# Paramètres

> [Accueil](../../README.md) › [Produit](../README.fr.md) › [Fonctionnalités](README.fr.md)

- ✅ **Écran Settings** (22 novembre 2026,
  [ADR 0014](../../adr/0014-dates-and-reminders.md)) : ⌘, ou l'entrée
  « Settings » au-dessus de la corbeille. Premier réglage : **l'heure par
  défaut des rappels** (8 h), pour les rappels sur une date sans heure. On
  tape une heure (`8am`, `7:30 pm`, `17:45`), Entrée applique, Échap ferme
- Version de l'app, notes de version et mise à jour. Décidé le 30 novembre
  2026 ([ADR 0038](../../adr/0038-updating-the-app.md)) : **mise à jour
  intégrée**, automatique par défaut (vérifiée, téléchargée, installée
  quand on quitte). Réglages : « Update automatically » (désactivé, l'app
  n'envoie plus aucune requête), le canal (Stable ou Release candidates),
  « Check now », « Restart to update ». Le choix sera aussi proposé à
  l'onboarding. Homebrew et Flathub viendront plus tard, mis à jour par
  eux-mêmes.
  - ✅ **Section « Linked images »** (17 décembre 2026,
    [ADR 0080](../../adr/0080-linked-images.md)) : « Load from the web »
    (activé par défaut ; désactivé, seules les copies enregistrées
    s'affichent et aucune requête n'est faite) et « Keep full-size
    copies » (désactivé par défaut). Choix de l'appareil, pas du workspace.
  - ✅ **Section « Updates »** (3 décembre 2026,
    [ADR 0038](../../adr/0038-updating-the-app.md)) : ce que fait la
    mise à jour (« Checking for updates… », « Downloading Atelier 0.2.0…
    40% », « Atelier 0.2.0 is ready. It is installed when you quit. »,
    avec un avertissement si elle prépare le workspace), « Restart to
    update », « What's new », « Check now », « Update automatically »
    (On/Off) et le canal (Stable / Release candidates). Une copie qui ne
    peut pas se mettre à jour (lancée depuis l'image disque, par exemple)
    le dit et propose « Download… ». Hors version officielle : « Updates
    are off in development builds. »
  - ✅ **En-tête des réglages** (14 décembre 2026) : en haut, le logo en
    grand, la version, l'état des mises à jour, « Check for updates » (ou
    « Restart to update », « Download… ») et « What's new », qui ouvre la
    page des notes de version du site. La section « Updates » ne garde que
    « Update automatically ». Un bouton « What's new » hors des réglages
    viendra plus tard.
  - ✅ **Section « About »** (3 décembre 2026,
    [ADR 0039](../../adr/0039-several-versions-of-atelier-and-one-workspace.md)) :
    la version de l'app (« · development build » hors version officielle),
    le format du workspace, et quelle version l'a créé et l'a mis à jour
    en dernier, quand, et depuis laquelle.
  - ✅ **Carte de notification après une mise à jour** (3 décembre 2026,
    [ADR 0038](../../adr/0038-updating-the-app.md)) : « Atelier was
    updated », « 0.1.0 → 0.2.0 », bouton « What's new » (notes de version
    sur GitHub en attendant le site). Elle part après 30 secondes, sauf
    si la souris est passée dessus : elle reste alors jusqu'à ce qu'on la
    ferme.
  - ✅ **Carte « Atelier 0.2.0 is ready »** (3 décembre 2026,
    [ADR 0038](../../adr/0038-updating-the-app.md)) : quand une mise à
    jour est téléchargée et vérifiée, une carte le dit une fois, « It is
    installed when you quit. » (et, si elle prépare le workspace, que les
    versions plus anciennes ne pourront plus le modifier), avec le bouton
    « Restart to update ». Mêmes règles que la carte d'après mise à jour.
- 🚧 **Accueil au premier lancement** (14 décembre 2026,
  [ADR 0065](../../adr/0065-first-launch-onboarding.md)) : une petite
  fenêtre de taille fixe (960 × 600), au-dessus des autres au lancement puis normale dès
  qu'on s'en sert, déplaçable par son bord supérieur, un écran à la fois.
  Faits : bienvenue, apparence (System/Light/Dark et teinte, appliqués en
  direct sur un aperçu et mémorisés), import (« Start fresh », Notion,
  Obsidian, AppFlowy ou Anytype : les fichiers sont vérifiés tout de suite,
  l'import démarre à l'ouverture de l'éditeur), puis la phrase de récupération en
  trois écrans : à quoi elle sert, les 24 mots (copie effacée du
  presse-papiers après 60 s, impression possible sous macOS), et 3 mots à retaper. Le workspace n'est créé
  qu'après cette vérification. À venir : mises à jour.
  La maquette est `design-protos/onboarding-proto.html`. La
  langue n'y sera qu'avec les traductions.
- Langue de l'interface
- Nom d'utilisateur (sert d'auteur des pages)
- ✅ **Teinte et apparence** (4 décembre 2026,
  [ADR 0044](../../adr/0044-a-flat-visual-system-with-tints-and-dark-mode.md)) :
  « Tint », sept pastilles rondes (Blue par défaut, Ink, Sage, Lilac,
  Blush, Sand, Carbon) qui teintent toute l'app aussitôt ; « Appearance »,
  System (par défaut, suit le Mac en direct), Light ou Dark. Les deux
  sont des préférences de l'appareil (`preferences.txt`,
  [ADR 0016](../../adr/0016-device-preferences.md)).
- ✅ **Teinte « System »** (5 décembre 2026,
  [ADR 0046](../../adr/0046-the-system-tint-follows-the-accent-colour.md)) :
  un choix « System », par défaut, avant les pastilles : la teinte la plus
  proche de la couleur d'accentuation du Mac (relue quand la fenêtre
  revient au premier plan). Sous Linux (GNOME 47 et plus, KDE), via le
  portail du bureau, de la même façon ; ailleurs : Blue.
- Gestion des workspaces (nom, couleur)
- Page d'accueil au lancement
- Gestion de la synchronisation
- ✅ **Liste des raccourcis clavier** (30 novembre 2026,
  [ADR 0033](../../adr/0033-command-registry-and-keyboard-layouts.md)) :
  « Keyboard shortcuts » dans Settings ou dans Cmd+K ouvre la liste de
  tous les raccourcis, par groupe, tels qu'on les tape sur son clavier
  (⌘: en AZERTY, Ctrl+: sous Linux). En lecture seule pour l'instant ;
  les raccourcis personnalisés (et leur import/export) viendront ensuite
- ✅ **Recherche dans les paramètres et dans les raccourcis** (9 décembre
  2026) : un champ en haut de Settings et de la liste des raccourcis ; chaque
  mot tapé doit commencer un mot du nom (ou du groupe), comme dans la palette
  Cmd+K. Dans Settings, chaque section se trouve aussi par d'autres mots
  (« dark », « notion », « remind »…). La liste des raccourcis a maintenant
  des sections « Writing », « Moving », « Selecting » et « Deleting », puis
  « Typing shortcuts » (les raccourcis Markdown, `/` et `@`) et « Mouse and
  trackpad » (les gestes de retour et d'avance, et depuis le 18 décembre
  2026 ceux qui déplacent et zooment un whiteboard)
- Notifications (son, mode silencieux…)

## Où vivent les paramètres

Décidé le 25 octobre 2026 : tous les paramètres et raccourcis dans un
fichier de configuration modifiable à la main, comme VS Code et Zed.

✅ **Revu le 22 novembre 2026** : un fichier à éditer à la main n'est pas
nécessaire. À la place :

- les paramètres se règlent dans l'écran **Settings** ;
- ils pourront être **importés et exportés** dans un fichier (JSON ou
  TOML, le plus pratique ; à concevoir, avec sa dépendance) ;
- deux niveaux, comme VS Code :
  - **les paramètres du workspace** (l'heure par défaut des rappels, et ce
    qui dépend des pages) vivent dans le workspace, avec ses pages, et le
    suivront quand la synchronisation arrivera ;
  - **les paramètres de l'app** (thème, langue, raccourcis…) n'ont pas
    besoin d'être chiffrés : un simple fichier de l'app suffira, quand le
    premier arrivera ;
- les raccourcis restent modifiables, depuis l'écran Settings.
