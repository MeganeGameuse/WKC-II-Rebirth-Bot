"""Local ledger for administrator-verified PayPal payments; no PayPal API claims."""
import hashlib
import re
from datetime import datetime, date, timezone
from decimal import Decimal, InvalidOperation
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

PARIS=ZoneInfo('Europe/Paris')
DEFAULT_GOAL=10000

def month(now=None):
    return (now or datetime.now(timezone.utc)).astimezone(PARIS).strftime('%Y-%m')

def day(value):
    d=date.fromisoformat(value)
    if d.isoformat()!=value or d>datetime.now(PARIS).date(): raise ValueError('Date invalide / Invalid date / 日付が無効')
    return value

def cents(value, zero=False):
    s=str(value).strip().replace(',','.')
    if not re.fullmatch(r'\d{1,7}(?:\.\d{1,2})?',s): raise ValueError('Montant EUR invalide / Invalid EUR amount / 金額が無効')
    n=int(Decimal(s)*100)
    if n< (0 if zero else 1): raise ValueError('Montant positif requis / Positive amount required / 正の金額が必要')
    return n

def refhash(ref):
    s=ref.strip().upper()
    if not re.fullmatch(r'[A-Z0-9-]{8,64}',s): raise ValueError('Référence invalide / Invalid reference / 取引IDが無効')
    return hashlib.sha256(s.encode()).hexdigest()

def paypal_url(value):
    if not value: return ''
    p=urlsplit(value.strip())
    if p.scheme!='https' or p.netloc.lower()!='paypal.me' or not re.fullmatch(r'/[A-Za-z0-9]{1,50}/?',p.path) or p.query or p.fragment: raise ValueError('Lien https://paypal.me/… requis / required / が必要')
    return 'https://paypal.me/'+p.path.strip('/')

def migrate(db):
    with db:
        db.executescript('''CREATE TABLE IF NOT EXISTS rebirth_don_config(gid INTEGER PRIMARY KEY, role_id INTEGER, channel_id INTEGER, message_id INTEGER);
        CREATE TABLE IF NOT EXISTS rebirth_don_goals(gid INTEGER, month TEXT, cents INTEGER NOT NULL CHECK(cents>0), PRIMARY KEY(gid,month));
        CREATE TABLE IF NOT EXISTS rebirth_don_payments(gid INTEGER, ref TEXT, uid INTEGER NOT NULL, paid TEXT NOT NULL, gross INTEGER NOT NULL, fee INTEGER NOT NULL, actor INTEGER NOT NULL, reversed INTEGER NOT NULL DEFAULT 0, PRIMARY KEY(gid,ref));
        CREATE TABLE IF NOT EXISTS rebirth_don_refunds(gid INTEGER, ref TEXT, payment TEXT NOT NULL, paid TEXT NOT NULL, debit INTEGER NOT NULL, actor INTEGER NOT NULL, full INTEGER NOT NULL, PRIMARY KEY(gid,ref));
        CREATE TABLE IF NOT EXISTS rebirth_don_visibility(gid INTEGER,uid INTEGER, public INTEGER NOT NULL DEFAULT 0, PRIMARY KEY(gid,uid));''')

def config(db,gid):
    return db.execute('SELECT role_id,channel_id,message_id FROM rebirth_don_config WHERE gid=?',(gid,)).fetchone() or (None,None,None)

def set_config(db,gid,role,ch,msg):
    with db: db.execute('INSERT INTO rebirth_don_config VALUES(?,?,?,?) ON CONFLICT(gid) DO UPDATE SET role_id=excluded.role_id,channel_id=excluded.channel_id,message_id=excluded.message_id',(gid,role,ch,msg))

def goal(db,gid,m):
    row=db.execute('SELECT cents FROM rebirth_don_goals WHERE gid=? AND month<=? ORDER BY month DESC LIMIT 1',(gid,m)).fetchone()
    return row[0] if row else DEFAULT_GOAL

def set_goal(db,gid,n):
    with db: db.execute('INSERT INTO rebirth_don_goals VALUES(?,?,?) ON CONFLICT(gid,month) DO UPDATE SET cents=excluded.cents',(gid,month(),n))

def record(db,gid,uid,ref,paid,gross,fee,actor):
    h=refhash(ref); day(paid)
    if not 0<=fee<gross: raise ValueError('Frais invalides / Invalid fee / 手数料が無効')
    with db:
        if db.execute('SELECT 1 FROM rebirth_don_refunds WHERE gid=? AND ref=?',(gid,h)).fetchone(): raise ValueError('Référence déjà utilisée / Reference already used / 使用済みID')
        return db.execute('INSERT OR IGNORE INTO rebirth_don_payments(gid,ref,uid,paid,gross,fee,actor) VALUES(?,?,?,?,?,?,?)',(gid,h,uid,paid,gross,fee,actor)).rowcount==1

def refund(db,gid,original,reference,paid,debit,full,actor):
    h,r=refhash(original),refhash(reference); day(paid)
    with db:
        if db.execute('SELECT 1 FROM rebirth_don_refunds WHERE gid=? AND ref=?',(gid,r)).fetchone(): return None
        if db.execute('SELECT 1 FROM rebirth_don_payments WHERE gid=? AND ref=?',(gid,r)).fetchone(): raise ValueError('Référence déjà utilisée / Reference already used / 使用済みID')
        p=db.execute('SELECT uid,paid,gross,reversed FROM rebirth_don_payments WHERE gid=? AND ref=?',(gid,h)).fetchone()
        if not p or p[3] or paid<p[1]: raise ValueError('Paiement introuvable ou annulé / Invalid payment / 支払いが無効')
        prev=db.execute('SELECT COALESCE(SUM(debit),0) FROM rebirth_don_refunds WHERE gid=? AND payment=?',(gid,h)).fetchone()[0]
        if debit<=0 or prev+debit>p[2]: raise ValueError('Remboursement invalide / Invalid refund / 返金額が無効')
        db.execute('INSERT INTO rebirth_don_refunds VALUES(?,?,?,?,?,?,?)',(gid,r,h,paid,debit,actor,int(full)))
        if full: db.execute('UPDATE rebirth_don_payments SET reversed=1 WHERE gid=? AND ref=?',(gid,h))
        return p[0]

def totals(db,gid,m):
    gross,fee,count=db.execute('SELECT COALESCE(SUM(gross),0),COALESCE(SUM(fee),0),COUNT(*) FROM rebirth_don_payments WHERE gid=? AND substr(paid,1,7)=?',(gid,m)).fetchone()
    refunds=db.execute('SELECT COALESCE(SUM(debit),0) FROM rebirth_don_refunds WHERE gid=? AND substr(paid,1,7)=?',(gid,m)).fetchone()[0]
    return dict(gross=gross,fee=fee,count=count,refund=refunds,net=gross-fee-refunds,goal=goal(db,gid,m))

def history(db,gid,uid):
    return db.execute('SELECT paid,gross,fee,reversed FROM rebirth_don_payments WHERE gid=? AND uid=? ORDER BY paid DESC LIMIT 20',(gid,uid)).fetchall()

def eligible(db,gid,uid):
    return bool(db.execute('''SELECT 1 FROM rebirth_don_payments p WHERE gid=? AND uid=? AND reversed=0 AND gross-fee>(SELECT COALESCE(SUM(debit),0) FROM rebirth_don_refunds r WHERE r.gid=p.gid AND r.payment=p.ref)''',(gid,uid)).fetchone())

def visible(db,gid,uid):
    row=db.execute('SELECT public FROM rebirth_don_visibility WHERE gid=? AND uid=?',(gid,uid)).fetchone()
    return bool(row and row[0])

def set_visible(db,gid,uid,value):
    with db: db.execute('INSERT INTO rebirth_don_visibility VALUES(?,?,?) ON CONFLICT(gid,uid) DO UPDATE SET public=excluded.public',(gid,uid,int(value)))

def public_badge(db,gid,uid):
    if not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='rebirth_don_payments'").fetchone(): return False
    return visible(db,gid,uid) and eligible(db,gid,uid)
