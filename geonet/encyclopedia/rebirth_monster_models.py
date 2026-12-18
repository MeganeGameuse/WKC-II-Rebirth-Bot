"""Rendered 3D model pictures of monsters (data/monster_models/<creature id>.png, transparent PNG). Optional: absent = no picture."""
import io
from pathlib import Path

DIR = Path(__file__).resolve().parents[2] / 'data' / 'monster_models'
LAYOUTS = ('mobile', 'pc', 'big', 'full')

TEXT = {
 'FR': dict(enlarge='Agrandir', back='Fiche', full='Fiche complète', mobile='Affichage mobile', pc='Affichage PC', model='Modèle 3D', loot='Butins', more='+ {n} autres', hp='PV', size='Taille', level='Niv.'),
 'US': dict(enlarge='Enlarge', back='Card', full='Full card', mobile='Mobile view', pc='Desktop view', model='3D model', loot='Drops', more='+ {n} more', hp='HP', size='Size', level='Lv.'),
 'JP': dict(enlarge='拡大', back='戻る', full='詳細', mobile='モバイル表示', pc='PC表示', model='3Dモデル', loot='ドロップ', more='＋{n}件', hp='HP', size='サイズ', level='Lv.'),
}


def tx(lang): return TEXT.get(lang, TEXT['FR'])
def path(creature_id):
    p = DIR / f'{creature_id}.png'
    return p if creature_id and '/' not in str(creature_id) and p.is_file() else None
def has(creature_id): return path(creature_id) is not None
def attachment(creature_id):
    """discord.File of the picture (new object each call: a File can only be sent once)."""
    import discord
    return discord.File(io.BytesIO(path(creature_id).read_bytes()), filename='modele.png')


def group_names(names, more_text, lang='FR', limit=6):
    """Families of loot: 'Noix Douloureuse', 'Noix Explosive'… → 'Noix ×4' (FR: first word, EN: last word). Single items keep their name."""
    fam = {}
    for n in names:
        w = n.split()
        key = n if len(w) < 2 or lang == 'JP' else (w[-1] if lang == 'US' else w[0])
        fam.setdefault(key, []).append(n)
    out = [items[0] if len(items) == 1 else f'{key} ×{len(items)}' for key, items in fam.items()]
    if len(out) == limit + 1: limit += 1
    shown, rest = out[:limit], out[limit:]
    return ' · '.join(shown) + (' · ' + more_text.format(n=len(rest)) if rest else '')
