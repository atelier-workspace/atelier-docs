# Organisation et navigation

> [Accueil](../../README.md) › [Produit](../README.fr.md) › [Fonctionnalités](README.fr.md)

- ✅ **Navigation entre les pages** (25 octobre 2026) : chaque sous-page
  apparaît comme un bloc cliquable dans sa page parente ; cliquer dessus
  ouvre la page. Des petites flèches ← → en haut de la fenêtre permettent de
  revenir à la page précédente et d'avancer, **comme l'historique d'un
  navigateur** (décidé le 25 octobre 2026).
  Le fil d'Ariane ([§6.1](documents.fr.md)) permet de remonter à n'importe quelle page parente.
- ✅ **Gestes du trackpad et boutons de souris** (30 novembre 2026,
  [ADR 0034](../../adr/0034-trackpad-gestures-and-haptic-feedback.md), revu
  le même jour par l'[ADR 0035](../../adr/0035-a-softer-swipe.md) pour un
  geste plus doux, façon Zen browser) : sur macOS, **balayer à deux
  doigts** vers la droite revient en arrière, vers la gauche avance, comme
  dans un navigateur. Une petite flèche ronde glisse depuis le bord de la
  page après un petit mouvement (24 px), vite au début puis de plus en
  plus lentement, comme tenue par un ressort. Arrivé assez loin (180 px),
  le geste est **armé** : la flèche devient bleue et grossit un peu, et un
  **petit clic haptique** se sent sous les doigts. **Lever les doigts**
  change alors de document ; revenir en arrière avant de les lever annule.
  La flèche ressort ensuite en douceur. Il faut un geste nettement
  horizontal : un défilement en diagonale reste un défilement. Suit le
  réglage système « Balayer entre les pages ». Une table large, un board
  ou le whiteboard gardent leur défilement latéral ; une table déjà au
  bord laisse passer le geste. Une fois le geste reconnu comme un
  balayage, il garde tout jusqu'au geste suivant : l'inertie ne fait
  jamais défiler le document qui vient de s'ouvrir (une base large ne
  glisse plus toute seule à l'arrivée). Les **boutons latéraux d'une
  souris** (et le balayage à trois doigts) reviennent en arrière et
  avancent aussi, sur macOS et Linux. Le balayage sous Linux viendra plus
  tard ([gros plus](big-pluses.fr.md)).
- ✅ **Retours haptiques** (30 novembre 2026,
  [ADR 0034](../../adr/0034-trackpad-gestures-and-haptic-feedback.md)) : sur
  un trackpad Force Touch, un micro-clic chaque fois que la ligne bleue (ou
  la ligne ou le bloc-page qui s'allume) d'un glisser-déposer change de
  place : blocs ([§ manipuler les blocs](editing.fr.md)), arbre, cartes
  d'un board et lignes d'une table ([bases de données](databases.fr.md)),
  document déposé dans une page ou une base. Rien quand la marque reste au
  même endroit ou disparaît ; sur un whiteboard, la carte suit librement
  le pointeur : un seul clic en y arrivant. Un clic aussi quand un
  balayage est armé (lever les doigts change alors de document), et un
  clic plus léger quand le zoom d'un whiteboard change l'écart de sa
  grille de points (15 décembre 2026). macOS décide s'il se sent (trackpad Force
  Touch, réglage « Clic forcé et retour haptique ») ; rien sous Linux.
- ✅ **Créer une page** : depuis le menu `/` (« Page »), ce qui crée une
  sous-page à cet endroit et l'ouvre, comme Notion ; puis depuis la barre
  latérale.
- **Une page vide reste là** (décidé le 31 octobre 2026) : si on crée une
  page et qu'on la quitte sans rien écrire (titre vide, aucun contenu), elle
  n'est pas supprimée. Elle reste dans la barre latérale et dans sa page
  parente, affichée « Untitled », comme dans Notion. Seule l'action
  « Delete » (ou ⌘Z juste après la création) la fait disparaître.
- **Onglets** (faits le 10 décembre 2026,
  [ADR 0056](../../adr/0056-tabs.md)) : une barre au-dessus de la page,
  cachée avec un seul onglet et révélée en pointant le haut de la fenêtre :
  elle apparaît et pousse la page. **+** et ⌘T ouvrent une page « New tab » :
  des cartes pour créer une page (⌘N), une base (⌘⇧N) ou un whiteboard
  (⌘⇧B), une recherche (⌘O) et la liste des documents. ⌘T, ⌘W, ⌘⇧T, ⌘1 à ⌘9, Ctrl+Tab, ⌘+clic et « Open in new
  tab » ; ⌘⇧S cache ou montre la barre quand rien n'est sélectionné. On
  réordonne les onglets en les glissant (un trait montre où l’onglet tombera, Échap annule), et ils reviennent au
  redémarrage, chacun sur son document (son historique et sa position ne
  sont pas gardés).
- **Sélection dans la barre latérale** : ⇧+clic sélectionne les pages
  listées entre la ligne active et la ligne cliquée ; Suppr les envoie toutes
  dans la Bin (un seul ⌘Z les ramène), Échap ou un clic annule la sélection.
- C'est la façon normale de garder plusieurs pages ouvertes, dans
  une seule fenêtre (plus tard, plusieurs fenêtres de la même app). Ouvrir le
  même workspace dans une deuxième copie de l'app est refusé avec un message
  clair (« déjà ouvert dans une autre fenêtre ») : voir le
  [stockage](../storage-and-sync.fr.md) (17 novembre 2026).
- Barre latérale repliable, avec toutes les pages du workspace et la page
  courante mise en évidence
- ✅ **Comportement de la barre latérale** (fait le 23 novembre 2026,
  [ADR 0015](../../adr/0015-sidebar-hidden-floating-pinned.md)) : cachée, elle
  apparaît **en flottant** au survol du bord gauche, avec un rendu givré et
  un léger grain, sans déplacer le contenu. **⌘S** (ou ⌘\\) l'ancre vraiment
  et le contenu lui fait alors de la place. Elle fonctionnera de la même façon
  sur les whiteboards.
- ✅ **Réorganiser l'arbre au glisser-déposer** (23 novembre 2026) : on attrape
  une page dans la barre latérale, avec ses sous-pages. Le haut d'une ligne
  place avant, le milieu place dedans (une page repliée se déplie si on y
  reste un instant), le bas place après. Une ligne bleue montre l'endroit
  (avec un micro-clic haptique à chaque nouvelle place, 30 novembre 2026),
  Échap annule et ⌘Z remet la page à sa place.
- ✅ **Clavier dans l'arbre** (23 novembre 2026) : un clic sur une page rend sa
  ligne active. Les flèches parcourent l'arbre (← replie, → déplie), Entrée
  revient au texte, **⌘C / ⌘V / ⌘D** copient, collent et dupliquent la page
  avec ses sous-pages, tant que la souris est sur la barre latérale et
  qu'aucun bloc de la page n'est sélectionné (les blocs sélectionnés passent
  toujours en premier). Taper du texte ou cliquer dans la page rend aussitôt
  le clavier à la page ; le simple survol ne le prend jamais. **Retour
  arrière** (ou Suppr) met la page active à la corbeille (24 novembre 2026).
- ✅ **Menu de page** (24 novembre 2026, maquette Figma « Page Menu ») : clic
  droit sur une page de la barre latérale, ou son bouton « … ». Il montre le
  type du document, puis **Copy** (toute la page : Atelier la recolle comme
  une copie avec ses sous-pages, les autres apps reçoivent son texte en
  Markdown), **Duplicate**, **Rename** (ouvre la page, son titre entier sélectionné),
  **Move to** (une recherche de la page de destination, ou « Documents »
  pour le premier niveau), **Import** (le menu se change, dans le même panneau, en
  liste des services d'où importer, Notion pour l'instant : elle glisse depuis
  la droite, et la ligne de retour la ramène vers la gauche), **Move to Bin** (en rouge au survol). Menu ouvert,
  **Suppr** ou Retour arrière met sa page à la corbeille, même si le curseur
  était dans le texte de la page. « Add to favourites » / « Remove from
  favourites » met le document dans les favoris ou l'en retire (depuis le
  10 décembre 2026). L'ouverture dans une nouvelle fenêtre est cachée en
  attendant d'exister
  (25 novembre 2026, [ADR 0018](../../adr/0018-search-palette-and-workspace-name.md)). « Change icon » quitte ce menu : l'icône se change
  depuis la page elle-même.
- ✅ **Pastille de recherche** (9 décembre 2026) : la pastille de la
  recherche Cmd+K ne dit plus « In » devant le nom (« Emma » au lieu de « In
  Emma ») et prend la couleur du type de document cherché : bleu pour les
  pages, vert pour les bases de données, violet pour les whiteboards (que le
  filtre soit « Pages first », « Databases », « Whiteboards », ou qu'on
  cherche dans un document)
- ✅ **Traînée au survol** (24 novembre 2026) : le survol d'une page de la
  barre latérale s'allume tout de suite et s'éteint en 160 ms quand la souris
  part. Balayer vite une liste laisse une petite traînée de deux ou trois
  lignes qui s'effacent. Réglage : `HOVER_TRAIL_FADE_MS` dans `theme/layout.rs`.
  Les liens vers des sous-pages, dans les pages, ont le même survol (mêmes
  coins arrondis, même traînée)
- ✅ **Barre du haut** (24 novembre 2026) : opaque, au-dessus de la page, sans
  fondu ; la page défile sous son bord. L'effet paper et la barre flottante
  ont été essayés puis mis de côté (ils cassaient les coins arrondis avec
  une cover)
- À prévoir : repli automatique (option) quand la fenêtre devient trop
  étroite, barre d'onglets cachée par défaut et visible au survol du haut
  (option pour désactiver), passage rapide d'un workspace à l'autre comme
  dans Arc et Zen.
- ✅ **Favoris** (10 décembre 2026, [ADR 0061](../../adr/0061-favourite-documents.md)) :
  une étoile en haut à gauche d'un document (avant son chemin) le met dans
  les favoris ; pleine, elle l'en retire. La barre latérale montre, sous la
  recherche, la liste **« Favourites »** puis la liste **« Documents »**
  (l'ancienne « Private »). Chaque titre replie sa liste ; sans favori, le
  titre « Favourites » n'a pas de chevron. On glisse n'importe quel
  document depuis « Documents », un bloc-page depuis une page ou une carte
  depuis un whiteboard sur la liste : il devient un favori là où on le
  lâche, et reste à sa place. Un favori se déplace dans la liste en le
  glissant. Un favori mis à la corbeille disparaît de la liste et revient
  à sa place quand on le restaure. Pas d'annulation (⌘Z) pour les favoris.
  La rangée de tuiles vides (ADR 0042) disparaît ; elle pourra revenir sous
  le nom **« Essentials »**.
- ➕ Pages récentes dans la barre latérale
- ✅ **Retours** (14 décembre 2026) : un bouton en bas de la barre latérale,
  après les boutons de création, propose « Report a bug » et « Suggest an idea »
  (aussi dans ⌘K). Chacun ouvre le navigateur sur une nouvelle issue GitHub
  d'`atelier-desktop`, avec un texte à compléter. L'app n'envoie rien
  elle-même ; seul un signalement de bug indique la version et le système.
  Il faut un compte GitHub, et l'issue est publique.
- ✅ **Recherche ⌘K** (25 novembre 2026) : ⌘K, ou un clic sur « Search »
  dans la barre latérale, ouvre une recherche par titre ; ↑/↓, Entrée pour
  ouvrir, Échap pour fermer. Sur du texte sélectionné ou un lien, ⌘K édite
  toujours le lien, comme dans Notion. Depuis le 29 novembre 2026, elle
  cherche aussi dans le contenu (voir l'omnisearch, [ADR 0027](../../adr/0027-searching-content.md)).
- ✅ **Nom du workspace** (25 novembre 2026) : un clic sur le nom, en bas de
  la barre latérale, permet de le renommer ; Entrée enregistre.
- ✅ **Glisser un document vers la barre latérale, et retour** (essentiel
  ajouté et fait le 29 novembre 2026,
  [ADR 0029](../../adr/0029-dragging-documents-to-and-from-the-tree.md)) :
  une sous-page, une sous-base ou un sous-whiteboard (son bloc-page glissé
  seul par sa poignée ⋮⋮), ou une carte de whiteboard, glissé depuis la page
  ou le board jusqu'à l'arbre, s'y range avant, après ou dans un autre
  document, avec les mêmes marques que pour réorganiser l'arbre. Barre
  cachée : elle apparaît au bord gauche pendant le glissement. Dans l'autre
  sens, une ligne de l'arbre lâchée sur la page ouverte devient un bloc-page
  à l'endroit de la ligne bleue ; sur un whiteboard ouvert, une carte à
  l'endroit du lâcher ; sur une base ouverte, sa dernière ligne (une page
  seulement). Refusé sans marque : un document dans lui-même ou ses
  sous-documents, une ligne de base, une base ou un whiteboard devenant une
  ligne. Échap annule, ⌘Z remet en place. Chaque nouvelle place donne un
  micro-clic haptique (30 novembre 2026). Plus tard : glisser plusieurs
  documents d'un coup.
- Recherche dans la page (⌘F)
- Rétroliens (« quelles pages parlent de celle-ci ? »)
- Raccourcis clavier, affichés au survol de chaque bouton
- Utilisation de la barre de menus universelle de macOS
