# Monstres par zone dans l'encyclopédie (`/encyclopedie`)

Tous les monstres du jeu (BLUS30784 1.01) avec leurs zones : recherche par nom en FR / EN / JP, boutons **Monstres** et **Zone**.

- Fiche monstre : taille, PV de base (niveau mini / maxi), zones avec niveaux (terrain, quêtes, boss), parties du corps, butins référencés (noms, sans taux).
- Fiche zone : monstres rencontrés et leurs niveaux dans la zone. Les objets de butin ouvrent leur fiche.
- Les 8 monstres et la zone du lot Balastor gardent leur page d'origine ; les zones et la liste de monstres y sont ajoutées.
- Base séparée `data/rebirth_monsters.db` (lecture seule). Absente : l'encyclopédie fonctionne sans.
- Non importés : faiblesses (signification non confirmée), valeurs brutes de butin, textes de description.

## Régénérer

1. `python extract_monsters.py "F:\...\BLUS30784" --lang fr --out export_monstres`
2. `python tools/build_monsters_db.py export_monstres/all_monsters.json` → recrée `data/rebirth_monsters.db`
3. `python -m unittest discover -s tests -v`, puis commit de la base.
