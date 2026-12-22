# L'app iPad

> [Accueil](../../README.md) › [Produit](../README.fr.md) › [Fonctionnalités](README.fr.md)

La v2 d'Atelier, c'est l'iPad ([ADR 0058](../../adr/0058-the-roadmap-in-three-versions.md)),
et sa première raison d'être est **le whiteboard à l'Apple Pencil**.
Décisions du 18 et 19 décembre 2026, après quatre spikes sur l'iPad Air M1
d'Alexandre : [ADR 0093](../../adr/0093-the-ipad-app.md).

## Ce que c'est

- Une **app native en Swift** (dépôt `atelier-ipad`), branchée sur le même
  cœur Rust que l'app desktop. Mêmes workspaces, même chiffrement.
- **PencilKit** (le moteur d'encre d'Apple) dessine l'encre : pression,
  inclinaison, les huit encres d'Apple, la gomme, Scribble. Atelier garde
  tout ce que PencilKit calcule, pour qu'un trait revienne identique.
- Il faut **iPadOS 27** au minimum.

## Le whiteboard

- Les éléments (formes, post-it, textes, flèches, sections, cartes) sont
  dessinés **sous** l'encre ; l'encre est toujours au-dessus.
- **L'encre écrite sur une forme lui appartient** : elle bouge avec elle.
- **Une seule sélection et un seul lasso** pour l'encre et les éléments,
  qui se ressemblent.
- **L'annulation est celle d'Atelier**, pour l'encre et les éléments
  ensemble (pas celle de PencilKit).

## Les gestes

| Geste | Effet |
|---|---|
| Pencil | écrit et dessine |
| Un doigt qui glisse | déplace la vue, même sur un élément |
| Deux doigts | zoom et déplacement |
| Toucher | sélectionne, ou désélectionne |
| Glisser ce qui est sélectionné | le déplace, avec son encre |
| Appui long sur le vide, puis glisser | lasso |
| Double toucher | menu de création |
| Toucher à deux doigts | annuler |
| Double toucher du Pencil | le réglage du système |

Depuis un **connecteur d'une forme sélectionnée** : la première fois, le
menu de création ; ensuite, une forme sœur comme la dernière créée, déjà
reliée. À affiner à l'usage.

## L'allure

- **Liquid Glass** seulement pour ce qui flotte (outils, pilules, menus) ;
  le whiteboard reste plat, dans le style d'Atelier.
- Les **dix couleurs** d'Atelier sont la palette d'encre par défaut.
- Un réglage **droitier / gaucher** inverse les barres flottantes.

## Thoughts

Une base de données de whiteboards brouillons où chaque idée arrive
d'abord, sans titre ni rangement ; le tri se fait plus tard. Sur l'iPad,
elle est proposée depuis un coin du whiteboard. Voir le
[glossaire](../../glossary.md).

## Le premier prototype

Un **workspace d'exemple** (quelques whiteboards en arbre, des formes,
des post-it, des flèches, une scène, de l'encre, quelques pages et une base
Thoughts), **sans synchronisation** pour commencer.

La synchronisation est venue ensuite
([ADR 0098](../../adr/0098-sync-on-the-ipad.md)) : le nom de l'espace, en
haut de la barre latérale, ouvre un menu avec « Join a workspace… ». On y
tape les 24 mots de l'espace de l'ordinateur ; il s'ajoute à côté de
l'espace d'exemple. Les deux appareils doivent être allumés, Atelier ouvert,
sur le même Wi-Fi.
