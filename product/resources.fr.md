# Ressources

> [Accueil](../README.md) › [Produit](README.fr.md)

## Notion et Craft

Comment fonctionnent les blocs et les bases de données dans Notion et Craft :

- [Notion : écrire, éditer et personnaliser](https://www.notion.com/help/category/write-edit-and-customize)
- [Notion : bases de données](https://www.notion.com/help/category/databases)
- [Notion : vues de bases de données](https://www.notion.com/help/category/database-views)
- [Craft : écrire et éditer](https://support.craft.do/en/write-and-edit)
- [Craft : cards](https://support.craft.do/en/write-and-edit/styling/cards)
- [Craft : tâches (Plan and do)](https://support.craft.do/en/plan-and-do)

## GPUI et Zed

- [GPUI](https://github.com/zed-industries/zed/tree/main/crates/gpui) : la
  bibliothèque d'interface de notre app de bureau. Ses `examples/` montrent
  chaque élément (listes, animations, dessin) ; à lire avant d'utiliser une
  fonction peu documentée.
- [Zed](https://github.com/zed-industries/zed) : l'éditeur de code construit
  avec GPUI, la référence pour les performances (listes virtualisées, rendu
  du texte, raccourcis par clavier, Linux et Windows). Quand on bloque sur
  GPUI, regarder comment Zed fait.

## Applications natives en Rust à étudier

- [FigCraft](https://github.com/storytold/figcraft) : design d'interfaces
  (comme Figma), 100 % Rust, MIT / Apache-2.0.
- [VectorCraft](https://github.com/storytold/vectorcraft) : illustration
  vectorielle (comme Illustrator), 100 % Rust, MIT / Apache-2.0.

Ce qu'on peut en apprendre et en réutiliser (rendu vectoriel, stylet,
performances) : voir [l'étude](../research/figcraft-vectorcraft.md).

## Canvas et dessin (plugins d'Obsidian)

À étudier pour les whiteboards :

- [Advanced Canvas](https://github.com/developer-mike/obsidian-advanced-canvas)
  (**canvas** ; GPL-3.0, TypeScript) : formes des cartes, styles et tracés des
  flèches, groupes repliables, mode présentation, « portails ».
- [Excalidraw pour Obsidian](https://github.com/zsviczian/obsidian-excalidraw-plugin)
  (**dessin et stylet** ; AGPL-3.0, TypeScript) : dessins inclus dans les
  notes, liens et images dans un dessin, stylos personnalisés.
