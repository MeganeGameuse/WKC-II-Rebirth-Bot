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
