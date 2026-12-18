# Armurerie royale (`/arme`)

Encyclopédie des armes de White Knight Chronicles II (BLUS30784 1.01) : niveau, grade, ATQ/MAG, poids,
améliorations, effets et recette de forge, en FR / US / JP.

## Données

- Base **séparée** : `data/rebirth_equipment.db` (lecture seule). `rebirth_game.db` (lot Balastor) n'est pas touchée.
- Si la base est absente, `/arme` répond « base indisponible » sans planter le bot.
- Seuls les **noms, statistiques numériques et recettes** sont versionnés. Les textes de description du jeu ne sont
  ni exportés dans la base ni commités.
- Les noms japonais sont facultatifs (`n_ja`) ; sans eux, l'affichage JP retombe sur l'anglais.
- Effets / éléments / types de dégâts : libellés anglais d'origine, non traduits.

## Régénérer

1. Extraire (poste local, jeu copié) :
   `python extract_weapons.py "F:\...\BLUS30784" --lang fr --out export`
2. Copier dans `data/sources/equipement/` : tous les `<type>.json` et `materials.json` (pas `all_weapons.json`, pas les `.csv`).
3. `python tools/build_equipment_db.py` → crée `data/rebirth_equipment.db`.
4. `python -m unittest discover -s tests -v`, puis commit des sources + de la base.

Ne jamais commiter les fichiers du jeu (`.psarc`, `.hpk`, dossier `USRDIR`).

## Commande

`/arme nom:` — autocomplétion sur les trois langues ; sans nom : menu des catégories. Réponses privées.
Les ingrédients de recette qui sont eux-mêmes des armes (amélioration « +N requis ») ouvrent la chaîne via « Sert à forger ».
