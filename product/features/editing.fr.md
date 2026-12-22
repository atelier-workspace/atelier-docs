# Manipuler les blocs et le texte

> [Accueil](../../README.md) › [Produit](../README.fr.md) › [Fonctionnalités](README.fr.md)

- Annuler / rétablir (⌘Z et ⌘⇧Z)
- ✅ **Couper, copier, coller des blocs** (20 novembre 2026,
  [ADR 0012](../../adr/0012-block-menu-clipboard-code.md)) : les blocs
  copiés reviennent identiques dans Atelier (types, imbrication, to-dos
  cochés), et partent en Markdown vers les autres apps. Une image copiée
  seule part comme une vraie image (22 décembre 2026) : elle se colle dans
  une autre app ou un autre workspace. Copiées avec d'autres blocs, les
  images d'un autre workspace ne sont pas collées, et un message le dit.
  Copier une page :
  plus tard
- ✅ **Coller du Markdown venu d'ailleurs** (20 novembre 2026) : un texte de
  plusieurs lignes devient un bloc par ligne (titres, listes, to-dos,
  citations, séparateurs, code entre ```` ``` ````, imbrication par
  l'indentation). Une seule ligne se colle dans le bloc du curseur.
  Plus tard : pages web et Notion
- ✅ **Indenter avec Tab et ⇧Tab** (19 novembre 2026) : Tab range une
  puce, un élément de liste numérotée ou un toggle (avec ses enfants) sous
  le bloc du dessus ; sur les autres blocs, Tab ne fait rien ; ⇧Tab le remonte d'un niveau, et
  ses frères en dessous deviennent ses enfants, comme dans Notion. Entrée
  sur une puce vide indentée la remonte d'abord ; Retour arrière au début
  d'un paragraphe indenté aussi, avant de le fusionner.
- ✅ **Entrée au début d'un bloc** (19 novembre 2026) : le bloc entier
  (son type, ses enfants) descend d'une ligne, sous un nouveau paragraphe
  vide, et le curseur reste au début du bloc, comme dans Notion. Sur le titre,
  Entrée ajoute toujours un paragraphe en dessous. **Retour arrière** au
  début du bloc fait l'inverse : si le bloc du dessus est vide (et sans
  enfants), il disparaît et le bloc remonte en gardant son type.
- ✅ **⇧Entrée** (25 novembre 2026) : revient à la ligne **dans** le bloc de
  texte, sans créer de nouveau bloc (Entrée seule crée toujours un nouveau
  bloc). Partout sauf dans le titre ; coller du texte et transformer du code
  en texte se comportent comme avant
- ✅ « Transformer en… » (Turn into) : raccourcis ⌘⌥0…7, menu `/`, et le
  menu du bloc
- Commandes `/` et `@`. Le menu `/` (22 décembre 2026) s'ouvre au début d'un
  bloc ou après un espace, jamais dans un mot (« et/ou »). Ses choix sont
  rangés par groupes : Text, Lists and toggles, Pages and databases,
  Whiteboards, Media, Import. Il se place sous le bloc, ou au-dessus s'il y a
  plus de place, et défile : il ne cache jamais le texte qu'on écrit
- 🚧 **Sélection de blocs et glisser-déposer**
  ([ADR 0010](../../adr/0010-block-selection.md)) : on sélectionne des blocs
  entiers (avec leurs enfants), puis on les supprime, duplique (⌘D), indente,
  transforme ou déplace, en les glissant par la poignée ⋮⋮. Fait le 19
  novembre 2026 : les règles (core) et la sélection dans l'éditeur. Appuyer
  dans la marge, ou n'importe où hors du texte (à côté d'une ligne, entre
  deux blocs, sous la page), et glisser dessine un rectangle qui sélectionne les blocs
  qu'il traverse. Échap sélectionne le bloc, ⇧↑/⇧↓ le sélectionnent avec son voisin puis en ajoutent, glisser la souris d'un bloc à
  l'autre ou ⇧clic aussi, et un second ⌘A sélectionne tous les blocs.
  Glisser depuis le titre reste dans le texte du titre, jusqu'à sa fin si
  la souris descend dessous : le titre n'est jamais un bloc sélectionné
  (24 novembre 2026).
  Près du haut ou du bas de la page, **elle défile toute seule** (11
  décembre 2026) pendant qu'on sélectionne du texte ou des blocs, qu'on
  dessine le rectangle ou qu'on glisse des blocs ou une page de l'arbre,
  même souris immobile, d'autant plus vite qu'on est près du bord ; la
  sélection suit ce qui apparaît, et le rectangle reste accroché au contenu.
  Ensuite : Suppr, Tab/⇧Tab, ⌘D, ⌘⌥0…7, ⌘C/⌘X (le texte, une ligne par
  bloc), Entrée pour revenir au texte. **Glisser-déposer** : la poignée ⋮⋮
  apparaît au survol ; on la glisse, une ligne bleue montre où les blocs
  vont tomber, et à quelle profondeur (aller vers la droite range une puce,
  une liste numérotée ou un toggle comme enfant du bloc du dessus, comme
  Tab ; les autres blocs restent au plus à côté de lui) ; Échap annule.
  Chaque fois que la ligne change de place, le trackpad donne un
  micro-clic haptique (30 novembre 2026,
  [ADR 0034](../../adr/0034-trackpad-gestures-and-haptic-feedback.md)).
  Des blocs page (un ou plusieurs, sans texte avec eux) glissés jusqu'à
  l'arbre y partent ensemble ; lâchés au milieu d'un autre bloc page, qui
  s'allume, ils entrent dans son document (29 novembre 2026,
  [ADR 0029](../../adr/0029-dragging-documents-to-and-from-the-tree.md)).
  **⌘⇧↑ / ⌘⇧↓** (20 novembre 2026) : le bloc du curseur, ou les blocs
  sélectionnés, passent au-dessus de leur frère précédent ou sous le
  suivant, en sautant toute sa branche ; un premier ou dernier enfant sort
  de son parent.
- ✅ **Poignée ⋮⋮** : dessinée d'après la maquette Figma (24 novembre 2026),
  un petit cadre blanc à 80 % avec six points gris, visible au survol de la
  ligne, à 8 px du texte, avec une légère ombre quand la souris est dessus,
  qui disparaît quand on appuie ou qu'on glisse des blocs. Le surlignage
  d'un bloc sélectionné déborde de 6 px à gauche du texte
- ✅ **Menu du bloc** (20 novembre 2026, redessiné le 24 novembre d'après
  la maquette Figma « Block Edit Menu ») : un clic sur la poignée ⋮⋮ ou un
  clic droit sur le bloc. En haut, **Search actions** : taper filtre toutes
  les actions, types de blocs et polices compris (« heading » trouve les
  titres, « todo » les to-dos : les mots du menu `/`). Puis le type du bloc, **Turn into** et **Font**, qui ouvrent au
  survol (ou avec →) un sous-menu collé à droite, ou à gauche s'il n'y a
  pas la place (Font : Sans serif, Serif, Mono), puis **Copy**, **Paste**,
  **Duplicate**, **Delete**. Sur une seule sous-page, « Change icon » vient
  en premier. **Mono** (25 novembre 2026) écrit le bloc en Lilex, la
  police du code, en gardant ses styles, mentions et liens ; Font est caché
  sur une sous-page seule. **Colour** est grisé : il demande de changer le
  format enregistré. Ouvert depuis la poignée, le menu se place à gauche
  du bloc, ou sous le bloc s'il manque de place. Au clavier : ↑↓, →/← pour
  les sous-menus, Entrée, Échap. Tant que la recherche est vide, les
  raccourcis (Suppr, ⌘C, ⌘D, ⌘V…) agissent sur les blocs sélectionnés et
  ferment le menu ; taper du texte remplit la recherche. Plus tard : déplacer vers une autre page
- ✅ Sélectionner un bloc et appuyer sur Retour arrière pour le supprimer
- Placeholders pour guider l'utilisateur (« Tapez / pour les commandes »)

**Mise en forme du texte**

- ✅ **Gras ⌘B, italique ⌘I, souligné ⌘U, barré ⌘⇧S, code en ligne ⌘E**
  (20 novembre 2026, [ADR 0013](../../adr/0013-text-styles-mentions.md)),
  Ctrl au lieu de ⌘ hors macOS. Sur une sélection, le raccourci met le
  style ou l'enlève ; sans sélection, il s'applique à ce qu'on tape ensuite ;
  sur des blocs sélectionnés, à tout leur texte. Le copier-coller et le
  Markdown suivent (`**gras**`, `*italique*`, `~~barré~~`, `` `code` ``).
  Pas de style dans un titre ni dans un bloc de code. Taper `**gras**`,
  `*italique*`, `~~barré~~` ou `` `code` `` met le style dès le marqueur
  fermant
- ✅ **Menu texte** (24 novembre 2026, maquette Figma « Text Edit Menu ») :
  dès qu'un bout de texte est sélectionné (souris relâchée, ou Maj+flèches),
  un menu flotte au-dessus, ou dessous s'il manque de place, toujours dans
  la fenêtre. En haut, le type du bloc : un clic liste les types pour
  transformer tout le bloc. Dessous, une grille qui agit sur le texte
  sélectionné seulement : couleur (grisée en attendant les couleurs), gras,
  italique, souligné, **Clear formatting** (retire tous les styles et les
  liens, garde mentions, équations et dates), lien, barré, code, équation,
  et « ··· » qui propose **Date** : le panneau de date s'ouvre sur
  « today », et Entrée remplace le texte sélectionné par la date tapée. Un
  bouton allumé (bleu) indique que tout le texte sélectionné a ce style. Le
  menu disparaît avec la sélection
- ✅ **Filtre par type dans les menus de documents** : `@db`, `@page` ou
  `@whiteboard` liste d'abord les documents de ce type, et `@db voyage` y
  cherche « voyage ».
- ✅ **Mentions `@` et backlinks** (20 novembre 2026) : taper `@` en début
  de mot ouvre la liste des pages (filtrée par ce qu'on tape après) ;
  Entrée ou un clic insère la mention, affichée `@Titre`. Renommer la page
  renomme toutes ses mentions ; une page dans la corbeille s'affiche
  « @Deleted page » (la restaurer remet son nom), et la supprimer pour de
  bon retire ses mentions de toutes les pages (⌘Z les remet). Un clic sur une mention ouvre la page. Le curseur et
  Retour arrière passent une mention d'un coup. En bas de chaque page, la
  liste des pages qui la mentionnent (sans celles de la corbeille). Pas de
  mention dans un titre ni dans un bloc de code
- ✅ **Scènes dans le menu `@`** (15 décembre 2026,
  [ADR 0075](../../adr/0075-sidebar-in-pills-and-scenes-in-the-mention-menu.md)) :
  après les documents, les scènes des whiteboards dont le titre du board et
  le nom contiennent les mots tapés (quatre au plus) ; en choisir une écrit
  un lien vers elle. `/scene` n'existe plus.
- ✅ **Dates dans le texte `@`** (22 novembre 2026,
  [ADR 0014](../../adr/0014-dates-and-reminders.md)) : le menu `@` propose,
  après les pages, Today, Tomorrow et Yesterday, et la date que l'on tape
  (`@dec 25`, `@friday at 9am`, `@in 2 weeks`, `@2026-12-25 17:00`) ; dans ce
  cas les dates passent en premier. Le menu reste ouvert tant que ce qu'on
  tape peut encore devenir une date. La date s'affiche `@Tomorrow`,
  `@Dec 25 at 5:00 PM`… vue depuis aujourd'hui, et le libellé suit les jours.
  Un clic ouvre un petit panneau pour la retaper (vide = supprimer). Heure
  « flottante », sans fuseau horaire. En Markdown : `2026-12-25`. Le
  calendrier en grille viendra avec la refonte visuelle
- **Rappels** (à concevoir ensemble) : `@remind me next thursday`,
  `@remind me at 5pm`, et un interrupteur « rappel » dans le panneau de la
  date ; puis les notifications système et une vue « Upcoming »
- ✅ **Équations en ligne ⌘⇧E** (20 novembre 2026) : sur une sélection, le
  texte devient une équation ; avec seulement un curseur, un petit champ
  s'ouvre pour taper le LaTeX. Taper `$$x^2$$` en crée une aussi, comme
  dans Notion. Un clic sur une équation rouvre son source pour le modifier
  (vide = supprimer). En Markdown : `$x^2$`. Depuis le 27 novembre 2026,
  l'équation s'affiche comme une formule (fractions, racines, sommes,
  matrices…), nette à toutes les tailles et de la couleur du texte
  ([ADR 0019](../../adr/0019-rendering-equations.md)) ; un LaTeX invalide
  reste affiché en source pour pouvoir le corriger
- ✅ **Police par bloc** (20 novembre 2026) : menu du bloc › Font › Sans
  serif (Inter) ou Serif (Source Serif 4, provisoire en attendant la
  refonte visuelle), sur le bloc ou la sélection. Entrée garde la police ;
  le code reste toujours en police fixe
- ✅ **« Collapse to page »** (essentiel ajouté et fait le 29 novembre
  2026, [ADR 0028](../../adr/0028-collapse-to-page.md)) : plusieurs blocs
  ou pages sélectionnés, dans une page ou sur un whiteboard, partent dans
  une nouvelle page, qui prend la place du premier bloc (ou de la première
  carte) de la sélection. Les blocs gardent leur imbrication et les
  sous-pages, bases et whiteboards déplacés passent sous la nouvelle page.
  Celle-ci s'ouvre, le curseur dans son titre vide, comme avec `/page`.
  Une seule annulation remet tout. Dans une page : le menu du bloc. Sur un
  whiteboard : Shift+clic sélectionne des cartes, un clic droit ouvre leur
  menu. Jamais dans une base (ses lignes ne se regroupent pas)
- ✅ **Le menu du bloc au clavier** (essentiel ajouté et fait le
  29 novembre 2026, [ADR 0030](../../adr/0030-block-menu-from-the-keyboard.md)) :
  **⌘:** sur un clavier AZERTY (⌘/ sur QWERTY, Ctrl+/ hors macOS)
  sélectionne le bloc où l'on écrit et ouvre son menu, placé comme depuis
  la poignée. Il se pilote au clavier (↑↓, →/←, Entrée, « Search
  actions »). Échap, ou ⌘: à nouveau, le ferme et remet le curseur (et le
  texte sélectionné) où il était ; « Turn into », « Font » et « Copy » le
  remettent aussi, pour continuer à écrire. Sur des blocs déjà
  sélectionnés, le menu agit sur tous et Échap les garde sélectionnés
- Couleur du texte
- Surlignage du bloc
- ✅ **Liens web** (20 novembre 2026) : ⌘K sur du texte sélectionné ouvre
  un champ pour coller l'adresse (⌘K dans un lien la modifie, un champ vide
  l'enlève) ; coller une adresse sur du texte sélectionné en fait un lien ; collée sans
  sélection, elle entre comme texte lié à elle-même (`www.…` reçoit
  `https://`) ;
  ⌘+clic l'ouvre dans le navigateur (seulement `http`, `https` et
  `mailto`, jamais un fichier). ✅ **Carte de lien** (17 décembre 2026) :
  survoler un lien montre son adresse (complète au survol) avec « Edit
  link », « Copy link » et « Remove link » ; le pointeur devient une main. Un bloc
  URL a la même carte, et un clic sur son adresse l'ouvre (« Remove link »
  le rend texte ; une adresse tapée sans `https://`, comme `example.org`,
  l'est quand même). La carte reste un instant après que la souris a
  quitté le lien, le temps d'aller dessus
