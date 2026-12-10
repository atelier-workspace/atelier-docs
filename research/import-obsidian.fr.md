# Importer depuis Obsidian : ce qu'il nous faut

> Recherche du 10 décembre 2026, sans code. Complète
> [l'ADR 0024](../adr/0024-importing-from-notion.md) (un lecteur par app, un
> écrivain partagé). Les mots d'Atelier sont ceux du [glossaire](../glossary.md).

## En bref

- Un « coffre » Obsidian (*vault*) est **un simple dossier** : des notes
  `.md`, des fichiers joints, des `.canvas` (tableaux blancs), des `.base`
  (vues type base de données) et un dossier caché `.obsidian` (réglages)
  ([stockage](https://help.obsidian.md/data-storage),
  [formats acceptés](https://help.obsidian.md/file-formats)). Il n'y a donc
  **pas d'export à faire**.
- Le texte est facile à lire. La difficulté est dans les **liens** (par nom de
  fichier), la **syntaxe propre à Obsidian**, les **plugins** et le fait
  qu'un coffre n'a **pas de bases de données** au sens d'Atelier.

## 1. Ce qu'Alexandre doit fournir ou faire

### Créer un coffre de test

Un coffre neuf, nommé `Atelier Test`, **sans aucune donnée personnelle** (il
servira de base aux fichiers de test du dépôt). Pas d'image sous droits :
captures d'écran à toi ou images libres.

### Réglages et plugins

- Plugins principaux (*core*) à activer : **Canvas, Bases, Daily notes,
  Templates, Bookmarks, Properties view**.
- Plugins communautaires à installer : **Dataview, Tasks, Kanban,
  Excalidraw**. Optionnel : **Templater**.
- *Settings → Files and links* : **Default location for new attachments** =
  « In the folder specified below » → `Attachments`. Laisser les wikilinks
  activés au départ.
- Version d'Obsidian : la noter dans le fichier `README` du coffre (la vue
  Kanban des Bases demande la 1.14 ou plus).

### Liste de ce qu'il faut mettre dedans

Une ligne = quelque chose à créer au moins une fois.

**Organisation**
- [ ] Des dossiers sur trois niveaux, dont un dossier vide.
- [ ] Une « note de dossier » : `Projets/Projets.md`.
- [ ] Deux notes de **même nom** dans deux dossiers (`A/Réunion.md`,
      `B/Réunion.md`) et des liens vers chacune.
- [ ] Un nom avec accents, emoji, espaces et parenthèses.
- [ ] Une note vide, une très longue note, une note qui n'est liée nulle part.

**Liens**
- [ ] `[[Note]]`, `[[Dossier/Note]]`, `[[Note|autre texte]]`.
- [ ] `[[Note#Titre]]`, `[[Note#^bloc]]`, `[[#Titre]]` (dans la même note).
- [ ] Un lien vers une note qui n'existe pas.
- [ ] Un lien Markdown `[texte](Mon%20dossier/Note.md)` (désactiver les
      wikilinks le temps d'en créer deux ou trois, puis réactiver).
- [ ] Une note avec des **alias**, et un lien qui passe par un alias.

**Inclusions (*embeds*)**
- [ ] `![[Note]]`, `![[Note#Titre]]`, `![[Note#^bloc]]`.
- [ ] `![[image.png]]`, `![[image.png|200]]`, une image en lien web, un
      `![texte](image.png)`.
- [ ] `![[document.pdf]]`, `![[document.pdf#page=3]]`, un audio, une vidéo.
- [ ] `![[tableau.canvas]]`, `![[liste.base]]`.

**Mise en forme**
- [ ] Titres de niveau 1 à 6 ; gras, italique (avec `*` et `_`), barré,
      `==surligné==` et surligné en couleur (`==🔴texte==`).
- [ ] Un paragraphe sur plusieurs lignes ; des caractères échappés (`\*`).
- [ ] Listes à puces, numérotées et à cocher, imbriquées et mélangées ; des
      cases spéciales `- [?]`, `- [-]`.
- [ ] Citations ; **callouts** : plusieurs types, titre personnalisé, replié
      (`-`), déplié (`+`), imbriqué, avec liste et image dedans.
- [ ] Blocs de code avec langage, avec `~~~`, par indentation.
- [ ] Un tableau avec alignements, liens et image dans une cellule.
- [ ] Formules `$…$` et `$$…$$` ; un diagramme `mermaid`.
- [ ] Notes de bas de page (`[^1]` et `^[en ligne]`).
- [ ] Commentaires `%% … %%` sur une ligne et sur plusieurs.
- [ ] HTML : `<u>`, `<span style="…">`, `<br>`, un `<iframe>`.
- [ ] Des `^identifiants` de bloc après un paragraphe et après une liste.
- [ ] Des tags : `#projet`, `#projet/atelier`, `#étude`.

**Propriétés (en-tête YAML)**
- [ ] Une de **chaque type** : Text, List, Number, Checkbox, Date,
      Date & time, Tags ; plus `aliases`, `cssclasses`, une URL et un
      `"[[lien]]"`.
- [ ] La même propriété avec des valeurs incohérentes sur deux notes.
- [ ] Un en-tête YAML cassé (écrit en mode source).

**Fichiers joints**
- [ ] png, jpg, gif, webp, svg, pdf, mp3, mp4, un `.zip`.
- [ ] Une image de plus de 20 Mo (nos limites : image 20 Mo, fichier 50 Mo).
- [ ] Un fichier joint hors du dossier `Attachments`, un jamais utilisé.

**Canvas, Bases, réglages**
- [ ] Un canvas avec les 4 sortes de cartes (texte, fichier, lien web,
      groupe), une image, une carte « Narrow to heading », des couleurs, des
      flèches avec étiquette, un groupe avec fond.
- [ ] Une base avec filtres (par tag et par dossier), une formule, des vues
      table, cards, list et Kanban, tri et regroupement.
- [ ] Une base **intégrée dans une note** (bloc de code `base`).
- [ ] Deux notes du jour, un modèle (avec `{{date}}`), quelques favoris
      (*bookmarks*) dont un groupe.

**Plugins**
- [ ] Dataview : un bloc `dataview` (TABLE et LIST), un `dataviewjs`, un
      calcul en ligne `` `= this.file.name` ``, des champs `Clé:: valeur`,
      `[clé:: valeur]` et `(clé:: valeur)`.
- [ ] Tasks : des tâches avec échéance 📅, début 🛫, prévu ⏳, fait ✅,
      priorité, récurrence 🔁, dépendance ; un bloc `tasks`.
- [ ] Kanban : un tableau avec colonnes, cartes cochées, dates, liens,
      archive.
- [ ] Excalidraw : un dessin avec du texte, une image et un lien, et ce
      dessin inclus dans une note.

### Comment nous le transmettre

1. Fermer Obsidian.
2. Copier **le dossier entier, `.obsidian` compris** (dans le Finder,
   `Cmd+Shift+.` montre les fichiers cachés) dans
   `Exports Examples/Obsidian/Atelier Test/`.
3. Y ajouter aussi une version compressée (clic droit → *Compresser*) : cela
   nous permet de tester la lecture d'un `.zip`.
4. Joindre 5 à 10 **captures d'écran** des notes les plus riches telles
   qu'Obsidian les affiche : c'est notre référence du résultat attendu.

Utile en plus, sans le transmettre : la **taille** de ton vrai coffre
(nombre de notes, poids), les plugins que tu y utilises, et ce que tu ne veux
surtout pas perdre.

## 2. Ce que donne le coffre, ce qui se perdrait, vers quoi dans Atelier

« Direct » : la même chose existe. « Approché » : conversion signalée dans le
rapport. « Perdu » : rien d'équivalent aujourd'hui. Les choix marqués D*n*
sont à décider (partie 3).

### Structure et liens

| Obsidian | Atelier | Sort |
|---|---|---|
| Note `.md` | Page (titre = nom du fichier) | Direct |
| Dossier | Page contenant ses sous-pages (D1) | Approché |
| Dossier d'images/fichiers seuls | Pas de page : les fichiers vont dans les pages qui les utilisent | Direct |
| `[[Note]]`, lien Markdown interne | Mention | Direct |
| `[[Note\|texte]]` | Mention : le texte choisi disparaît (D6) | Approché |
| Lien vers un titre ou un bloc | Mention de la page, sans l'ancre | Approché |
| Lien vers une note absente | Texte (ou page vide, D7) | Approché |
| `^identifiant` de bloc | Retiré du texte | Perdu |
| Alias | Servent à résoudre les liens, puis disparaissent | Perdu |
| Rétroliens, graphe | Les rétroliens d'Atelier se recalculent ; pas de graphe | Approché / Perdu |
| Dates de création et de modification (du système de fichiers) | Les pages n'ont pas ce champ (`Page`) | Perdu |

Résolution des liens : un lien donne le nom seul ou un chemin depuis la
racine du coffre, avec ou sans `.md`
([liens internes](https://help.obsidian.md/links)). **Je n'ai trouvé aucune
règle officielle pour deux notes de même nom** : à établir avec le coffre de
test.

### Texte et blocs

| Obsidian ([syntaxe](https://help.obsidian.md/syntax), [avancée](https://help.obsidian.md/advanced-syntax)) | Atelier | Sort |
|---|---|---|
| Texte, titres 1 à 4, puces, numéros, cases, citations, séparateurs, code, gras, italique, barré, code en ligne, liens web | Même bloc ou style | Direct |
| Titres 5 et 6 | Titre 4 | Approché |
| `<u>` | Souligné | Direct |
| Formules `$…$`, `$$…$$` | Équation en ligne, bloc équation | Direct (MathJax et notre rendu LaTeX peuvent différer) |
| [Callout](https://help.obsidian.md/callouts) | Callout ; type, icône et couleur perdus, titre en première ligne | Approché |
| Callout repliable | Toggle ou callout (D8) | Approché |
| Cases spéciales `[?]`, `[-]`… | Case cochée ou non (D9) | Approché |
| Surligné `==…==` | Texte simple, tant qu'il n'y a pas de couleurs | Perdu |
| Tableau | Une liste à puces par ligne, comme pour Notion, en attendant le bloc tableau | Approché |
| Mermaid | Bloc code (le source est gardé, pas le dessin) | Approché |
| Langage d'un bloc code | Non gardé : le bloc code d'Atelier n'a pas encore de langage | Perdu |
| Notes de bas de page | Numéro dans le texte et notes en fin de page (D10) | Approché |
| Commentaires `%%…%%` | Retirés (D11) | Perdu |
| HTML (`span`, `div`, `iframe`…) | Texte sans les balises ; `iframe` → lien | Approché |
| Tags `#a/b` | Texte tel quel, et/ou propriété multi-select (D3) | Approché |

### Inclusions et fichiers joints

| Obsidian ([inclusions](https://help.obsidian.md/embeds), [pièces jointes](https://help.obsidian.md/attachments)) | Atelier | Sort |
|---|---|---|
| Image PNG, JPEG, GIF, WebP | Bloc image | Direct (largeur `\|200` perdue) |
| SVG, AVIF, BMP | Bloc fichier | Approché |
| PDF, audio, vidéo, autres | Bloc fichier (`#page=3` perdu) | Direct / Approché |
| `![[Note]]`, `![[Note#Titre]]` | Mention de la page (D5) | Approché |
| Image au milieu d'une phrase ou d'une cellule | Bloc image après le paragraphe | Approché |
| Image web | Gardée en lien, comme pour Notion | Approché |
| Fichier > limite | Laissé de côté | Perdu |
| Fichier jamais utilisé | Non importé (D12) | Perdu |

L'emplacement des pièces jointes est
[un réglage](https://help.obsidian.md/attachments) (racine, dossier fixe, à
côté de la note, sous-dossier). Pour importer, il vaut mieux **retrouver le
fichier par le lien** (chemin puis nom), sans dépendre du réglage.

### Propriétés

[Types Obsidian](https://help.obsidian.md/properties) : un nom de propriété a
le même type dans tout le coffre ; le YAML imbriqué n'est pas géré par
Obsidian lui-même.

| Obsidian | Atelier |
|---|---|
| Text | Texte ; URL ou email si la valeur en est un |
| List | Multi-select |
| Number | Nombre |
| Checkbox | Case |
| Date, Date & time | Date (avec heure) |
| Tags | Multi-select |
| Lien `"[[…]]"` dans une propriété | Titre de la page en texte (comme les relations Notion) |
| `aliases`, `cssclasses`, `publish`, `permalink` | Ignorés (signalés) |
| YAML imbriqué ou invalide | Gardé en bloc code en haut de page |

Bonne nouvelle : dans Atelier, une page **garde ses valeurs même hors d'une
base** ([ADR 0008](../adr/0008-databases.md)), mais **cachées**. Il faut donc
décider où l'utilisateur les voit (D2).

### Canvas → whiteboard

Format ouvert [JSON Canvas 1.0](https://jsoncanvas.org/spec/1.0/) :
[Canvas](https://help.obsidian.md/plugins/canvas).

| JSON Canvas | Whiteboard d'Atelier aujourd'hui |
|---|---|
| Carte `file` vers une note | Carte (mais le document devient **enfant** du whiteboard : une seule place possible dans l'arbre) |
| La même note sur deux canvas, ou rangée dans un dossier | Impossible : une seule carte par document, et une seule place |
| Carte `file` vers une image, un PDF… | Pas de carte pour un fichier |
| Carte `text` | Pas de carte texte (prévue plus tard) |
| Carte `link`, `group` | N'existent pas |
| Largeur, hauteur, couleur | Une carte n'a qu'une position |
| Flèches (`edges`) et étiquettes | N'existent pas |

Un import fidèle est donc **impossible aujourd'hui** (D4).

### Bases → bases de données

Un fichier [`.base`](https://help.obsidian.md/bases/syntax) est du YAML : des
filtres, des formules et des vues **sur les notes du coffre**. Ce n'est pas un
conteneur : une note peut apparaître dans dix bases. Dans Atelier, une ligne
appartient à **une seule** base. Il faudrait donc évaluer les filtres, puis
décider où vit chaque note (D13). Vues : table → tableau, cards → galerie,
Kanban → board ; list et map n'ont pas d'équivalent ; les formules seraient
figées en texte (si on sait les calculer, ce qui demande de réécrire une
partie du [langage des Bases](https://help.obsidian.md/bases/functions)).

### Le dossier `.obsidian`

[Réglages du coffre](https://help.obsidian.md/configuration-folder). Le nom
peut avoir été changé. Fichiers utiles (**noms et contenus non décrits par la
documentation officielle** ; observés dans des coffres publics comme
[kepano-obsidian](https://github.com/kepano/kepano-obsidian/tree/main/.obsidian),
à confirmer avec le coffre de test) :

| Fichier | Ce qu'on y prend |
|---|---|
| `types.json` | Le type de chaque propriété (`text`, `multitext`, `number`, `checkbox`, `date`, `datetime`, `tags`, `aliases`) |
| `app.json` | Dossier des pièces jointes, format des liens |
| `daily-notes.json`, `templates.json` | Dossiers des notes du jour et des modèles |
| `bookmarks.json` | Favoris (Atelier : rien à en faire aujourd'hui) |
| `community-plugins.json` | La liste des plugins, pour prévenir dans le rapport |

Thèmes, extraits CSS, raccourcis, disposition des fenêtres : ignorés. Le
dossier peut contenir des **clés secrètes de plugins** : on ne lit que les
fichiers ci-dessus, et on les retire du coffre de test avant de le versionner.

### Plugins qui mettent des données dans les notes

Choix de départ fondé sur leur popularité connue (Excalidraw est en tête des
téléchargements selon [Obsidian Stats](https://www.obsidianstats.com/posts/2025-12-04-wrapped-2025)) ;
**je n'ai pas vérifié un classement chiffré à jour** des autres.

| Plugin | Ce qu'il écrit | Proposition |
|---|---|---|
| [Dataview](https://blacksmithgu.github.io/obsidian-dataview/annotation/add-metadata/) | Champs `Clé:: valeur` dans le texte ; requêtes dans des blocs `dataview`/`dataviewjs` et en ligne | Champs : texte gardé tel quel (ou propriétés, D14). Requêtes : bloc code, jamais exécutées |
| [Tasks](https://github.com/obsidian-tasks-group/obsidian-tasks/blob/main/docs/Reference/Task%20Formats/Tasks%20Emoji%20Format.md) | Dates et priorités en emojis (ou [`[due:: …]`](https://github.com/obsidian-tasks-group/obsidian-tasks/blob/main/docs/Reference/Task%20Formats/Dataview%20Format.md)) ; blocs `tasks` | Case + texte ; 📅 → mention de date (D15). Requêtes : bloc code |
| [Kanban](https://github.com/mgmeyers/obsidian-kanban) | Une note avec `kanban-plugin` en en-tête, `## Colonne`, `- [ ] carte`, réglages dans `%% kanban:settings`, dates `@{…}` et heures `@@{…}` | Base de données en vue board (D16) |
| [Excalidraw](https://github.com/zsviczian/obsidian-excalidraw-plugin) | Notes `.excalidraw.md` : texte des éléments, liens, fichiers, puis le dessin en JSON (qui peut être compressé) | Pas de dessin dans Atelier : texte + fichier original joint, ou l'image `.svg`/`.png` si le plugin l'a exportée (D17) |
| Templater | Du code `<% … %>` dans les modèles | Laissé tel quel (texte) |

La documentation de Kanban ne décrit pas le format : il est tiré de son
[code](https://github.com/mgmeyers/obsidian-kanban/blob/main/src/parsers/formats/list.ts).
Même remarque pour Excalidraw. Les deux sont à vérifier sur le coffre de test.

## 3. Décisions de produit à prendre

Avec ma recommandation.

| # | Question | Recommandation |
|---|---|---|
| D1 | Que devient un dossier ? | Une page avec ses sous-pages ; si `Dossier/Dossier.md` existe, c'est elle la page |
| D2 | Les propriétés d'une note ordinaire, où les voir ? | Un dossier dont les notes ont des propriétés communes devient une base : à comparer avec « un bloc texte en haut de page ». À discuter en premier |
| D3 | Les tags ? | Les garder dans le texte ; en plus, une propriété « Tags » si D2 donne une base |
| D4 | Canvas ? | v1 : une page par canvas (texte des cartes, mentions, fichiers) + le `.canvas` joint ; whiteboard quand il aura cartes texte et flèches |
| D5 | `![[Note]]` (inclusion) ? | Mention. Recopier le contenu créerait des doublons qui divergent |
| D6 | Texte personnalisé d'un lien ? | Mention ; le texte est perdu et signalé. L'alternative serait des mentions avec libellé (changement de format) |
| D7 | Lien vers une note absente ? | Texte, signalé |
| D8 | Callout repliable ? | Toggle s'il est replié ou dépliable |
| D9 | Cases spéciales ? | `[x]`, `[-]` cochées ; les autres non cochées ; signalé |
| D10 | Notes de bas de page ? | `[1]` dans le texte, notes à la fin |
| D11 | Commentaires `%%` ? | Les garder en texte plutôt que les perdre ? Je recommande de les retirer et de les compter au rapport |
| D12 | Fichiers non utilisés ? | Non importés, listés au rapport |
| D13 | Les `.base` ? | v1 : non importées (YAML gardé en bloc code, signalé) ; plus tard les filtres simples |
| D14 | Champs Dataview `::` ? | Texte en v1 |
| D15 | Emojis de Tasks ? | Échéance en mention de date, le reste en texte |
| D16 | Tableaux Kanban ? | Base + board : c'est exactement notre modèle |
| D17 | Excalidraw ? | Texte + original joint |
| D18 | Notes du jour et modèles ? | Pages ordinaires, dans leur dossier |
| D19 | Comment l'utilisateur donne-t-il son coffre ? | En choisissant le **dossier** (et en option un `.zip`) |
| D20 | Que veut dire « Obsidian est importé » en v1 ? | Notes, dossiers, liens, fichiers, propriétés, tâches, callouts. Canvas, Bases et plugins ensuite |

## 4. Besoins techniques

### Nouvelles dépendances (à approuver)

| Crate | Pour quoi | Licence | Alternatives |
|---|---|---|---|
| [`pulldown-cmark`](https://crates.io/crates/pulldown-cmark) 0.13 | Lire CommonMark/GFM ; options pour tableaux, notes de bas de page, tâches, maths, wikilinks, en-tête YAML, surligné | MIT | [`comrak`](https://crates.io/crates/comrak) (BSD-2-Clause, arbre complet, plus lourd) ; étendre `markdown.rs` (beaucoup de pièges) |
| [`saphyr`](https://crates.io/crates/saphyr) ou [`serde-saphyr`](https://crates.io/crates/serde-saphyr) | Lire les propriétés et les `.base` (YAML) | MIT ou Apache-2.0 | [`yaml-rust2`](https://crates.io/crates/yaml-rust2) (même licence). **Pas** `serde_yaml`, abandonnée |
| [`serde_json`](https://crates.io/crates/serde_json) | `.canvas`, `types.json`, `app.json` | MIT ou Apache-2.0 | Déjà dans `Cargo.lock` (indirectement) |
| [`walkdir`](https://crates.io/crates/walkdir) (optionnel) | Parcourir un dossier | Unlicense ou MIT | `std::fs::read_dir` suffit sans doute ; déjà dans `Cargo.lock` |

À tester avant de choisir : `pulldown-cmark` n'est pas fait pour Obsidian
(`%%`, `^id`, `![[…]]` avec taille, callouts de tout type). Il faudra un
prétraitement ou un post-traitement à nous.

### Ce qui manque dans l'importeur actuel

1. **Lire un dossier** : `ExportFiles` n'ouvre que des `.zip`. Il faut une
   source « dossier », en ignorant `.obsidian`, `.trash`, les fichiers cachés,
   les liens symboliques qui bouclent, et `__MACOSX` dans un zip.
2. **L'écrivain n'est pas encore neutre** : `ImportJob` appelle directement
   `read_page_export`, `read_page_content` et `read_database_content`, qui
   lisent le HTML de Notion. Il faut une frontière commune (un *trait* ou un
   `enum` de lecteurs) ; elle servira aussi à AppFlowy et Anytype.
3. **Une première passe sur tout le coffre** : indexer noms, chemins et alias
   avant de pouvoir convertir le premier lien.
4. **Propriétés de page hors base** : `ImportedPage` n'a pas de champ pour
   elles ; l'écrivain ne remplit que les lignes de bases.
5. **Whiteboards** : `ImportedKind` ne connaît que page et base.
6. **Markdown** : `blocks_from_markdown` (le collage) ne suffit pas. Il
   transforme l'en-tête `---` en séparateurs, ne connaît ni wikilinks, ni
   callouts, ni tableaux, ni images, ni échappements, et crée une citation par
   ligne. Le lecteur Obsidian doit avoir sa propre lecture ; le collage ne
   change pas.
7. **Retours à la ligne** : par défaut Obsidian affiche
   [un retour simple comme un saut de ligne](https://help.obsidian.md/syntax),
   sauf avec le réglage *Strict line breaks*. Les respecter.
8. **Rapport et progression** : réutilisables tels quels. Les textes visibles
   disent « Notion » : « Import an Obsidian vault… » à ajouter.
9. **Échelle** : un coffre peut avoir des milliers de notes : prévoir un test
   de performance avec un coffre généré.
10. **Tests** : coffre nettoyé dans `atelier-core/tests/fixtures/obsidian/`,
    petits cas unitaires par syntaxe, et un test `proptest` « aucun Markdown
    ne fait paniquer le lecteur ».

Aucun changement du format enregistré n'est nécessaire pour la v1 proposée.

## Ce que je n'ai pas pu vérifier

- La règle de résolution des liens ambigus.
- Le format des fichiers de `.obsidian` (non documenté officiellement).
- Les formats de Kanban et Excalidraw au-delà d'une lecture partielle de leur
  code (dont la compression du dessin et l'export automatique en image).
- Un classement à jour des plugins les plus installés.
- Le tableau Kanban tel que le plugin le réécrit : celui du coffre de test
  est écrit à la main et n'a pas été réenregistré.

## Ce que le coffre de test a montré

Coffre `Exports Examples/Obsidian/Base vault`, le 10 décembre 2026.

- **Un réglage laissé par défaut n'est pas écrit** : `app.json` vaut `{}`.
  `daily-notes.json`, `templates.json` et `bookmarks.json` sont absents. Le
  lecteur ne doit exiger aucun de ces fichiers.
- `types.json` contient `aliases`, `cssclasses`, `tags` et des propriétés
  `TQ_*` (Tasks), mais **aucune** des propriétés de nos notes : il faut
  deviner leur type d'après les valeurs.
- Un plugin peut **ajouter des champs** à un canvas : avec Advanced Canvas,
  `styleAttributes`, `toFloating` et `metadata`. Le lecteur doit ignorer ce
  qu'il ne connaît pas.
- Obsidian **réécrit les fichiers** : dans la base, `note.status` est devenu
  `status`. Les deux formes sont à lire.
- Un zip fait avec `ditto` (l'outil de compression de macOS) garde
  `.obsidian` et le dossier vide, et ajoute des entrées `__MACOSX` (122 sur
  222) à ignorer.
- Un **dessin Excalidraw** créé par le plugin
  (`Excalidraw/Drawing ….excalidraw.md`) est **compressé** par défaut (bloc
  `compressed-json`). Pour lire ses éléments, il faut décompresser (format
  LZ-String, d'après le début des données et le plugin ; à confirmer au
  codage) : crate [`lz-str`](https://crates.io/crates/lz-str) (MIT ou
  Apache-2.0, dernière mise à jour en 2022) à approuver, sinon on joint le
  fichier sans le lire.
- « + New » dans une base crée une note aux propriétés **vides** (`status:`).

## Plugins pris en charge (état au 2026-12-10)

Le lecteur est écrit et fusionné dans `proto`
([ADR 0057](../adr/0057-importing-a-folder-of-markdown-notes.md)). Il ne dépend d'aucun plugin : il lit des fichiers.

| Plugin ou format | Pris en charge | Ce qui est lu |
|---|---|---|
| Kanban | Oui | Base de données avec vue en colonnes : une colonne par titre `##`, une fiche par tâche, dates `@{…}` et `@@{…}`, case cochée, archive en dernière colonne |
| Tasks | En partie | Dates après ➕ ⏳ 🛫 ✅ ❌ 📅 ; 📅 reçoit un rappel. Priorités, récurrence et dépendances restent du texte. Les requêtes restent du code |
| Dataview | Très peu | `[due:: …]` devient une date avec rappel. Les autres champs restent du texte, les requêtes du code |
| Excalidraw | En partie | Les textes du dessin ; le fichier est joint |
| Canvas (natif) | En partie | Un tableau blanc ; une carte vers une note y déplace la note, les autres cartes deviennent des pages. Flèches et groupes perdus |
| Bases (natif) | Non | La source est gardée comme code |
| Advanced Canvas | En partie | Comme Canvas, ses ajouts sont ignorés |

Quand un plugin change son format : l'import n'a lieu qu'une fois, seuls les
imports suivants sont concernés, et ce qui n'est plus reconnu reste du texte.
On ne suit donc pas les versions ; on corrige quand un cas réel se présente.

