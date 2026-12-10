# Bases de données

> [Accueil](../../README.md) › [Produit](../README.fr.md) › [Fonctionnalités](README.fr.md)

✅ Décidé le 17 novembre 2026 : voir l'[ADR 0008](../../adr/0008-databases.md).

## Le principe, comme dans Notion

- Une base de données est un **document** du workspace, comme une page : elle
  apparaît dans la barre latérale et peut être rangée dans une page.
- On définit des **propriétés** une seule fois, au niveau de la base. Elles
  sont alors disponibles dans **chaque page** de la base.
- **Chaque ligne est une vraie page** : on peut l'ouvrir et écrire dedans. Ses
  propriétés s'affichent en haut, au-dessus de son contenu.
- La propriété **Titre** (« Name ») est toujours là, en premier : c'est le
  titre de chaque page. On peut la renommer, pas la supprimer.
- La barre latérale montre les bases, pas leurs lignes (il peut y en avoir
  des milliers).

## Les valeurs appartiennent à la page

Décidé le 19 novembre 2026, sur le modèle de Notion :

- **Une page créée dans une base** a toutes les propriétés de la base, avec
  des cellules vides.
- **Supprimer ou modifier une propriété** (renommer, changer son type, ses
  options) s'applique à toutes les pages **présentes** dans la base.
- **Une page sortie de sa base** (elle n'est plus son enfant direct) garde ses
  valeurs, mais **cachées** : on ne les voit plus et on ne peut plus les
  modifier. Elles restent pour toujours, et l'app ne propose jamais de les
  effacer. Les exports, le partage et l'IA ne voient que les valeurs visibles.
- **Une page qui entre dans une base** (elle y revient, ou elle arrive d'une
  autre base, ou d'ailleurs) est **adaptée à la base**, jamais l'inverse. Pour
  chaque propriété de la base, on cherche dans les valeurs de la page :
  1. une valeur **du même type**, avec le même identifiant ou le même nom
     (sans tenir compte des majuscules ni des accents : « État » = « etat ») ;
  2. sinon, une valeur d'un autre type **convertible** (un nombre devient du
     texte, une sélection devient une sélection multiple…).

  Parmi plusieurs valeurs possibles, **la plus récemment modifiée** gagne
  (une page qui fait A → B → A avec une modification dans B revient avec
  cette modification). Les options qui manquent sont **créées** avec leur
  couleur ; une option du même nom est réutilisée telle quelle.
- Chaque valeur garde une **copie de sa propriété** (son nom, son type, le
  nom et la couleur des options choisies) : la correspondance marche même si la
  base d'origine a été supprimée.
- Tout ça fait partie du déplacement : ⌘Z l'annule en entier.
- **Faire entrer une page** : depuis le 29 novembre 2026, on glisse une page
  de l'arbre de la barre latérale sur une base ouverte, elle en devient la
  dernière ligne, avec ses valeurs adaptées comme ci-dessus
  ([ADR 0029](../../adr/0029-dragging-documents-to-and-from-the-tree.md)).
  Une base ou un whiteboard ne devient jamais une ligne.

**Bon à savoir** (trouvé par les tests de propriétés) : la correspondance se
fait quand une page **entre** dans une base. Une propriété **ajoutée** à une
base ne va pas chercher les valeurs cachées des pages déjà dedans ; elle les
trouvera si la page ressort puis revient.

## Les types de propriétés

| Type | Réglages dans la base | Quand |
|---|---|---|
| Titre (« Name ») | — | ✅ Dès le départ |
| Text | — | ✅ Dès le départ |
| Number | Format d'affichage : entier, décimal (nombre de décimales), pourcentage, monnaie (€, $, £…). Le format ne change que l'affichage, jamais la valeur | ✅ Dès le départ |
| Select | Options (nom, couleur) | ✅ Dès le départ |
| Multi-select | Options (nom, couleur) | ✅ Dès le départ |
| Status | Options rangées en trois groupes : *To-do*, *In progress*, *Complete* | ✅ Dès le départ |
| Checkbox | — | ✅ Dès le départ |
| URL | — | ✅ Dès le départ |
| Email | — | ✅ Dès le départ |
| Phone | — | ✅ Dès le départ |
| Created time | Format de date. Lecture seule : c'est la date de création de la page | ✅ Dès le départ |
| Last edited time | Format de date. Lecture seule : mise à jour à chaque modification | ✅ Dès le départ |
| Date | Un jour ou une période (début et fin), avec une heure ou non | ✅ 27 novembre 2026 : on tape comme après `@` (`dec 25 at 5pm`), une période avec `to` ou `→` (`dec 24 to dec 28`) ; la cellule affiche « Dec 24 → Dec 28 ». Le choix du format d'affichage viendra avec la traduction |
| Files | — | Plus tard, avec les médias chiffrés |
| Relation, rollup, formule | — | Plus tard : ils relient les bases entre elles |

- Renommer une propriété ou une option garde toutes les valeurs.
- Supprimer une propriété supprime ses valeurs dans toutes les pages (⌘Z
  ramène tout).
- Changer le type d'une propriété convertit ce qui peut l'être et vide le
  reste, après confirmation.

## Modifier les valeurs

- On modifie une cellule **directement dans le tableau** : un clic sur un
  texte, un nombre, une URL, un email ou un téléphone en fait un petit champ
  de saisie (Entrée, Échap ou un clic ailleurs enregistre) ; un clic sur une
  sélection, une sélection multiple ou un statut ouvre la liste de ses
  options, avec un filtre et « Create » pour en ajouter une ; une case se
  coche d'un clic. Chaque modification s'annule avec ⌘Z.
- Les nombres se tapent comme on veut : « 1 234,50 € », « $1,234.50 »,
  « 25% » (seul le nombre est gardé, le format ne change que l'affichage).
- Dans les cellules et les noms de propriétés, les raccourcis de macOS
  marchent : ⌥⌫ (mot précédent), ⌘⌫ (tout avant le curseur), ⌥←/→ (par
  mot), ⇧⌥←/→ (sélection par mot), ⌘A.
- Le tableau défile de côté quand il est plus large que la fenêtre.
- **Les propriétés s'affichent aussi en haut de chaque page de la base**,
  sous son titre, et se modifient de la même façon.

## Modifier les propriétés

- Un clic sur l'en-tête d'une colonne ouvre son menu, comme dans Notion :
  son **nom** (enregistré en fermant le menu), **Edit property** (couleur et
  suppression des options, ou format d'un nombre : nombre, avec virgules,
  pourcentage, €, $, £, ¥, CHF), **Change type** (les valeurs sont
  converties, les options gardées), **Filter** (ajoute un filtre sur cette propriété), **Hide**
  (masque la colonne dans la vue affichée), **Duplicate** (avec ses
  valeurs), **Copy** (copie son nom) et **Delete property**. Le titre peut
  seulement être renommé et copié.
- Le menu d'une propriété **reste ouvert** après une action (10 décembre
  2026) : « Hide » devient « Show » ; « Filter » ouvre le filtre, dont le
  retour ramène à la propriété. Seul « Delete property » le quitte, pour la
  liste des propriétés.
- Une propriété dupliquée prend un numéro (« Date 1 », puis « Date 2 »).
- Un **toast** en bas de la fenêtre, pendant 5 secondes, dit ce qui vient
  d'être fait (dupliquée, copiée, collée, triée, filtrée). Seul celui
  d'une duplication a un bouton, **Edit property**, qui ouvre la copie. Il
  dit aussi « Undone » et « Redone » après Cmd+Z et Cmd+Shift+Z.
- **Copy** retient la propriété, et **Paste** (dans le menu d'une
  propriété) l'ajoute après celle-ci. Dans la même base, avec ses valeurs ;
  dans une autre, son type et ses options seulement. Le nom est numéroté
  s'il est déjà pris. Le titre ne se colle pas.
  Les deux boutons nomment la propriété (« Copy Release date »). Le menu
  du **+** propose aussi, tout en haut, « Paste … » quand une propriété est
  copiée : elle est ajoutée en dernier.
- Le **+** au bout de l'en-tête ajoute une propriété : on choisit son type,
  puis on tape son nom.
- Chaque type a son icône (Lucide, comme le reste de l'app).
- Au-dessus du tableau, les **onglets des vues**, un **+** pour ajouter une
  vue, le bouton **réglages** et le bouton **New** (ajoute une ligne et
  l'ouvre).
- **+ New page**, sous les lignes, ajoute une ligne sans l'ouvrir : on tape
  son nom directement dans le tableau (Entrée valide).
- À gauche de chaque ligne (au survol) : une **poignée ⋮⋮** pour la
  déplacer dans l'ordre manuel, et une **case** pour la sélectionner. La
  case de l'en-tête sélectionne tout (ou rien). Avec des lignes
  sélectionnées, les onglets laissent place à « N selected » et
  **Delete** (les pages vont à la corbeille ; Cmd+Z les ramène) ; tirer la
  poignée d'une ligne sélectionnée déplace toute la sélection (un
  micro-clic haptique à chaque nouvelle place de la ligne bleue, 30 novembre
  2026). Échap vide la sélection. Depuis le 5 décembre 2026, on prend
  aussi une ligne par **n'importe quelle cellule** : dès que la souris
  bouge, c'est un déplacement ; un clic sans bouger garde son effet
  (éditer la cellule, ouvrir la page). La cellule en cours d'édition
  garde ses clics, pour sélectionner son texte.
- ✅ Un **clic droit sur une ligne** (ou une carte de galerie ou de
  board), ou un clic sur sa poignée ⋮⋮ sans la tirer, ouvre le **menu de
  la ligne** : Copy, Paste, Duplicate, Delete, comme le menu d'une page.
  La ligne est sélectionnée d'abord, sauf si elle l'est déjà : le menu
  agit alors sur toute la sélection. Duplicate et Paste placent les
  copies juste après (titre « … (copy) », avec leurs valeurs, leur
  contenu et leurs sous-pages) ; Paste colle des lignes copiées depuis
  cette base **ou une autre** (grisé s'il n'y a rien à coller, ou dans une
  base verrouillée quand les lignes viennent d'une autre) ; Delete les met
  à la corbeille. Collées dans une autre base, les lignes gardent leur
  titre (sans « (copy) ») et leurs valeurs sont adaptées à la base comme
  celles d'une page qui y entre (ADR 0008) : même identifiant ou même nom,
  même type d'abord, puis type convertible, options manquantes créées. Ce
  qui ne correspond à rien reste caché dans la ligne, et une notice le dit
  (« Not matched: Author (kept hidden in the pasted rows) ») ; si tout
  correspond, pas de notice. ⌘V sans ligne sélectionnée, sur la page d'une
  base, colle les lignes à la fin (pas dans un bloc de vue, et pas quand du
  texte ou des blocs sont sélectionnés). Un seul ⌘Z annule tout
  ([ADR 0053](../../adr/0053-pasting-rows-into-another-database.md),
  6 décembre 2026).
  Dans une base dans une page, un clic droit ne sélectionne plus tout le
  bloc ; sur l'en-tête d'une colonne, il ouvre le menu de la propriété
  (5 décembre 2026). Les mêmes actions passent par le clavier sur les
  lignes sélectionnées : ⌘C, ⌘V (après la dernière ligne sélectionnée),
  ⌘D, Delete ou Retour arrière. Un clic dans le texte de la page oublie
  les lignes sélectionnées, pour que ces touches reviennent au texte.
  Au-delà de 100 lignes copiées, Duplicate et Paste demandent d'abord
  (« Copy these 150 rows? »). Quand ce sont les bases sous les lignes
  copiées qui ont plus de 100 lignes en tout, la question propose
  « Copy everything » ou « Properties and views only », comme la barre
  latérale. Une base
  seulement affichée dans la ligne n'est pas copiée : la copie l'affiche
  aussi (ADR 0023).
- Recliquer sur l'en-tête d'une colonne dont le menu est ouvert le ferme ;
  le menu s'ouvre centré sous la colonne, à 4 pixels d'elle (5 décembre
  2026).
- Une page sans icône montre l'icône « page » de Lucide.
- On **redimensionne une colonne** en tirant le bord droit de son en-tête,
  entre 80 et 800 pixels. Chaque vue garde ses propres largeurs (Cmd+Z
  annule, Échap pendant le geste aussi). Un **double clic** sur ce bord
  ajuste la colonne à son contenu (5 décembre 2026) : la plus large de
  son en-tête et de ses cellules, dans toutes les lignes que la vue
  montre (pas seulement celles à l'écran), plus 12 pixels.
- Le bouton réglages ouvre le **menu de la vue** : son nom, puis « View
  settings » (**Layout type** : tableau, galerie ou board ;
  **Property visibility** : afficher ou masquer chaque propriété ;
  **Filter** et **Sort** ; Conditional Colour pas encore), puis « Data source » (**Edit
  properties** : ouvre le menu d'une propriété ; Data Source pas encore ; Lock
  Database ✅), et **Delete view** en bas (grisé pour la dernière
  vue de la base, qui ne peut pas être supprimée).
- Un **clic droit sur un onglet** de vue ouvre un petit menu avec
  **Delete view** (même règle). Son « Rename » affiche cette vue et ouvre
  le menu de la vue, le nom sélectionné.
- Une propriété et une vue peuvent avoir leur **icône** (emoji ou symbole,
  comme une page) : un clic sur l'icône à gauche du nom, dans leur menu,
  ouvre le sélecteur d'icônes. Sans icône choisie, on voit celle du type
  (propriété) ou de la mise en page (vue).
- Filtrer, trier, grouper et « Wrap content » viendront avec les réglages
  des **vues** : ce sont des réglages d'une vue, pas de la base. « AI
  Autofill », « Calculate », « Freeze », « Insert left/right » et « Property
  access » ne sont pas prévus pour l'instant.

## Dupliquer une base (plus tard)

Deux actions, comme Notion : **Dupliquer** (propriétés, vues et pages) et
**Dupliquer sans le contenu** (propriétés et vues seulement).

## Les vues

Chaque vue a un nom, un type, et ses propres colonnes visibles (ordre,
largeur), tris et filtres. Ordre de développement :

1. **Tableau** (comme la capture de Notion du 17 novembre 2026) ;
2. **Galerie** : des cartes en grille ;
3. **Board** : des colonnes par sélection ou statut (kanban) ;

   Commencés le 27 novembre 2026 (le cœur) : une vue peut être une galerie
   ou un board. Le board range les lignes de la vue (filtrées et triées)
   en colonnes : d'abord « sans valeur », puis une par option, dans l'ordre
   du menu (pour un statut, par groupe). Il regroupe par un Select ou un
   Status (le premier Status de la base, sinon le premier Select, au
   départ). Déplacer une carte change sa valeur, et sa place si la vue
   n'est pas triée. Supprimer la propriété de regroupement, ou changer son
   type, laisse le board sans regroupement ;

   La **galerie** est dans l'app depuis le 27 novembre 2026 : « Layout
   type » › « Gallery ». Chaque carte montre le titre de la page, puis les
   valeurs non vides des propriétés affichées (en lecture seule) ; un clic
   ouvre la page, et une dernière carte « + New page » en ajoute une. Les
   filtres, les tris et les propriétés masquées de la vue s'appliquent.
   Depuis le 28 novembre 2026, une carte montre en haut la couverture
   (image) de sa page ; dès qu'une carte de la galerie en a une, les
   autres ont une bande vide, pour rester alignées. En pleine page, la
   galerie ne dessine que les lignes de cartes à l'écran et montre 100
   cartes, puis « Load more » en ajoute 100. Depuis le 5 décembre 2026,
   toutes les cartes d'une galerie ont **la même hauteur**, celle de sa
   carte la plus remplie : les valeurs longues (texte, plusieurs
   options) passent à la ligne, et l'app mesure leur texte sans le
   dessiner. La galerie d'un bloc de vue sait ainsi où est chaque ligne
   de cartes, et ne dessine elle aussi que celles proches de l'écran.
   « Card size » dans le menu de la vue choisit **Small, Medium ou
   Large** : des cartes d'au moins 160, 240 ou 360 px de large (4, 2 ou 1
   par ligne dans une page), avec une couverture de 96, 132 ou 200 px
   (5 décembre 2026) ;

   Le **board** est dans l'app depuis le 27 novembre 2026 : « Layout
   type » › « Board ». Chaque colonne montre la pastille de son option (ou
   « No Status »), le nombre de cartes, ses cartes (comme celles de la
   galerie), puis « + New page », qui crée une page déjà dans cette colonne
   et l'ouvre. « Group by » dans le menu de vue choisit la propriété des
   colonnes ; sans Select ni Status, le board dit ce qu'il lui faut. Le
   board défile de côté quand il est plus large que la fenêtre. On glisse
   une carte vers une autre colonne (elle prend son option) ou à une
   autre place (si la vue n'est pas triée) : elle s'estompe, une ligne
   bleue montre où elle tombe (un micro-clic haptique à chaque nouvelle
   place, 30 novembre 2026) et son titre suit le pointeur ; Échap
   annule, ⌘Z revient en arrière. Un clic sans glisser ouvre la page. Chaque
   colonne montre 25 cartes, puis « Load more » en ajoute 25 (depuis le
   28 novembre 2026) ;
4. les autres (liste, calendrier, chronologie) ensuite.

Première étape (26 novembre 2026) : une base a une ou plusieurs vues en
onglets, toujours au moins une (« Table » pour une base neuve). Chaque vue
a un nom, un type (le tableau pour l'instant) et peut **masquer** des
propriétés, jamais le titre. Masquer une propriété ne change que la vue,
pas les valeurs. Chaque vue garde aussi la largeur de ses colonnes (27
novembre 2026).

**Tris** (27 novembre 2026) : une
vue peut trier ses lignes par une ou plusieurs propriétés, chacune dans
l'ordre croissant ou décroissant. Le premier tri compte le plus ; le
suivant départage les égalités ; à égalité complète, l'ordre manuel reste.
Le texte se compare sans majuscules ni accents, les options dans l'ordre de
leur menu, les statuts par groupe (To-do, In progress, Complete) puis dans
l'ordre du menu, les cases décochées avant les cochées. Les cellules vides
vont toujours à la fin, dans un sens comme dans l'autre, comme dans Notion.
Les dates de création et de modification ne se trient pas encore (les
pages ne les gardent pas) : les menus ne les proposent pas.

Dans l'interface : le menu d'une propriété propose « Sort ascending » et
« Sort descending » (une coche montre le sens actuel ; le choisir à
nouveau retire le tri). La page « Sort » du menu de vue liste les tris :
un clic inverse le sens, « × » retire le tri, et « Add a sort » ajoute
une propriété. Sous les onglets, une pastille par tri (flèche et nom de
la propriété) ouvre cette page. Depuis le 5 décembre 2026
([ADR 0047](../../adr/0047-moving-rows-in-a-sorted-view.md)), on peut
aussi déplacer une ligne dans une vue triée : l'ordre manuel prend
d'abord l'ordre affiché, la vue perd ses tris, puis la ligne bouge ; une
carte « Sort removed » le dit, et ⌘Z ramène le tri (avant, la poignée
disparaissait). Chaque changement s'annule avec ⌘Z.

**Filtres** (27 novembre 2026) : une
vue n'affiche que les lignes qui passent **tous** ses filtres (les « ou »
et les groupes viendront plus tard). Une même propriété peut avoir
plusieurs filtres, par exemple « Prix > 10 » et « Prix < 50 ». Conditions :

- **toutes les propriétés** (sauf la case à cocher et les dates) : est
  vide, n'est pas vide ;
- **texte** (et titre, URL, email, téléphone) : est, contient, ne
  contient pas, sans tenir compte des majuscules ni des accents ;
- **nombre** : =, >, < ;
- **select, statut, multi-select** : est l'une des options, n'est aucune
  des options (un multi-select passe s'il a l'une des options) ;
- **case à cocher** : cochée, non cochée (une case jamais cochée compte
  comme non cochée) ;
- **date** : est, avant, après, au plus tard le, au plus tôt le, est
  vide, n'est pas vide. Le jour se tape comme après `@` ; « today »,
  « tomorrow » et « yesterday » restent **relatifs** (« avant today »
  montre toujours ce qui est en retard). Les heures ne comptent pas ; une
  période passe « est X » si X est dedans, « avant X » si elle est finie
  avant X.

Le tri par date range par jour de début, puis de fin ; le même jour, une
date sans heure passe avant une date avec heure.

Un filtre pas encore rempli (texte vide, pas de nombre, aucune option)
ne cache rien. Supprimer une option la retire des filtres ; changer le
type d'une propriété retire les filtres qui ne vont plus. Une ligne créée
dans une vue filtrée reçoit les valeurs demandées par les filtres quand
c'est simple (« est », « = », « est l'une des options », case à cocher),
pour ne pas disparaître aussitôt.

Dans l'interface : « Filter » dans le menu d'une propriété ajoute un
filtre sur elle et ouvre sa page. La page « Filter » du menu de vue liste
les filtres (un clic en ouvre un, « × » le retire) et propose d'en
ajouter. La page d'un filtre montre les conditions possibles pour son
type (une coche sur la condition choisie), puis ce qu'il cherche : un
champ de texte ou de nombre (« 2,5 » se lit 2,5), ou les options à
cocher ; « Delete filter » en bas. Pendant la frappe, le tableau se
filtre en direct ; le texte n'est enregistré qu'en quittant la page (une
seule étape d'annulation). Sous les onglets, une pastille par filtre le
résume (« Status: Done, In progress ») et ouvre sa page, à côté des
pastilles des tris. Les filtres et les couleurs conditionnelles
viendront ensuite.

## Chantier « vues » (décidé le 5 décembre 2026)

> 🚧 À faire. Décisions prises avec Alexandre avant le code ; les points
> qui changent le format enregistré auront leur ADR.

**Communs à toutes les vues**

- ✅ Recliquer sur une propriété dont le menu est ouvert ferme le menu.
- ✅ Créer une vue demande tout de suite son type (tableau, galerie, board)
  et son nom : le « + » après les onglets ouvre un petit menu, un champ
  de nom (vide, la vue prend le nom de son type) puis Table, Board et
  Gallery. On tape le nom tout de suite ; Haut et Bas choisissent la
  mise en page (Table au départ), Entrée crée la vue, un clic aussi.
- ✅ **Déplacer une ligne** en la prenant n'importe où : un appui suivi d'un
  mouvement la déplace, un clic sans mouvement édite la cellule. Si la vue
  est triée, l'ordre affiché devient l'ordre manuel, le tri est retiré
  et une carte le dit, avec ⌘Z pour revenir
  ([ADR 0047](../../adr/0047-moving-rows-in-a-sorted-view.md)).
- ✅ Déplacer les **colonnes** d'un tableau par glisser-déposer : un appui
  sur l'en-tête suivi d'un mouvement la déplace (un trait montre où elle
  tombera, Échap annule, ⌘Z revient), un clic sans mouvement ouvre
  toujours le menu de la propriété. L'ordre est **propre à chaque vue**
  (ADR 0051). Le titre reste la première colonne. Le menu de la vue, page
  « Property visibility », montre le même ordre, avec une poignée ⋮⋮ à
  gauche de chaque propriété pour la déplacer ; les cartes d'une galerie
  et d'un board suivent aussi cet ordre (décembre 2026).
- ✅ **Changer la source** d'un bloc de vue : le brancher sur une autre
  base (« Data Source » dans les paramètres de la vue, ou « Change
  source » dans le menu du clic droit sur un onglet du bloc). La palette
  propose la base, puis la vue à importer (ou « New view ») : le bloc ne
  garde que la copie de cette vue, ses anciens tris et filtres n'ayant
  plus de sens ; ⌘Z rend l'ancienne base et ses vues (5 décembre 2026).
- ✅ Dans une base dans une page, les onglets des vues, les paramètres et
  le bouton « New » restent en place ; seul le tableau (ou le board)
  défile de côté (5 décembre 2026).
- ✅ Une base dans une page montre **25 lignes**, puis un bouton
  **« Load N more »** en bas en montre autant de plus ; le nombre (10, 25,
  50, 100) se règle dans la vue (« Rows shown »), pour le tableau, la
  galerie et chaque colonne d'un board. Changer ce réglage revient à ce
  nombre. Défiler ne charge rien (un premier essai chargeait au
  défilement : un coup de trackpad chargeait presque tout). Le format des pages passe à 15, avec les
  autres réglages de vue en attente
  ([ADR 0051](../../adr/0051-view-settings-in-page-format-15.md),
  5 décembre 2026).
- ✅ « + New page » sous un bloc de vue garde la nouvelle ligne **en bas
  du bloc**, prête à recevoir son titre, même au-delà de « Rows shown »
  ou quand un tri ou un filtre la placerait ailleurs ; une ligne « … »
  la sépare des lignes affichées quand d'autres sont cachées entre les
  deux. Entrée sur son titre ajoute la suivante. Elle reprend sa place
  quand la page s'ouvre à nouveau (5 décembre 2026). Pareil pour
  « New » en haut du bloc, et pour les cartes : la galerie garde la
  nouvelle carte à la fin (sans « … » : elle s'ouvre dans le panneau
  latéral), et le board la garde en bas de sa colonne, après un « … »
  (5 décembre 2026).
- ✅ Un bloc de vue montre le **nom de la base en grand** (taille titre 2,
  avec son icône) au lieu du petit lien ; un clic ouvre la base
  (5 décembre 2026). « Show database name » dans le menu de la vue le
  cache ou le remontre (coché : affiché) ; les onglets remontent alors
  (5 décembre 2026).
- ✅ Changer l'**icône** d'une page depuis le tableau (à côté du titre) et
  depuis les cartes, sans ouvrir la page : un clic sur l'icône ouvre le
  sélecteur d'icônes ; il n'ouvre pas la page et ne déplace pas la ligne.
- ✅ Sur les cartes (galerie, board), **chaque valeur affichée s'édite** d'un
  clic dessus, comme dans le tableau (champ de texte, menu d'options,
  date ; une case se coche tout de suite) ; un clic ailleurs sur la carte
  ouvre la page. Une propriété vide ne se remplit que dans la page :
  l'essai de les montrer au survol (5 décembre 2026) a été abandonné, la
  carte grandissait et poussait toute la ligne de cartes du dessous. Sur
  le board, appuyer sur une valeur puis
  bouger déplace toujours la carte. En lecture seule, un clic sur une
  valeur ouvre la page.
- ✅ La flèche **retour**, après avoir ouvert une page depuis un bloc de vue,
  revient sur la page qui contient le bloc, pas sur la base : c'était
  déjà le cas, un test le garde (5 décembre 2026).
- ✅ En revenant en arrière (ou en avant) sur une base, on retrouve
  l'endroit où on l'avait quittée : la ligne ouverte en pleine page est
  là où on l'avait laissée, même si un tri l'a déplacée entre-temps
  (ADR 0049, 5 décembre 2026). La même ancre servira aux futures tables
  des matières.
- ✅ **Verrouiller la base** (« Lock database », 6 décembre 2026,
  [ADR 0052](../../adr/0052-locking-a-database.md)) : vaut pour la base
  entière et toutes ses vues, partout, y compris celles des blocs de vue.
  On peut encore ajouter, copier et supprimer des pages, et changer les
  valeurs et le contenu dans la page d'une ligne, mais plus les filtres,
  les tris, les propriétés, leurs options, les vues, l'ordre des lignes, ni
  les valeurs dans les vues. Le cœur refuse (`DatabaseLocked`) ; l'app
  n'offre plus les boutons concernés. Un bouton cadenas en haut à droite de
  la page d'une base, et « Lock database » / « Unlock database » dans le
  menu de la vue (qui ne garde alors que « Unlock database »), verrouillent
  et déverrouillent, annulable.

**Ouvrir une page de base**, au choix dans les réglages de chaque vue
(réglage de la vue, pas de la base) : « Open pages in » dans le menu de
la vue, Side panel par défaut, Centre ou Full page ✅ (5 décembre 2026).
Le panneau à droite montre deux
**volets**, la page et le panneau (ADR 0048) :

- ✅ **Panneau à droite** : la page s'ouvre dans un panneau flottant, la
  moitié de l'app au départ, entièrement modifiable (propriétés, contenu)
  comme dans la fenêtre principale. Ses boutons sont à gauche : un bouton
  (et ⌘O, rappelé dans sa bulle) l'ouvre en pleine page ; × ou Échap le
  ferment, comme tout changement de page ; un lien
  dans le panneau ouvre sa page en pleine page. Un clic dans la page
  garde le panneau ouvert et rend le clavier à la page (5 décembre
  2026). Il glisse depuis le bord droit de la page à l'ouverture (260 ms)
  et y repart à la fermeture (210 ms) ; avec ⌘O, il s'agrandit par-dessus la page
  jusqu'à la remplacer (330 ms), en gardant son curseur et son défilement, le
  contenu de la page apparaissant en fondu. On le redimensionne en
  tirant son bord gauche, par crans calés sur la grille de points du
  fond, avec un retour haptique à chaque cran ; il garde au moins 360 px
  et laisse toujours 216 px de page ; sa largeur est retenue pour toute
  l'app, dans les préférences de l'appareil. Tant que le bord est tenu,
  le curseur de redimensionnement reste affiché partout dans la fenêtre,
  et la couverture garde sa largeur sous un flou très fort ; une fois le
  bord lâché, elle revient nette en fondu, à la nouvelle largeur. Les
  boutons des couvertures (des deux volets) ne s'affichent pas pendant
  ce temps.
- ✅ **Au centre** : le même panneau, au milieu de la page, sur un voile
  sombre (900 px de large au plus, 48 px de marge autour). Il apparaît en
  fondu en remontant un peu ; un clic sur le voile, × ou Échap le
  ferment. Avec ⌘O, en trois temps : son contenu s'efface en fondu
  (120 ms), puis le panneau vide s'agrandit depuis le centre jusqu'à
  remplir la page (330 ms), ses coins s'arrondissant de moins en moins,
  pendant que la vue et son voile s'effacent ; enfin le contenu de la
  page réapparaît en fondu (200 ms). Il ne se redimensionne pas
  (5 décembre 2026) ;
- ✅ **Pleine page** : la page de la ligne remplace la vue, comme un lien ;
  « Retour » ramène à la vue (5 décembre 2026).

**Tableau**

- ✅ Shift+clic sur les cases de gauche sélectionne toutes les lignes
  entre le dernier clic et celui-ci ; en tenant Shift, le survol montre
  cette plage avant le clic (cases à demi cochées, fond plus léger).
- ✅ Shift+clic sur une case à cocher d'une propriété l'applique aux
  lignes sélectionnées et à la plage depuis le dernier clic : si elle
  était décochée, toutes sont cochées, et inversement (une seule étape
  d'annulation).

  « Le dernier clic » est le dernier clic sur une case de gauche **ou**
  sur une case à cocher du même tableau : les Shift+clics s'enchaînent
  depuis lui. Échap, ou une autre page, l'oublie. Un clic simple sur une
  case à cocher ne coche que sa ligne, même avec des lignes
  sélectionnées.
- ✅ Le menu de l'en-tête d'une colonne s'ouvre centré sous elle.

**Cartes (galerie et board)** ✅ (5 décembre 2026) : posées à plat, de
la couleur neutre des menus, avec le grain du Papier et son liseré clair
en haut ; les couvertures suivent leurs coins arrondis. Au survol, la
carte se soulève en 150 ms : elle monte de 3 pixels, une petite ombre
apparaît sous elle (assez petite pour tenir dans l'écart entre les
cartes, sinon les voisines la coupent) et elle prend une légère teinte
du Papier ; elle reste opaque, pour ne pas laisser voir sa propre ombre.
Elle se repose quand la souris part. Une carte qu'on
glisse reste soulevée. La carte « + New page » garde un simple contour.

**Galerie** ✅ (5 décembre 2026) : elle prend toute la largeur, son bord
droit aligné sur le bouton « New » : autant de colonnes que possible avec
au moins 240 pixels par carte, puis les cartes s'élargissent pour remplir
la ligne. Une dernière ligne incomplète garde la même largeur de cartes.
Plus tard, avec les autres réglages de vue (un seul changement de
format) : un réglage de **densité** dans la vue, 3 ou 4 tailles de
cartes.

**Board** : le fond de chaque groupe prend la couleur de son option, bien
plus claire que sa pastille (un gris pour les lignes sans valeur) ✅ (5
décembre 2026). « Colour columns » dans le menu de la vue l'enlève : toutes
les colonnes prennent le gris des lignes sans valeur, les pastilles gardent
leur couleur (5 décembre 2026).

## Où apparaissent les bases

> ✅ Fait le 29 novembre 2026
> ([ADR 0023](../../adr/0023-data-sources-and-view-blocks.md)) : une base
> affichée dans une page est un **bloc de vue** avec ses propres vues,
> copiées et jamais synchronisées. « Database – Inline » demande d'où
> viennent les données : « New data source », ou une base existante, puis
> une de ses vues (copiée) ou « New view ». Une base créée depuis une page
> est rangée à la racine mais la barre latérale la montre sous la page, en
> « Base – Vue » (un clic ouvre la page sur le bloc), tant qu'une page la
> montre. Supprimer le bloc ne supprime jamais les données ; un bloc dont
> la base est dans la corbeille propose « Restore ». Clic droit sur l'onglet
> d'une vue de bloc : « Push to data source » ajoute une copie de la vue à
> la base (« Table 2 » si le nom est pris). Dupliquer une page dont les
> bases ont plus de 100 lignes demande « Duplicate everything » ou
> « Properties and views only ».

1. **En pleine page** d'abord, avec leurs vues en onglets : depuis « New
   database » dans la barre latérale, ou `/database` dans une page (la base
   devient une sous-page, comme `/page`) ;
2. **dans une page** ensuite : un bloc qui affiche une vue d'une base, créée
   là ou déjà existante ailleurs (« vue liée »). Commencé le 27 novembre
   2026 : le cœur sait placer une sous-base **en ligne** dans sa page (ses
   vues et ses lignes y sont affichées) ou comme un simple lien. Une base
   en ligne se comporte comme un lien de sous-page : la supprimer l'envoie
   à la corbeille, dupliquer la page la copie. Ses vues sont celles de la
   base (un tri ajouté dans la page se voit aussi en pleine page). Les vues
   liées, avec leurs propres vues, viendront ensuite.

   Dans l'app : le menu `/` propose « Database – Inline » (la base dans la
   page, avec une colonne « Tags » ; le curseur reste dans la page, sur la
   ligne suivante) et « Database – Full page » (le lien, qui ouvre la
   base). Une base en ligne montre son titre (un clic l'ouvre en pleine
   page), ses onglets, ses pastilles, son en-tête, ses lignes et « + New
   page », dans la largeur de la page ; elle défile de côté si elle est plus
   large. Elle montre au plus 50 lignes : au-delà, une ligne propose de
   l'ouvrir en pleine page, où les longues bases défilent sans à-coups.

## Performances

- Ouvrir une base charge les valeurs de propriétés de toutes ses lignes en
  une fois (quelques Mo pour 10 000 lignes), triées et filtrées en
  quelques millisecondes.
- Le contenu d'une ligne (ses blocs) n'est chargé que si on l'ouvre.
- Le tableau ne dessine que les lignes visibles.

## Ressources

Voir les [ressources](../resources.fr.md) : l'aide de Notion sur les bases et
les vues.
