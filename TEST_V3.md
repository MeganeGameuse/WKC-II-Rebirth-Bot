# ⚔️ WKC II Rebirth — V3.0 Bêta 1

Extension de test de la V2.8, sans remplacement de `bot.py` et sans modification automatique des rôles, salons, réactions ou permissions. Les commandes historiques restent disponibles. Le code GitHub réellement déployé n'a pas été fourni : la compatibilité est basée sur l'archive V2.8 et sur la modification SQLite Railway décrite précédemment.

## Déployer sur Railway

1. Conserver le dernier commit GitHub fonctionnel et sauvegarder le volume Railway avant toute manipulation. Ne jamais déposer `.env`, `community.sqlite3`, `backups/` ou le JSON de configuration sur GitHub.
2. Extraire le ZIP. Envoyer **seulement** `rebirth_v3.py`, `rebirth_v3_ui.py`, `rebirth_v3_storage.py` et `TEST_V3.md` à la racine du dépôt, à côté de `bot.py`. Faire un commit `V3.0 beta 1`. Aucun remplacement du bot existant, des dépendances ou des autres fichiers.
3. Garder les variables Railway, le volume et une seule instance du bot. Dans Settings → Deploy → Custom Start Command, remplacer `python bot.py run` par `python rebirth_v3.py` puis déployer. Ne pas lancer le bot local.
4. Lire les logs : sauvegarde SQLite créée, interfaces enregistrées, commandes synchronisées, puis « Bot actif V2.8 » (message hérité du bot ; le message V3 confirme que l'extension est chargée).
5. En cas d'erreur, remettre `python bot.py run` et redéployer. Cela remet en service le code V2.8 ; les deux tables V3 et le déclencheur restent dans SQLite. Ne pas supprimer le volume. Ne pas restaurer une sauvegarde par-dessus des données récentes sans audit.

## Protection de la base

Le lanceur vérifie le schéma SQLite V2.8 et exige que `community.sqlite3` existe sur le volume Railway. Il crée une sauvegarde cohérente dans `backups/` à chaque démarrage V3. Aucune sauvegarde n'est supprimée automatiquement : surveiller l'espace du volume. Ce n'est pas une sauvegarde hors Railway. Il vérifie également que le bot historique ouvre réellement la même base. Si le bot utilise toujours `BASE/'community.sqlite3'`, le test s'arrête pour éviter d'utiliser la mauvaise base. Le bot historique peut toutefois avoir créé un fichier local vide lors de son import avant ce contrôle ; il n'est pas utilisé par V3. Vérifier le chemin et le contenu avant toute correction ou transfert, sans écraser une base existante.

Dans le `bot.py` V2.8 d'origine, la ligne était `db=sqlite3.connect(BASE/'community.sqlite3')` (suivie de l'initialisation des tables). Sur Railway, le chemin doit pointer vers le volume, par exemple `sqlite3.connect(Path(os.getenv('RAILWAY_VOLUME_MOUNT_PATH', str(BASE))) / 'community.sqlite3')`. Ne modifier que si l'audit indique que le chemin est erroné, et après sauvegarde. Ne pas remplacer le fichier `bot.py` complet par une ancienne archive.

## Tests sur Discord

Avec le propriétaire : `/publier_portail` dans un salon textuel de test. Le message public n'est ni épinglé ni installé automatiquement. Le menu permanent envoie des réponses privées au joueur. `/export_v3` génère un JSON privé de la configuration courante, incluant la hiérarchie, les couleurs, les permissions, les descriptions, les correspondances configurées des réactions et les IDs de panneaux SQLite. Il n'exporte pas les conversations ni le token ; il ne vérifie pas que les réactions existent réellement sur Discord. Ne partager que si nécessaire, car le JSON contient des IDs et des métadonnées de salons privés.

Avec un compte disposant du rôle Aventurier GeoNet et ayant accès au salon :

| Commande | Test |
|---|---|
| `/portail` | Menu déroulant, navigation privée |
| `/profil_v3` | Formulaire, fiche, image avatar Discord, données conservées |
| `/disponible_v3` | Disponibilité et entraide |
| `/annuaire_v3` | Filtres cumulables plateforme, région (rôles FR/US/JP), GR |
| `/expedition_v3` | Annonce et boutons rejoindre/quitter/fermer/actualiser avec deux comptes |
| `/roadmap_v3` | Embed alimenté par les statuts existants |

Tester ensuite un redémarrage Railway : profil conservé, message public du portail et boutons de session encore actifs. Les formulaires et les filtres privés sont temporaires. Les anciens boutons règlement/tickets et les rôles par réaction doivent toujours fonctionner comme avant. Les anciennes commandes `/rejoindre`, `/quitter`, `/fermer` modifient la même base, mais la carte V3 se rafraîchit via le bouton Actualiser.

## Périmètre et limites

Cette bêta est un premier lot fonctionnel, pas la V3.0 complète. À venir : correction des accès des salons après audit de la configuration réelle, restauration, traductions FR/US/JP, logo et bannières, capture personnalisée du personnage, rappels, calendrier, vocaux temporaires, distinctions, gestion privée de roadmap, encyclopédie vérifiée et statistiques. Pas de connexion au jeu ni de guildes. GR et niveau sont déclaratifs ; l'annuaire utilise les membres présents dans le cache Discord. Les profils sont enregistrés avec accord du joueur et consultables par les membres autorisés ; `/supprimer_profil` reste disponible. L'export est en lecture seule sur Discord. Aucune opération `install` ni ancienne mise à jour des permissions ne doit être relancée pour ce test.

Contrôles locaux : compilation Python et tests SQLite sur base fictive (sauvegarde, migration répétée, conservation des tables V2.8, modifications de profil et sessions). Pas de token, de connexion Discord, ni de test Railway réel ; la bibliothèque discord.py n'est pas installée dans l'environnement de vérification local.
