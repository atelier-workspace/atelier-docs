# Importer depuis Anytype : ce qu'il nous faut

> Recherche du 10 décembre 2026. Les choix faits ensuite sont dans
> [ADR 0060](../adr/0060-importing-a-bundle-of-objects.md). Base :
> [ADR 0024](../adr/0024-importing-from-notion.md) (un lecteur par app qui
> produit un `ImportedTree`, un seul écrivain partagé).
>
> Versions regardées : application `anytype-ts` (dernière version sans
> suffixe : v0.57.7 ; bêta v0.57.13), moteur `anytype-heart` (branche
> `develop`), format `any-block`. La première analyse vient de la
> documentation et du code source ; la section 6 porte sur un premier export
> réel.

## L'essentiel

- Anytype exporte en **Markdown**, **Any-Block v1** (JSON ou Protobuf) et
  **Any-Block v2 (Preview)** ; PDF existe pour un objet seul mais ne sert
  pas à importer.
- **Format retenu par Alexandre (10 décembre 2026) : Any-Block v2.** Il est
  documenté et lisible, mais marqué « Preview » : il peut encore changer. Le
  lecteur vérifiera `formatVersion` (`2.0`) et refusera clairement une
  version plus récente.
- **Le Markdown perd trop** pour être notre format.
- La grande différence avec Notion : Anytype n'a **pas d'arbre de pages**.
  Tout est un objet typé, relié aux autres par des liens. Comment ranger
  tout cela dans l'arbre d'Atelier est la principale décision à prendre.

## 1. Ce qu'Alexandre doit fournir ou faire

### 1.1 Installer

1. Installer l'application **de bureau** Anytype (<https://anytype.io>),
   version stable. L'import et l'export décrits ici sont ceux du bureau.
2. Créer un **coffre jetable** pour les tests, avec un nom fictif et sans
   photo. Les exports contiennent le nom du profil et des membres. Si
   l'application propose un mode « local only » (sans synchronisation), le
   choisir.
3. Noter le numéro de version de l'application (à donner avec les exports).

### 1.2 Créer l'espace de test

Un **espace** (appelé « Channel » dans les versions récentes) nommé
« Import test ». Contenu **entièrement inventé** : pas de texte privé, pas
d'image dont on n'a pas les droits (les exports deviendront des fichiers de
test dans le dépôt).

**A. Une page « Tous les blocs »** (type Page), avec une icône emoji et une
image de couverture :

- [ ] paragraphe avec gras, italique, souligné, barré, code en ligne, lien
      web, couleur de texte, couleur de fond ;
- [ ] **un emoji placé avant du texte en gras** dans la même ligne (piège
      de positions, voir 4.3) ;
- [ ] titres 1, 2, 3 ; les trois titres repliables ; un toggle ouvert et un
      fermé, chacun avec des blocs dedans ;
- [ ] listes à puces et numérotées imbriquées sur 3 niveaux ; cases cochée
      et décochée ;
- [ ] citation, callout avec emoji, séparateur ligne et séparateur points ;
- [ ] bloc de code avec un langage ; équation LaTeX ; un diagramme Mermaid
      (bloc « embed ») ;
- [ ] tableau simple avec une ligne d'en-tête ; deux colonnes côte à côte ;
- [ ] table des matières ; un bloc « propriété » inséré dans le texte ;
- [ ] image, PDF, audio, vidéo, un fichier quelconque ; une image ajoutée
      par adresse web ;
- [ ] un signet (bookmark) ;
- [ ] mention d'un objet, lien vers un objet (en bloc, en carte et dans le
      texte), mention d'une date ;
- [ ] une collection et une requête affichées **dans** la page.

**B. Des types et des propriétés**

- [ ] un type personnalisé « Livre » avec une propriété de **chaque
      format** : texte, nombre, select, multi-select (options colorées),
      date (une avec heure), case, URL, e-mail, téléphone, objet (vers un
      autre objet), fichiers ;
- [ ] trois « Livres », dont un avec **toutes** les valeurs remplies, un
      vide, et un avec du texte dans le corps ;
- [ ] sur un « Livre », ajouter une propriété **qui n'est pas dans le type** ;
- [ ] un **template** pour « Livre » ;
- [ ] un objet de chaque type fourni : Page, **Note** (sans titre), **Task**
      (une faite, une non faite), Bookmark.

**C. Des listes**

- [ ] une **requête** (Query, anciennement « Set ») sur « Livre » avec au
      moins : une vue grille (filtre, tri, colonne masquée, colonne
      élargie), une galerie, un kanban ;
- [ ] une **collection** contenant 3 objets de types différents, dans un
      ordre choisi à la main ;
- [ ] dans la vue du type « Livre », une vue ajoutée avec son propre tri.

**D. Les cas limites**

- [ ] deux objets avec **le même nom** ;
- [ ] un nom contenant `/ : ? "` et des accents ;
- [ ] un objet complètement vide ;
- [ ] un objet **archivé** (dans la corbeille) ;
- [ ] deux objets qui se lient mutuellement ;
- [ ] un widget épinglé dans la barre latérale.

### 1.3 Exporter

**Tout l'espace** : réglages du Channel → **Export** → choisir le format.
Faire ces quatre exports :

| Dossier | Format | Options |
|---|---|---|
| `v1-json/` | Any-Block v1, « File Format » = **JSON** | Zip ✔, Include files data ✔, Include archived objects ✘ |
| `v2/` | Any-Block v2 (Preview) | mêmes options |
| `markdown/` | Markdown | Zip ✔, Include files ✔, archivés ✘ |
| `v1-json-archives/` | Any-Block v1 JSON | tout coché |

**Un seul objet** : ouvrir « Tous les blocs » → menu **⋯** en haut à droite
→ **Export** → Any-Block v1, JSON, Zip ✔, **Include linked objects** ✔,
**Include files data** ✔ → dans `page-seule/`. Refaire une fois avec
« Include linked objects » ✘.

**Important : « Include files data » doit être coché.** Sinon l'export ne
contient pas les images ni les fichiers, seulement leurs clés pour les
télécharger depuis le réseau Anytype.

### 1.4 Déposer

Dans `Exports Examples/Anytype/<dossier du tableau>/`, les `.zip` tels
quels (sans les décompresser), avec un petit fichier `version.txt`
contenant la version d'Anytype. Si l'application affiche un rapport
d'export avec des erreurs, le copier à côté.

Ne pas versionner ces fichiers bruts : on en fera des fixtures nettoyées
(identité, identifiants de compte, clés), comme pour Notion.

## 2. Les formats

### 2.1 Comparaison

| | Markdown | Any-Block v1 JSON | Any-Block v2 (Preview) |
|---|---|---|---|
| Statut | stable | stable | « ne pas utiliser pour des sauvegardes » |
| Forme | un `.md` par objet, `files/`, `schemas/` | un `.pb.json` par objet : `objects/`, `types/`, `relations/`, `relationsOptions/`, `templates/`, `filesObjects/`, `files/` | `index.json`, `properties.json`, un JSON par objet |
| Documentation | aucune (le code) | les fichiers `.proto` | spécification complète et guide de lecture |
| Types, propriétés, options colorées | très partiel | oui | oui |
| Vues, filtres, tris | **non** | oui | oui |
| Collections | liste dans l'en-tête | oui | oui (`collection_items`) |
| Requêtes | définition perdue | oui | oui (`query_source`) |
| Templates | non | oui | oui |
| Texte | Markdown | texte + « marques » à positions | Markdown + balises (`<u>`, `<font>`, `<mention>`) |

**Choix : v2** (Alexandre, 10 décembre 2026). Il se décrit comme une
version candidate, d'où deux précautions : vérifier la version du format, et
garder de petits exports réels comme fichiers de test pour voir les
changements. v1 reste la solution de repli.

### 2.2 Ce que le Markdown perd

D'après le code du convertisseur :

- souligné, couleurs de texte et de fond ;
- colonnes (mises à la suite), langage des blocs de code, callouts (devenus
  du texte), titres repliables (devenus des titres) ;
- les vues, filtres et tris ; les requêtes (le bloc n'est pas rendu) ;
- les templates, les types et les définitions de propriétés (hors schémas
  JSON joints) ;
- **les valeurs des propriétés qui ne sont pas rattachées au type** : seules
  celles du type et quelques propriétés système (type, créateur, date de
  création, icône, image d'icône, couverture) vont dans l'en-tête YAML ;
- un objet sans aucun bloc peut ne pas avoir de fichier (à vérifier).

Le texte officiel dans l'application n'annonce que « columns and text color
styling » : la réalité est plus large.

### 2.3 Ce qu'aucun export ne donne

- **Chats et discussions** : jamais exportés (liés aux clés des membres).
- **Membres** : les propriétés « assignee » ou « created by » désignent des
  participants ; on n'a que leur nom.
- **Les résultats d'une requête** : seulement sa définition. Il faut la
  rejouer, et elle ne vaut que sur les objets présents dans l'export.
- **Les fichiers** si « Include files data » est décoché.
- **L'historique des versions**.
- Dans un export partiel : les objets liés non inclus (liens dans le vide).

### 2.4 Correspondance avec Atelier

#### Objets, types, listes

| Anytype | Atelier (proposition) |
|---|---|
| Espace | Un import dans le premier niveau (ou sous une page) |
| Objet Page | Page |
| Objet Note (sans titre) | Page, titre tiré du début du texte |
| Objet d'un type à propriétés (Task, Livre…) | Ligne d'une base du même nom → décision D1 |
| Type | Base de données (propriétés, vues du type) |
| Propriété (« relation » dans le code) | Propriété de la base. Colonnes = celles du type **plus** celles utilisées par ses objets |
| Requête sur un type | Bloc de vue sur la base, avec ses vues, filtres et tris → D3 |
| Requête sur plusieurs types ou sur une propriété | Pas d'équivalent → D3 |
| Collection | Pas d'équivalent exact (liste manuelle d'objets mélangés) → D4 |
| Template | Non importé (comme Notion) → D6 |
| Objet Bookmark | Page contenant le lien, ou ligne d'une base → D1 |
| Type, propriété, option, fichier (objets techniques) | Jamais des documents |
| Widgets, page d'accueil | Ignorés (signalés) |
| Archivés | Non importés (signalés) → D7 |

#### Propriétés

| Format Anytype | Propriété Atelier |
|---|---|
| texte (court ou long) | Texte |
| nombre | Nombre |
| select (`status` dans le code) | Select ; Status pour la propriété « Status » des tâches → D5 |
| multi-select (`tag`) | Multi-select, mêmes couleurs ou la plus proche |
| date | Date |
| case, URL, e-mail, téléphone | La même |
| emoji | Texte |
| objet (vers d'autres objets) | Texte avec les titres, comme les relations Notion → D8 |
| fichiers | Noms en texte et blocs fichier en haut de la page |
| créé le, modifié le | Created time, Last edited time |
| créé par, assignee… | Texte avec le nom |

#### Blocs et styles

| Anytype | Atelier |
|---|---|
| paragraphe, titres 1 à 3 (et l'ancien titre 4), listes, case, citation, callout, toggle, titres repliables, séparateur, code | Le même bloc (l'icône du callout est signalée tant qu'Atelier n'en a pas) |
| embed LaTeX (sans `processor`, ou `latex`) | Equation |
| embed d'une app (YouTube, Spotify, Figma…) | **Un lien**, pour le moment (décidé, signalé). Si le texte est une `<iframe>`, on en tire l'adresse `src` |
| embed écrit en texte source (Mermaid, Graphviz, chart…) | Bloc de code (proposition, signalé) |
| tableau simple | Une liste à puces par ligne, comme Notion (signalé) |
| colonnes | Blocs à la suite (signalé) |
| table des matières, bloc « propriété » | Retirés (signalés) |
| signet | Texte avec le lien |
| lien vers un objet (bloc ou carte) | Bloc page si l'objet devient sous-page, sinon mention |
| mention, lien d'objet dans le texte | Mention |
| mention de date | Mention de date |
| image | Bloc image |
| fichier, PDF, audio, vidéo | Bloc fichier |
| dataview dans une page | Bloc de vue |
| gras, italique, souligné, barré, code, lien | Le même style |
| couleurs de texte et de fond | Abandonnées (signalé), comme pour Notion |
| icône emoji | Emoji |
| icône nommée d'Anytype (~400 noms) | Symbole le plus proche (`closest_symbol`, table à étendre) |
| icône image | Emoji par défaut (signalé) : Atelier n'a pas d'icône image |
| couverture image | Couverture image |
| couverture couleur ou dégradé | Motif le plus proche ou rien → D9 |

#### Vues

| Anytype | Atelier |
|---|---|
| Grid, List | Tableau |
| Gallery | Galerie (taille des cartes reprise) |
| Kanban | Board |
| Calendar, Graph | Tableau (signalé) |

Colonnes visibles, largeurs, tris et filtres sont dans l'export v1, ce que
Notion ne donnait pas. Les filtres seront à traduire un par un.

## 3. Décisions à prendre par Alexandre

- **D1. Ranger sans arbre.** (a) tout à plat, en pages ; (b) une base par
  type, pour tout ; (c) **recommandé** : Page et Note restent des pages au
  premier niveau, chaque autre type utilisé devient une base. Un objet
  « Page » avec des propriétés remplies pose la question d'une base
  « Pages ».
- **D2. Reconstituer des sous-pages ?** Un objet lié depuis une seule page
  pourrait devenir sa sous-page. Recommandé : non au début (règle devinée,
  difficile à expliquer), les liens restent des mentions.
- **D3. Requêtes.** Recommandé : sur un seul type → bloc de vue sur sa base ;
  sinon une page avec la liste des mentions des objets trouvés, et un
  message dans le rapport.
- **D4. Collections.** Recommandé : une page listant des mentions, dans
  l'ordre. Alternative : une base, quand tous les objets ont le même type.
- **D5. Statut des tâches** : Status ou Select ? Et la case « done » d'une
  Task : propriété Checkbox (recommandé).
- **D6. Templates** : ignorés et signalés (recommandé).
- **D7. Archivés** : jamais importés, ou dans la Bin ? Recommandé : jamais.
- **D8. Propriétés « objet »** : texte avec les titres, comme Notion, en
  attendant les relations dans Atelier ; ou blocs de mention en haut de la
  page.
- **D9. Couvertures unies ou dégradées** : motif proche ou rien.
- **D10. Quoi accepter** : l'espace entier seulement, ou aussi des exports
  d'objets (« Import from Anytype… » dans le menu d'une page) ?
  Recommandé : les deux, le lecteur est le même.
- **D11. Markdown Anytype** : le refuser avec un message qui explique quel
  format choisir (recommandé), ou en faire un second lecteur.

## 4. Besoins techniques

### 4.1 Dépendances (à approuver)

| Crate | Pour | Licence | Alternative |
|---|---|---|---|
| `serde_json` (1.0) | Lire les fichiers JSON de l'export | MIT OU Apache-2.0 | un lecteur écrit à la main (non). Déjà dans `Cargo.lock`, mais pas en dépendance directe |

`zip` est déjà là. Avec v2 il faut aussi un petit analyseur à nous pour le
texte (ce n'est pas du CommonMark standard). Les licences seront revérifiées
à l'ajout.

Le format `any-block` est sous licence MIT. `anytype-heart` et `anytype-ts`
sont sous une licence maison (non standard) : on peut les lire pour
comprendre le format, **sans en recopier de code**.

### 4.2 Manques de l'importeur actuel

- **Pas de point de branchement par app.** `ImportJob` et l'écrivain
  (`workspace/importing.rs`) appellent directement `read_page_export`,
  `read_page_content` et `read_database_content`, qui lisent du HTML. Il
  faut d'abord une interface commune des lecteurs (un « trait » Rust, comme
  une interface Blueprint). **À faire une seule fois pour AppFlowy, Obsidian
  et Anytype** : à coordonner avant de coder.
- Reconnaître le contenu d'un `.zip` (ou laisser l'utilisateur choisir
  l'app).
- `ImportedTree` : une base y a ses lignes pour enfants ; ici les bases
  n'existent pas dans l'export, le lecteur les **fabrique** à partir des
  types.
- `ImportedDatabase` ne porte que des tris et des largeurs : il manque
  plusieurs vues, leur disposition, les colonnes masquées et les filtres.
- Une vue de bloc doit pouvoir recevoir ses propres vues.
- Dates de création et de modification : vérifier que l'écrivain peut les
  reprendre.
- Icônes Anytype à ajouter à la table de `import/icons.rs`.

### 4.3 Pièges du lecteur v2

- Les blocs sont une liste à plat ; l'imbrication vient du champ `indent`.
- Le texte porte ses styles en ligne (`**`, `<u>`, `<font>`, `<mention>`),
  avec ses propres règles d'échappement. Un test `proptest` s'impose.
- Les propriétés sont désignées par leur nom : passer par
  `property_internal_keys` puis `properties.json`.
- `manifest.files` fait foi pour savoir quels fichiers sont des pièces
  jointes (certaines sont elles-mêmes en `.json`).
- Les liens désignent des identifiants ; certains ne pointent sur rien :
  signaler, ne jamais planter.
- Gros espaces : lire les objets un par un, comme pour Notion.

## 5. Ce qui n'a pas pu être vérifié

- Le code lu est celui de la branche de développement ; la version stable
  installée peut différer.
- Le contenu exact d'un export d'un objet seul.
- Comment les widgets et la page d'accueil se comportent sur un vrai espace.

## 6. Exports reçus (10 décembre 2026, Anytype 0.57.7)

Un espace entier en v2 : l'exemple « Get Started » d'Anytype, complété par
Alexandre. Le second export (21 h 38) remplace le premier : 34 pages,
16 types, 4 templates, 62 fichiers dont les contenus sont tous présents.

**Ce qu'il couvre** : audio, vidéo, PDF et fichiers ; embeds YouTube,
Spotify et LaTeX ; couleurs de fond ; type « Livre » ; vues kanban,
calendrier, liste et graphe ; noms identiques, vides, ou avec ponctuation et
accents ; collections ; objets archivés.

**Ce qu'il a montré** : un objet de la corbeille est exporté avec la
propriété `"Archived": true` (si « Include archived objects » est coché). Le
lecteur doit donc la tester.

**Ce qui manque encore** (utile, pas bloquant pour commencer)

- [ ] des propriétés **remplies** sur les « Livre » : select et multi-select
      avec options, date avec heure, nombre, case, URL, e-mail, téléphone,
      fichiers, et la propriété « Object » vers un autre objet ;
- [ ] une **requête** (un objet de type Query) : toujours aucune ;
- [ ] une vue avec un filtre et un tri à nous (les seuls filtres sont ceux
      des tâches) ;
- [ ] une collection de 3 objets dans un ordre choisi (une seule entrée
      aujourd'hui) ;
- [ ] un diagramme Mermaid ;
- [ ] un export d'**un seul objet**.

Dans « All blocks », une image et un PDF restent vides (restes d'un collage) ;
c'est un bon cas à signaler dans le rapport.

**Avant d'en faire un fichier de test** : retirer le signet vers un workflow
GitHub du dépôt dans « All blocks », et les fichiers de l'exemple dont on n'a
pas les droits (images Unsplash, captures d'Anytype).

## Sources

- Documentation : [Import & Export](https://doc.anytype.io/anytype/data/import-and-export)
- Format : [any-block](https://github.com/anyproto/any-block),
  [guide de lecture v2](https://github.com/anyproto/any-block/blob/main/format/v2/READING.md),
  [spécification v2](https://github.com/anyproto/any-block/blob/main/format/v2/SPEC.md),
  [texte en ligne v2](https://github.com/anyproto/any-block/blob/main/format/v2/INLINE_MARKUP.md),
  [modèle v1](https://github.com/anyproto/any-block/blob/main/format/v1/proto/models.proto)
- Moteur : [export.go](https://github.com/anyproto/anytype-heart/blob/develop/core/block/export/export.go),
  [Markdown](https://github.com/anyproto/anytype-heart/blob/develop/core/converter/md/md.go),
  [JSON v1](https://github.com/anyproto/anytype-heart/blob/develop/core/converter/pbjson/pbjson.go),
  [propriétés système](https://github.com/anyproto/anytype-heart/blob/develop/pkg/lib/schema/exporter.go)
- Application : [fenêtre d'export](https://github.com/anyproto/anytype-ts/blob/develop/src/ts/component/popup/export.tsx),
  [export du Channel](https://github.com/anyproto/anytype-ts/tree/develop/src/ts/component/page/main/settings/export)
