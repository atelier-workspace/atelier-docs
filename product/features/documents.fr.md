# Les objets de base : workspace, pages, imbrication

> [Accueil](../../README.md) › [Produit](../README.fr.md) › [Fonctionnalités](README.fr.md)

**Workspace** ✅
Comme dans Notion, un workspace est une couche au-dessus de tout le reste : il
regroupe des pages, des bases de données et (plus tard) des tableaux blancs.
Chaque workspace a un nom et une couleur, et ses propres tags.

**Page** ✅
Chaque page a des propriétés :

- un titre 🔥
- une description 🔥
- ✅ une **icône** 🔥 (23 novembre 2026,
  [ADR 0017](../../adr/0017-page-icons-and-covers.md)) : un emoji ou l'un des
  81 symboles Ionicons, les mêmes que dans les dossiers de Zen, choisi dans
  un panneau classé par catégories, avec une recherche tolérante : anglais ou
  français, fautes de frappe, idées associées (🐧 répond à `bird`, `ice`,
  `pinguin`, `oiseau`, `manchot`). Il s'ouvre depuis l'icône de la page, « Add
  icon » au-dessus du titre, le menu « … » de la barre latérale, ou le clic
  droit sur une sous-page dans une page
- une image de couverture 🔥
- des tags, comme dans Craft. Ils servent à retrouver les pages, et sont
  propres au workspace, pas à toute l'app 🔥
- une date et heure de création 🔥
- une date et heure de dernière modification 🔥
- un auteur 🔥 (le nom d'utilisateur choisi dans les paramètres)
- son emplacement : le chemin de ses pages parentes, affiché en haut de la page
  (le « fil d'Ariane »)

> 💬 Ta question « l'emplacement, c'est la même chose que les rétroliens ? » :
> non. L'**emplacement**, c'est *où la page est rangée* (une seule réponse : sa
> page parente, puis la parente de la parente…). Les **rétroliens**, c'est
> *quelles autres pages mentionnent celle-ci* (zéro, une ou plusieurs pages,
> n'importe où dans le workspace).

**Imbrication** ✅
Une page peut contenir des pages enfants, sans limite de profondeur.
