# Où on en est

> [Accueil](../README.md) › [Produit](README.fr.md)

Mis à jour le **23 décembre 2026**. Le détail, en anglais, est dans
[Where we are](../roadmap/status.md) ; tout ce qui a été fait, date par
date, est dans [l'historique](../roadmap/history.md).

## La version actuelle

- **`0.1.0`**, publiée le 18 décembre 2026, **la première vraie version** :
  les whiteboards, les tableaux simples, les aperçus de whiteboard dans une
  page, la sync entre appareils sur le réseau local, l'historique des pages,
  les images liées et le fichier Atelier. Une image disque pour macOS et une
  AppImage pour Linux ; l'app installée se met à jour toute seule. Elle est
  sortie de `proto` sans période de gel
  ([ADR 0092](../adr/0092-0-1-0-without-a-freeze.md)) et termine la v0.
- **À partir de maintenant**, chaque changement de format d'enregistrement
  demande une migration : un espace de travail de la `0.1.0` doit toujours
  pouvoir s'ouvrir ([ADR 0037](../adr/0037-data-migrations-from-the-first-release.md)).
  Le premier gel sera la `0.2`.
- Chaque version a ses notes, affichées sur le
  [site web](https://atelier-workspace.github.io/atelier-website/)
  ([ADR 0050](../adr/0050-release-notes.md)).
- **L'app iPad est un prototype qui marche**
  ([ADR 0093](../adr/0093-the-ipad-app.md)) : une app native Swift, l'encre
  par PencilKit, un espace de travail d'exemple, des whiteboards avec formes,
  flèches, scènes, notes, un lasso et l'annulation, essayée sur ton iPad Air M1.
  Les formes se redimensionnent par les coins et les côtés en gardant leurs
  proportions ([ADR 0098](../adr/0098-resizing-shapes-on-the-ipad.md)).
  La **synchro avec l'ordinateur** marche sur le réseau local
  ([ADR 0099](../adr/0099-sync-on-the-ipad.md)) : l'iPad rejoint un espace
  avec ses 24 mots, et le desktop dessine l'encre et les notes de l'iPad.
  Essayée une première fois sur l'iPad Air M1 et le Mac, avec un espace de
  test. Les **pages s'ouvrent en lecture seule**
  ([ADR 0100](../adr/0100-reading-pages-on-the-ipad.md)), et l'app a son
  icône, son écran de lancement, la version 0.1.0 et une taille de fenêtre
  minimale : installée sur ton iPad, pas encore relue dessus. Les
  **whiteboards ont leurs menus**
  ([ADR 0107](../adr/0107-pictures-of-a-board-and-its-menus-on-the-ipad.md),
  vérifiés au simulateur et essayés sur l'iPad Air M1) : menu du lasso,
  couleurs, tracé des flèches, exports PNG, PDF et SVG, déplacement et Bin,
  avec les icônes du desktop. Le **texte d'une flèche a sa police**, sur
  l'iPad et le desktop
  ([ADR 0108](../adr/0108-a-font-for-the-text-of-an-arrow.md)) : le format
  de sauvegarde change, donc le Mac et l'iPad se mettent à jour ensemble.
  Il reste une
  coupure du Wi-Fi à essayer, l'édition des pages, les bases sur iPad et le
  dépôt GitHub.
- Une **installation par `curl`** est en ligne sur le site depuis le
  14 décembre 2026 : sur Mac, l'app s'ouvre alors sans
  l'avertissement « Ouvrir quand même »
  ([ADR 0066](../adr/0066-installing-from-a-terminal.md)).

## Ce que l'app sait faire

- **Des pages** en blocs : titres, listes, toggles, citations, callouts,
  code, équations, images (y compris depuis une adresse web, avec une
  copie légère gardée hors ligne) et fichiers, mentions et rétroliens, la
  Bin.
- **Des bases de données** : propriétés, vues tableau, galerie et board,
  tris, filtres, bases dans une page, verrouillage, copie de lignes.
- **Des dates et des rappels**, avec notifications sur macOS.
- **Des whiteboards** : formes avec du texte, flèches, sections, tableaux,
  images, fichiers, pages et bases montrées par leur contenu, dessin à la
  main, scènes (qu'une page peut citer depuis le menu `@`), et aperçus d'un
  board ou d'une scène dans une page.
- **La navigation** : barre latérale, onglets, panneau latéral, recherche
  (⌘K), gestes du trackpad, raccourcis qui suivent le clavier.
- **Le look** : un style plat, des teintes, le mode sombre.
- **La sécurité** : tout chiffré, résistant aux plantages, sauvegardé
  chaque jour, exportable en Markdown, CSV et HTML.
- **L'import** depuis Notion, Obsidian, AppFlowy et Anytype. Le rapport d'import est
  une page qu'on garde ([ADR 0062](../adr/0062-the-import-report-as-a-page.md)), avec des
  liens vers les blocs concernés.

## En cours

- **Un seul atelier pour tous les appareils**, construit sur ordinateur et
  sur iPad, pas encore publié
  ([ADR 0110](../adr/0110-one-atelier-across-devices.md)) : une seule phrase
  pour tous les espaces de travail, un appareil ajouté avec un code ou avec
  la phrase, des espaces qui apparaissent partout et qu'on peut décharger,
  supprimer et restaurer, une phrase qu'on peut revoir, vérifier et changer.
  Tous les appareils se mettent à jour ensemble. Il reste à relire les
  écrans du Mac, ceux derrière Touch ID, et à essayer l'appairage par code
  et la suppression sur un vrai iPad.

- **Les whiteboards sur ordinateur**, fusionnés dans `proto` : barre
  d'outils plus courte, post-it et menu des documents
  ([ADR 0101](../adr/0101-a-shorter-whiteboard-toolbar.md)), voisins créés
  d'un clic sur un point
  ([ADR 0102](../adr/0102-a-sibling-from-a-dot.md)), un raccourci par outil, crayon avec du grain et surligneur à pointe plate
  ([ADR 0104](../adr/0104-grain-and-chisel-tip-inks.md)), mode tablette
  ([ADR 0103](../adr/0103-a-tablet-mode-for-the-desktop-whiteboards.md)),
  pas encore essayé avec un vrai stylet ni un vrai écran tactile.

- **L'historique des pages** est construit sur la branche
  `feat/page-history` ([ADR 0079](../adr/0079-page-history.md)) : versions
  d'une page, versions nommées, fenêtre pour regarder et restaurer. Pas
  encore fusionné ; le bouton du menu « … » viendra avec le menu.

- **Le fichier Atelier** ([ADR 0091](../adr/0091-the-atelier-file.md)),
  pour la 0.0.11 : « Atelier » dans la fenêtre d'export écrit un seul
  fichier `.atelier` (tous ceux faits depuis la 0.1.0 se relisent), que l'onglet « Atelier » de la fenêtre d'import
  ramène, ici ou dans un autre workspace, avec de nouveaux ids et sans
  rien perdre.

## La suite

La [feuille de route](../roadmap/README.md) tient en trois versions
([ADR 0058](../adr/0058-the-roadmap-in-three-versions.md)) :

- **v0**, presque finie : les favoris sont faits
  ([ADR 0061](../adr/0061-favourite-documents.md)) ; les whiteboards sont
  faits et fusionnés dans `proto`
  ([ADR 0067](../adr/0067-elements-on-a-whiteboard.md)) ; **les tableaux
  simples** aussi ([ADR 0074](../adr/0074-simple-tables-in-a-page.md)) ;
  **les aperçus de whiteboard dans une page** aussi
  ([ADR 0078](../adr/0078-whiteboard-previews-in-pages.md)) ;
  reste à les utiliser au quotidien, puis le premier gel et la `0.1.0`.
- **v1** : les finitions (dont l'app macOS signée), la synchro (au moins
  deux méthodes), la fin des whiteboards (transitions), les couvertures par lien,
  l'historique des pages, de nouveaux blocs, les notifications sous Linux,
  plusieurs workspaces.
- **v2** : la version iPad et l'IA cloisonnée par page.

Pas de tâches : un rappel sur une date suffit.
