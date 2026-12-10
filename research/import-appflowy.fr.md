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
- **Rien de cela n'est vérifié sur un vrai fichier.** La première chose à
  faire est ta sauvegarde de test.
- Attention : le code public de l'app s'arrête à la version **0.11.4**
  ([pubspec](https://github.com/AppFlowy-IO/AppFlowy/blob/main/frontend/appflowy_flutter/pubspec.yaml)),
  alors que la version publiée est la **0.15.2** du 7 décembre 2026
  ([versions](https://github.com/AppFlowy-IO/AppFlowy/releases)). Le dépôt du
  serveur est
  [archivé](https://github.com/AppFlowy-IO/AppFlowy-Cloud), remplacé par une
  version commerciale. Ce que j'ai lu dans le code peut donc avoir changé.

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

« Proposé » est mon avis ; rien n'est décidé.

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

- Le contenu réel d'une sauvegarde 0.15 (structure, fichiers joints, corbeille,
  commentaires, noms des personnes).
- Le bouton *Backup* sur un espace local de la version actuelle (le
  [guide](https://appflowy.com/guide/back-up-your-data) le dit ; il n'est pas
  dans le code public de bureau).
- Les menus exacts de la 0.15 : ceux ci-dessus viennent du guide et du code
  0.11.4
  ([onglet Export](https://github.com/AppFlowy-IO/AppFlowy/blob/main/frontend/appflowy_flutter/lib/plugins/shared/share/export_tab.dart)).
- L'export HTML, et le texte CSV des relations et fichiers.
- Que le plan gratuit permette la sauvegarde (la page des tarifs ne le dit
  pas).

## Pour la suite

1. Toi : l'espace de test et les exports.
2. Nous : comparer la sauvegarde à ce document, trancher D1 à D14.
3. Écrire l'ADR, puis la frontière « lecteur », puis le lecteur AppFlowy.
