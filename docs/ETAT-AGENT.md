# État de l'agent — WKC-II-Rebirth-Bot

> Journal court, à relire AVANT de toucher au dépôt, et à mettre à jour APRÈS chaque chantier.
> Objectif : ne pas tout relire à chaque demande.

## Identité
- Bot Discord GeoNet Companion pour White Knight Chronicles II (Rebirth), hébergé sur Railway.
- Lanceur : `python rebirth_v3.py`. Base communautaire hors GitHub (volume Railway).

## Carte rapide
- `geonet/core` portail, stockage · `community` profils, builds · `encyclopedia` recherche jeu, bestiaire, photos
- `geonet/localization` FR/EN/JP · `support` soutien · `tutorials` guides · `editorial` Archiviste royal
- Données : `data/*.db` (lecture seule), `data/sources/`. Outils : `tools/build_*_db.py`.

## Écosystème (3 dépôts)
- **WKC-II-Rebirth-Bot** (ce dépôt) : le bot.
- **WKN_Extraction** : données extraites du jeu (armes, etc.), source pour l'encyclopédie.
- **WKC-Rebirth-Mods** : patchs RPCS3, traduction JAP, convertisseur de saves, notes de reverse.

## Décisions en vigueur
- Armes affichées uniquement via `/encyclopedie`.
- Noms FR du jeu (`item_text_fr`) comme référence ; japonais mis de côté pour l'instant.
- Commits : « GeoNet Companion - <sujet> » ; branche + aperçu avant chaque commit/push.

## Dernier état connu
- Dernier commit vu : `b546a5b` — Test image modèle 3D Polkan.
- Structure d'écosystème ajoutée sur la branche `structure/ecosysteme-3-depots` (en attente de validation).

## À faire / en attente
- Intégrer les armes de WKN_Extraction dans l'encyclopédie.
- Commande `/avatar_live` (outil local par joueur) — voir ROADMAP.

## Fichiers à demander si besoin (au lieu de tout relire)
- Module concerné dans `geonet/…`, le test associé dans `tests/`, et le JSON/CSV d'extraction visé.
