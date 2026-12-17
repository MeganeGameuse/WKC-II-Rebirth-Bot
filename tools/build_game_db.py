"""Rebuild the scoped game DB from the supplied Balastor export; no community DB access."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import sqlite3
import tempfile
from collections import Counter

ROOT=Path(__file__).resolve().parents[1]
SCHEMA='''
PRAGMA foreign_keys=ON;
CREATE TABLE entity(id TEXT PRIMARY KEY,kind TEXT NOT NULL CHECK(kind IN ('monster','item','zone')),fr TEXT NOT NULL,en TEXT NOT NULL,ja TEXT NOT NULL);
CREATE TABLE enemy_group(id TEXT PRIMARY KEY,monster_id TEXT NOT NULL REFERENCES entity(id),map_id TEXT NOT NULL REFERENCES entity(id),profile_id TEXT NOT NULL,table_id TEXT NOT NULL,context TEXT NOT NULL CHECK(context IN ('scenario','local')),source_pointer TEXT NOT NULL);
CREATE TABLE hp(monster_id TEXT REFERENCES entity(id),profile_id TEXT,level INTEGER CHECK(level>0),base_hp INTEGER CHECK(base_hp>0),PRIMARY KEY(monster_id,profile_id,level));
CREATE TABLE drop_ref(table_id TEXT,subgroup INTEGER,source_offset INTEGER,item_id TEXT REFERENCES entity(id),raw_value INTEGER,raw_bound_1 INTEGER,raw_bound_2 INTEGER,PRIMARY KEY(table_id,subgroup,source_offset));
CREATE TABLE metadata(key TEXT PRIMARY KEY,value TEXT NOT NULL);
CREATE INDEX group_monster ON enemy_group(monster_id);
CREATE INDEX group_table ON enemy_group(table_id);
CREATE INDEX drop_item ON drop_ref(item_id);
CREATE INDEX entity_kind ON entity(kind);
'''

def build(source, target):
    source,target=Path(source),Path(target)
    for line in (source/'SHA256.txt').read_text().splitlines():
        digest, filename=line.split()
        if filename not in {'README.md','monstres.csv','pv_base.csv','drops.csv','balastor.json','manifest.json','validation.json'}: raise ValueError('Unexpected source file')
        if hashlib.sha256((source/filename).read_bytes()).hexdigest()!=digest: raise ValueError('SHA256 mismatch: '+filename)
    def csvrows(n):
        with (source/n).open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))
    data=json.loads((source/'balastor.json').read_text(encoding='utf-8-sig'))
    manifest=json.loads((source/'manifest.json').read_text())
    monsters=csvrows('monstres.csv'); hp=csvrows('pv_base.csv'); drops=csvrows('drops.csv')
    assert len(monsters)==manifest['monsters'] and len(hp)==manifest['hp_rows'] and len(drops)==manifest['drop_reference_rows']
    assert len(data['groups'])==manifest['scenario_groups']+manifest['map_local_groups']
    refs=[]
    for tid,table in data['drop_tables'].items():
        for s in table['subgroups']:
            for x in s['item_references']:
                refs.append((tid,s['subgroup_index'],x['source_offset'],x['resolved_item'],x['raw_value'],*s['raw_bounds_pair']))
    assert Counter((a,b,d,e,f,g) for a,b,c,d,e,f,g in refs)==Counter((x['table_id'],int(x['subgroup_index']),x['item_id'],int(x['raw_value']),int(x['raw_bound_1']),int(x['raw_bound_2'])) for x in drops)
    js={m['id']:m for m in data['monsters']}
    for m in monsters:
        assert all(m[k]==js[m['id']]['names'][k] for k in ('fr','en','ja'))
    items={}
    for x in drops:
        value=(x['item_id'],'item',x['name_fr'],x['name_en'],x['name_ja'])
        if x['item_id'] in items: assert items[x['item_id']]==value
        items[x['item_id']]=value
    target.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        staged=Path(tmp)/'game.db'; c=sqlite3.connect(staged)
        try:
            c.executescript(SCHEMA)
            c.executemany('INSERT INTO entity VALUES(?,?,?,?,?)', [(m['id'],'monster',m['fr'],m['en'],m['ja']) for m in monsters]+list(items.values())+[(data['map_id'],'zone',data['names']['fr'],data['names']['en'],data['names'].get('ja',''))])
            c.executemany('INSERT INTO enemy_group VALUES(?,?,?,?,?,?,?)',[(g['group_id'],g['monster_base_id'],data['map_id'],g['profile_id'],g['drop_table_id'],'scenario' if g['group_id'].startswith('qs1001:') else 'local',g['source_pointer']) for g in data['groups']])
            c.executemany('INSERT INTO hp VALUES(?,?,?,?)',[(x['monster_id'],x['profile_id'],int(x['level']),int(x['base_hp_max'])) for x in hp])
            c.executemany('INSERT INTO drop_ref VALUES(?,?,?,?,?,?,?)',refs)
            c.executemany('INSERT INTO metadata VALUES(?,?)',[('schema','1'),('scope','Balastor f02 / qs1001'),('versions','BLUS30784 01.01 / BCJS30042 01.15 (3 identical payloads reported)'),('manifest',json.dumps(manifest)),('limits',json.dumps(data['limits'])),('validation',(source/'validation.json').read_text())])
            assert c.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
            assert not c.execute('PRAGMA foreign_key_check').fetchall()
            assert not c.execute('SELECT DISTINCT h.monster_id,h.profile_id FROM hp h LEFT JOIN enemy_group g ON h.monster_id=g.monster_id AND h.profile_id=g.profile_id WHERE g.id IS NULL').fetchall()
            assert not c.execute('SELECT DISTINCT g.table_id FROM enemy_group g LEFT JOIN drop_ref d ON g.table_id=d.table_id WHERE d.table_id IS NULL').fetchall()
            c.commit()
        finally: c.close()
        staged.replace(target)
    return len(items)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--source',type=Path,default=ROOT/'data'/'sources'/'balastor');p.add_argument('--output',type=Path,default=ROOT/'data'/'rebirth_game.db');a=p.parse_args();print('Distinct items:',build(a.source,a.output))
