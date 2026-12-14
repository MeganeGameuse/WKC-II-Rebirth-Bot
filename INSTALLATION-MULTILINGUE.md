# GeoNetCompanion — Mise à jour cumulative FR / EN / JP

Base reconstituée à partir des archives Rebirth disponibles : mise à jour GitHub, synchronisation des réactions, centre multijoueur, formulaire, builds, distinctions, TUTO 01, TUTO 02 BLUS30784 et moteur de traduction. Ce ZIP remplace le correctif multilingue précédent. Il ne contient pas `bot.py`, `.env`, la base SQLite, ni les fichiers de configuration des salons/rôles. Le dépôt GitHub réel n'a pas été consulté.

## Installation

1. Exécuter `/backup` et conserver une copie privée du volume Railway et du commit actuel.
2. Extraire le ZIP à la racine du dépôt, ajouter/remplacer les fichiers de même nom. Conserver tous les autres fichiers existants, en particulier `bot.py` et `rebirth_textes.py`. Ne pas supprimer les fichiers du dépôt qui ne figurent pas dans le ZIP.
3. Le fichier `rebirth_i18n_catalog.tsv` est indispensable au démarrage (catalogue éditorial de 472 entrées distinctes). Le déployer avec les modules Python, pas seulement les `.py`.
4. Commit : `GeoNet - Internationalisation cumulative FR EN JP`.
5. Conserver la commande Railway `python rebirth_v3.py`, le volume, et ses variables actuelles. Ne pas exécuter le mode install de l'ancien bot.

## Langue du joueur

La préférence explicite dans `/moi` prime sur un rôle unique FR/US/JP, puis la locale Discord départage plusieurs rôles. Pour les notifications MP planifiées, aucune locale d'interaction n'est disponible : en l'absence de préférence/rôle, le français sert de repli. Aucun rôle n'est modifié par la traduction. Les codes internes FR/US/JP et les commandes existantes restent inchangés.

Les réponses privées prises en charge utilisent la langue détectée. Pour les embeds privés sans fichier et avec une rangée disponible, les boutons permettent une copie traduite en lecture seule, visible seulement par le destinataire. Une interaction de traduction ne modifie pas le profil ni le message source. Les actions restent sur le panneau d'origine. Les formulaires sont traduits à leur ouverture ; les valeurs de choix et les textes saisis restent inchangés. Les boutons privés expirent avec leur interface, contrairement aux contrôles publics persistants.

Le message public partagé ne peut pas être différent suivant le lecteur. Les panneaux compatibles disposent de 🌐 Ma langue, 🇫🇷 FR, 🇺🇸 EN, 🇯🇵 日本語. Le clic ouvre une copie privée. Les actions restent disponibles sur le message original.

## Actualiser l'existant sans doublons

- `/publier_tuto_rpcs3 actualiser:True`
- `/publier_tuto_wkc2 actualiser:True` (BLUS30784 demeure l'édition à installer)
- `/actualiser_langues message_id:IDENTIFIANT` dans le salon du message, administrateur uniquement : portail, centre multijoueur, expéditions ouvertes enregistrées ou fermées enregistrées, règlement, ticket et panneaux de rôles reconnus. Le bot vérifie l'auteur et les composants connus avant d'éditer uniquement la vue. Les anciennes règles personnalisées sont refusées pour la traduction intégrale si elles diffèrent du texte de référence. Les anciennes publications d'accueil avec liens ne sont pas migrées par cette commande.
- `/traductions_post message_id:IDENTIFIANT` dans le salon du message pour les autres publications statiques admissibles du bot. Saisir les traductions EN et JP, le texte FR reste inchangé. Les anciens posts inconnus ne sont jamais modifiés en masse, ni traduits fictivement. Un texte modifié exige une nouvelle traduction.
- Les sujets de forum archivés ou verrouillés peuvent nécessiter une réouverture manuelle avant édition. Ne pas republier le portail uniquement pour ajouter les langues : utiliser son ID.

Les nouvelles expéditions, le portail, le centre et les nouveaux messages d'accueil incluent leurs propres boutons de traduction. Les messages d'expédition fermés conservent les boutons de langue. Le règlement et les tickets existants doivent être actualisés explicitement. Les liens, réactions et commentaires restent en place lors des éditions ciblées.

## Couverture et limites

Catalogue local appliqué aux principaux écrans privés : portail, annuaire, profils, préférences, expéditions, bibliothèque, favoris, distinctions, guide, notifications, rappels, suivi Rebirth et plusieurs réponses d'administration. Les deux tutoriels et le règlement de référence disposent de textes complets en trois langues. Les textes libres des joueurs (noms, builds, descriptions, rapports) et les contenus éditoriaux inconnus ne sont pas traduits automatiquement. Certains messages dynamiques ou hérités, notamment les confirmations directes des anciens callbacks de règlement/ticket et forum, les descriptions natives des commandes slash et des champs d'audit, peuvent rester en français. Les réponses privées contenant des fichiers et les vues sans rangée disponible n'ajoutent pas de boutons supplémentaires. Les traductions japonaises sont à relire par un locuteur natif.

Aucune traduction externe, API payante, nouveaux rôles/salons ou changement des permissions. Le correctif de synchronisation des réactions précédemment livré reste inclus ; il conserve son fonctionnement propre, notamment son rattrapage additif au démarrage. Aucun nouveau changement de rôle n'est introduit par ce module de langue.

## Validation après déploiement

- [ ] Logs Railway sans erreur, catalogue présent, commandes synchronisées.
- [ ] /moi : profil FR, US, JP ; le rôle ne change pas.
- [ ] /portail, /profil, /joueurs, /multijoueur, /build, /favoris, /distinctions en trois langues.
- [ ] Expédition : formulaire, heure, prévisualisation, publication, participation et fermeture.
- [ ] /guide et notifications MP consenties : bonne langue.
- [ ] Actualiser un panneau public existant et tester les quatre boutons avec deux membres distincts ; aucune action supprimée ni traduction publique collective.
- [ ] Actualiser TUTO 01/02 et vérifier l'absence de doublon.
- [ ] Règlement et ticket : vérifier les boutons fonctionnels (sans lancer de migration des rôles).
- [ ] Redémarrage Railway : vérifier les boutons publics persistants, profils et préférences.

95 tests locaux réussis (81 précédents + 14 nouveaux). Tests des interactions réalisés avec des doubles Discord ; discord.py et le serveur réel n'étaient pas disponibles dans cet environnement. Compilation Python et archive vérifiées. Ce n'est pas une certification de traduction exhaustive de chaque réponse historique ni une validation en production.
