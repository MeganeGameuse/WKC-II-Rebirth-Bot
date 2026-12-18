# Objets dans l'encyclopédie (`/encyclopedie`)

Tous les objets hors armes de White Knight Chronicles II (BLUS30784 1.01) : armures, boucliers, accessoires, consommables,
matériaux, marchandises, objets clés, équipements artéfacts, jetons de quête, pièces de Georama. Recherche par nom en FR / EN / JP
dans `/encyclopedie nom:` ou menu « Objets par catégorie » de l'accueil.

- Fiche : catégorie, niveau, grade, DEF/RÉS, poids, améliorations, bonus, résistances, prix, fabrication et objets que celui-ci permet de fabriquer.
  Les ingrédients et produits qui existent dans la base ouvrent leur fiche via le sélecteur.
- Les 94 objets du lot Balastor gardent leur page d'origine (monstres qui les lâchent) ; les données d'objet y sont ajoutées.
- Base séparée `data/rebirth_objects.db` (lecture seule). Absente : l'encyclopédie fonctionne sans objets.
- Aucun texte de description du jeu, chemin de modèle 3D ni coordonnée d'icône n'est importé. Éléments, résistances, bonus et poids restent en anglais.
- Les variantes d'objets propres à une quête (identifiant contenant `@`) sont ignorées. Les lieux d'obtention (boutiques, butins hors Balastor, récolte) ne sont pas encore reliés.

## Régénérer

1. `python extract_items.py "F:\...\BLUS30784" --lang fr --out export_objets`
2. `python tools/build_objects_db.py export_objets/all_items.json` → recrée `data/rebirth_objects.db`
3. `python -m unittest discover -s tests -v`, puis commit de la base (le JSON source de plusieurs Mo n'est pas versionné).
