# Rebirth — Espace aventurier

Mise à jour fonctionnelle du bot actuel, sans nouvelle numérotation publique et sans réinstallation du Discord.

## Installation GitHub et Railway

- Conserver le commit fonctionnel actuel (et sauvegarder le volume Railway avant de déployer).
- À la racine du dépôt, remplacer `rebirth_v3_ui.py` et `rebirth_notifications.py`, ajouter `rebirth_players.py` et cette notice.
- Ne pas remplacer `bot.py`, `rebirth_v3.py`, `rebirth_v3_storage.py` ou `requirements.txt`. Le suffixe interne des fichiers reste pour compatibilité ; aucune commande publique ne porte `_v3`.
- Garder `python rebirth_v3.py` comme commande de démarrage Railway. Garder les variables et le volume. Ne lancer ni installateur ni script de permissions.
- Vérifier le commit déployé, les logs et la synchronisation Discord. Pour afficher la nouvelle option « Mon espace personnel » dans un portail publié avant la mise à jour, publier un portail neuf avec `/publier_portail` ; ne supprimer l'ancien qu'après vérification si tu le souhaites. Les anciens boutons restent compatibles.

## Nouveautés

| Commande | Fonction |
|---|---|
| `/moi` | Menu personnel : fiche, informations avancées, avatar, historique des expéditions, préférences, notifications |
| `/avatar image:<capture>` | Ajouter une capture PNG/JPG/WebP de 2 Mo maximum |
| `/avatar retirer:True` | Retirer la capture |
| `/profil` | Carte enrichie ; consultation d'autrui en lecture seule et respect de la visibilité |
| `/audit` | Rapport privé de comparaison des rôles et panneaux de réactions à la référence historique, réservé aux personnes ayant Gérer le serveur |
| `/backup` | Sauvegarde SQLite sur le volume Railway (aucune base envoyée par MP), réservé aux personnes ayant Gérer le serveur |
| `/export` | Export privé de la configuration réelle pour comparer les permissions des salons, sans écriture |

Le formulaire avancé ajoute arme secondaire, réincarnations, version du jeu et biographie. Les préférences permettent de choisir un fuseau horaire, une langue souhaitée (FR/US/JP, mémorisée seulement) et une visibilité publique ou privée. Une fiche privée est masquée à autrui et retirée de l'annuaire. Les anciennes commandes restent accessibles ; le guide et le catalogue MP sont actualisés. Les MP de nouveautés sont réservés aux abonnés qui ont déjà reçu un guide, sans répétition sur un redémarrage identique. Les captures sont enregistrées dans SQLite et supprimées avec le profil ou via /avatar retirer. Choisir une capture sans informations personnelles.

## Protection du serveur

Le module ne crée, ne supprime, ne déplace ni ne modifie aucun rôle ou salon ; aucune modification d'overwrites ou de hiérarchie. Les événements historiques de rôle d'entrée, règlement, tickets et réactions de `bot.py` restent inchangés. L'audit signale les écarts (qui peuvent correspondre à des choix manuels) et ne les corrige pas. Il ne valide pas les permissions effectives de chaque membre : /export et un test avec un compte normal sont nécessaires. La table `rebirth_player_extra` et son trigger sont additifs. Lancer /backup et conserver également une copie indépendante du volume ; une sauvegarde dans le même volume ne protège pas contre sa suppression.

## Tests après déploiement

1. `/moi` : menu, formulaire avancé, préférences.
2. `/profil` : fiche personnelle, puis consultation par un autre joueur ; définir la fiche privée, vérifier l'annuaire et la consultation, repasser en public si souhaité.
3. `/avatar` : envoyer une capture valide, consulter la fiche après redémarrage, retirer la capture.
4. `/groupe`, `/sessions`, `/rejoindre` : vérifier les anciennes inscriptions. Voir l'historique dans /moi.
5. `/guide`, `/notifications` : vérifier le catalogue mis à jour et l'absence de doublons lors d'un redémarrage identique.
6. `/audit`, `/backup`, `/export` avec un administrateur et avec un membre normal (accès refusé pour ce dernier). Comparer les exports avant/après hors horodatage. Ne pas publier l'export ni la base sur GitHub.

## Retour arrière

Revenir au commit précédent dans GitHub/Railway. Ne pas supprimer le volume. Le code précédent ignore les nouveaux champs ; en particulier, il ne respecte pas le nouveau réglage « profil privé ». Si des joueurs ont choisi cette option, prévenir les membres et ne pas réactiver les anciens profils publics sans précaution. Les migrations sont additives, aucune restauration de base n'est nécessaire pour un simple rollback de code.

## Limites

Compilation Python, test SQLite local et inventaire statique des 26 commandes effectués. Pas de bibliothèque discord.py installée ici, ni connexion à Discord, Railway ou au dépôt privé. Les interactions Discord restent à valider. Les builds, favoris, distinctions, rappels, liste d'attente, salons vocaux temporaires, traduction intégrale et encyclopédie ne sont pas inclus. Aucun changement de permissions, y compris si certains salons sont déjà bloqués.
