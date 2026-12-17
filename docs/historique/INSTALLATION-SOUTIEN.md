# White Knight Chronicle Rebirth — Soutien communautaire

Correctif ciblé pour la version **Encyclopédie Balastor + Correctif Encyclopédie & MP**. Ne pas appliquer sur un ancien socle sans installer ces mises à jour. Aucun remplacement de bot.py, du volume Railway, de rebirth_game.db ou de l'encyclopédie.

## Installation

1. Faire `/backup`, récupérer la sauvegarde dans un stockage privé et sauvegarder le dépôt. La base contient désormais des données financières personnelles : ne jamais publier les sauvegardes ni `community.sqlite3` sur GitHub.
2. Extraire les fichiers du ZIP à la racine du dépôt. Les nouveaux modules et les fichiers remplacés doivent être déployés ensemble.
3. Conserver `python rebirth_v3.py` sur Railway. Vérifier les logs de synchronisation.
4. En tant que propriétaire ou administrateur Discord, lancer `/installer_dons`. C'est la seule opération qui crée des ressources : un rôle `💎 Donateur Rebirth`, sans permissions ni mention collective, et un salon `💎・soutenir-rebirth` dans la catégorie `🔥・PROJET REBIRTH` (ID 1580334523806384199). Les accès de la catégorie sont repris pour ce nouveau salon en lecture seule. Les administrateurs Discord conservent leurs droits habituels. Le panneau est publié en français avec boutons FR/EN/JP et Ma langue. Réexécuter la commande est sans duplication pour les ressources enregistrées. Si une interruption survient entre création Discord et écriture SQLite, le module refuse d'adopter automatiquement un homonyme : vérifier manuellement. Aucun changement de hiérarchie des rôles existants. La couleur du nouveau rôle est dorée, mais Discord affiche la couleur du rôle coloré le plus haut du membre.
5. Lorsque le lien personnel est prêt, ajouter **REBIRTH_PAYPAL_ME** dans Variables du service Railway avec le lien public réel, au format `https://paypal.me/VotrePseudo`, puis redéployer. Sans lien valable, pas de bouton de paiement et le panneau indique que le paiement n'est pas configuré. Ne jamais saisir de mot de passe PayPal, de secret API ni de données bancaires dans GitHub ou Discord.

## Mode PayPal particulier : vérification manuelle

PayPal.Me est un lien de paiement, pas un flux de confirmation lié à Discord. PayPal indique qu'un compte Business est requis pour la mise en production des intégrations REST. Aucun webhook ni accès API n'est activé dans cette livraison. Ne pas présenter le compteur comme directement synchronisé à PayPal. Vérifier l'usage autorisé du compte et les frais ; ce soutien n'est pas une collecte caritative ou un reçu fiscal. Ne pas demander d'utiliser une catégorie de paiement inappropriée pour éviter des frais.

- https://www.paypal.com/fr/cshelp/article/quest-ce-que-paypalme%C2%A0-help432
- https://developer.paypal.com/api/rest

Le joueur utilise `/donation` ou le bouton PayPal et contacte le responsable en privé. **Vérifier soi-même** dans PayPal que le paiement est effectivement reçu, en EUR, qu'il correspond au projet et au joueur, et qu'il n'est pas en attente ou annulé. Une capture ou une référence seule n'est pas une preuve. N'enregistrer que les paiements réellement vérifiés. Utiliser les commandes financières administratives dans un salon privé du Conseil royal. Les références saisies transitent par Discord ; le registre SQLite conserve uniquement leur empreinte SHA-256, le compte Discord, la date, les montants et l'administrateur ayant effectué l'enregistrement. Les noms PayPal et e-mails ne sont pas collectés. Le bot ne déclenche aucun paiement ni remboursement.

### Exemple (fictif, ne pas enregistrer en production)

`/valider_don joueur:@Joueur reference:REFERENCE1234 date_paiement:AAAA-MM-JJ montant_brut:10,00 frais:0,50 confirmer:True`

Le compteur augmente de 9,50 € net, un MP de remerciement est tenté une seule fois après le nouvel enregistrement. Aucun MP renvoyé en cas de doublon ; si le MP est bloqué ou si le processus s'interrompt, le membre peut consulter `/mes_dons`. Le membre choisit lui-même **Afficher ma reconnaissance** dans `/mes_dons` pour obtenir le rôle et la distinction Bienfaiteur de Rebirth (si sa fiche RPG est publique, la distinction y est visible). La participation est privée par défaut. Le rôle ne confère aucun privilège et ne nécessite pas de renouvellement mensuel. Il peut être retiré à la demande du membre ou en cas d'annulation/absence de soutien net éligible. Si la mise à jour Discord échoue, utiliser `/sync_dons` ; les écritures du registre ne sont pas annulées.

### Commandes

| Commande | Fonction |
|---|---|
| `/soutenir` | Panneau privé dans la langue du profil, ou rôle/langue Discord |
| `/donation` | Lien et instructions |
| `/financement` | Compteur mensuel |
| `/mes_dons` | 20 dernières participations et 20 derniers remboursements personnels, confidentialité |
| `/bilan_financier` | 12 derniers mois de participations agrégées |
| `/installer_dons` | Installer ou actualiser les ressources enregistrées — propriétaire/admin |
| `/objectif_dons montant:100` | Objectif du mois courant et des suivants — propriétaire/admin |
| `/valider_don` | Enregistrement vérifié — propriétaire/admin |
| `/rembourser_don` | Enregistrer le débit réellement constaté, pas exécuter un remboursement — propriétaire/admin |
| `/sync_dons` | Réconcilier rôle Donateur et panneau — propriétaire/admin ; ne contacte pas PayPal |

Le compteur est calculé en centimes EUR, à partir des paiements moins les frais et remboursements. Les remboursements sont imputés au mois de leur date réelle, et peuvent rendre le net négatif. Une référence ne peut être comptabilisée deux fois. Pour un remboursement, utiliser une référence distincte et celle du paiement initial. Indiquer le montant effectivement débité et `total:True` uniquement pour un remboursement intégral. Les devises étrangères ne sont pas converties automatiquement ; ne saisir qu'un montant EUR vérifié. Les anomalies et litiges sont à traiter manuellement. L'historique est conservé, le panneau change de mois à minuit Europe/Paris (actualisation dans la minute en fonctionnement normal). Le bilan du mois précédent apparaît sur le même panneau ; il n'y a pas de nouveau message de bilan automatique par mois. Le bilan décrit les recettes et non les dépenses ; aucun report d'excédent automatique dans le compteur suivant. Le reste des fonds demeure dans le budget hors compteur.

Les nouvelles commandes publiques sont dans `/aide`, `/guide`, `/nouveautes` et le catalogue MP opt-in. Interfaces de soutien FR/EN/JP, messages d'administration principalement FR. Les publications publiques restent communes à tous ; les traductions sont éphémères. Pas de traduction automatique des textes libres.

## Tests et vérification sur Discord

137 tests locaux (117 anciens + 20 nouveaux : registre, montants, frais, doublons, changement de mois, remboursements, anonymat, configuration, rendu des embeds et enregistrement des commandes simulé). Compilation Python. Les tests utilisent des doubles Discord : pas de connexion réelle ni de paiement PayPal. Après déploiement, vérifier `/audit`, l'encyclopédie, `/soutenir`, le lien désactivé puis configuré, le panneau, ses trois langues, `/mes_dons`, les notifications MP et le rôle sur un paiement réel vérifié. Tester les opérations financières fictives sur une base de test séparée, jamais sur le registre de production. Vérifier en compte membre que le salon est en lecture seule et que les commandes financières administratives sont inaccessibles. Le passage à une intégration PayPal Business réellement automatisée nécessitera une autre mise à jour et des tests Sandbox.
