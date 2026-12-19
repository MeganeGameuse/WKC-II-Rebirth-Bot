# ⚜️ White Knight Chronicle Rebirth — GeoNetCompanion

Bot Discord communautaire pour White Knight Chronicles II. Profils RPG, sessions multijoueurs, builds, distinctions, tutoriels, encyclopédie et soutien communautaire. Interfaces principales en français, anglais et japonais.

## Écosystème (3 dépôts reliés)

| Dépôt | Rôle |
|---|---|
| **WKC-II-Rebirth-Bot** (ici) | Le bot Discord GeoNet Companion |
| **WKN_Extraction** | Données extraites du jeu (armes, etc.), source de l'encyclopédie |
| **WKC-Rebirth-Mods** | Patchs RPCS3, traduction JAP, convertisseur de saves, notes de reverse |

Suivi du chantier : [ROADMAP.md](ROADMAP.md) · état de l'agent : [docs/ETAT-AGENT.md](docs/ETAT-AGENT.md) · agent du dépôt : [docs/agents/agent-bot.md](docs/agents/agent-bot.md).

## Démarrage

Production Railway : `python rebirth_v3.py`.

Le bot s'appuie sur le volume Railway existant ; ne pas créer une nouvelle base communautaire ni modifier `bot.py` sans vérifier le chemin de stockage. Les variables et secrets restent dans Railway. `REBIRTH_PAYPAL_ME` configure le lien public de soutien ; les paiements sont validés manuellement avec le compte PayPal actuel.

## Organisation

| Dossier | Responsabilité |
|---|---|
| `geonet/core` | Portail, stockage, réactions, notifications |
| `geonet/community` | Joueurs, expéditions, builds, distinctions |
| `geonet/encyclopedia` | Recherche du jeu, bestiaire et photos |
| `geonet/localization` | Traductions et préférences linguistiques |
| `geonet/support` | Participations, compteur, gestion du rôle donateur |
| `geonet/tutorials` | Guides officiels et leurs traductions |
| `data` | Catalogue du jeu et sources Codex |
| `tests` | Tests automatisés |
| `tools` | Outils de maintenance |
| `docs` | Documentation et historique |

Voir [architecture et maintenance](docs/ARCHITECTURE.md). Le README d'origine du lot Balastor est conservé dans `data/sources/balastor/README.md` avec son empreinte originale. Les anciens guides de mise à jour sont dans `docs/historique/`.

## Tests locaux

```bash
python -m unittest discover -s tests -q
python -m compileall -q geonet rebirth_v3.py tests tools
```

Les tests ne nécessitent ni token ni connexion au serveur Discord ; ils ne remplacent pas les vérifications en production. L'encyclopédie initiale couvre Balastor, et ne confirme pas les taux de drop ou les conditions d'apparition.

## Règles de maintenance

Sauvegarder avant migration, préserver les données de production, éviter toute reconfiguration automatique des rôles et salons, maintenir les traductions FR/EN/JP et les notifications lors des nouvelles commandes. Ne jamais déposer `.env`, `community.sqlite3`, ses sauvegardes ni les données financières sur GitHub.
