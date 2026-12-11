# Importer depuis AppFlowy : ce qu'il nous faut

> Recherche du 10 décembre 2026, sans code. Complète
> [l'ADR 0024](../adr/0024-importing-from-notion.md) (un lecteur par app, un
> écrivain partagé). Les mots d'Atelier sont ceux du [glossaire](../glossary.md).

## En bref

- Le meilleur format est a priori la **sauvegarde de l'espace** (*Backup*, un
  `.zip`). D'après le code d'AppFlowy, elle contient l'arbre, les pages et les
  bases en **JSON**, donc presque tout.
- Les exports **Markdown** (une page) et **CSV** (une base) perdent beaucoup,
  dont du texte entier dans certains paragraphes.
- **Format vérifié le 10 décembre 2026** sur une vraie sauvegarde d'un espace
  cloud (voir [plus bas](#vérifié-sur-une-vraie-sauvegarde)). Les exports
  Markdown et CSV n'ont pas été essayés.
- Attention : le code public de l'app s'arrête à la version **0.11.4**
  ([pubspec](https://github.com/AppFlowy-IO/AppFlowy/blob/main/frontend/appflowy_flutter/pubspec.yaml)),
  alors que la version publiée est la **0.15.2** du 7 décembre 2026
  ([versions](https://github.com/AppFlowy-IO/AppFlowy/releases)). Le dépôt du
  serveur est
  [archivé](https://github.com/AppFlowy-IO/AppFlowy-Cloud), remplacé par une
  version commerciale. Ce que j'ai lu dans le code peut donc avoir changé.

## Vérifié sur une vraie sauvegarde

Espace de test créé dans l'app web (compte cloud gratuit), sauvegarde du 10
décembre 2026, gardée hors des dépôts dans `Exports Examples/AppFlowy/`.

**Structure** (`metadata.json` : version d'archive `1.0`, `integrity`,
`omitted_item_count`) :

```text
metadata.json
relation_map.json                    views, collab_objects, dependencies,
                                     workspace_database_meta
collab_jsons/documents/<id>.json     page_id, blocks, meta (children_map,
                                     text_map)
collab_jsons/databases/<vue>.json    database_id, views, fields, rows, row_metas
collab_jsons/databases/<vue>/row_documents/<id>.json
collab_objects/…                     les mêmes objets en binaire (à ignorer)
```

Tout est lisible en JSON : **`serde_json` suffit**, rien à décoder du binaire.

**Pièges pour le lecteur**

- Une base est **recopiée en entier pour chacune de ses vues** (7 fichiers
  identiques ici) : la reconnaître à son `database_id`.
- Dans `views`, une base est une vue « conteneur » (`is_database_container`)
  dont les enfants sont ses vues. Une vue intégrée dans une page (`embedded`)
  apparaît comme sous-page : ne pas en faire une page.
- Le contenu d'une ligne est un document à part ; sa vue porte
  `extra.row_document.source` (base et `row_id`).
- Les dispositions n'ont pas les mêmes numéros dans l'arbre (grille 1, board 2,
  calendrier 3, graphique 5, liste 6, galerie 7) et dans la base (0 à 5, dans
  le même ordre).
- Un espace est une vue avec `extra.is_space`. Le favori est
  `extra.is_pinned`. Une page sans titre a un nom vide.
- La page mise à la corbeille **n'est pas dans la sauvegarde** (D14 est réglée).

**Blocs** : `ty` + `data`, le texte étant dans `meta.text_map` (liste de
`insert` avec `attributes` : `bold`, `italic`, `underline`, `strikethrough`,
`code`, `mention`). Une mention est un `@` qui porte la page (`page_id`) ou la
date : la phrase autour est intacte. Un titre repliable est un `toggle_list`
avec `level` ; Mermaid est un `code` de langage `mermaid` ; la base intégrée
est un bloc `grid` (`view_id`, `database_id`).

**Champs** (`field_type`) : texte 0, nombre 1, date 2, sélection 3,
multi-sélection 4, case 5, URL 6, checklist 7, modifié le 8, créé le 9,
relation 10, temps 13, fichiers 14, rollup 16, créé par 17.

**Valeurs** : dates en secondes Unix (`data`, `end_timestamp`, `is_range`,
`include_time`) ; case `"Yes"` ; sélection par identifiant d'option (égal à son
nom ici), plusieurs séparées par des virgules (un nom contenant une virgule
reste à tester) ; relation en liste d'identifiants de lignes ; checklist en
JSON avec les éléments cochés. Les vues gardent filtres, tris, groupes,
colonnes (ordre, largeur, visibilité) et réglages de disposition.

**Données personnelles** : ni nom ni adresse e-mail trouvés dans l'archive.
Il reste des identifiants numériques de compte (`created_by`) et d'espace.

**Images** (seconde sauvegarde, avec une image envoyée et une par lien) :

- Une image **envoyée** est dans `local_files/<empreinte>=.<uuid>`, **sans
  extension**. Le bloc `image` la désigne par
  `url: "<id de la page>/<même nom>"`, avec `source: "upload"` et son nom
  d'origine dans `name`. `dependencies` la liste en `FileAttachment`, et
  `metadata.json` la compte dans `total_local_files`. Le type se reconnaît au
  contenu (PNG ici) ou à `name`.
- Une image **par lien** (`source: "network"`) reste une adresse : elle n'est
  pas dans l'archive.
- Les pages d'exemple fournies par AppFlowy pointent vers GitHub ou vers leur
  cloud : absentes aussi (D13).
- Un bloc `multi_image` (galerie) porte une liste `images` d'adresses.

**Fichiers joints** (troisième sauvegarde) : un bloc `file` suit la même règle
qu'une image envoyée (`url: "<id de la page>/<nom dans local_files>"`,
`url_type: 2`, `name` pour le nom d'origine, `uploaded_at`). Chaque fichier est
listé en `FileAttachment`.

**Pas encore vérifié** : le champ *Media* rempli, la vidéo, l'audio, le PDF, le
bloc Google Drive, les colonnes, les commentaires, les champs Personne, Formula et IA, les couvertures
image.

## 1. Ce qu'Alexandre doit fournir ou faire

### Installer

1. Installer la dernière version d'AppFlowy pour macOS
   ([versions](https://github.com/AppFlowy-IO/AppFlowy/releases)) et **noter
   le numéro**.
2. Essayer d'abord un espace **local** (sans compte). S'il n'y a pas de bouton
   *Backup*, créer un compte AppFlowy Cloud gratuit. Le plan gratuit limite à
   100 Mo de stockage et 7 Mo par fichier envoyé
   ([tarifs](https://appflowy.com/pricing)) : garder des fichiers petits.

### Créer l'espace de test

Un espace neuf, `Atelier Test`, **sans aucune donnée personnelle** (il servira
de base aux fichiers de test du dépôt), avec des images libres ou des captures
à toi. Si un élément n'existe pas dans ta version, note-le.

**Organisation**

- [ ] Deux **espaces** (*spaces*), avec icône ; un privé et un public si
      possible ; un espace vide.
- [ ] Des sous-pages sur trois niveaux ; deux pages de même nom ; une page
      sans titre ; une page vide.
- [ ] Une icône emoji, une icône tirée de leur bibliothèque, et chaque sorte
      de couverture (couleur, dégradé, image fournie, image envoyée, lien).
- [ ] Une page mise en favori, une page à la corbeille.
- [ ] Une base placée sous une page, une base à la racine d'un espace, une
      page sous une base si l'app le permet.
- [ ] Un chat IA (juste pour voir ce que l'export en fait).

**Blocs (dans une grande page)**

- [ ] Texte, titres 1 à 3 (et plus si possible), puces, numéros, cases à
      cocher (cochées et non), listes imbriquées sur trois niveaux.
- [ ] Liste repliable (ouverte et fermée) et titre repliable, avec des blocs
      dedans.
- [ ] Citation, séparateur, callout (emoji, puis autre icône, avec sous-blocs).
- [ ] Code avec langage, équation en bloc, équation dans le texte.
- [ ] Image envoyée, image par lien, **galerie d'images**, vidéo, fichier PDF,
      audio, fichier envoyé et fichier par lien.
- [ ] Aperçu de lien (*bookmark*), sommaire (*outline*), sous-page.
- [ ] Tableau simple (avec en-tête, couleurs, une liste dans une cellule),
      **colonnes**.
- [ ] Notes de réunion IA et bloc rédigé par l'IA, s'ils sont disponibles.
- [ ] Une base **intégrée** dans la page en grille, une en tableau (*board*),
      une en calendrier, et une base existante affichée deux fois.

**Dans le texte**

- [ ] Gras, italique, souligné, barré, code, lien, couleur du texte, surlignage,
      police différente.
- [ ] Mention d'une page, d'une date, d'un rappel, d'une personne, chacune **au
      milieu d'une phrase**.
- [ ] Un retour à la ligne dans un paragraphe, des emojis, des accents.
- [ ] Un commentaire.

**Base de données (une base « Tout »)**

- [ ] Un champ de **chaque type** : Texte, Nombre (plusieurs formats : nombre,
      euro, dollar, pourcentage, une autre monnaie), Date (seule, avec heure,
      période, avec rappel), Sélection, Multi-sélection (toutes les couleurs),
      Case, URL, Checklist (cochée en partie), Créé le, Modifié le, Relation,
      Rollup, Fichiers (*Media*), Personne, Temps, Résumé IA, Traduction IA.
- [ ] Au moins six lignes, dont une presque vide, deux de même titre, une avec
      du **contenu dans sa page**, une avec icône et couverture.
- [ ] Une vue de chaque disposition (grille, board, calendrier, et liste,
      galerie, graphique ou fil si elles existent).
- [ ] Sur la grille : un filtre, deux tris, un regroupement, une colonne
      masquée, des colonnes redimensionnées et réordonnées, un calcul en pied
      de colonne.
- [ ] Une deuxième base, liée par la relation, et une base vide.

### Exporter

1. **Sauvegarde de l'espace** (le plus important) : ouvrir l'espace →
   *Settings* → *Manage Data* → *Backup your workspace* → *Backup*. Réservé au
   propriétaire. Espace cloud : le `.zip` arrive par e-mail ; espace local :
   l'app prévient
   ([guide officiel](https://appflowy.com/guide/back-up-your-data)). Cocher les
   fichiers joints si l'app le demande.
2. **Markdown** de la grande page : *Share* → *Export* → *Markdown* (un
   `.zip`). Refaire en **HTML** au même endroit.
3. **CSV** de la base « Tout » : ouvrir la base → *Share* → *Export* → *CSV*.
4. **Captures d'écran** de la grande page et de chaque vue : notre référence.
5. Si *Manage Data* propose aussi *Export data* (choix de pages), le faire.

Ranger dans `Exports Examples/AppFlowy/`, avec les sous-dossiers `Backup/`,
`Markdown/`, `HTML/`, `CSV/`, `Screenshots/`, et un `README` d'une ligne :
version de l'app, espace local ou cloud. Garder les `.zip` tels quels.

## 2. Ce que donnent les formats

| Format | Portée | Ce qu'il garde | Ce qu'il perd |
|---|---|---|---|
| **Backup `.zip`** | Tout l'espace | Arbre, ordre, icônes, blocs, styles, bases avec champs, lignes, vues (d'après le code) | À vérifier : fichiers joints, noms des personnes, commentaires, corbeille |
| **Markdown** | Une page, sans ses sous-pages | Texte et styles simples, images locales, bases intégrées en CSV | Voir ci-dessous |
| **HTML** | Une page | Non vérifié | Non vérifié |
| **CSV** | Une base | Noms des colonnes et valeurs en texte | Types, options, couleurs, vues, pages des lignes |
| **PDF** | Une page ou base | Le rendu | La structure : inutilisable pour nous |
| **Export data** (réglages) | Pages choisies | `.afdocument` (JSON) et CSV | À plat, un seul niveau sous chaque espace |
| **Dossier de données** | Tout (local) | Tout, au format interne | Illisible sans de grosses dépendances |

### Markdown, d'après le code

Sources :
[export](https://github.com/AppFlowy-IO/AppFlowy/blob/main/frontend/appflowy_flutter/lib/shared/markdown_to_document.dart),
[convertisseurs](https://github.com/AppFlowy-IO/AppFlowy/tree/main/frontend/appflowy_flutter/lib/plugins/document/presentation/editor_plugins/parsers).

- Un paragraphe contenant une mention de page ou de date est **remplacé** par
  la seule mention : le reste de la phrase disparaît.
- Couleurs et surlignage disparaissent ; souligné écrit `<u>`.
- Une liste repliable devient une puce.
- Les images ne sont copiées que si elles sont sur le disque, sinon c'est un
  lien. Les fichiers joints restent des liens.
- Un bloc sans convertisseur est sauté (vraisemblablement vidéo, colonnes,
  sommaire, réunions IA).
- Une sous-page est écrite `[identifiant](nom)`, à l'envers.

### CSV, d'après le code

[export.rs](https://github.com/AppFlowy-IO/AppFlowy/blob/main/frontend/rust-lib/flowy-database2/src/services/share/csv/export.rs) :
colonnes et lignes de la première vue, tout en texte mis en forme. Une
checklist donne les noms de ses éléments, sans dire lesquels sont cochés. Les
relations et fichiers n'ont pas été vérifiés.

### La sauvegarde, d'après le code

La bibliothèque d'AppFlowy qui relit une sauvegarde
([workspace_remapper.rs](https://github.com/AppFlowy-IO/AppFlowy-Collab/blob/main/collab/src/importer/workspace/workspace_remapper.rs),
[entities.rs](https://github.com/AppFlowy-IO/AppFlowy-Collab/blob/main/collab/src/importer/workspace/entities.rs))
attend :

```text
relation_map.json                          l'arbre : nom, parent, ordre des
                                           enfants, disposition, icône, extra
                                           (couverture, espace), dépendances
collab_jsons/documents/<id>.json           une page : blocs, texte et styles
collab_jsons/databases/<id>.json           une base : champs, lignes, vues
collab_jsons/databases/<id>/row_documents/ le contenu des pages des lignes
```

Que la sauvegarde de la version 0.15 ait bien cette forme, et où sont les
fichiers joints, reste **à vérifier**. Le dépôt contient des sauvegardes de
test
([dossier](https://github.com/AppFlowy-IO/AppFlowy-Collab/tree/main/collab/tests/importer/asset)) :
je ne les ai pas téléchargées. On peut le faire avec ton accord, mais ta
propre sauvegarde sera plus fiable.

**Format recommandé : la sauvegarde `.zip`.** Si elle n'a pas les fichiers
joints ou n'est pas lisible, le plan B est Markdown + CSV, avec les pertes
ci-dessus (je le déconseille).

## 3. Décisions de produit

« Proposé » est mon avis ; seule D15 est décidée.

| N° | Question | Proposé |
|---|---|---|
| D1 | Format accepté | La sauvegarde seule, tant que le test la confirme |
| D2 | Que devient un **espace** (*space*) ? Atelier n'en a pas | Une page de premier niveau avec ses pages dedans |
| D3 | Import « sous cette page » ou seulement au premier niveau ? | Les deux : un espace entier peut aller sous une page |
| D4 | **Checklist** (champ) | Des cases à cocher en haut de la page de la ligne |
| D5 | Plusieurs **vues** par base : filtres, tris, regroupement, colonnes masquées | Importer toutes les vues que nous savons faire |
| D6 | Dispositions absentes (calendrier, graphique, liste, fil) | Un tableau (*table*), signalé |
| D7 | Au moins 15 couleurs d'options chez eux, 10 chez nous | La plus proche, avec une table de correspondance |
| D8 | Couleur du texte, surlignage, police | Retirés, signalés (comme Notion) |
| D9 | Tableaux simples, colonnes, galerie d'images, vidéo, aperçu de lien, sommaire | Comme Notion : liste par ligne, à la suite, plusieurs images, bloc fichier, lien, ignoré |
| D10 | Relation, rollup, personne | Texte, comme Notion |
| D11 | Champs et blocs IA (résumé, traduction, réunion), chats IA | La valeur en texte ; chats non importés, signalés |
| D12 | Couvertures de couleur ou dégradé | Le motif d'Atelier le plus proche, sinon aucune |
| D13 | Fichiers absents de la sauvegarde (stockés dans leur cloud) | Garder le lien et le signaler (il demandera sans doute leur compte) |
| D14 | Corbeille | Ne pas l'importer |
| D15 | Bloc Google Drive | **Décidé (Alexandre, 10/12/2026)** : un texte portant le lien |

AppFlowy n'a pas de champ **Statut** : ses sélections deviennent des
*Select*. Les périodes, heures et rappels des dates seront à comparer aux
nôtres au moment de coder.

## 4. Besoins techniques

### Dépendances

| Crate | Pour | Licence | Remarque |
|---|---|---|---|
| `serde_json` | Lire les JSON de la sauvegarde | MIT ou Apache-2.0 | À approuver ; déjà dans `Cargo.lock` par une autre dépendance |
| `zip` | Ouvrir l'archive | MIT | Déjà là |
| `csv`, `pulldown-cmark` | Seulement pour le plan B | MIT ou Unlicense ; MIT | À ne pas ajouter sans ça |

Écartées : lire le dossier de données demanderait `rocksdb` et `yrs` pour un
format interne qui peut changer à chaque version.

AppFlowy est sous AGPL-3.0, comme le cœur d'Atelier (AGPL-3.0-or-later). Nous
n'avons de toute façon pas besoin de reprendre leur code, seulement de lire
leur format.

### Manques de l'importeur actuel

1. **`ImportJob` est lié à Notion** : il appelle directement
   `read_page_export`, `read_page_content` et `read_database_content`
   (`atelier-core/src/workspace/importing.rs`). Il faut une frontière
   « lecteur » (trait ou enum). Commun avec Obsidian et Anytype : **à faire une
   seule fois, avant les lecteurs**.
2. **Une seule vue** : `ImportedDatabase` porte les tris et largeurs d'une vue
   *table*. Pour D5, il faut plusieurs vues avec nom, disposition,
   regroupement, filtres et colonnes masquées.
3. **Couvertures** : `ImportedPage` n'accepte qu'un chemin d'image (D12).
4. **Liens** : les blocs désignent d'autres pages et bases par identifiant de
   *vue* ou de base ; le lecteur devra faire la correspondance (plusieurs vues
   pour une même base).
5. **Identification** : reconnaître une sauvegarde AppFlowy (présence de
   `relation_map.json`) et refuser clairement une version inconnue.
6. **Limites** : image 20 Mo, fichier 50 Mo chez nous ; au-delà, signalé.
7. **App** : une entrée « Import an AppFlowy workspace… » à côté de Notion.

Ce qui sert tel quel : `ExportFiles`, l'arbre `ImportedTree`, les blocs prêts
(`Block`), les fichiers, les pages de lignes, le rapport, l'annulation et
l'import en arrière-plan.

## 5. Non vérifié

- Le champ *Media*, la vidéo, l'audio, le PDF, Google Drive et les commentaires.
- Le bouton *Backup* sur un espace local.
- Les exports Markdown, HTML et CSV (décrits d'après le code 0.11.4).

## Pour la suite

Le lecteur est écrit, essayé et intégré dans `proto`
([ADR 0059](../adr/0059-importing-a-workspace-backup.md)). Il reste à vérifier
les points de la section « Non vérifié ».
