# Plaine de Balastor — lot de données pour les essais

Références : US BLUS30784 01.01 et données JAP BCJS30042 01.15. Les trois archives de profils, drops et groupes de ce lot sont identiques octet par octet entre les sources US et JAP comparées.

## Monstres des groupes de scénario qs1001/f02

| Nom US anglais | Nom dans la locale française US | Groupes définis |
|---|---|---:|
| Polkan | polkan | 6 |
| Kibble | kibble | 8 |
| Giant Vespid | vespide géante | 8 |

## Autres groupes locaux de f02

Ces définitions sont conservées à part : leur activation dépend de la progression, qui n’est pas encore interprétée.

| Nom US anglais | Nom dans la locale française US |
|---|---|
| Windspider Sprog | jeune araign. de vent |
| Popo | Popo |
| Toto | Toto |
| Briareus | Briareus |
| Weald | Weald |

## Fichiers

- `monstres.csv` : identifiants, noms officiels JA/EN/FR et comptes des groupes.
- `pv_base.csv` : PV de base calculés selon le profil et le niveau ; plusieurs profils sont possibles pour un même monstre.
- `drops.csv` : références d’objets avec noms officiels et sous-groupes préservés.
- `balastor.json` : groupes, profils, courbes, tables et provenance détaillée.
- `manifest.json` : comptes réels du lot.

## Points importants pour le test

Les 22 groupes de scénario et les cinq groupes locaux sont des définitions présentes dans les fichiers. Cela ne signifie pas que les 27 groupes sont actifs simultanément. Le lot ne revendique pas toutes les phases ou toutes les quêtes de la zone.
Les scalaires des groupes restent bruts : aucun niveau de génération ni nombre de monstres n’est inventé. Les niveaux de `pv_base.csv` appartiennent aux courbes de profils et ne fixent pas le niveau d’un ennemi rencontré.
Les données de drops peuvent être remplacées par une table propre au scénario. Exemple : certains groupes Kibble de qs1001 utilisent la table locale DF1DE540, qui référence la Maka Flower / Fleur de maka. Ce cas ne doit pas être généralisé à tous les Kibbles.
Les valeurs numériques de drops ne sont pas publiées comme des pourcentages ou des quantités. Les bornes des sous-groupes ne sont pas encore interprétées.
Les seize arguments de statistiques dont le nom n’est pas prouvé restent anonymes. Le calcul des PV a été vérifié dans le moteur JAP ; les payloads US comparés sont identiques. La rencontre en jeu, ses modificateurs et son activation restent à valider.

## Vérifications simples

Pour le profil Vespide : niveau 2 → 41 PV de base ; niveau 5 → 60 PV ; niveau 7 → 66 PV. Ce sont des points de courbe, pas une affirmation de niveau de spawn.
Les huit groupes Vespide de qs1001/f02 référencent le profil 27400A4E et la table de drops 21F6F57E. Les Kibbles conservent leurs deux profils et deux tables possibles ; aucune fusion par nom n’est faite.

Depuis la racine du projet, les outils locaux permettent de consulter les données :

```powershell
python rebirth_game_database/tools/query.py stats base_e0030 --level 5
python rebirth_game_database/tools/query.py stats base_e0031 --level 5
python rebirth_game_database/tools/query.py drops base_e0042
```

Ce dossier est un lot de données, pas un patch RPCS3. Il ne contient pas les archives du jeu ni les sauvegardes. Aucun lancement du jeu n’est effectué par ces fichiers.

Comptes : 8 identités, 22 groupes qs1001, 5 groupes locaux, 92 courbes PV, 7 tables de drops sélectionnées.
