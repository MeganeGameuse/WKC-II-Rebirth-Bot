# ⚔️ Rebirth — Stabilisation des commandes et notifications

Cette mise à jour est destinée à l’installation qui démarre déjà avec `python rebirth_v3.py` sur Railway. Elle ne réinstalle pas le serveur, ne modifie pas les rôles, les permissions ou les panneaux de réactions. Elle conserve le `bot.py` déployé, les paramètres Railway, la base SQLite et les anciens identifiants des boutons persistants. Les noms de fichiers internes restent inchangés pour assurer la compatibilité.

## Installation GitHub / Railway

1. Conserver le dernier commit fonctionnel et sauvegarder le volume Railway avant de modifier le dépôt. Garder une seule instance du bot. Ne jamais déposer `.env`, `community.sqlite3`, `backups/` ou un export privé de Discord dans GitHub.
2. À la racine du dépôt actuel, remplacer **rebirth_v3.py** et **rebirth_v3_ui.py**, ajouter **rebirth_notifications.py**. Ce fichier `MISE_A_JOUR.md` est une notice facultative. Ne remplacer ni `bot.py` ni `rebirth_v3_storage.py` ni `requirements.txt`.
3. Commit proposé : `Stabilisation des commandes et guide GeoNet`. Dans Railway, conserver `python rebirth_v3.py` et le volume actuel. Laisser Railway déployer le commit ou lancer un redéploiement si nécessaire. Ne lancer ni `install` ni un ancien patch de permissions.
4. Logs attendus : sauvegarde SQLite créée, interfaces et commandes enregistrées, commandes synchronisées, bot actif, vérification des notifications terminée. Le texte hérité « Bot actif V2.8 » peut encore apparaître : il ne signifie pas que les nouvelles interfaces sont absentes.
5. La synchronisation du serveur configuré remplace les anciennes commandes de cette application. Actualiser le client Discord si nécessaire. Si des commandes globales avaient été créées indépendamment de l'installateur, elles ne sont pas supprimées automatiquement par ce patch.
6. Si un message du portail déjà publié doit afficher l'option « Guide des commandes », publier un nouveau portail avec `/publier_portail` dans le salon voulu. Les anciennes interfaces restent utilisables grâce à leurs identifiants persistants. Aucun ancien message n'est supprimé automatiquement.

## Commandes officielles

| Commande | Utilisation |
|---|---|
| `/portail` | Menu interactif GeoNet |
| `/aide` | Guide privé dans le salon |
| `/profil` | Ma fiche ou celle d'un autre joueur ; modification via bouton pour sa propre fiche |
| `/joueurs` | Annuaire interactif avec filtres |
| `/disponible` | Disponibilités et entraide |
| `/groupe` | Publier une expédition interactive dans un salon textuel où l'on peut écrire |
| `/sessions` | Dernières expéditions ouvertes |
| `/rejoindre`, `/quitter`, `/fermer` | Gestion des expéditions par numéro ; les boutons restent disponibles |
| `/roles` | Panneau de réactions existant |
| `/roadmap` | Avancement du projet sous forme d'embed |
| `/geonet` | Informations GeoNet |
| `/suggestion`, `/bug` | Forums communautaires existants |
| `/supprimer_profil` | Retrait de son profil |
| `/guide` | Demander le guide par MP (ne souscrit pas aux mises à jour) |
| `/notifications` | Activer, désactiver ou consulter son abonnement MP |
| `/nouveautes` | Dernières améliorations, sans MP |
| `/publier_portail`, `/export` | Gestion du serveur, mêmes restrictions que précédemment |
| `/roadmap_maj` | Mise à jour du suivi par les responsables autorisés |

## Notifications : fonctionnement

- Un membre reçoit le guide lorsqu'il demande `/guide` ou choisit **Activer** via `/notifications`. Le bot ne contacte pas automatiquement des membres n'ayant pas accepté les MP ; le guide peut être recommandé dans l'accueil existant sans modifier ses permissions.
- Les membres abonnés qui ont reçu le guide reçoivent uniquement les différences lors d'un prochain déploiement avec un catalogue modifié. Aucun message à chaque redémarrage identique. Un désabonnement est pris en compte immédiatement. Les MP refusés par Discord sont signalés en cas de demande manuelle ; un échec automatique n'est pas répété en boucle. Un membre peut redemander `/guide` pour actualiser son historique.
- Les deux tables supplémentaires `rebirth_dm_preferences` et `rebirth_dm_deliveries` sont créées sans effacer les tables précédentes. Une empreinte du catalogue et un journal de livraison évitent les doublons. En cas d'interruption ambiguë durant un envoi, le bot privilégie l'absence de doublon et ne réessaie pas automatiquement. Ne pas supprimer le volume.
- Une future commande publique doit être enregistrée dans Discord **et** documentée dans `CATALOG` de `rebirth_notifications.py` ; les notifications se calculent automatiquement. Les commandes administratives ne sont pas diffusées. Pour les améliorations majeures, mettre à jour `RELEASE_NOTES` pour `/nouveautes` et la description de la commande concernée dans le catalogue si son utilisation change. Un simple correctif interne n'envoie pas de MP.
- Il n'existe pas d'historique de guide envoyé par les anciennes archives : aucun envoi rétroactif ou abonnement de masse n'est déduit. Les notifications démarrent lorsque les membres donnent leur accord.

## Tests à faire sur le serveur

- `/profil` sans argument : fiche avec bouton Modifier. `/profil joueur:<autre membre>` : fiche sans bouton de modification et sans l'erreur `view=None` constatée dans les logs Railway.
- `/joueurs`, `/groupe`, `/sessions` et anciennes annonces interactives : tester les filtres, inscriptions et retraits avec deux comptes. Un ancien message peut être actualisé par ses boutons ; les commandes par numéro sont conservées. Les annonces connues dans des salons non visibles ne sont pas listées.
- `/aide` : aucune commande publique avec suffixe `_v3`. `/guide` : MP demandé. `/notifications` : activation, désactivation. Redéployer sans changer le catalogue : aucun MP de nouveautés supplémentaire. Vérifier également avec un compte aux MP bloqués.
- Tester `/roles`, le règlement, les tickets et comparer les permissions avant/après via `/export` (ne pas publier l'export). Les fonctions historiques de règlement, de réaction et de tickets restent dans `bot.py` ; leur fonctionnement n'est pas modifié ici.

## Retour arrière

En cas de souci, revenir au commit précédent (ou Rollback du dernier déploiement fonctionnel dans Railway si disponible). Conserver le volume et la commande de démarrage. La base conserve les deux tables de notifications et les données déjà créées. Une restauration d'une ancienne sauvegarde n'est pas nécessaire pour un simple retour de code et risquerait de perdre les données récentes.

## Limites des vérifications

Contrôles locaux sur les fichiers Beta 1 et V2.8 fournis : compilation Python, inventaire et unicité des commandes, test simulé de la réponse du profil avec/sans vue et tests SQLite sur base de test (persistance du consentement, historique, déduplication et migration répétée). Pas de connexion au dépôt GitHub privé, à Railway ou à Discord et pas de bibliothèque Discord installée dans l'environnement de vérification. Vérifier les interactions réelles après déploiement. Ce patch ne prétend pas ajouter les autres fonctionnalités envisagées (avatar en jeu, builds, distinctions, rappels, traduction intégrale) ni réparer les permissions existantes.
