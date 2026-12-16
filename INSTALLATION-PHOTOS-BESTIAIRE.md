# White Knight Chronicle Rebirth — Photos du bestiaire

Correctif ciblé sur la version Soutien communautaire + Encyclopédie Balastor corrigée.

## Installation GitHub / Railway

1. Exécuter `/backup` sur Discord. Conserver une copie du commit stable.
2. Extraire ce ZIP à la racine du dépôt. Remplacer les quatre fichiers existants indiqués ci-dessous et ajouter les nouveaux. Ne pas remplacer `bot.py`, `rebirth_game.db` ou `community.sqlite3`.
3. Commit : `GeoNet - Photos du bestiaire et validation privee`.
4. Railway conserve `python rebirth_v3.py`, son volume et ses variables, notamment `REBIRTH_PAYPAL_ME`. Aucun ajout de dépendance.
5. Vérifier les logs de démarrage et la présence de `/photo_monstre` et `/photos_en_attente`.

Fichiers à remplacer : `rebirth_v3.py`, `rebirth_encyclopedie.py`, `rebirth_notifications.py`, `rebirth_i18n_catalog.tsv`.
Fichiers à ajouter : `rebirth_monster_photos.py`, `rebirth_monster_photos_data.py`, `tests/test_monster_photos.py`, cette documentation.

## Parcours joueur

- Ouvrir `/monstre nom:Kibble`. Tant qu'aucune photo n'est approuvée, le bouton « Proposer une photo » indique comment utiliser la commande.
- `/photo_monstre nom:Kibble image:<fichier>` : choisir une suggestion et joindre un PNG, JPG ou WebP de 2 Mio au maximum. Le paramètre `source` distingue une capture de jeu (défaut) et un guide avec autorisation. Ne joindre que des images que l'on a le droit de partager.
- La photo reste privée et en attente. Le propriétaire du serveur reçoit un MP comprenant l'image, le nom du monstre, le contributeur et la source déclarée. Le bot vérifie la taille et la signature du fichier, pas l'identité visuelle du monstre ni la validité juridique de la source.
- Le propriétaire choisit « Valider définitivement » ou « Refuser ». Une validation est irréversible via le bot. Un refus permet une nouvelle proposition. Si plusieurs membres ont proposé une image pour ce monstre, les autres propositions sont closes et leurs images sont effacées de la base lors de l'approbation.
- La fiche `/monstre` ou `/encyclopedie` affiche ensuite l'image officielle lors de sa prochaine ouverture ou actualisation par navigation. Le bouton de proposition disparaît ; l'autocomplétion de `/photo_monstre` ignore les monstres déjà illustrés. Les anciennes fiches ouvertes ne sont pas modifiées à distance.
- Les interfaces joueur et les nouveautés sont en FR / EN / JP. Le MP et la commande de modération du propriétaire sont en français. Aucune traduction automatique externe.

## MP de modération

Le destinataire est le **propriétaire actuel du serveur Discord configuré**, pas l'ensemble du staff ni les donateurs. Les boutons sont contrôlés de nouveau à chaque clic, même après redémarrage. Si Discord bloque les MP, les demandes sont conservées. Autoriser les MP du bot, puis exécuter `/photos_en_attente` dans le serveur. Cette commande propriétaire uniquement renvoie les cinq premières demandes ; le paramètre `apres` permet de poursuivre si nécessaire. Les demandes sont persistantes ; les MP de récupération peuvent être renvoyés sans risque d'approbation en double. Les propositions refusées ne sont pas annoncées publiquement. Pas de notification de décision au contributeur dans cette version.

## Stockage et protections

Table additive `rebirth_monster_photos` dans `community.sqlite3`, sur le volume Railway. Les images sont des BLOB, pas des URL temporaires. Une image approuvée au maximum par monstre et serveur ; index unique et triggers bloquant les mises à jour/suppressions des lignes approuvées. Les identifiants stables de la base de jeu servent de clé interne et ne sont pas affichés aux joueurs. Les images sont incluses dans les sauvegardes SQLite ; conserver celles-ci privées et surveiller leur taille. Maximum : 3 demandes ouvertes par joueur, 5 par monstre et 60 par serveur. Une demande ouverte au maximum par joueur et monstre. Taille 2 Mio par image, y compris les images approuvées. Aucun nouveau rôle, salon, droit ou changement au système de soutien. Les profils, builds, distinctions, réactions, dons, commandes et données du jeu restent en place. Ne pas publier la base communautaire sur GitHub.

## Guide PDF fourni

BradyGames, White Knight Chronicles: International Edition, ©2011, bestiaire imprimé pp. 171–173 (pages PDF 173–175). Trois visuels explicitement nommés correspondent à Giant Vespid, Kibble et Polkan. Il s'agit du premier jeu et d'images de 128 × 104 px. Le lot de références est séparé du correctif : aucune image du guide n'est préchargée, diffusée ou verrouillée sur Discord. Vérifier la correspondance avec WKC II et les droits de diffusion avant de les utiliser publiquement. Préférer des captures de la version BLUS30784 actuelle. Ne pas importer les statistiques ni les pourcentages de butin du premier jeu dans la base WKC II.

## Tests à réaliser après déploiement

- Soumettre une vraie capture de Kibble, puis constater le MP du propriétaire et l'absence de photo publique tant qu'elle est en attente.
- Refuser une première proposition, en soumettre une seconde, la valider et rouvrir `/monstre`. Le visuel doit apparaître et être identique en FR, EN et JP.
- Vérifier que la commande refuse une nouvelle photo pour Kibble, même pour le propriétaire, puis redémarrer Railway et vérifier la persistance.
- Vérifier que les photos restent absentes des fiches d'objets et que la navigation ne conserve pas par erreur la photo du monstre précédent.
- Vérifier `/aide`, `/guide`, `/nouveautes`, `/notifications` et le MP de nouveauté chez les abonnés. Tester `/soutenir` pour contrôler l'absence de régression.

Tests locaux : 151 réussis (137 existants + 14 nouveaux), compilation Python vérifiée. Les interactions Discord utilisent des doubles de test ; aucun accès direct à Discord ou Railway, donc aucune promesse de validation en production. Les contrôles d'image sont des contrôles de signature et taille, non un décodage complet.
