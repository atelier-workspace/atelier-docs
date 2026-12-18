# Les objets de base : workspace, pages, imbrication

> [Accueil](../../README.md) › [Produit](../README.fr.md) › [Fonctionnalités](README.fr.md)

**Workspace** ✅
Comme dans Notion, un workspace est une couche au-dessus de tout le reste : il
regroupe des **documents** : pages, bases de données et whiteboards.
Chaque workspace a un nom et une couleur, et ses propres tags.
Aujourd'hui l'app a un seul workspace ; en avoir **plusieurs** (en créer,
passer de l'un à l'autre) est prévu dans la [v1](../../roadmap/v1.md).

**Page** ✅
Chaque page a des propriétés :

- un titre 🔥
- une description (➕ après la V0, comme les autres métadonnées : voir les
  [gros plus](big-pluses.fr.md))
- ✅ une **icône** 🔥 (23 novembre 2026,
  [ADR 0017](../../adr/0017-page-icons-and-covers.md)) : un emoji ou l'un des
  81 symboles Ionicons, les mêmes que dans les dossiers de Zen, choisi dans
  un panneau classé par catégories, avec une recherche tolérante : anglais ou
  français, fautes de frappe, idées associées (🐧 répond à `bird`, `ice`,
  `pinguin`, `oiseau`, `manchot`). Il s'ouvre depuis l'icône de la page, « Add
  icon » au-dessus du titre, le menu « … » de la barre latérale, ou le clic
  droit sur une sous-page dans une page
- ✅ une **image de couverture** 🔥 (24 novembre 2026) : « Add cover » au
  survol du titre choisit une image sur l'ordinateur (PNG, JPEG, GIF ou WebP,
  20 Mo au plus), gardée chiffrée dans le workspace ; « Change cover » et
  « Reposition » et « Remove » au survol de la cover. On peut aussi déposer
  un fichier image (PNG, JPEG, GIF, WebP, ou HEIC converti par macOS) sur le
  titre ou la cover. Pendant qu'on glisse un fichier au-dessus de la
  fenêtre, « Add cover » apparaît surligné en bleu avec un contour en
  pointillés, pour montrer qu'on peut le déposer là. L'image n'est jamais recadrée : « Reposition » permet de
  la faire glisser dans son cadre. À venir : déposer un lien web
- ✅ des **covers à motif** (26 novembre 2026) : « Add cover » et « Change
  cover » ouvrent un menu à onglets. **Pattern** propose une *Dot grid* ou
  du *Graph Paper*, dessinés par l'app (toujours nets, quelle que soit la
  taille de la fenêtre ou de l'écran) ; **Local** est une zone où déposer
  une image, ou cliquer pour en choisir une ; **Link** prend l'adresse d'une
  image du web (17 décembre 2026, [ADR 0080](../../adr/0080-linked-images.md)) :
  l'image est lue une fois, gardée comme cover en copie légère
  (1 600 px), et l'adresse est retenue. « Reposition » n'existe que pour une image
- ✅ en passant d'une page à une autre (en pleine page ou dans le panneau
  latéral), la **cover de la nouvelle page apparaît en fondu** (220 ms)
  par-dessus celle de la page quittée, ou par-dessus la page si elle n'en
  avait pas ; une page sans cover la perd d'un coup (5 décembre 2026)
- des tags, comme dans Craft. Ils servent à retrouver les pages, et sont
  propres au workspace, pas à toute l'app 🔥
- une date et heure de création (➕ après la V0)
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
