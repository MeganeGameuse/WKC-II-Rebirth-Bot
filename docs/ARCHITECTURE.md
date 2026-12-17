# White Knight Chronicle Rebirth — Architecture GeoNetCompanion

## Organisation cible

```text
WKC-II-Rebirth-Bot/
├── rebirth_v3.py                  # Lanceur Railway, inchangé en nom
├── bot.py                         # Socle historique, configuration locale préservée
├── rebirth_update.py              # Migration historique, utilisée par bot.py
├── rebirth_textes.py              # Descriptions et règlement historiques
├── requirements.txt
├── .gitignore
├── .gitattributes
├── .env.example
├── skill.md
├── README.md
├── geonet/
│   ├── core/                      # Démarrage UI, stockage, réactions, notifications
│   ├── community/                 # Profils, multi, builds, distinctions
│   ├── encyclopedia/              # Recherche, fiches, photos et modération
│   ├── localization/              # FR/EN/JP, catalogue TSV et préférences
│   ├── support/                   # Soutien PayPal, compteur, registre
│   ├── tutorials/                 # Tutoriels et traductions
│   └── editorial/                 # Archiviste royal, catalogue et publications
├── data/
│   ├── rebirth_game.db            # Données du jeu, lecture seule
│   └── sources/balastor/           # Sources Codex, manifest et empreintes
├── tests/
├── tools/build_game_db.py
└── docs/
    ├── ARCHITECTURE.md
    └── historique/                # Instructions des anciens correctifs (obsolètes)
```

Les noms des modules sont conservés pour faciliter les comparaisons. Les imports Python utilisent les chemins de paquets. Le lanceur, `bot.py` et ses deux dépendances historiques restent à la racine afin de préserver la configuration Railway personnelle et les éventuels usages historiques. Aucun changement de fonctionnalité ou de permissions.

## Production

Commande Railway : `python rebirth_v3.py`. Ne pas exécuter les modes `install` historiques pour une mise à jour ordinaire. Ne pas déplacer la base communautaire `community.sqlite3` ni le volume Railway. Les profils, photos, donations, préférences et sauvegardes y demeurent. Le catalogue `data/rebirth_game.db` est distinct et versionnable si les droits le permettent. Les exports originaux sont conservés octet pour octet. Le lien PayPal et les secrets restent dans Railway. Ne pas publier des données propriétaires sans autorisation.

## Ce qui peut quitter le dépôt après validation

- Anciens ZIP de mises à jour (copie locale ou historique Git, pas de dépendance de production).
- Scripts ponctuels `MAJ_DESCRIPTIONS.*`, `MAJ_ROLES.*`, `MAJ_REGION.*`, `MAJ_HIERARCHIE.*`, `MAJ_V28.bat`, `AUDIT_V28.bat` ; ne les lancer ni depuis Railway ni pour cette migration. Garder hors dépôt si souhaité. Les autres anciens `.bat` de démarrage/installation sont facultatifs, et doivent être vérifiés avant retrait si encore utilisés localement.
- Anciens `LIRE-MOI*.txt`, `MAJ-V2.txt`, `MAJ-PATCH.txt`, `TEST_V3.md`, `MISE_A_JOUR.md`, `EVOLUTION_GEONET.md`, `INSTALLATION-LANGUES.md` : archive historique, pas des dépendances de production. Les déplacer dans `docs/historique/` ou garder hors dépôt. Les six guides récents du dépôt sont déplacés ; leurs anciennes instructions ne s'appliquent plus à la nouvelle architecture.
- `__pycache__/`, `.pytest_cache/`, `.venv/`, journaux de développement : non requis dans Git, mais ne pas supprimer un environnement local utilisé sans le recréer.
- Les anciens modules racine et l'ancien dossier de sources sont déplacés automatiquement. Ne pas en conserver de copie concurrente à la racine.

## À ne jamais supprimer à l'aveugle

`bot.py`, `rebirth_v3.py`, `rebirth_update.py`, `rebirth_textes.py`, `requirements.txt`, fichiers de configuration du déploiement, modules dans `geonet/`, catalogue TSV, base de jeu, sources, tests, scripts de reconstruction et éventuel `skill.md`. Les fichiers inconnus de la copie de référence sont laissés en place. Conserver les sauvegardes locales hors Git ; ne jamais supprimer la base de production.

Si `.env`, une base communautaire ou un export privé ont été suivis par Git, `.gitignore` ne les retire pas de l'historique. Les retirer de l'index séparément après sauvegarde, vérifier l'exposition et renouveler les secrets concernés. Ne pas pousser le dossier de migration ou les sauvegardes.

## Validation

`python -m unittest discover -s tests -q`

`python -m compileall -q geonet rebirth_v3.py tests tools`

`python tools/build_game_db.py --output /chemin/vers/base-test.db` (utiliser un chemin hors production). L'importateur actuel concerne uniquement Balastor.

Après déploiement : `/audit`, `/moi`, `/multijoueur`, `/build`, `/distinctions`, `/encyclopedie`, `/monstre`, `/photos_en_attente`, `/financement`, `/guide`. Vérifier les boutons existants, les traductions, le compteur et la conservation des données. Ne pas republier les panneaux sauf nécessité.

## Archiviste royal
`/editorial` (propriétaire) et `/salons` (membres). Catalogue FR/EN/JP dans `geonet/editorial/catalogue.json`. Les références et décisions sont dans SQLite communautaire. Voir `docs/INSTALLATION-EDITORIAL.md`.
