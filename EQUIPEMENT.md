# Armes dans l'encyclopédie (`/encyclopedie`)

Les armes de White Knight Chronicles II (BLUS30784 1.01) sont consultables comme les monstres et objets de Balastor,
avec `/encyclopedie nom:` (autocomplétion FR / EN / JP) ou depuis l'accueil de l'encyclopédie (menu « Armes par catégorie »).
Chaque fiche : catégorie, niveau, grade, ATQ/MAG, poids, améliorations, effets, recette de forge et armes que celle-ci permet de forger.

## Données

- Base **séparée** : `data/rebirth_equipment.db` (lecture seule). `rebirth_game.db` (lot Balastor) n'est pas touchée.
- Si la base d'armes est absente, l'encyclopédie fonctionne comme avant, sans armes.
- Seuls les **noms, statistiques numériques et recettes** sont versionnés. Les textes de description du jeu ne sont
  ni exportés dans la base ni commités.
- Les noms japonais sont facultatifs (`n_ja`) ; sans eux, l'affichage JP retombe sur l'anglais.
- Effets / éléments / types de dégâts / poids : libellés anglais d'origine, non traduits.

## Régénérer

1. Extraire (poste local, jeu copié) : `python extract_weapons.py "F:\...\BLUS30784" --lang fr --out export`
2. Copier `export/all_weapons.json` dans `data/sources/equipement/` (retirer au besoin les champs `d`, `d_fr`, `mdl`, `ic`).
3. `python tools/build_equipment_db.py` → recrée `data/rebirth_equipment.db`.
4. `python -m unittest discover -s tests -v`, puis commit des sources et de la base.

Ne jamais commiter les fichiers du jeu (`.psarc`, `.hpk`, dossier `USRDIR`).
