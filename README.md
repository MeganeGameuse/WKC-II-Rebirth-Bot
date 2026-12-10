# ⚔️ WHITE KNIGHT CHRONICLES II — REBIRTH

**Communauté GeoNet · PS3 & RPCS3 · Restauration · Traduction française · Entraide**

![Version](https://img.shields.io/badge/Version-V2.8-D4AF37?style=flat-square)
![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square)
![Discord](https://img.shields.io/badge/Discord-Communaut%C3%A9-5865F2?style=flat-square)
![Railway](https://img.shields.io/badge/H%C3%A9bergement-Railway-18181B?style=flat-square)

Bienvenue à Balandor ! Rebirth rassemble les passionnés de **White Knight Chronicles II** autour d'un espace d'entraide, de recherche de joueurs, de documentation et de suivi de la restauration communautaire du jeu.

> **Version de référence : V2.8 — Audit & Réparation.** Documentation mise à jour le 10 décembre 2026 pour le passage à GitHub et Railway. Le code de référence est celui du patch V2.8 ; les changements effectués directement sur le serveur et le dépôt GitHub n'ont pas été inspectés ici. Les fonctionnalités annoncées dans la feuille de route ne sont pas encore livrées.

## Sommaire

- [Le projet Rebirth](#-le-projet-rebirth)
- [Premiers pas sur Discord](#-premiers-pas-sur-discord)
- [Organisation du serveur](#-organisation-du-serveur)
- [Rôles, réactions et permissions](#-rôles-réactions-et-permissions)
- [Commandes du bot](#-commandes-du-bot)
- [Règlement et assistance](#-règlement-et-assistance)
- [Architecture et données](#-architecture-et-données)
- [Hébergement Railway](#-hébergement-railway)
- [Mises à jour et sauvegardes](#-mises-à-jour-et-sauvegardes)
- [Dépannage et validation](#-dépannage-et-validation)
- [Historique et feuille de route](#-historique-et-feuille-de-route)

## 🏰 Le projet Rebirth

Rebirth est un projet communautaire indépendant consacré à White Knight Chronicles II et à la préservation de ses fonctionnalités. Il s'appuie sur le contexte de la restauration du multijoueur GeoNet de Yuvi, sans présumer d'un partenariat officiel.

Nos objectifs :

- Rassembler les joueurs PS3 et RPCS3 et faciliter les sessions multijoueurs.
- Centraliser les guides, quêtes, builds, équipements, matériaux et astuces.
- Suivre la traduction française et les travaux de restauration des contenus japonais des versions 1.02 à 1.15.
- Documenter les essais de compatibilité et publier des résultats accompagnés de preuves.
- Accueillir une communauté internationale autour des régions FR, US et JP.

**Le bot organise les activités sur Discord. Il ne se connecte pas directement au jeu ni à GeoNet.** Les profils et les rangs GR sont déclarés par les joueurs, et non récupérés automatiquement. Aucun système de guildes jouables n'est prévu dans le périmètre actuel.

## 🚪 Premiers pas sur Discord

1. Rejoins le serveur et consulte `👋・bienvenue-welcome`.
2. Le bot t'attribue automatiquement le rôle `🌱 Nouvel aventurier` lorsqu'il est actif et correctement configuré.
3. Lis `📜・reglement-rules` et clique sur **Accepter le règlement**.
4. Le bot attribue `⚔️ Aventurier GeoNet` et retire le rôle d'entrée.
5. Dans `🎭・choisir-ses-roles`, sélectionne ta plateforme, ta région et tes notifications par réaction.
6. Utilise `/profil` pour publier ta fiche et `/joueurs` pour trouver d'autres aventuriers.
7. Consulte les forums GeoNet, les guides ou utilise `/groupe` pour organiser une session.

Si les salons restent invisibles ou en lecture seule après validation, contacte le staff : le rôle Aventurier ou les permissions du salon doivent être contrôlés. Le choix d'une région ou d'une plateforme seul ne donne pas accès à la communauté.

## 🗺️ Organisation du serveur

Arborescence cible issue de la V2.8. Des renommages ou ajouts manuels peuvent exister sur le serveur réel.

| Catégorie | Salons et fonctions |
| --- | --- |
| 🏰 PORTES DE BALANDOR | 👋 Bienvenue, 📜 règlement, 📣 annonces, 🎭 choix des rôles, 🔗 liens utiles |
| 🌍 COMMUNAUTÉ GEONET | 💬 Place du village FR, 💬 village square EN, 🤝 présentations, 📸 souvenirs d'aventure, 🍻 La Taverne (vocal) |
| ⚔️ TABLEAU DES QUÊTES | 🌐 État du multi, 🔎 recherche de joueurs, ⚔️ sessions coop, 🛡️ entraide quêtes, 📅 événements, 🎙️ expéditions I à III (vocaux) |
| 📚 ARCHIVES ROYALES | 🧭 Bien débuter, 🎮 installation PS3, 💻 installation RPCS3, 🌐 configuration GeoNet, 🆘 assistance technique, 🎫 ouvrir un ticket |
| 📖 ENCYCLOPÉDIE | 🗡️ Armes et builds, 🏆 quêtes et rangs GR, 💎 monstres et butins, 🏡 Géorama |
| 🔥 PROJET REBIRTH | 📌 Présentation, 🚧 avancement, 🔓 contenus japonais, 📝 patch notes, ⚙️ compatibilité, ✅ validations, 🇫🇷 traduction française, 📦 patchs et téléchargements |
| 🧪 PARTICIPATION | 💡 Suggestions, 🐛 rapports de bugs, 🧪 rapports de tests, 🔬 bêta-tests |
| 🎥 MÉGANE | 🎥 Lives et actualités, 🎨 créations communautaires |
| 🔒 CONSEIL ROYAL | 👑 Staff, 🛡️ journal de modération, 🔒 signalements privés |

Les annonces, règles et publications officielles sont destinées à la lecture. Les salons communautaires accueillent les échanges, les forums organisent les sujets, et les vocaux servent à la coordination. Les descriptions sont définies dans `rebirth_textes.py` pour les salons compatibles.

## 🎭 Rôles, réactions et permissions

### Hiérarchie de référence

Le véritable rôle technique géré par Discord pour le bot doit être placé au-dessus des rôles qu'il administre. Ce rôle n'est pas le rôle décoratif `🤖 Automate`.

| Ordre | Rôle | Couleur | Fonction |
| ---: | --- | --- | --- |
| 1 | 👑 Fondateur | `#E74C3C` | Direction et gestion des rôles |
| 2 | ⚜️ Administrateur | `#E67E22` | Administration du serveur |
| 3 | 🛡️ Modérateur | `#3498DB` | Modération de la communauté |
| 4 | ⚙️ Développeur Rebirth | `#9B59B6` | Développement du projet |
| 5 | 📖 Équipe Traduction | `#1ABC9C` | Localisation du jeu |
| 6 | 📖 Contributeur | `#1ABC9C` | Contributions communautaires |
| 7 | 🧪 Bêta-testeur | `#E91E63` | Tests du projet |
| 8 | 🏆 Chevalier vétéran | `#F1C40F` | Distinction honorifique |
| 9 | ⚔️ Aventurier GeoNet | `#2ECC71` | Membre ayant accepté le règlement |
| 10 | 🌱 Nouvel aventurier | `#95A5A6` | Accueil avant validation |
| 11 | 🎮 Joueur PS3 | `#5865F2` | Plateforme |
| 12 | 💻 Joueur RPCS3 | `#2ECC71` | Plateforme |
| 13 | ⚔️ Notifications multi | `#F1C40F` | Préférence de notifications |
| 14 | 📢 Notifications Rebirth | `#E67E22` | Préférence de notifications |
| 15 | 🎥 Notifications lives | `#E91E63` | Préférence de notifications |
| 16 | 🇫🇷 FR | `#95A5A6` | Région |
| 17 | 🇺🇸 US | `#95A5A6` | Région |
| 18 | 🇯🇵 JP | `#95A5A6` | Région |
| 19 | 🤖 Automate | `#607D8B` | Rôle décoratif |
| — | @everyone | Discord | Rôle par défaut |

### Rôles à sélectionner par réaction

| Emoji | Rôle |
| --- | --- |
| 🎮 | Joueur PS3 |
| 💻 | Joueur RPCS3 |
| ⚔️ | Notifications multi |
| 📢 | Notifications Rebirth |
| 🎥 | Notifications lives |
| 🇫🇷 | FR |
| 🇺🇸 | US |
| 🇯🇵 | JP |

Les réactions sont gérées sur deux panneaux enregistrés en SQLite. Ajouter une réaction attribue le rôle correspondant ; la retirer retire le rôle. Les rôles à privilèges ne sont jamais accessibles par ce système. Le bot doit être en ligne, les panneaux correctement référencés et le membre validé. Les préférences de notifications ne déclenchent pas à elles seules des rappels automatiques.

### Politique de permissions V2.8

| Accès | Visiteur | Aventurier / vétéran | Équipe projet | Staff |
| --- | --- | --- | --- | --- |
| Accueil, règlement, annonces d'accueil | Lecture | Lecture | Lecture | Gestion selon rôle |
| Panneaux de réactions | Non | Oui | Oui | Oui |
| Communauté, forums, vocaux | Non | Oui | Oui | Oui |
| Publications officielles | Non hors accueil | Lecture | Lecture / publication autorisée selon rôle | Selon rôle |
| Rapports de tests et bêta-tests | Non | Non | Oui | Oui |
| Conseil royal | Non | Non | Non | Oui |
| Ticket individuel | Non | Son ticket uniquement | Son ticket uniquement | Oui |

Les rôles Fondateur et Administrateur disposent des permissions de gestion et de modération définies dans `ROLE_FLAGS` ; le Modérateur peut notamment gérer les messages et discussions, exclure et appliquer un timeout. Seul le Fondateur reçoit `manage_roles` dans la configuration Rebirth. Les autres rôles n'ont aucun privilège global ajouté par la V2.8. Discord conserve ses propres règles, notamment le contournement des restrictions par les administrateurs disposant de la permission Administrator.

**Anomalie à traiter :** des membres ont signalé des salons privés ou non inscriptibles après la V2.8. Vérifier leurs rôles, les permissions effectives et les exceptions manuelles avant toute correction. L'ouverture du panneau de rôles aux nouveaux arrivants et le correctif d'accessibilité sont prévus, mais pas livrés dans la version de référence.

## 🤖 Commandes du bot

Les commandes slash fonctionnent sur le serveur Discord configuré et sont accessibles aux membres validés et aux rôles autorisés. La V2.8 utilise principalement des réponses textuelles ; les fiches RPG et les menus enrichis font partie de la prochaine évolution.

| Commande | Fonction |
| --- | --- |
| `/aide` | Afficher les commandes disponibles |
| `/roles` | Retrouver le salon des réactions |
| `/profil` | Publier ou remplacer un profil : pseudo, plateforme, GR |
| `/supprimer_profil` | Retirer son profil de l'annuaire |
| `/joueurs` | Consulter les profils publics enregistrés |
| `/groupe` | Créer une session : plateforme, activité, horaire et places |
| `/sessions` | Lister les sessions ouvertes |
| `/rejoindre` | Rejoindre une session à l'aide de son ID |
| `/quitter` | Quitter une session (hors organisateur) |
| `/fermer` | Fermer une session (organisateur ou staff) |
| `/suggestion` | Publier une idée dans le forum des suggestions |
| `/bug` | Signaler un bug reproductible dans le forum dédié |
| `/roadmap` | Consulter les statuts du projet et leurs preuves |
| `/roadmap_maj` | Publier un statut documenté (direction ou responsables autorisés) |
| `/geonet` | Afficher les limites et informations GeoNet du bot |

> La V2.8 définit **15 commandes slash** dans le code, y compris `/roadmap_maj`. L'aide intégrée n'affiche pas cette commande réservée et n'énumère pas `/aide` elle-même.

### Exemples

```text
/profil pseudo:MonAvatar plateforme:RPCS3 gr:35
/groupe plateforme:RPCS3 activite:Farm de matériaux horaire:Samedi 21h (Paris) places:6
/sessions
/rejoindre id:1
```

Ces exemples sont fictifs. Le nombre de places proposé par le bot va de 2 à 6 ; il ne valide pas les contraintes réelles d'une quête. L'hôte doit indiquer un horaire explicite avec son fuseau. Le bot accepte actuellement un GR de 0 à 100 comme valeur déclarative, sans validation auprès du jeu.

## 📜 Règlement et assistance

Le règlement officiel est affiché dans Discord sous forme d'embed avec un bouton d'acceptation. Il comporte dix articles : respect, échanges organisés, équité multijoueur, spoilers, confidentialité, droits d'auteur, contributions et tests, contenus adaptés, modération et recours, acceptation.

Aucun partage de token, mot de passe, données personnelles ou fichiers de jeu non autorisés. Les signalements confidentiels passent par le bouton **Ouvrir un ticket**. Les tickets sont réservés au demandeur et au staff autorisé ; leur archivage reste manuel.

## ⚙️ Architecture et données

```mermaid
flowchart LR
    G[GitHub - code source] --> R[Railway - bot Python]
    R <--> D[Discord - commandes et événements]
    R <--> V[Volume persistant - SQLite]
```

| Fichier | Fonction |
| --- | --- |
| `bot.py` | Point d'entrée, commandes slash, profils, sessions, accueil, réactions et tickets |
| `rebirth_update.py` | Audit et migration cumulative des ressources Discord reconnues |
| `rebirth_textes.py` | Descriptions des salons et règlement officiel |
| `requirements.txt` | Dépendances Python (`discord.py`, `python-dotenv`) |
| `.env.example` | Modèle des variables de configuration, sans secrets |
| `skill.md` | Registre maître historique du projet, à maintenir avec les décisions validées |
| `community.sqlite3` | Base de données privée : profils, sessions, participants, roadmap et références des panneaux |
| `MAJ_V28.bat`, `AUDIT_V28.bat` | Outils Windows historiques, pas nécessaires au fonctionnement Railway |
| `README.md` | Documentation principale du dépôt |

Le bot démarre avec `python bot.py run`. Il utilise Python 3.11+ recommandé et les dépendances suivantes :

```txt
discord.py>=2.5,<3
python-dotenv>=1,<2
```

## ☁️ Hébergement Railway

Le dépôt GitHub privé devient la référence officielle du code. Railway exécute le bot sans exiger que le PC personnel soit allumé. Le service reste soumis aux quotas, crédits et conditions de l'offre Railway choisie.

### Configuration du service

| Paramètre | Valeur |
| --- | --- |
| Source | Dépôt GitHub Rebirth, branche de production (généralement `main`) |
| Custom Start Command | `python bot.py run` |
| Variables Railway | `DISCORD_TOKEN` et `DISCORD_GUILD_ID` |
| Volume | Persistant, monté sur `/data` |
| Instances | 1 seule |
| Restart Policy | On Failure |
| Domaine public / port HTTP | Non requis pour ce bot |

Dans le [Discord Developer Portal](https://discord.com/developers/applications), activer **Server Members Intent** et vérifier les scopes `bot` et `applications.commands`. Le bot doit disposer des permissions nécessaires aux opérations souhaitées et être au-dessus des rôles qu'il gère. Ne pas donner Administrator par défaut ; le mode `install` V2.8 exige notamment les droits qu'il configure sur les rôles staff.

### Persistance des données — point critique

L'archive V2.8 d'origine ouvre `community.sqlite3` dans le dossier du code. Un volume monté ne suffit pas si le programme n'utilise pas son chemin. Dans le `bot.py` déployé, vérifier que l'ouverture de SQLite utilise bien le volume (une seule connexion, conserver les instructions qui créent les tables) :

```python
db = sqlite3.connect(Path(os.getenv("RAILWAY_VOLUME_MOUNT_PATH", str(BASE))) / "community.sqlite3")
```

Avec le volume monté sur `/data`, le fichier attendu est `/data/community.sqlite3`. La variable Railway doit correspondre au chemin réel du volume. Avant de basculer une installation existante, sauvegarder la base d'origine bot arrêté, transférer la copie par une méthode privée et vérifier que les profils et les références des panneaux sont présents. Ne pas écraser une base de production active. Ne jamais déposer la base sur GitHub.

**Le README ne modifie pas le code et ne confirme pas que la migration SQLite a déjà été réalisée.** Vérifier ce point avant de supprimer les sauvegardes locales.

## 🔄 Mises à jour et sauvegardes

### Mise à jour classique du code

1. Vérifier la dernière version de GitHub et sauvegarder le code ainsi que les données de production avant une migration importante.
2. Examiner le patch : remplacer seulement les fichiers concernés dans GitHub (ou utiliser GitHub Desktop).
3. Enregistrer un commit avec un intitulé précis, par exemple `V2.9 — Cloud & Protection`.
4. Si le déploiement automatique de la branche est actif, Railway construit et redéploie le bot. Sinon, déclencher un déploiement manuellement.
5. Lire les logs et tester le bot sur Discord : `/aide`, `/joueurs`, réactions et boutons existants.

Le dossier Windows reste une copie de secours ou un environnement de test facultatif. Il ne pilote plus le bot de production. Ne jamais lancer simultanément le bot local et celui sur Railway avec le même token et le même serveur.

### Mise à jour des rôles, permissions et salons

Publier du code sur GitHub ne modifie pas automatiquement la configuration Discord. Le mode normal `run` synchronise les commandes et traite les interactions ; il ne relance pas la migration des rôles et salons.

| Mode | Usage |
| --- | --- |
| `python bot.py run` | Fonctionnement permanent |
| `python bot.py dry-run` | Affiche la configuration cible hors ligne, sans comparaison avec Discord |
| `python bot.py audit` | Consulte les ressources Discord et produit un rapport ; n'applique pas de modification Discord |
| `python bot.py install` | Applique la migration V2.8 après confirmation interactive `OUI` |

Les modes `audit` et `install` ouvrent aussi SQLite et peuvent créer les tables manquantes. Le mode `install` peut remplacer les permissions personnalisées des salons et catégories reconnus, affecter les salons synchronisés, et supprimer des doublons cosmétiques identifiés comme sûrs. Il ne doit donc pas être lancé à l'aveugle ni être utilisé comme commande permanente Railway. Les ressources absentes ou ambiguës sont signalées ; la migration n'est pas un installateur complet pour un serveur vierge.

La procédure d'administration doit être effectuée dans un environnement contrôlé, avec les bons identifiants, une base de référence sauvegardée et une seule instance du bot. Le rapport `rapport-v28-*.json` distingue notamment les contrôles `OK`, `CORRIGÉ`, `ERREUR` et les anomalies à corriger. Les sauvegardes générées par V2.8 sont écrites à côté du code ; sur Railway, vérifier leur emplacement et les récupérer avant tout redéploiement.

### Protéger les modifications personnelles

Avant toute future migration Discord, relever les modifications manuelles (rôles, noms, descriptions, positions et permissions) et les comparer à la configuration cible. Ne pas réappliquer les anciens patchs indépendants. L'exportateur complet, le suivi différentiel par ID et la restauration automatisée sont des fonctionnalités prévues pour la V2.9, non présentes dans le patch V2.8 de référence.

### Sauvegardes et retour arrière

| Élément | Où sauvegarder |
| --- | --- |
| Code source | Historique GitHub, copie de la version stable |
| SQLite | Sauvegarde privée du volume Railway (copie cohérente ou sauvegarde SQLite) |
| Rôles, salons et permissions | Export privé de la configuration avant migration |
| Token et variables | Railway et stockage personnel sécurisé |

En cas de régression du code, revenir à un commit ou déploiement stable. Le retour arrière du code ne restaure ni les données SQLite ni les modifications Discord. Les identifiants de rôles supprimés et les messages supprimés ne peuvent pas être restaurés à l'identique par un simple export de configuration.

**À exclure de GitHub** : `.env`, `*.sqlite3`, `*.sqlite3-*`, `backup-v28-*`, `rapport-v28-*`, `.venv/` et autres sauvegardes contenant des données privées. Les fichiers déjà publiés ne sont pas protégés rétroactivement par `.gitignore` ; si un token a été exposé, le réinitialiser immédiatement dans le portail Discord et mettre à jour Railway.

## 🛠️ Dépannage et validation

| Symptôme | Vérification |
| --- | --- |
| `the following arguments are required: mode` | Régler la commande Railway sur `python bot.py run` (et non `python bot.py`) puis redéployer |
| Bot hors ligne | Consulter les logs, variables Railway, quotas et état du service |
| Commandes absentes | Vérifier les logs de synchronisation, le Guild ID, les scopes et l'accès du membre |
| Rôles non attribués | Vérifier le rôle technique du bot, ses droits, Server Members Intent et le panneau utilisé |
| Réactions sans effet | Vérifier les références des deux panneaux en SQLite et le rôle Aventurier |
| Salons privés / impossibilité d'écrire | Vérifier les permissions effectives d'un membre ordinaire et ses rôles, puis comparer les permissions de catégorie et du salon |
| Profils disparus après redéploiement | Vérifier que SQLite utilise le volume et que la base attendue a été transférée |
| Migration interrompue | Lire le rapport, conserver les sauvegardes et ne pas relancer un ancien patch |

Après chaque mise à jour importante : tester avec un compte membre ordinaire l'arrivée, l'acceptation du règlement, l'ajout et le retrait des huit réactions, les commandes, l'écriture dans les salons publics aux membres, l'accès vocal et la confidentialité des tickets. Contrôler aussi les permissions des catégories réservées. Vérifier à nouveau les profils et panneaux après un redémarrage.

**État de validation :** les archives de référence ont fait l'objet de vérifications locales ; le fonctionnement du serveur réel, les permissions effectives, les crédits Railway et la persistance du volume ne sont pas attestés par ce README. Le lancement sur Railway doit être confirmé dans les logs.

## 📜 Historique et feuille de route

| Version | Évolution |
| --- | --- |
| V1.0 | Structure initiale, commandes, profils, sessions et roadmap |
| V2.0 | Identité Rebirth, salons thématiques, accueil et tickets |
| V2.1 | Hiérarchie, permissions et rôles par réactions |
| V2.3 | Descriptions des salons et règlement complet |
| V2.4 | Mise à jour dédiée aux rôles |
| V2.5 | Nettoyage des régions et choix FR / US / JP |
| V2.6 | Correctif des tables SQLite de réactions |
| V2.7 | Correctif de hiérarchie et des permissions globales |
| V2.8 | Audit et réparation cumulative ; dernière archive de référence |
| Hébergement cloud | Passage de l'exécution locale à Railway et GitHub, configuration réelle à vérifier |

### Prochaines évolutions validées dans leur principe

| Version | Objectifs prévus — non livrés |
| --- | --- |
| V2.8.1 / V2.9 — Cloud & Protection | Correctif d'accessibilité ; export du serveur, sauvegardes, comparaisons par ID, mises à jour différentielles et protection des personnalisations |
| V3.0 — Community Experience | Identité du Gardien de GeoNet, embeds RPG, profils avec illustration, menus déroulants, formulaires, annuaire filtrable, expéditions interactives, vocaux temporaires, rappels, mentors et roadmap publique/privée |
| V3.1 — GeoNet Encyclopedia | Encyclopédie vérifiée des quêtes, équipements, matériaux et builds |
| V3.2 — International Community | Interfaces FR/EN/JP, événements, distinctions et statistiques communautaires |

Les données de jeu doivent être vérifiées avant publication. Le projet reste sans système de guildes jouables. Les nouvelles fonctionnalités devront préserver les données, permissions et personnalisations existantes, avec une procédure de retour arrière.

---

**Liens utiles** : [Discord Developer Portal](https://discord.com/developers/applications) · [GitHub](https://github.com/) · [Railway](https://railway.com/) · [RPCS3](https://rpcs3.net/) · [discord.py](https://discordpy.readthedocs.io/)

*White Knight Chronicles II — Rebirth est une initiative communautaire indépendante. Les marques, noms du jeu et éléments de propriété intellectuelle appartiennent à leurs titulaires respectifs. Aucun lien officiel avec Sony, Level-5 ou Yuvi n'est revendiqué.*

**⚔️ Que les portes de Balandor restent ouvertes aux aventuriers de GeoNet.**
