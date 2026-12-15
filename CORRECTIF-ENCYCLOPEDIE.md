# GeoNetCompanion — Fiches épurées et notifications

Correctif ciblé pour l'archive `WKC-Rebirth-Encyclopedie-Balastor.zip` déjà installée. Les données, identifiants internes, commandes, droits, profils et bases SQLite restent inchangés.

## Installation

1. Effectuer `/backup`.
2. Remplacer `rebirth_encyclopedie.py`, `rebirth_notifications.py`, `rebirth_i18n.py`, `rebirth_i18n_catalog.tsv` à la racine du dépôt. Ajouter `tests/test_encyclopedie_polish.py` dans `tests/`. Ce fichier Markdown est facultatif.
3. Commit : `GeoNet - Encyclopedie lisible et notifications MP`.
4. Redéployer Railway sans modifier `python rebirth_v3.py`.
5. Relancer `/monstre nom:Kibble`, `/objet nom:Fleur de maka`, `/monstre nom:Vespide niveau:5`, puis `/nouveautes` et `/aide`.

## Modifications

- Les noms et catégories remplacent les identifiants dans les suggestions et menus. Les valeurs internes restent inchangées. Les codes des monstres, profils, objets, tables et cartes sont masqués dans les fiches ; les numéros de version restent affichés.
- Les PV égaux sont dédupliqués à niveau donné. Les valeurs différentes restent affichées. Les intervalles de profil identiques sont dédupliqués, sans les confondre avec des niveaux de rencontre.
- Les contextes des butins sont conservés : certains groupes seulement lorsque la référence ne concerne pas tous les groupes du contexte dans le lot. Aucun taux ou niveau de rencontre n'est inventé.
- Les quatre commandes encyclopédiques sont ajoutées au catalogue utilisé par `/aide`, `/guide` et le worker de notifications. `/nouveautes` est actualisé. Les textes sont traduits FR/EN/JP.
- À son prochain démarrage, le worker compare le nouveau catalogue au dernier catalogue connu des membres abonnés et éligibles. Un MP de nouveautés est envoyé si différent, sous réserve d'un précédent guide enregistré et de la disponibilité des MP. Aucune inscription forcée, aucun envoi collectif public. Une tentative déjà enregistrée n'est pas répétée automatiquement ; les compteurs d'envois réussis, refusés et en erreur sont affichés dans les logs Railway.
- Si aucun MP n'arrive : `/notifications` → Consulter mon abonnement ; si nécessaire activer, vérifier les MP Discord, puis `/guide` pour tester et obtenir le guide à jour. `/nouveautes` reste disponible sans abonnement. Le guide peut mettre à jour le catalogue connu et éviter un envoi redondant lors d'un démarrage suivant.

## Validation

117 tests locaux (110 précédents, 7 supplémentaires), avec simulations Discord. Compilation Python vérifiée. Le serveur Discord et le déploiement Railway ne sont pas accessibles depuis l'environnement de test. Aucune confirmation d'envoi réel de MP.
