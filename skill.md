# Registre maître V1.0
- GeoNet Yuvi comme référence ; aucune guilde jouable.
- Aucun statut de restauration inventé, preuve obligatoire pour publication staff.
- Gratuit, API officielle, aucun token dans GitHub.
- Installation additive, serveur cible explicite.
- V1 : structure, rôles, profils, sessions, suggestions, bugs, roadmap manuelle.
- À valider : nom Rebirth, forums, permissions réelles, capacités des quêtes, tutoriels, sources GeoNet.
- Futur : synchronisation GitHub autorisée, votes, événements, traduction, sauvegarde structurelle et tests de non-régression.


## Architecture actuelle
- Lanceur Railway : `python rebirth_v3.py`, conserver le volume et `bot.py`.
- Modules : `geonet/core`, `community`, `encyclopedia`, `localization`, `support`, `tutorials`.
- Données jeu en lecture seule : `data/rebirth_game.db` ; sources : `data/sources/`.
- Toute évolution conserve FR/EN/JP, notifications MP opt-in et tests ; aucun changement de rôles/salons sans accord.
- Les photos approuvées sont remplaçables uniquement après validation du propriétaire ; les membres peuvent proposer une autre photo.
- Soutien : 100 EUR/mois par défaut, PayPal.Me, vérification des paiements manuelle.
- Ne pas versionner la base communautaire, les sauvegardes ni les secrets.
- Voir `docs/ARCHITECTURE.md`.

## Écosystème 3 dépôts
- Bot (ici), `WKN_Extraction` (données du jeu, lecture seule pour le bot), `WKC-Rebirth-Mods` (patchs, traduction JAP, outils).
- Avant tout chantier : lire `docs/ETAT-AGENT.md` et `docs/agents/agent-bot.md`, ne lire que les fichiers concernés, mettre l'état à jour ensuite.
- Git : branche dédiée, commit « GeoNet Companion - <sujet> », aperçu validé par le propriétaire avant commit et push.

## Archiviste royal
- Module `geonet/editorial` : `/editorial` propriétaire, `/salons` joueurs. 46 salons de référence ; aucun changement de structure Discord.
- Consulter `docs/agents/agent-editorial-discord.md` et `docs/AUDIT-EDITORIAL-DISCORD.md` avant chaque publication. Prévisualiser, vérifier les contenus présents, publier uniquement sur confirmation ; préserver les panneaux fonctionnels.
- Conserver les références SQLite et les trois langues. Pas de statut de jeu ni de progression inventés. Maintenance technique indépendante.
