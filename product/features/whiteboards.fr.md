# Les whiteboards

> [Accueil](../../README.md) › [Produit](../README.fr.md) › [Fonctionnalités](README.fr.md)

✅ Idée validée le 30 octobre 2026 (conception à approfondir) :

**Les objets d'un workspace :**

```
Workspace
├── Bases de données   (contiennent des pages et des whiteboards)
├── Whiteboards        (peuvent contenir des pages et des whiteboards)
└── Pages              (contiennent des blocs, des pages, des whiteboards
                        et des bases de données intégrées)

Dans les blocs d'une page : un bloc peut afficher un whiteboard.
```

- Un **whiteboard** est un document à part entière, comme une page : il a un
  titre, il a sa place dans l'arborescence, et il peut être une entrée d'une
  base de données.
- Une **page** peut avoir des enfants pages et whiteboards, et affiche des
  blocs et des bases de données intégrées (« inline database »).
- Un **whiteboard** peut avoir des enfants whiteboards et pages, et peut
  afficher des blocs. ✅ Il peut aussi contenir des **bases de données**
  (29 novembre 2026), sous forme de carte qui l'ouvre. (Afficher une vue de
  base ou d'autres blocs sur le whiteboard : à voir à l'usage.)

**Deux façons de travailler, sur les mêmes données :**

- **Sur ordinateur, de façon « linéaire » à la Notion** : je travaille dans des
  pages. Au besoin, j'ajoute des blocs **manuscrits** (comme Craft) pour un
  schéma ou du texte écrit à l'iPad ou à la tablette graphique. J'ajoute des
  pages enfants dans ma page.
- **Sur iPad ou tablette graphique, en carte mentale** : je travaille dans des
  whiteboards, avec des petits dessins, des flèches, etc. J'y ajoute des liens
  vers des pages et des pages enfants.

**Liens partout, recherche unique :**

- Depuis une page ou un whiteboard, je peux créer un lien vers n'importe quelle
  page ou whiteboard, même hors de sa propre arborescence.
- ✅ **Une seule fonction de recherche par nom**, très rapide, sert à la fois
  pour la recherche globale (⌘K), pour créer un lien (`@`), et pour toutes les
  autres recherches de documents. Elle s'appuie sur l'index des pages, toujours
  en mémoire (ADR 0004).

**Ce que fait chaque app** (✅ décidé le 30 octobre 2026) :

| | iPad, puis tablette Android | Ordinateur (app desktop) |
|---|---|---|
| Créer un whiteboard | ✅ | ✅ |
| Dessiner, écrire à la main | ✅ (Apple Pencil, stylet) | ✅ à la souris et au trackpad (revu le 14 décembre 2026) |
| Voir un whiteboard et s'y déplacer (défiler, zoomer) | ✅ | ✅, y compris les dessins faits sur iPad |
| Ajouter des blocs, du texte, des liens `@`, des pages | ✅ | ✅ par glisser-déposer |
| Blocs manuscrits venus de l'iPad | ✅ modifiables | **Contenu non modifiable**, mais on peut les **sélectionner, déplacer, supprimer**, et les **convertir en page de texte** |

- La conversion en texte s'appuie sur le texte reconnu **sur l'iPad** au
  moment de l'écriture (reconnaissance d'écriture du système), enregistré avec
  le bloc manuscrit : l'ordinateur n'a pas besoin de savoir lire l'écriture.
- Les traits sont enregistrés dans **notre propre format** (points, pression,
  inclinaison, couleur, épaisseur), défini dans le cœur et partagé par toutes
  les apps, et pas dans le format interne d'Apple : l'app Android et l'app
  desktop doivent pouvoir les afficher.

**Conséquence technique :** l'app desktop n'a pas besoin du stylet, mais doit
savoir afficher beaucoup de traits et zoomer de façon fluide. Le prototype
de la phase 0 (31 octobre 2026, `cargo run --release --example whiteboard`)
le confirme avec GPUI : dessin, déplacement et pincement fluides avec 2 000
traits. Reste à réduire la mémoire quand des milliers de traits sont
affichés en même temps (traits simplifiés au dézoom, découpage en tuiles),
voir l'[étude GPUI](../../research/gpui-evaluation.md).

**Enregistrement (décidé le 17 novembre 2026) :** un whiteboard est
enregistré dans la même base chiffrée que les pages, en octets, **découpé en
tuiles** (des carrés du canevas). Ajouter un trait ne réécrit que la tuile
touchée. (Revu le 14 décembre 2026 : toutes les tuiles sont lues à
l'ouverture, 12 ms pour 20 000 traits, voir
l'[ADR 0068](../../adr/0068-strokes-on-a-whiteboard.md).) Un whiteboard de
20 000 traits reste rapide à ouvrir et à enregistrer. Voir le
[stockage](../storage-and-sync.fr.md) et l'[ADR 0007](../../adr/0007-saving-pages.md).

**Un squelette avant la V0** (✅ décidé le 29 novembre 2026,
[ADR 0025](../../adr/0025-whiteboard-skeleton.md)) : un whiteboard minimal,
pour que le cœur gère dès maintenant un 3ᵉ type de document et que les
formats soient fixés avant la première version. On le crée depuis la barre
latérale ou avec `/whiteboard` ; on le range, déplace, copie et met à la
corbeille comme une page ; il s'ouvre sur le fond à points (déplacement,
zoom) et affiche des **cartes** pour ses sous-pages, sous-bases et
sous-whiteboards, qu'on glisse et qu'on ouvre. Pas encore de traits, de
tuiles ni de cartes de texte.

✅ **Fait le 29 novembre 2026** dans l'app desktop : bouton « nouveau
whiteboard » en bas de la barre latérale (à côté de « nouvelle base ») et
`/whiteboard` dans une page ; sur le board, le défilement déplace, le
pincement ou ⌘ + molette zoome autour du pointeur ; un clic sur le titre le
renomme ; une barre d'outils en bas (« Page », « Database »,
« Whiteboard ») crée le document au centre de la vue et l'ouvre ; on glisse
une carte pour la déplacer (⌘Z la remet), un double-clic l'ouvre (une page, à côté du board), et ← (⌘[)
ramène au board, cadré comme on l'avait laissé. Glissée jusqu'à l'arbre de
la barre latérale, une carte quitte le board pour s'y ranger ; une ligne de
l'arbre lâchée sur le board y devient une carte, à l'endroit du lâcher
([ADR 0029](../../adr/0029-dragging-documents-to-and-from-the-tree.md)).

Revu le 29 novembre 2026 après essai : le board est posé **directement sur
le fond de l'app** (même couleur, même grain, mêmes points, qui suivent le
zoom), pas dans le container blanc des pages. Il prend toute la fenêtre :
la barre latérale épinglée reste à sa place mais devient transparente, et
on voit le board à travers ; flottante, elle le recouvre.
Le chemin reste visible en haut à gauche. Le board a une icône (emoji ou
symbole) devant son titre, qu'on change d'un clic, comme une page.

Revu le 3 décembre 2026 : les points du board gardent à peu près le même
écart à l'écran quel que soit le zoom (entre 12 et 24 pixels). En
dézoomant, un point sur deux s'efface en fondu ; en zoomant, de nouveaux
points apparaissent entre les autres. Tous les points ont la même taille,
calée sur les pixels de l'écran, au lieu de tailles inégales qui
scintillaient pendant les déplacements.

Ajouté le 3 décembre 2026 : un petit bouton de zoom en bas à droite
affiche le zoom (« 100% »). Au survol, il s'ouvre en un menu : un bouton
pour revenir au **centre du board**, un curseur de zoom (de 10 % à 400 %,
qui s'accroche à 100 %) et le zoom, qu'un clic remet à 100 %. Le centre du
board est le milieu de la zone qui a le plus de cartes, pour ne jamais se
perdre ; une petite croix discrète, couleur d'accent, le marque et suit
les cartes quand elles bougent. Le design du menu est provisoire.

Ajouté le 18 décembre 2026
([ADR 0089](../../adr/0089-moving-around-a-whiteboard-with-a-mouse-and-the-keyboard.md)) :
le board se parcourt aussi **à la souris et au clavier**. Espace tenu
montre une main : glisser déplace alors le board, quoi qu'il y ait dessous
(en écrivant, Espace tape une espace) ; glisser avec le bouton du milieu
fait de même. La molette zoome autour du pointeur (Shift + molette déplace
de côté, Option + molette de haut en bas) ; le trackpad, lui, défile
toujours. **+** et **-** zooment par paliers autour du milieu de la vue,
**0** revient à 100 %, sur tous les claviers (AZERTY, QWERTY, QWERTZ).
Limite connue : sous Linux X11, un pavé tactile zoome au lieu de défiler.

**Whiteboard et fond de l'app** (✅ décidé le 22 novembre 2026, animations à
tester) :

- **Règle** : quand un container de page ou de base de données est affiché,
  le fond de l'app reste neutre (petits points ou papier millimétré), sans
  aucun dessin. Le contenu d'un whiteboard n'apparaît que lorsque ce
  whiteboard est ouvert.
- **Nouvel onglet** : « New whiteboard » fait tomber les cartes et les
  récents vers le bas, et le fond devient le whiteboard.
- **Dans une page** : `/whiteboard` crée une vue vers un nouveau whiteboard.
  `/whiteboard fullpage` envoie le container vers le bas et ouvre le
  whiteboard sur le fond de l'app, en laissant un lien dans la page.
- **Depuis la barre latérale** : le container disparaît, puis les éléments du
  whiteboard apparaissent en fondu.
- **Retour arrière** : le container remonte du bas et le whiteboard retrouve
  son cadrage exact quand on y revient.
- **D'un whiteboard à un autre** : le fond ne bouge pas, seuls les éléments
  font un fondu.
- **Ouvrir une page depuis un whiteboard** : dans un panneau latéral, pour
  garder le contexte. C'est la seule exception à la règle du fond neutre.
- **Vue intégrée vers plein écran** : la vue s'agrandit jusqu'à devenir le
  fond. ✅ Fait le 15 décembre 2026 pour les aperçus de whiteboard
  ([ADR 0078](../../adr/0078-whiteboard-previews-in-pages.md)).
- **Motif et caméra** : le motif est fixe sur une page et suit le zoom sur un
  whiteboard. Le passage de l'un à l'autre ne doit pas faire de saut.
- **Whiteboard vide** : il affiche ses outils et un titre, et n'est pas gardé
  si on repart sans rien y mettre.
- **Clics rapides** : toute transition peut s'inverser en cours de route.
- **Barre latérale** : sur un whiteboard, elle reste flottante et disponible
  au survol, comme sur les pages.

**Sélection au rectangle** (essentiel ajouté le 29 novembre 2026) : sur un
whiteboard, glisser dans le vide trace un rectangle qui sélectionne des
cartes ; on peut alors les regrouper dans une nouvelle page (« Collapse
to », voir [Manipuler les blocs](editing.fr.md)), les déplacer (« Move
to »), les supprimer, etc.

✅ **Fait le 29 novembre 2026**
([ADR 0031](../../adr/0031-selecting-cards-on-a-whiteboard.md)) :

- glisser dans le vide trace un rectangle qui sélectionne les cartes qu'il
  **touche** ; avec **Shift**, elles s'ajoutent à la sélection. Faire
  défiler pendant le tracé déplace le canevas sous le rectangle, qui reste
  accroché au board ;
- Shift+clic ajoute ou retire une carte ; un clic dans le vide désélectionne
  tout ; **Échap** ferme le menu, puis arrête le rectangle (ses cartes
  restent sélectionnées), puis désélectionne tout ;
- glisser une carte sélectionnée **déplace toute la sélection** : une seule
  étape d'annulation, et l'ordre de la barre latérale ne change pas.
  Glissées jusqu'à l'arbre de la barre latérale, toutes les cartes
  sélectionnées quittent le board ensemble, côte à côte, là où chacune peut
  aller ;
- **Suppr** ou **Retour arrière** met la sélection à la **Bin**, en une
  étape d'annulation ;
- le clic droit ouvre le menu des cartes : « Collapse to page »
  ([ADR 0028](../../adr/0028-collapse-to-page.md)), « Move to » (la palette
  qui déplace les documents, qui ne propose que les endroits où toutes les
  cartes peuvent aller ; elles y arrivent côte à côte, dans l'ordre des
  cartes) et « Move to Bin ». **⌘:** (⌘/ sur QWERTY) ouvre ce menu au
  clavier, sous la dernière carte sélectionnée, sa première ligne
  surlignée : ↑ et ↓ changent de ligne, Entrée choisit, Échap ferme le menu
  et garde la sélection
  ([ADR 0030](../../adr/0030-block-menu-from-the-keyboard.md)).

Plus tard : Espace + glisser pour déplacer le canevas à la souris.

## Les whiteboards de la 0.0.10

✅ **Fait le 14 décembre 2026**, fusionné dans `proto` le 15 décembre
([ADR 0067](../../adr/0067-elements-on-a-whiteboard.md),
[ADR 0068](../../adr/0068-strokes-on-a-whiteboard.md),
[ADR 0069](../../adr/0069-scenes-in-pages-and-arrows-that-snap.md)).

**Ce qu'on pose** : formes avec du texte dedans (carré, cercle, losange,
triangles, pilule, cylindre), texte libre, sections, flèches et lignes
(courbes par défaut, coudées aux coins arrondis, droites, avec un texte dont
on choisit la police, [ADR 0108](../../adr/0108-a-font-for-the-text-of-an-arrow.md)), tableaux simples, images, fichiers, pages,
bases, whiteboards, et liens vers des documents rangés ailleurs.

**La barre d'outils** : un clic prend l'outil « en main », un clic sur le
board pose l'élément, un glisser dessine sa taille. On peut aussi glisser
l'outil depuis la barre. Survoler un outil montre son raccourci. Le stylo, le
crayon, le surligneur et la gomme restent en main
jusqu'à Échap ou V.

| Geste | Effet |
|---|---|
| Clic, Shift+clic | sélectionne, ajoute ou retire |
| Glisser | déplace, accroché à la grille ; **⌘** maintenu = libre |
| **Shift** en dessinant ou en redimensionnant, coin ou côté | garde les proportions |
| **Option** + glisser, ⌘D | duplique |
| ⌘C, ⌘X, ⌘V | copie, aussi d'un board à l'autre |
| Flèches, Shift+flèches | déplace de 4, de 18 (un pas de grille) |
| Double-clic ou Entrée | écrit dans l'élément, ouvre un document |
| En écrivant : Entrée, Shift+Entrée | termine le texte, va à la ligne |
| Survoler un élément | montre les points d'où tirer une flèche |
| Lâcher dans le vide une flèche tirée d'un élément | cherche quoi poser au bout ([ADR 0073](../../adr/0073-the-end-of-an-arrow-and-texts-that-fit.md)) |
| Approcher une flèche d'un point | l'accroche, avec un retour haptique sur le trackpad |
| Zoomer au trackpad (pincer, ou ⌘ et défiler) ou à la molette | un clic très léger chaque fois que la grille de points change d'écart (rien à la souris : le trackpad seul le joue) |
| **Espace** + glisser, ou glisser avec le **bouton du milieu** | déplace le board (main ouverte, puis fermée) |
| Molette, ⌘ + molette | zoome autour du pointeur |
| Shift + molette, Option + molette | déplace de côté, de haut en bas |
| **+**, **-** | zoome, dézoome par paliers (10, 25, 50, 75, 100, 150, 200, 300, 400 %) |
| **0** | revient à 100 % |
| ⌘⇧↑, ⌘⇧↓ | premier plan, arrière-plan |
| **F** | cadre la sélection, ou revient au centre du board |
| R, O, X, L | carré, cercle, flèche (A marche aussi), ligne |
| T, S, ⇧S, ⇧T | texte, post-it, section, tableau |
| P, ⇧P, H, E, V | stylo, crayon, surligneur, gomme, pointeur |
| **Option** + une flèche du clavier | fabrique un voisin de l'élément sélectionné, de ce côté |
| Cliquer un point d'un élément | fabrique un voisin identique, relié par une flèche |

**Outils regroupés** (22 décembre 2026,
[ADR 0101](../../adr/0101-a-shorter-whiteboard-toolbar.md)) : le carré, le
cercle, la flèche et la dernière autre forme prise sont affichés en petit,
cliquables directement ; le chevron à côté ouvre toutes les formes. Le bouton
des documents montre au survol « New page », « New database » et « New
whiteboard » (un clic garde la liste ouverte, au doigt). Les **post-it** ont
leur bouton : jaunes par défaut, on y écrit aussitôt.

**Voisins** ([ADR 0102](../../adr/0102-a-sibling-from-a-dot.md)) : cliquer un
point d'une forme, d'un post-it, d'un texte ou d'un tableau en fabrique un
autre de ce côté : même forme, même taille, même couleur, sans texte, relié
par une flèche. Si la place est prise, il se décale le long du côté. Il est
sélectionné, pour enchaîner. Depuis un document, une image ou un fichier, le
clic trace la flèche et demande quoi poser au bout. **Option + une flèche du
clavier** fait la même chose sans la souris, dans la direction choisie.

**Au bout d'une flèche**, le menu est rangé par groupes : « Documents »
(nouveau, ou « Link to a document » vers un document existant),
« Text and notes », « Shapes » (sur deux colonnes), puis « Existing
documents » quand on cherche.

**Dessin des flèches** : les bouts et les pointes sont arrondis. Une flèche
tenue par un élément s'arrête juste avant son bord et n'y entre jamais. C'est
le même dessin sur l'ordinateur et sur l'iPad.

**Style d'un texte** : on peut choisir la taille, la police ou la couleur
avant d'écrire ou pendant ; l'écriture continue. Un texte laissé vide
disparaît toujours quand on en sort.

**Encres** ([ADR 0104](../../adr/0104-grain-and-chisel-tip-inks.md)) : le
crayon a le grain du papier, plus dense quand on appuie ; le surligneur a une
pointe plate et inclinée, des couleurs vives, et ne fonce pas là où il se
croise. De loin, ou quand il y en a trop à l'écran, le crayon redevient un
trait simple.

**Mode tablette** ([ADR 0103](../../adr/0103-a-tablet-mode-for-the-desktop-whiteboards.md)) :
un bouton au bout de la barre l'active, pour tous les whiteboards de
l'ordinateur. Une barre à gauche réunit stylo, crayon, surligneur, feutre
fin, gomme, lasso, annuler et rétablir ; cinq tailles et dix couleurs par
outil. L'épaisseur suit la pression, ou la vitesse sans elle. Un dessin
maintenu immobile une demi-seconde devient une forme propre. Le lasso
sélectionne ce qu'il entoure, puis le déplace.

| | Pression, inclinaison, bout gomme | Doigts |
|---|---|---|
| macOS, tablette graphique | ✅ | non |
| Linux sous Wayland | ✅ | ✅ |
| Linux sous X11, Windows | non (souris, l'épaisseur suit la vitesse) | non |

Au doigt, sous Wayland : un doigt déplace le board et sélectionne, sans
jamais écrire ; maintenu, c'est un clic droit ; deux doigts déplacent et
zooment ; tapés ensemble, deux annulent et trois rétablissent. La paume est
ignorée tant que le stylet est proche. **Pas encore essayé sur un vrai
stylet ni un vrai écran tactile.**

**Pages et bases** : une carte, ou leur contenu, à lire et à faire défiler
une fois sélectionnées. Une page affichée par son contenu montre aussi son
image de couverture. Un double-clic ouvre la page ou la ligne dans le
panneau latéral. Rien ne se modifie directement sur le board.

**Pages liées** : une page reliée par une flèche à un autre document
l'affiche en bas, dans « Linked pages » ; un clic montre la flèche sur son
whiteboard.

**Autour du board** ([ADR 0070](../../adr/0070-what-floats-over-a-whiteboard.md)) :
le chemin, le titre et l'étoile sont dans une capsule opaque ; un clic sur le
titre le renomme ; à côté de la barre latérale épinglée, elle commence
au même endroit que les onglets. Avec des onglets, elle est juste
dessous, à la hauteur de la recherche et de la même taille ; sans, elle
prend leur place en haut, barre latérale épinglée ou masquée. Épinglée,
la barre latérale se pose sur trois pastilles : la recherche ; les favoris
et les documents ; les icônes du bas avec l'espace de travail. Rien ne
bouge par rapport à une page : en arrivant sur un board, chaque pastille
se découpe dans le papier du board puis se soulève ; en le quittant, elle
s'aplatit dessus. Entre elles, le board reste visible et cliquable
([ADR 0075](../../adr/0075-sidebar-in-pills-and-scenes-in-the-mention-menu.md),
[ADR 0076](../../adr/0076-sidebar-pills-cut-out-of-the-whiteboard.md),
[ADR 0077](../../adr/0077-the-capsule-follows-the-tabs.md),
qui remplacent le fond de l'[ADR 0072](../../adr/0072-flat-sidebar-over-a-whiteboard.md)).
Masquée, ses flèches passent dans la capsule, et les boutons de la fenêtre
partent avec elle.
Une page du board (double-clic, ou tout juste posée) s'ouvre à droite, dans un
panneau flottant, et sa carte glisse au milieu de la zone restée visible.

**Options** ([ADR 0071](../../adr/0071-whiteboard-options-and-floating-panel.md)) :
le bouton de la capsule règle où s'ouvrent les pages (panneau, centre, pleine
page), la forme des nouvelles flèches et l'aimantation. Elles valent pour tous
les whiteboards de cet ordinateur.

**Textes** : les trois polices des blocs (sans, serif, mono), dans une forme
comme dans un texte libre, qui a aussi quatre tailles (S, M, L, XL). Le cadre
d'un texte libre suit ce qu'on tape, en largeur comme en hauteur ; rétréci par
un côté, il garde sa largeur et va à la ligne.

**Aimantation des flèches** : près d'un élément, ses points d'accroche
poussent autour du pointeur ; relâcher la flèche l'accroche au plus proche.
« Auto snap » coupe ce comportement (liste des flèches, ou barre de style
d'une flèche) ; ⌘ maintenu le coupe le temps d'un geste.

**Sur l'iPad** ([ADR 0098](../../adr/0098-resizing-shapes-on-the-ipad.md)) :
on redimensionne par les **coins** et par les **côtés**. Depuis un coin, les
proportions sont gardées (une diagonale en pointillés le montre) tant qu'on ne
tire pas franchement de travers. Depuis un côté, on étire un seul axe ; une
forme s'aimante à ses proportions idéales (1:1, ou celles de la pilule) quand
on en approche. Une forme qu'on **change** en une autre prend les proportions
de la nouvelle, à peu près à la même taille.

**Sections** : pendant qu'on en redimensionne une, ce qu'elle contiendra est
entouré.

**Scènes** : clic droit sur une sélection, « Create a scene ». La liste
s'ouvre au survol du bouton, au-dessus du zoom. Survoler une scène l'entoure
sur le board, un clic la cadre ; on peut la renommer. Dans une page,
le menu `@` liste aussi les scènes, par le titre de leur board et leur nom
(`@voyage dernier jour`, quatre au plus) : en choisir une écrit un lien
(« Board - Scène »), et un clic ouvre le board et y glisse
([ADR 0075](../../adr/0075-sidebar-in-pills-and-scenes-in-the-mention-menu.md)).
Pour la montrer dans la page plutôt que la citer, voir « Aperçus dans une
page » ci-dessous.
Sur l'iPad, toucher une scène dans la liste y glisse, là où sont ses
éléments maintenant, et son contour clignote deux fois.

**Aperçus dans une page** ([ADR 0078](../../adr/0078-whiteboard-previews-in-pages.md)) :
`/` puis « Whiteboard preview » ouvre une palette qui choisit un board, puis
l'une de ses scènes (ou le board entier). Le bloc montre une miniature en
lecture seule, qui reste vraie quand le board change. Son cadre s'aligne (à
gauche, au centre, à droite, pleine largeur) et se redimensionne en tirant
ses bords ou ses coins ; un double-clic rend la taille par défaut. La
pastille du bloc change l'alignement ou la source, ouvre le board, copie,
duplique ou supprime le bloc. Supprimer le bloc ne touche jamais le board ;
il compte comme une mention de ce board (rétroliens, suppression). Une scène
retirée du board : le cadre montre le board entier. Un clic ouvre le board
d'un seul zoom continu depuis le cadre ; Retour rejoue ce zoom à l'envers
jusqu'à la page. Sans animation si « Réduire les animations » est actif.
Plusieurs aperçus d'un même board partagent un seul dessin, à un niveau de
détail réduit : 12 aperçus d'un gros board (20 000 traits) tiennent en
216 Mo, sans image en retard. Les exports Markdown et HTML écrivent un lien
vers le board ; une image de l'aperçu viendra plus tard.

**Images** : celles données par une adresse sont téléchargées une fois et
gardées dans le workspace.

**Écriture** : chaque point garde son moment et, plus tard sur tablette, la
pression et l'inclinaison. C'est ce qu'il faudra pour copier de l'écriture
en texte : rien d'autre n'est à prévoir maintenant.

**Pas fait** : carte mentale (abandonnée), modifier une page sur le board, voir le contenu des fichiers autres que les
images, importer un canvas avec ses flèches et ses groupes (v1), écrire au
stylet sur l'iPad (v2).
