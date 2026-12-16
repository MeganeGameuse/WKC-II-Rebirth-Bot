# White Knight Chronicle Rebirth — Remplacement des photos du bestiaire

Correctif ciblé pour la mise à jour Photos du Bestiaire déjà installée. Aucun changement de rôle, salon, permission, dons ou données de jeu.

## Installation

1. Exécuter `/backup`, récupérer la sauvegarde et conserver le commit stable.
2. Extraire les fichiers du ZIP à la racine du dépôt GitHub et remplacer les fichiers homonymes. Ne jamais remplacer `community.sqlite3`, `rebirth_game.db` ou `bot.py`.
3. Commit : `GeoNet - Remplacement des photos du bestiaire`.
4. Railway conserve `python rebirth_v3.py`, son volume et toutes ses variables. Le module est déjà installé par le démarrage précédent. Aucun ajout de dépendance.

## Joueurs

- `/photo_monstre` accepte désormais les monstres déjà illustrés dans l'autocomplétion. Joindre une image autorisée PNG, JPG ou WebP de 2 Mio maximum ; source capture ou guide autorisé.
- Sur la fiche, le bouton « Proposer une autre photo » affiche les instructions, même lorsqu'une image est approuvée. Le bouton n'est pas un téléversement direct.
- La photo officielle reste inchangée tant que la nouvelle proposition n'est pas validée. Un refus ne supprime pas l'ancienne image. Une proposition identique à l'image actuelle est refusée.
- Les limites existantes de demandes ouvertes sont conservées. Les interfaces joueurs sont en français, anglais et japonais.

## Propriétaire du serveur

- `/modifier_photo_monstre nom:Kibble image:<fichier>` : proposer directement une nouvelle image. Cette commande est contrôlée par l'identifiant du propriétaire actuel du serveur, pas simplement par le rôle administrateur. Elle utilise la même confirmation privée pour éviter un remplacement accidentel.
- Pour chaque proposition de remplacement, le MP affiche l'image officielle actuelle et l'image proposée. « Valider cette image » rend la nouvelle image officielle ; « Refuser » conserve l'image actuelle. Seul le propriétaire peut cliquer valablement. Les autres demandes ouvertes pour ce monstre sont closes lors d'une validation, afin d'éviter les remplacements obsolètes. Les membres peuvent ensuite proposer de nouvelles images.
- `/photos_en_attente` permet de renvoyer les demandes non traitées si les MP sont fermés ou perdus. Les boutons persistants et leurs identifiants sont conservés.
- Les fiches déjà ouvertes ne sont pas modifiées à distance ; rouvrir `/monstre` ou naviguer dans l'encyclopédie pour voir la nouvelle image.

## Migration et retour arrière

La migration ajoute une colonne `replaces_id` et une table `rebirth_monster_photo_current` qui pointe vers une seule photo officielle par monstre et serveur. Les photos déjà approuvées sont reprises sans modification. Les anciens enregistrements approuvés restent immuables, y compris leurs BLOB et métadonnées. L'index unique historique des approbations est remplacé par la clé unique du pointeur courant ; les triggers de verrouillage des anciennes lignes approuvées sont conservés. Les anciennes images sont conservées dans SQLite (pas encore d'interface de restauration des versions). Surveiller la taille des sauvegardes. Une fois plusieurs versions approuvées, ne pas redéployer l'ancien module qui attend une unique ligne approuvée par monstre : en cas de retour arrière, restaurer une sauvegarde compatible réalisée avant cette migration, en tenant compte des nouvelles données communautaires créées depuis.

Les nouveautés et le guide des commandes sont actualisés, ce qui déclenche le mécanisme de notification MP pour les membres éligibles et abonnés. Aucun MP collectif forcé.

## Validation

Tester avec un membre normal, un administrateur non propriétaire et le propriétaire. Vérifier la proposition d'une nouvelle image sur un monstre déjà illustré, le MP avec les deux images, le refus, la confirmation du propriétaire, la conservation de la nouvelle photo après redémarrage, la fermeture des demandes concurrentes et l'impossibilité d'approuver avec un autre compte. Tester la commande réservée et les trois langues. Contrôler également `/soutenir` et les profils.

Tests locaux : 158 réussis (151 précédents adaptés aux nouvelles règles + 7 supplémentaires). Tests Discord simulés, sans connexion réelle. Contrôles de taille et signature d'image inchangés ; pas de décodage complet ni de vérification automatique du contenu visuel.
