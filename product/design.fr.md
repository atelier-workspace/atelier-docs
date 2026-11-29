# Le design

> [Accueil](../README.md) › [Produit](README.fr.md)

✅ **Un entre-deux Notion / Craft :**

- de **Notion** : la densité, la structure, des tableaux sérieux, une
  hiérarchie sobre ;
- de **Craft** : la belle typographie, les espacements généreux dans le texte,
  le beau rendu des médias ;
- **pas** le côté « fluffy » de Craft : des animations uniquement
  fonctionnelles, sans effet décoratif. Exception choisie le 23 novembre
  2026 : la barre latérale flottante s'installe avec un très léger ressort
  ([ADR 0015](../adr/0015-sidebar-hidden-floating-pinned.md)) ;
- **le clavier d'abord** : chaque bouton affiche son raccourci au survol ;
- références d'inspiration : Arc, Notion, Airbnb, Craft.


## Spécifications visuelles

### Polices

| Usage | Police |
|---|---|
| Monospace (code) | **Lilex Nerd Font Mono** (OFL), intégrée à l'app depuis le 23 novembre 2026 |
| Serif | **Lora** (OFL), à l'essai dans l'app depuis le 23 novembre 2026 (Source Serif 4 reste embarquée tant que le choix n'est pas définitif) |
| Sans serif (interface et texte) | **San Francisco** sur macOS (la police du système, comme Notion ; Apple interdit de l'embarquer) et **Inter** (OFL, embarquée) sur Windows et Linux, décidé le 23 novembre 2026 après essais d'Instrument Sans et Hanken Grotesk, trop marquées pour de longs textes |

### Couleurs

❓ À définir (la palette actuelle du prototype est proche de Notion :
texte gris foncé chaud sur blanc, un accent bleu).

### Menus

✅ Un seul style pour tous les menus (maquette Figma « Menu », 24 novembre
2026) : 240 px de large, coins de 8 px, ombre douce, texte de 12 px en
Medium, lignes de 32 px avec une icône [Lucide](https://lucide.dev) de 16 px,
le raccourci à droite (⌘ sur macOS, Ctrl ailleurs), des séparateurs gris
clair entre les groupes. Le fond suit le matériau Figma
« Material/Light/Popover » (24 novembre 2026) : ce qui est sous le menu,
flouté de 20 px, derrière un blanc à 80 %. Comme GPUI ne sait pas flouter le
contenu de la fenêtre, le texte de la page est redessiné flou, à la manière de
la barre latérale flottante, mais sans sa teinte, son reflet ni son grain.
Un menu apparaît en fondu (120 ms) et ses boutons s'allument au survol comme
les pages de la barre latérale : tout de suite, puis ils s'éteignent en
160 ms. Une action pas encore disponible est affichée à 40 % (proposition
à valider). Un menu reste toujours dans la fenêtre, à 8 px de ses bords ;
un sous-menu (Turn into, Font) se colle à droite du menu, ou à gauche s'il
n'y a pas la place, et remonte pour ne jamais dépasser le bas. Le menu
texte (261 px, une grille de 2 × 5 boutons) suit le même style ; un style
actif s'y montre en bleu.

### Papier

✅ Réglages du matériau « Paper » repris du prototype le 23 novembre 2026 :
papier `#f1f4f5` teinté à 16 %, opacité de la barre flottante 70 %, flou 20,
grain 5 % (finesse 115, fibres 6 %), points du fond espacés de 18 px, texture
du fond 6 %.

La couleur du papier se choisit dans les Settings : Natural, **Ice** (par
défaut, `#dfe8ec` une fois teinté), Mist, Sage, Lilac, Blush, Sand, Slate.
Ce choix est une préférence **de l'appareil**, valable pour tous les espaces
([ADR 0016](../adr/0016-device-preferences.md)).

## L'icône de l'app

Provisoire (29 novembre 2026) : un « A » tracé à la main, sombre, sur un
carré arrondi clair au grain léger et à la grille de points, comme le fond
de l'app. Dessinée dans le Figma d'Atelier, exportée en PNG de 1024 px sur
la grille d'Apple (une forme d'environ 820 px, centrée, avec une marge
transparente). Les fichiers sont dans `atelier-desktop/assets/app-icon/`,
avec un README qui explique comment la changer. Elle n'apparaît que dans
l'app empaquetée (`.app` sur macOS, AppImage sous Linux) ; pas de `.ico`,
Windows n'étant plus visé pour l'instant.

