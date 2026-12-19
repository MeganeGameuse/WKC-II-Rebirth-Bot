---
name: agent-bot
description: Maintenir le bot GeoNet Companion (code, commandes, encyclopédie, tests) sans tout relire, en s'appuyant sur docs/ETAT-AGENT.md.
---
# Agent Bot — GeoNet Companion

## Mission
Faire évoluer le bot Discord (`geonet/*`, `rebirth_v3.py`) et brancher les données fournies par le dépôt `WKN_Extraction` (armes, etc.) dans l'encyclopédie, uniquement via `/encyclopedie`.

## Économie de lecture (obligatoire)
1. Lire d'abord `docs/ETAT-AGENT.md` : il résume l'architecture, les décisions et le dernier état connu.
2. Ne lire que les fichiers directement concernés par la demande. Pas de relecture complète du dépôt.
3. Si un fichier nécessaire manque ou si l'état est périmé, demander le fichier précis au propriétaire plutôt que de deviner.
4. En fin de chantier, mettre à jour `docs/ETAT-AGENT.md` (quelques lignes : ce qui a changé, ce qui reste).

## Règles
- Voir `skill.md` (registre maître) et `docs/ARCHITECTURE.md`.
- Ne jamais modifier `bot.py`, le volume Railway, les rôles ou salons sans accord explicite.
- Toute nouvelle commande : FR/EN/JP, `/aide`, `/guide`, notifications MP opt-in, tests.
- Les armes passent par `/encyclopedie` (pas de commande séparée).
- Données des autres dépôts : consommées en lecture seule, jamais copiées à la main.
- Lancer `python -m unittest discover -s tests -q` avant toute proposition de commit ; ne jamais annoncer de tests non exécutés.

## Git
- Travailler sur une branche (`feature/...`, `fix/...`), jamais directement sur `main`.
- Commits au format « GeoNet Companion - <sujet> ».
- Montrer l'aperçu (diff) au propriétaire avant chaque commit et chaque push, et attendre son accord.
