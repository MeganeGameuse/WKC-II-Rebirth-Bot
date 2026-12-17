# Audit éditorial Discord — White Knight Chronicle Rebirth

17 décembre 2026 • Responsable : Meganegameuse • Bot : GeoNetCompanion

> Mise à jour éditoriale : le catalogue est maintenant exploité par `/editorial` et `/salons`. Les textes ci-dessous restent une référence ; aucune publication réelle n’est présumée. Voir `docs/INSTALLATION-EDITORIAL.md`.

## Périmètre et méthode

Inventaire : `configuration_serveur.json` (12 décembre 23:11 UTC, soit 13 décembre 00:11 à Paris), 9 catégories, 25 textuels, 16 forums, 4 vocaux ; salon de soutien ajouté selon les mises à jour et la confirmation de fonctionnement. Total attendu : 46 espaces, hors tickets privés temporaires et fils de forum. Vérification du code : `WKC-Rebirth-Depot-Reorganise-Windows.zip` (version stable, maintenance technique mise de côté). Les commandes indiquées existent dans le code ; leur visibilité et leurs permissions doivent être vérifiées sur Discord. Aucun historique de messages n'est disponible : ni le caractère vide d'un salon ni la présence réelle d'un embed ne sont certifiés. Aucun message publié, aucune modification Discord ou bot.

**Priorités :** P1 = orientation et utilisation immédiate ; P2 = enrichissement éditorial ; P3 = vocal, aucun message à publier juste pour remplir. Les textes FR/EN/JP ci-dessous sont des brouillons courts prêts à copier après vérification des contenus déjà présents. Pour un embed permanent, afficher le FR (EN en premier dans le village anglophone), et prévoir des boutons de lecture privée EN/JP lorsque l'intégration le permet ; à défaut, ajouter les traductions dans le même sujet. Les forums reçoivent un sujet de référence, non un message dans le canal parent. Ne jamais republier un panneau existant sans vérifier son message ; `/publier_portail` crée un nouveau message, contrairement à `/publier_multijoueur` qui sait actualiser le panneau enregistré. Les boutons affichés dans les maquettes sont des propositions, pas des commandes déjà installées.

## Ordre de publication immédiat

1. Vérifier les messages existants dans bienvenue, règlement, rôles, tickets et soutien. Ne pas remplacer leurs interactions. Publier le portail dans `bien-debuter` seulement s'il n'y a pas de portail équivalent (commande `/publier_portail` dans ce salon textuel avec droits de gestion). Épingler le message utile manuellement.
2. Dans `sessions-coop`, vérifier le panneau puis `/publier_multijoueur` si actualisation nécessaire. Dans `installation-rpcs3`, vérifier TUTO 01/02 ; utiliser les commandes `actualiser:True` uniquement pour les sujets correspondants si besoin. Dans le soutien, ne pas relancer l'installation ; `/sync_dons` uniquement si nécessaire, avec droits admin.
3. Publier les index et modèles prioritaires : bestiaire, builds, recherche, entraide, profil, assistance, état multi, présentation, avancement, patch notes, compatibilité, validations, téléchargements, traduction et contributions.
4. Ajouter les sujets de référence restants et les textes d'animation après vérification. Pas de publication dans les quatre vocaux ; renvoi dans sessions-coop.

## Inventaire et textes, salon par salon


### 🏰・PORTES DE BALANDOR


#### 👋・bienvenue-welcome — P1

- [ ] Vérifier l’existant, valider le texte, publier si utile.
- Type : text ; Panneau existant à vérifier, puis enrichir si nécessaire.
- Commandes disponibles : /portail, /aide, /guide.

**FR** : Bienvenue à Balandor ! Commence par lire le règlement, choisir tes rôles puis créer ton profil avec `/moi`. Le portail `/portail` te guidera dans le serveur.

**EN** : Welcome to Balandor! Read the rules, choose your roles and create your profile with `/moi`. Use `/portail` to explore the server.

**JP** : バランドールへようこそ！規約を読み、ロールを選び、`/moi` でプロフィールを作成してください。`/portail` でサーバーを案内します。


#### 📜・reglement-rules — P1

- [ ] Vérifier l’existant, valider le texte, publier si utile.
- Type : text ; Conserver le règlement et son bouton ; ajouter une orientation si absente.
- Commandes disponibles : /roles après acceptation.

**FR** : Lis et accepte le règlement déjà affiché avant de rejoindre les autres salons. Choisis ensuite tes rôles. Respecte les joueurs et ne partage pas de données privées.

**EN** : Read and accept the existing rules before exploring other channels. Then choose your roles. Respect others and never share private data.

**JP** : 既存の規約を読み、同意してから各チャンネルへ進んでください。その後ロールを選び、他の参加者を尊重し、個人情報は共有しないでください。


#### 📣・annonces — P1

- [ ] Vérifier l’existant, valider le texte, publier si utile.
- Type : text ; Embed index permanent puis annonces ponctuelles.
- Commandes disponibles : /nouveautes, /notifications.

**FR** : Retrouve ici les annonces officielles de White Knight Chronicle Rebirth. `/nouveautes` présente les changements du bot ; `/notifications` permet de choisir les nouveautés en MP.

**EN** : Official White Knight Chronicle Rebirth announcements appear here. Use `/nouveautes` for bot changes and `/notifications` to opt in to private updates.

**JP** : ここでは White Knight Chronicle Rebirth の公式告知を掲載します。`/nouveautes` でボットの更新を確認し、`/notifications` でDM通知を設定できます。


#### 🎭・choisir-ses-roles — P1

- [ ] Vérifier l’existant, valider le texte, publier si utile.
- Type : text ; Ne pas republier les réactions ; aide courte seulement.
- Commandes disponibles : /roles ; /sync_roles staff.

**FR** : Utilise les panneaux existants pour choisir tes régions FR, US ou JP, ta plateforme et les notifications disponibles. `/roles` retrouve le panneau.

**EN** : Use the existing panels to select your FR, US or JP region, platform and available notifications. `/roles` finds the panel.

**JP** : 既存のパネルで FR・US・JP の地域、機種、利用可能な通知を選択してください。`/roles` でパネルを確認できます。


#### 🔗・liens-utiles — P1

- [ ] Vérifier l’existant, valider le texte, publier si utile.
- Type : text ; Embed index de liens vérifiés ; pas de lien de jeu non autorisé.
- Commandes disponibles : /guide.

**FR** : Ressources utiles : site officiel RPCS3 https://rpcs3.net/ ; guides dans les Archives royales. Les liens GeoNet et patchs doivent être ceux approuvés par le staff.

**EN** : Useful resources: official RPCS3 website https://rpcs3.net/ and the Royal Archives. Use staff-approved GeoNet and patch links.

**JP** : 便利な情報：RPCS3公式サイト https://rpcs3.net/ と王立アーカイブ。GeoNet・パッチのリンクはスタッフ承認済みのものを利用してください。


### 🌍・COMMUNAUTÉ GEONET


#### 🍻・La Taverne — P3

- [ ] Vérifier l’existant, valider le texte, publier si utile.
- Type : voice ; Vocal : pas de publication de remplissage.
- Commandes disponibles : /multijoueur depuis un salon autorisé.

**FR** : Lieu de rencontre libre ; si tu cherches une expédition, consulte le centre multijoueur dans le salon textuel dédié.

**EN** : Casual voice chat; for expeditions, use the multiplayer centre in its text channel.

**JP** : 自由な交流用ボイスチャットです。遠征の募集は専用テキストチャンネルのマルチプレイセンターへ。


#### 💬・place-du-village-fr — P2

- [ ] Vérifier l’existant, valider le texte, publier si utile.
- Type : text ; Texte épinglé court, question de lancement facultative.
- Commandes disponibles : /moi, /aide.

**FR** : Bienvenue sur la place francophone ! Échangeons astuces, souvenirs et questions sur WKC II. Pour une recherche de groupe, utilise les salons du Tableau des quêtes.

**EN** : French-language community chat. Share tips and questions about WKC II; use the Quest Board for group searches.

**JP** : フランス語の交流チャンネルです。WKC II の攻略や質問を共有し、仲間募集はクエスト掲示板へ。


#### 💬・village-square-en — P2

- [ ] Vérifier l’existant, valider le texte, publier si utile.
- Type : text ; Texte épinglé EN en premier.
- Commandes disponibles : /moi, /aide.

**FR** : Espace anglophone : échanges et conseils WKC II. Les menus du bot peuvent être utilisés en anglais.

**EN** : Welcome to the village square! Share WKC II tips, memories and questions. Use `/moi` to select your language and the Quest Board to find teammates.

**JP** : 英語の交流チャンネルです。WKC II の攻略や質問を共有し、`/moi` で表示言語を選んでください。


#### 🤝・presente-ton-avatar — P1

- [ ] Vérifier l’existant, valider le texte, publier si utile.
- Type : text ; Embed guide profil + exemple de présentation, pas de publication privée automatique.
- Commandes disponibles : /moi, /avatar, /profil, /distinctions.

**FR** : Présente ton avatar : pseudo en jeu, plateforme, niveau, GR, arme favorite et une capture si tu le souhaites. `/moi` gère ton profil et `/avatar` ta photo. Partage ici uniquement ce que tu souhaites rendre visible.

**EN** : Introduce your avatar: in-game name, platform, level, GR, favourite weapon and optional screenshot. Manage your profile with `/moi` and image with `/avatar`. Share only what you want others to see.

**JP** : アバターを紹介しよう！ゲーム内名、機種、レベル、GR、好きな武器、任意の画像。`/moi` でプロフィール、`/avatar` で画像を設定できます。公開したい情報だけ共有してください。


#### 📸・souvenirs-d-aventure — P2

- [ ] Vérifier l’existant, valider le texte, publier si utile.
- Type : text ; Texte d'invitation ; pas de galerie automatisée pour l'instant.
- Commandes disponibles : —.

**FR** : Partage tes plus beaux souvenirs, captures de groupe et combats mémorables. Demande l'accord des autres joueurs si des informations personnelles apparaissent.

**EN** : Share your favourite memories, group screenshots and memorable battles. Ask permission if other players' private information is visible.

**JP** : 思い出の場面や集合写真、印象的な戦闘を共有してください。他のプレイヤーの個人情報が写る場合は許可を得てください。


### ⚔️・TABLEAU DES QUÊTES


#### 🔎・recherche-joueurs — P1

- [ ] Vérifier l’existant, valider le texte, publier si utile.
- Type : forum ; Sujet forum de référence avec modèle.
- Commandes disponibles : /joueurs, /multijoueur, /disponible.

**FR** : Crée un sujet : [PS3/RPCS3] – quête ou objectif. Indique version du jeu, GR, date/heure et fuseau, places et langue. Pour une session interactive, passe par `sessions-coop`.

**EN** : Create a post: [PS3/RPCS3] – quest or goal. Include game version, GR, time zone, slots and language. Use `sessions-coop` for interactive sessions.

**JP** : 投稿形式：[PS3/RPCS3] – クエストまたは目的。ゲーム版、GR、日時とタイムゾーン、募集人数、言語を記載してください。セッションは `sessions-coop` へ。


#### 🛡️・entraide-quetes — P1

- [ ] Vérifier l’existant, valider le texte, publier si utile.
- Type : forum ; Sujet forum modèle entraide.
- Commandes disponibles : /multijoueur, /disponible.

**FR** : Besoin d'aide ? Indique quête, plateforme, version, GR, difficulté rencontrée et disponibilités. Précise si tu souhaites des conseils ou un groupe.

**EN** : Need help? Include quest, platform, version, GR, problem and availability. Say whether you need advice or teammates.

**JP** : 助けが必要ですか？クエスト、機種、ゲーム版、GR、困っている点、参加可能時間を記載し、助言か仲間募集かを明記してください。


#### 🎙️・Expédition I — P3

- [ ] Vérifier l’existant, valider le texte, publier si utile.
- Type : voice ; Vocal ; indiquer usage dans sessions-coop.
- Commandes disponibles : /multijoueur.

**FR** : Vocal de coordination d'une expédition ; rejoins le groupe convenu dans le centre multijoueur.

**EN** : Voice coordination for your agreed expedition.

**JP** : 遠征用ボイスチャットです。事前に決めたグループで利用してください。


#### 🎙️・Expédition II — P3

- [ ] Vérifier l’existant, valider le texte, publier si utile.
- Type : voice ; Vocal ; indiquer usage dans sessions-coop.
- Commandes disponibles : /multijoueur.

**FR** : Deuxième vocal d'expédition pour les groupes simultanés.

**EN** : Second expedition voice channel for simultaneous groups.

**JP** : 複数グループ向けの第2遠征ボイスチャットです。


#### 🎙️・Expédition III — P3

- [ ] Vérifier l’existant, valider le texte, publier si utile.
- Type : voice ; Vocal ; indiquer usage dans sessions-coop.
- Commandes disponibles : /multijoueur.

**FR** : Troisième vocal d'expédition pour les groupes simultanés.

**EN** : Third expedition voice channel for simultaneous groups.

**JP** : 複数グループ向けの第3遠征ボイスチャットです。


#### 🌐・etat-du-multi — P1

- [ ] Vérifier l’existant, valider le texte, publier si utile.
- Type : text ; Embed statut manuel daté, jamais vert par défaut.
- Commandes disponibles : /geonet.

**FR** : GeoNet Yuvi : état actuel non vérifié par le bot. Le staff peut indiquer les derniers tests datés, leur version et les problèmes connus. Signale les difficultés dans l'assistance.

**EN** : GeoNet Yuvi: current status is not checked by the bot. Staff can share dated test results, versions and known issues. Report problems in support.

**JP** : GeoNet Yuvi の稼働状況はボットでは確認していません。スタッフが検証日時・ゲーム版・既知の問題を掲載します。問題はサポートへ。


#### ⚔️・sessions-coop — P1

- [ ] Vérifier l’existant, valider le texte, publier si utile.
- Type : text ; Panneau existant à actualiser, pas de doublon.
- Commandes disponibles : /publier_multijoueur (staff), /multijoueur, /groupe, /sessions.

**FR** : Le centre multijoueur permet de consulter les disponibilités et de préparer une expédition. Utilise `/multijoueur` ou `/groupe` dans ce salon. Indique ton fuseau dans `/moi`.

**EN** : Use `/multijoueur` to find available players or `/groupe` here to prepare an expedition. Set your time zone in `/moi`.

**JP** : `/multijoueur` で参加可能なプレイヤーを探し、このチャンネルで `/groupe` から遠征を準備できます。`/moi` でタイムゾーンを設定してください。


#### 📅・evenements — P2

- [ ] Vérifier l’existant, valider le texte, publier si utile.
- Type : text ; Embed calendrier manuel ; aucun faux événement.
- Commandes disponibles : /multijoueur.

**FR** : Les rendez-vous confirmés seront annoncés ici : date, heure et fuseau, organisateur, version, activité et places. Aucun événement n'est annoncé sans validation.

**EN** : Confirmed events will list date, time zone, host, version, activity and slots. Only approved events are announced.

**JP** : 確定したイベントの日時・タイムゾーン・主催者・ゲーム版・内容・人数を掲載します。承認済みのイベントのみ告知します。


### 📚・ARCHIVES ROYALES


#### 🎮・installation-ps3 — P2

- [ ] Vérifier l’existant, valider le texte, publier si utile.
- Type : forum ; Forum : sujet d'orientation, pas de tutoriel non vérifié.
- Commandes disponibles : /portail.

**FR** : Indique ton modèle de PS3, région et version du jeu, objectif et problème. Les procédures propres à la console seront publiées après validation ; ne suis pas un guide RPCS3 sur PS3.

**EN** : Include PS3 model, game region/version, goal and issue. Console-specific instructions will be published after validation; do not use RPCS3 instructions on PS3.

**JP** : PS3の機種、ゲーム地域・版、目的、問題を記載してください。実機向け手順は検証後に掲載します。RPCS3向け手順を実機に適用しないでください。


#### 💻・installation-rpcs3 — P1

- [ ] Vérifier l’existant, valider le texte, publier si utile.
- Type : forum ; TUTO 01/02 existants : actualiser seulement si besoin ; sujet index.
- Commandes disponibles : /publier_tuto_rpcs3 actualiser:True ; /publier_tuto_wkc2 actualiser:True (admin).

**FR** : Commence par TUTO 01 (RPCS3 et firmware), puis TUTO 02 (WKC II BLUS30784). Utilise ta propre copie du jeu ; notre référence technique JAP 1.15 n'est pas le parcours joueur actuellement recommandé.

**EN** : Start with TUTO 01 (RPCS3 and firmware), then TUTO 02 (WKC II BLUS30784). Use your own game copy; JAP 1.15 is our technical reference, not the current recommended player setup.

**JP** : TUTO 01（RPCS3とファームウェア）、次にTUTO 02（WKC II BLUS30784）を参照してください。自身のゲームを使用してください。JAP 1.15 は技術開発用の基準です。


#### 🌐・configuration-geonet — P1

- [ ] Vérifier l’existant, valider le texte, publier si utile.
- Type : forum ; Forum : fiche de préparation, guide RPCN/Yuvi après vérification.
- Commandes disponibles : /geonet.

**FR** : Pour demander de l'aide GeoNet, précise plateforme, région/version du jeu, version RPCS3 si applicable, étape et message d'erreur. Ne partage jamais identifiants, mots de passe ni tokens.

**EN** : For GeoNet help, include platform, game region/version, RPCS3 version if relevant, step and error. Never share credentials, passwords or tokens.

**JP** : GeoNetの質問には機種、ゲーム地域・版、RPCS3版（該当時）、手順、エラーを記載してください。認証情報やトークンは共有しないでください。


#### 🆘・assistance-technique — P1

- [ ] Vérifier l’existant, valider le texte, publier si utile.
- Type : forum ; Forum : modèle diagnostic public expurgé.
- Commandes disponibles : /portail.

**FR** : Un sujet par problème : plateforme, région/version, configuration utile, symptôme, étapes déjà essayées et extrait de log sans données privées. Les sujets sensibles passent par un ticket.

**EN** : One post per issue: platform, game region/version, relevant configuration, symptom, attempted steps and redacted logs. Use a private ticket for sensitive issues.

**JP** : 問題ごとに投稿し、機種、地域・版、必要な設定、症状、試した手順、個人情報を除いたログを記載してください。機密事項はチケットへ。


#### 🧭・bien-debuter — P1

- [ ] Vérifier l’existant, valider le texte, publier si utile.
- Type : text ; Embed parcours 5 étapes ; portail si absent seulement.
- Commandes disponibles : /portail, /moi, /guide, /aide.

**FR** : 1. Accepte le règlement. 2. Choisis tes rôles. 3. Crée ton profil `/moi`. 4. Consulte les guides de ta plateforme. 5. Rejoins les autres aventuriers via `/multijoueur`. Le guide des commandes est disponible avec `/aide` ou `/guide` en MP.

**EN** : 1. Accept rules. 2. Choose roles. 3. Create your profile with `/moi`. 4. Follow your platform guides. 5. Find players via `/multijoueur`. Use `/aide` or `/guide` for commands.

**JP** : 1. 規約に同意。2. ロールを選択。3. `/moi` でプロフィール作成。4. 機種別ガイドを確認。5. `/multijoueur` で仲間を探す。コマンドは `/aide` または `/guide` へ。


#### 🎫・ouvrir-un-ticket — P1

- [ ] Vérifier l’existant, valider le texte, publier si utile.
- Type : text ; Conserver le bouton existant ; texte confidentialité.
- Commandes disponibles : Bouton ticket existant, /portail.

**FR** : Utilise le bouton existant pour contacter le staff en privé. Décris ton problème et ne communique aucun mot de passe, token ou information de paiement.

**EN** : Use the existing button to contact staff privately. Describe your issue without passwords, tokens or payment details.

**JP** : 既存のボタンでスタッフに個別相談できます。パスワード、トークン、決済情報は送信しないでください。


### 📖・ENCYCLOPÉDIE


#### 🗡️・armes-et-builds — P1

- [ ] Vérifier l’existant, valider le texte, publier si utile.
- Type : forum ; Forum : index bibliothèque + modèle build.
- Commandes disponibles : /build, /favoris.

**FR** : Crée ou consulte un build avec `/build`, retrouve tes favoris avec `/favoris`. Pour un sujet de discussion, indique arme, niveau/GR, équipement, compétences, rôle et version du jeu. Les builds publiés sont des contributions des joueurs.

**EN** : Create or browse builds with `/build`, access favourites with `/favoris`. In posts, include weapon, level/GR, gear, skills, role and game version. Builds are player contributions.

**JP** : `/build` でビルドを作成・閲覧し、`/favoris` でお気に入りを確認できます。投稿には武器、レベル・GR、装備、スキル、役割、ゲーム版を記載してください。


#### 🏆・quetes-et-rangs-gr — P2

- [ ] Vérifier l’existant, valider le texte, publier si utile.
- Type : forum ; Forum : modèle de guide, pas de commande quête inventée.
- Commandes disponibles : /multijoueur pour une session.

**FR** : Indique nom de quête, version, GR requis, conditions, objectif, récompenses observées et source. Distingue données confirmées et informations à vérifier.

**EN** : Include quest name, game version, GR requirement, conditions, objective, observed rewards and source. Mark unverified information clearly.

**JP** : クエスト名、ゲーム版、必要GR、条件、目的、確認した報酬、出典を記載してください。未確認情報は明示してください。


#### 💎・monstres-et-butins — P1

- [ ] Vérifier l’existant, valider le texte, publier si utile.
- Type : forum ; Forum : index des commandes et sujet contributions photos.
- Commandes disponibles : /encyclopedie, /monstre, /objet, /materiau, /photo_monstre.

**FR** : Consulte le bestiaire et les objets avec `/encyclopedie`, `/monstre`, `/objet` et `/materiau`. Propose une capture avec `/photo_monstre`, même si une image existe déjà : seul le propriétaire valide son remplacement. Les données couvrent actuellement le lot Balastor ; taux de drop et localisations non confirmés ne sont pas inventés.

**EN** : Use `/encyclopedie`, `/monstre`, `/objet` and `/materiau`. Submit a screenshot with `/photo_monstre`, even for illustrated monsters; only the owner approves replacements. Current verified data covers the Balastor batch; unverified rates and locations are not asserted.

**JP** : `/encyclopedie`、`/monstre`、`/objet`、`/materiau` で調べられます。`/photo_monstre` で画像の新規・差替え提案が可能です。差替えは所有者のみ承認します。現時点のデータはバラストールの範囲で、未確認の確率・場所は断定しません。


#### 🏡・georama — P2

- [ ] Vérifier l’existant, valider le texte, publier si utile.
- Type : forum ; Forum : modèles construction, habitants, recettes.
- Commandes disponibles : —.

**FR** : Partage tes constructions et découvertes : version du jeu, habitant ou recette, conditions, matériaux et capture. Précise ce qui a réellement été testé.

**EN** : Share constructions and discoveries: game version, resident or recipe, conditions, materials and screenshot. State what you actually tested.

**JP** : 建築や発見を共有してください。ゲーム版、住人またはレシピ、条件、素材、画像、実際に検証した内容を記載してください。


### 🔥・PROJET REBIRTH


#### 🔓・contenus-japonais — P2

- [ ] Vérifier l’existant, valider le texte, publier si utile.
- Type : forum ; Forum : fiche de restauration par contenu.
- Commandes disponibles : /roadmap.

**FR** : Une fiche par contenu japonais : nom original, version, différences avec les versions occidentales, statut Rebirth et preuve. Une découverte n'est pas nécessairement une fonctionnalité restaurée.

**EN** : One post per Japanese feature: original name, version, Western differences, Rebirth status and evidence. Discovery does not mean restoration.

**JP** : 日本版の要素ごとに、原名、バージョン、海外版との差異、Rebirthの状態、検証資料を記録してください。発見と復元完了は別です。


#### ⚙️・compatibilite — P1

- [ ] Vérifier l’existant, valider le texte, publier si utile.
- Type : forum ; Forum : modèle rapport, index par version.
- Commandes disponibles : /bug si anomalie.

**FR** : Précise ID du jeu, région/version, plateforme, patchs actifs, scénario et résultat. Un test réussi sur une version ne garantit pas les autres.

**EN** : Include game ID, region/version, platform, active patches, scenario and result. A successful test on one version does not prove compatibility elsewhere.

**JP** : ゲームID、地域・版、機種、有効なパッチ、検証内容と結果を記載してください。ある版での成功は他の版の互換性を保証しません。


#### 📌・presentation-projet — P1

- [ ] Vérifier l’existant, valider le texte, publier si utile.
- Type : text ; Embed permanent identité, objectif et état actuel.
- Commandes disponibles : /roadmap.

**FR** : White Knight Chronicle Rebirth est un projet communautaire indépendant. Nous travaillons sur l'optimisation et l'équilibrage du jeu, puis sur l'intégration d'une traduction française intégrale dans la version japonaise 1.15, dont le contenu est plus riche. Le parcours joueur actuel privilégie BLUS30784 US 1.01. La traduction 100 % FR est un objectif, pas une disponibilité annoncée.

**EN** : White Knight Chronicle Rebirth is an independent community project focused on optimization and balance, then integrating a complete French translation into the richer Japanese 1.15 edition. Current player guides favour BLUS30784 US 1.01. Full French translation is a goal, not a released feature.

**JP** : White Knight Chronicle Rebirth は独立したコミュニティプロジェクトです。ゲームの最適化・バランス調整を行い、内容が充実した日本版1.15への完全フランス語翻訳の統合を目指します。現在の案内はBLUS30784 US 1.01が中心です。完全翻訳は目標であり公開済みではありません。


#### 🇫🇷・traduction-francaise — P1

- [ ] Vérifier l’existant, valider le texte, publier si utile.
- Type : forum ; Forum : modèle de correction, glossaire à venir.
- Commandes disponibles : /roadmap.

**FR** : Pour signaler une traduction : version, écran ou quête, texte original si disponible, texte actuel, proposition FR et capture. L'objectif est 100 % FR ; aucune progression chiffrée sans inventaire vérifié.

**EN** : To report a translation issue, include version, screen or quest, original text if available, current text, proposed French and screenshot. Full French coverage is the goal; percentages require a verified inventory.

**JP** : 翻訳報告には版、画面またはクエスト、可能なら原文、現行文、フランス語案、画像を記載してください。完全フランス語化が目標で、割合は確認済みの集計が必要です。


#### 🚧・avancement-rebirth — P1

- [ ] Vérifier l’existant, valider le texte, publier si utile.
- Type : text ; Embed statuts datés, /roadmap existante.
- Commandes disponibles : /roadmap ; /roadmap_maj (staff avec preuve).

**FR** : Suivi des chantiers : optimisation et équilibrage, contenus japonais, GeoNet, traduction, encyclopédie. Utilise `/roadmap` pour les états documentés. Les pourcentages ne sont publiés que lorsqu'un périmètre et un dénominateur sont vérifiés.

**EN** : Track optimization, balance, Japanese content, GeoNet, translation and encyclopedia. Use `/roadmap` for documented statuses. Percentages require a verified scope and denominator.

**JP** : 最適化・バランス調整、日本版コンテンツ、GeoNet、翻訳、百科事典の進捗を記録します。`/roadmap` で検証済みの状態を確認できます。割合には確認済みの範囲と母数が必要です。


#### 📝・patch-notes — P1

- [ ] Vérifier l’existant, valider le texte, publier si utile.
- Type : text ; Embed index puis notes par livraison.
- Commandes disponibles : /nouveautes pour le bot.

**FR** : Chaque livraison précise date, version cible, nouveautés, corrections, limites et procédure de retour arrière. Les notes du bot sont distinguées des patchs du jeu ; `/nouveautes` concerne GeoNetCompanion.

**EN** : Each release lists date, target version, changes, fixes, limitations and rollback instructions. Bot releases are separate from game patches; `/nouveautes` covers GeoNetCompanion.

**JP** : 各更新には日付、対象版、追加・修正、制限、戻す手順を記載します。ゲームパッチとボット更新は区別し、`/nouveautes` は GeoNetCompanion 用です。


#### ✅・validations — P1

- [ ] Vérifier l’existant, valider le texte, publier si utile.
- Type : text ; Embed registre de preuves ; pas de % fictif.
- Commandes disponibles : /roadmap.

**FR** : Une validation doit indiquer fonctionnalité, version, plateforme, scénario, résultat et date. Les tests locaux du bot, les essais Discord et les tests en jeu sont trois catégories distinctes.

**EN** : A validation records feature, version, platform, scenario, result and date. Local bot tests, live Discord checks and in-game tests are distinct.

**JP** : 検証には機能、版、機種、シナリオ、結果、日付を記録します。ローカルボットテスト、Discord実環境、ゲーム内検証は区別します。


#### 📦・patchs-et-telechargements — P1

- [ ] Vérifier l’existant, valider le texte, publier si utile.
- Type : text ; Embed catalogue approuvé, pas de lien inventé.
- Commandes disponibles : /roadmap.

**FR** : Télécharge uniquement les correctifs approuvés par le staff. Chaque fiche précise cible, version, prérequis, conflits, sauvegarde et retour arrière. Ne partage pas d'ISO ou d'accès au dépôt privé du bot.

**EN** : Use only staff-approved patches. Each entry specifies target, version, prerequisites, conflicts, backup and rollback. Do not share ISOs or access to the private bot repository.

**JP** : スタッフ承認済みのパッチのみ利用してください。対象、版、前提条件、競合、バックアップ、復元手順を確認し、ISOや非公開リポジトリへのアクセスは共有しないでください。


#### 💎・soutenir-rebirth — P1

- [ ] Vérifier l’existant, valider le texte, publier si utile.
- Type : text ; Panneau existant à conserver ; pas de nouveau rôle/salon.
- Commandes disponibles : /soutenir, /donation, /financement, /mes_dons, /bilan_financier.

**FR** : Le soutien est facultatif : objectif mensuel de 100 €, temps personnel de développement en priorité, hébergement, ChatGPT Plus, crédits Codex et ressources techniques. `/soutenir` ouvre le panneau ; le compteur inclut les paiements vérifiés manuellement. Aucun accès communautaire payant.

**EN** : Voluntary support: €100 monthly goal, prioritizing personal development time, hosting, ChatGPT Plus, Codex credits and technical resources. `/soutenir` opens the panel; only manually verified payments are counted. No paid community access.

**JP** : 任意支援：月額目標100ユーロ。開発に費やす時間を最優先に、ホスティング、ChatGPT Plus、Codexクレジット、技術リソースを支援します。`/soutenir` で確認でき、手動確認済みの支払いのみ集計します。有料限定のコミュニティアクセスはありません。


### 🧪・PARTICIPATION


#### 💡・suggestions — P1

- [ ] Vérifier l’existant, valider le texte, publier si utile.
- Type : forum ; Forum : modèle proposition et critères.
- Commandes disponibles : /suggestion.

**FR** : Propose une idée avec `/suggestion` ou un sujet : problème, amélioration souhaitée, bénéfice, limites éventuelles. Une proposition n'est pas une promesse de développement.

**EN** : Use `/suggestion` or a post: problem, proposed improvement, benefit and limitations. A suggestion is not a development commitment.

**JP** : `/suggestion` または投稿で、問題、改善案、利点、制限を記載してください。提案は開発の約束ではありません。


#### 🐛・rapports-de-bugs — P1

- [ ] Vérifier l’existant, valider le texte, publier si utile.
- Type : forum ; Forum : modèle reproductible.
- Commandes disponibles : /bug.

**FR** : Utilise `/bug` : titre, plateforme, version et étapes de reproduction. Ajoute résultat attendu, résultat observé et preuves expurgées. Aucun token, mot de passe ou fichier privé.

**EN** : Use `/bug`: title, platform, version and reproduction steps. Add expected/observed results and redacted evidence. No tokens, passwords or private files.

**JP** : `/bug` でタイトル、機種、版、再現手順を記載し、期待結果・実際の結果・機密情報を除いた証拠を添えてください。


#### 🧪・rapports-de-tests — P1

- [ ] Vérifier l’existant, valider le texte, publier si utile.
- Type : forum ; Forum : modèle validation normalisé.
- Commandes disponibles : /bug pour anomalie.

**FR** : Rapport : version/commit ou patch, plateforme, scénario, prérequis, résultat attendu, résultat observé, date et capture/log expurgé. Conclusion : réussi, échoué ou non concluant.

**EN** : Report: version/commit or patch, platform, scenario, prerequisites, expected and observed result, date and redacted screenshot/log. Outcome: pass, fail or inconclusive.

**JP** : 報告：版・コミットまたはパッチ、機種、シナリオ、前提条件、期待結果、実際の結果、日付、機密情報を除いた画像・ログ。結論：成功・失敗・判定不能。


#### 🔬・beta-tests — P2

- [ ] Vérifier l’existant, valider le texte, publier si utile.
- Type : text ; Embed campagnes confirmées ; calendrier manuel.
- Commandes disponibles : /notifications pour nouveautés du bot seulement.

**FR** : Les campagnes ouvertes préciseront version, prérequis, risques, sauvegarde, scénarios à tester et forum de retour. Ne teste pas un correctif non autorisé sur ta sauvegarde principale.

**EN** : Open campaigns specify version, prerequisites, risks, backup, test scenarios and feedback forum. Do not test unapproved patches on your main save.

**JP** : 募集中のテストには版、前提条件、リスク、バックアップ、検証手順、報告先を掲載します。未承認パッチをメインセーブに適用しないでください。


### 🎥・MÉGANE


#### 🎥・lives-et-actualites — P2

- [ ] Vérifier l’existant, valider le texte, publier si utile.
- Type : text ; Embed annonce manuelle, jamais faux statut live.
- Commandes disponibles : —.

**FR** : Retrouve les annonces et rendez-vous de MéganeGameuse autour de Rebirth : https://www.tiktok.com/@meganegameuse. Les lives et horaires sont annoncés lorsqu'ils sont confirmés.

**EN** : Find MéganeGameuse news and Rebirth streams at https://www.tiktok.com/@meganegameuse. Live status and times are announced only when confirmed.

**JP** : MéganeGameuseのRebirth関連ニュース・配信はこちら：https://www.tiktok.com/@meganegameuse。配信状況と時間は確認後に告知します。


#### 🎨・creations-communautaires — P2

- [ ] Vérifier l’existant, valider le texte, publier si utile.
- Type : text ; Texte d'invitation et crédit créateur.
- Commandes disponibles : —.

**FR** : Partage fan arts, montages, captures et créations WKC II. Crédite l'auteur, respecte les droits de diffusion et demande l'accord avant une republication hors du serveur.

**EN** : Share WKC II fan art, edits, screenshots and creations. Credit creators, respect usage rights and ask before reposting outside the server.

**JP** : WKC IIのファンアート、編集動画、画像、創作を共有してください。作者を明記し、利用権を尊重し、サーバー外への転載は許可を得てください。


### 🔒・CONSEIL ROYAL


#### 👑・staff — P1

- [ ] Vérifier l’existant, valider le texte, publier si utile.
- Type : text ; Embed privé tableau des outils, sans export public.
- Commandes disponibles : /audit, /backup, /export, /sync_roles, /photos_en_attente, /roadmap_maj.

**FR** : Espace de coordination : audit en lecture seule, sauvegarde avant modification, export privé, suivi des preuves et validation du propriétaire pour les images. Les données de paiement restent réservées aux personnes autorisées.

**EN** : Staff coordination: read-only audit, backup before changes, private export, evidence tracking and owner-only photo approval. Payment details remain restricted.

**JP** : スタッフ連携：読み取り専用監査、変更前のバックアップ、非公開エクスポート、検証資料管理、画像の所有者承認。決済情報は権限のある者のみ扱います。


#### 🛡️・journal-moderation — P2

- [ ] Vérifier l’existant, valider le texte, publier si utile.
- Type : text ; Modèle privé manuel ; pas de surveillance automatisée.
- Commandes disponibles : —.

**FR** : Journal interne : date, responsable, action, motif, référence et suivi. Ne publie que les informations nécessaires, sans données personnelles superflues.

**EN** : Internal log: date, staff member, action, reason, reference and follow-up. Include only necessary information, no excessive personal data.

**JP** : 内部記録：日時、担当者、対応、理由、参照、フォロー。必要な情報だけを記録し、不要な個人情報は残さないでください。


#### 🔒・signalements-prives — P2

- [ ] Vérifier l’existant, valider le texte, publier si utile.
- Type : text ; Texte privé procédure de traitement.
- Commandes disponibles : Bouton ticket pour les membres.

**FR** : Accès staff uniquement. Consigne les signalements nécessaires, l'urgence, la décision et le suivi. Oriente les membres vers les tickets privés ; ne republie aucun détail publiquement.

**EN** : Staff only. Record necessary reports, urgency, decision and follow-up. Direct members to private tickets and never repost details publicly.

**JP** : スタッフ専用です。必要な報告、緊急度、判断、対応を記録してください。メンバーには個別チケットを案内し、詳細を公開しないでください。


## Cahier des charges du module éditorial — référence historique

- Une commande administrative `/editorial` avec aperçu par catégorie, inventaire en lecture seule, filtrage des contenus du bot, et actions aperçu / publier / actualiser. Aucun nouveau salon, aucune modification de rôles. Une action confirmée à la fois ou lot explicitement approuvé.
- Stockage des références guild/channel/thread/message et version du contenu dans SQLite ; contrôle d'auteur, marqueur stable, type du salon et permissions effectives ; si l'ancien message est introuvable, demander une confirmation avant de créer. Ne jamais éditer un message humain ou un panneau dynamique inconnu. Ne jamais remplacer les boutons existants.
- Forums : un sujet permanent par clé éditoriale ; vérification des fils actifs et archivés, pas de doublons. Vocaux : ignorer. Conseil Royal : contrôles de visibilité avant envoi ; jamais de contenu privé dans un salon public.
- FR/EN/JP, lecture éphémère des traductions via les mécanismes existants ; aucune traduction automatique payante ; `/aide`, `/guide`, notifications MP opt-in si une nouvelle commande est ajoutée.
- Pas de mentions automatiques, pas de publication au démarrage, pas de boucle de remplissage ; journal des actions et historique des textes ; aperçu avant validation du propriétaire. Respect des limites Discord et gestion des erreurs sans retry aveugle.
- Tests : dry-run sans écriture ; permissions insuffisantes ; mauvais serveur ; mauvais type ; message non géré ; second passage idempotent ; forum archivé ; traduction et conservation des composants ; reprise après erreur. Préserver les 159 tests de la version stable et le volume Railway. Ne pas intégrer le ZIP de maintenance mis de côté dans ce chantier.

## Données à obtenir pour l'audit réel

Un nouvel `/export` permet de confirmer les noms/types et les nouveaux salons, mais n'exporte pas les messages. Vérifier les sujets/épingles via captures ou, lors d'un futur développement autorisé, par une commande bot en lecture seule limitée aux messages officiels, sans aspirer les conversations privées. Pour chaque salon : absent / existant à conserver / à compléter / à remplacer par approbation. Vérifier les droits de publication et les liens ; conserver l'auteur, les boutons et les permissions.
