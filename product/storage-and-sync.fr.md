# Stockage et synchronisation

> [Accueil](../README.md) › [Produit](README.fr.md)

## Stockage local et chiffrement

✅ **Décidé le 25 octobre 2026** : voir l'[ADR 0003](../adr/0003-encrypted-local-database.md).

- **Une base de données locale chiffrée par workspace** : un seul fichier
  SQLite, entièrement chiffré (SQLCipher). Sans la clé, le fichier est
  illisible ; avec la clé, l'app l'interroge normalement.
- **Deux niveaux d'information** :
  - les **métadonnées** de chaque page (titre, emoji, parent, tags, dates) :
    légères, toujours disponibles, pour afficher la barre latérale, filtrer par
    tag, trier par date ;
  - le **contenu** de chaque page (ses blocs) : chargé seulement quand on ouvre
    la page.
- **Les médias** (images, vidéos, audio) ne vont pas dans la base : ce sont des
  fichiers chiffrés rangés à côté.
- **La recherche** utilise un index plein texte rangé dans la même base, donc
  chiffré lui aussi.
- **Une clé, plusieurs façons de l'ouvrir** (décidé le 17 novembre 2026, [ADR 0007](../adr/0007-saving-pages.md)) :
  le workspace est chiffré avec une seule clé, **calculée à partir de la
  phrase de récupération** : la phrase seule ouvre toujours le workspace,
  même si tout le reste du dossier est perdu. On l'ouvre :
  - **🔒 avec l'ordinateur**, tous les jours : **Touch ID ou le mot de passe
    du Mac**, qui gardent une copie de la clé dans le Trousseau (Secret
    Service sous Linux, Windows Hello sous Windows) ;
  - **📝 avec la phrase de récupération** de 24 mots, affichée une fois à la
    création : on la range dans un ou plusieurs gestionnaires de mots de
    passe (Apple Mots de passe, Bitwarden, 1Password…) ou sur papier. Elle
    sert sur un autre ordinateur, après une réinstallation, si le fichier
    `keys` est perdu, ou pour ouvrir une sauvegarde ;
  - **🔑 avec des passkeys** (plus tard, en option) : une par gestionnaire,
    pour déverrouiller sans taper la phrase.

  Le fichier `keys` ne contient jamais la clé : seulement l'identifiant du
  workspace et une « empreinte » de la clé, qui permet de reconnaître tout
  de suite une mauvaise phrase. Touch ID demande une app signée par Apple :
  en attendant, la clé est dans le Trousseau sans Touch ID.
- **Chaque état du dossier a son écran clair**, et l'app ne crée, ne
  remplace ni ne supprime jamais rien sans qu'on le demande :
  - fichier `keys` manquant : la phrase rouvre le workspace et réécrit le
    fichier ;
  - pages (`workspace.db`) manquantes : rien n'est touché ; on peut ouvrir
    le dossier dans le Finder, quitter, ou repartir d'un workspace vide
    (avec confirmation, **la phrase reste la même**) ;
  - pages d'un autre workspace dans le dossier : message, bouton Finder,
    rien n'est touché.
- ✅ **En place depuis le 17 novembre 2026** : le fichier du workspace est
  illisible sans la clé. Au premier lancement, l'app affiche la phrase une
  seule fois (depuis le 14 décembre 2026, le workspace n'est écrit qu'une
  fois la phrase confirmée, [ADR 0065](../adr/0065-first-launch-onboarding.md)) ; sur un autre ordinateur, elle la demande. Un workspace
  enregistré avant le chiffrement est chiffré automatiquement, sans rien
  perdre. Pendant le développement, macOS peut demander le mot de passe du
  Mac pour le Trousseau après chaque recompilation (l'app n'est pas encore
  signée).

### Une seule app par workspace

✅ **Décidé le 17 novembre 2026** ([ADR 0007](../adr/0007-saving-pages.md)).

- Deux exemplaires de l'app ouverts sur le même workspace auraient chacun
  leurs pages en mémoire : le dernier à enregistrer effacerait sans
  prévenir les modifications de l'autre.
- **Un verrou l'empêche** : l'app verrouille un petit fichier du dossier du
  workspace en l'ouvrant. Un deuxième exemplaire voit le verrou et affiche
  « Ce workspace est déjà ouvert dans une autre fenêtre ». Le système retire
  le verrou si l'app plante : pas de verrou fantôme.
- **La façon normale de voir plusieurs pages, ce sont les onglets** (et plus
  tard plusieurs fenêtres), dans une seule app qui partage le même workspace
  en mémoire : toujours à jour, rien à synchroniser.
- **Plusieurs appareils** (Mac, iPhone…) : c'est la synchronisation, plus
  bas, qui fusionne les modifications.

### Les autres documents : whiteboards et bases de données

- La liste des documents a une colonne « type » (page, base de données ou
  whiteboard), et tous les documents partagent le même genre
  d'identifiant. Un whiteboard est
  rangé, imbriqué, supprimé et annulé comme une page.
- Le contenu est enregistré **en octets** (pas en texte), dans un format
  versionné propre à chaque type de document. Le texte en clair ne sert
  qu'aux titres (barre latérale, tris) et à l'index de recherche (FTS5,
  29 novembre 2026, [ADR 0027](../adr/0027-searching-content.md)).
- **Un whiteboard sera enregistré par tuiles** (des carrés du canevas)
  quand il aura des traits : ajouter un trait ne réécrira que sa tuile.
  Aujourd'hui, le squelette du whiteboard (ses cartes) est enregistré d'un
  bloc, comme une page ([ADR 0025](../adr/0025-whiteboard-skeleton.md)).
- Les images et fichiers sont rangés **dans la base chiffrée** (table
  `assets`, [ADR 0017](../adr/0017-page-icons-and-covers.md)), et non dans
  un dossier `media/` comme prévu au départ.

### Sauvegarder et déplacer un workspace

- Un workspace est **un simple dossier**, qu'on peut copier, déplacer ou
  sauvegarder à la main, sans l'app (sur Mac :
  `~/Library/Application Support/Atelier/workspaces/`). Time Machine le
  sauvegarde automatiquement. Le copier de préférence app fermée.
- **Ouvrir une copie** sur un autre ordinateur : l'app demande la phrase de
  récupération (ou une passkey).
- Un menu **« Afficher dans le Finder »** ouvre ce dossier, caché par défaut.
- ✅ **Sauvegardes automatiques** (29 novembre 2026,
  [ADR 0032](../adr/0032-never-lose-anything.md)) : un seul fichier
  chiffré par sauvegarde, ouvrable partout avec la phrase, fait chaque
  jour et gardé 6 mois au plus, plus une restauration. Exports Markdown
  (bases en CSV) et HTML. Plus tard : PDF, JSON, choisir le dossier des
  sauvegardes, ouvrir une sauvegarde au premier lancement sur un nouvel
  ordinateur (en attendant : la renommer `workspace.db` dans le dossier
  d'un workspace).
- Ne pas mettre ce dossier dans iCloud Drive ou Dropbox pendant que l'app
  l'utilise : la synchronisation est faite pour ça.
- ❓ Choisir l'emplacement du workspace (comme un coffre Obsidian) : à voir.

### L'enregistrement automatique

✅ **Décidé le 17 novembre 2026** : voir l'[ADR 0007](../adr/0007-saving-pages.md).

- Il n'y a **pas de bouton « Enregistrer »** : l'app enregistre toute seule
  les pages modifiées **1 seconde après la dernière frappe**, puis quand on
  change de page et quand on quitte.
- Chaque enregistrement est une **transaction** : soit tout est écrit, soit
  rien. Le fichier n'est jamais à moitié écrit.
- En cas de plantage, on perd **au plus la dernière seconde** de frappe.
  Si on tape sans aucune pause, l'app enregistre quand même **au moins
  toutes les 5 secondes**.
- ✅ **En place depuis le 17 novembre 2026.** Le workspace est rangé dans
  `~/Library/Application Support/Atelier/workspaces/` sur Mac. Pour essayer
  sans toucher à ses vraies notes : `cargo run -- --workspace <dossier>`.
- Le **chiffrement** est fait par la base elle-même (SQLCipher), au moment
  où elle écrit sur le disque : rien de lisible n'arrive jamais dans le
  fichier. Dans l'app ouverte, les pages sont en clair en mémoire, comme
  dans toutes les apps chiffrées.
- **Au premier lancement**, l'app crée un workspace avec les pages de
  bienvenue ; aux lancements suivants, elle rouvre ce même workspace, avec
  tout ce qu'on y a écrit.

## La synchronisation

### Le principe

- ✅ L'app est complète **sans aucune synchro**.
- ✅ Tout est chiffré **sur l'appareil** : les moyens de transport ne
  transportent que des paquets illisibles.
- ✅ Chaque appareil écrit **dans son propre journal** de modifications. Il n'y
  a donc jamais de conflit de fichiers, et c'est l'app qui fusionne (technique
  « CRDT »).
- ✅ **La fusion se fait par bloc** (décidé le 17 décembre 2026,
  [ADR 0081](../adr/0081-sync-first-choices.md)) : si deux appareils
  modifient deux blocs différents d'une page, les deux modifications sont
  gardées ; s'ils modifient le même bloc en même temps, une seule version
  entière du bloc gagne, la même partout. Pas de fusion lettre par lettre
  pour l'instant.
- ✅ **L'historique des pages reste local** à chaque appareil
  ([§6.7](features/history-and-safety.fr.md)) et sert de filet : quand une
  fusion remplace une modification de cet appareil, la page est d'abord
  archivée en version.
- ✅ **Du contenu peut rester sur un seul appareil** : un bloc, une page,
  une base de données ou un whiteboard peut ne pas synchroniser son
  contenu. Le réglage lui-même est synchronisé, pas le contenu : les autres
  appareils savent qu'il existe et qu'il est gardé ailleurs.
  Le titre d'un document local n'est pas synchronisé, et ses favoris non
  plus.
- ✅ **Le moteur est Loro** (17 décembre 2026,
  [ADR 0082](../adr/0082-storing-documents-in-loro.md)), choisi contre
  Automerge après un prototype : plus rapide à l'ouverture, et il sait
  déplacer un bloc sans le dupliquer. Chaque document a son propre
  document Loro ; tout est séparé par workspace.
- ✅ **Les rappels** sonnent sur chaque appareil allumé, mais un rappel
  traité sur un appareil (notification cliquée ou fermée, rappel modifié
  pendant qu'il sonne, document ouvert) ne sonne plus ailleurs. Un
  appareil qui était éteint se synchronise avant de sonner ce qu'il a
  manqué.
- ✅ **Le premier transport : le réseau local** (17 décembre 2026,
  [ADR 0083](../adr/0083-sync-on-the-local-network.md)). Les appareils se
  trouvent tout seuls sur le même réseau, sans serveur, et se
  synchronisent automatiquement ; un interrupteur dans Réglages › Sync
  coupe la synchro. Un nouvel appareil rejoint l'atelier en demandant à un
  appareil proche (code à six chiffres,
  [ADR 0105](../adr/0105-pairing-a-device-on-the-local-network.md)) ou avec
  la phrase de récupération. Un inconnu sur le même Wi-Fi voit seulement
  qu'un appareil Atelier est là.
- ✅ **Un seul atelier pour tous ses appareils**
  ([ADR 0110](../adr/0110-one-atelier-across-devices.md)) : une phrase, une
  liste d'appareils, tous les workspaces.
  - Un nouveau workspace arrive tout seul sur les autres appareils.
    « Offload » libère sa place ici, si un autre appareil connecté l'a en
    entier ; « Download » le ramène. « Delete » le supprime partout, avec
    30 jours pour le restaurer.
  - Un appareil retiré garde ce qu'il a, et peut redemander à
    synchroniser : ses changements sont alors fusionnés.
  - Un appareil qui a déjà des workspaces les apporte dans l'atelier qu'il
    rejoint.
  - Réglages › Encryption : revoir la phrase (après Touch ID ou le mot de
    passe), la vérifier, ou en changer. Les autres appareils reçoivent la
    nouvelle quand ils se croisent ; un appareil retiré ne la reçoit pas.
- ✅ Les moyens de transport sont **interchangeables et cumulables**.
- ✅ Un **QR code** viendra peut-être compléter la demande et la phrase.

### Les moyens de transport prévus

| Transport | Pour qui | Remarque |
|---|---|---|
| Dossier cloud (Dropbox, Google Drive, Proton Drive, iCloud, Syncthing) | Tout le monde | **En deuxième** |
| Stockage S3 / WebDAV (Nextcloud, NAS, B2…) | Utilisateurs à l'aise | Quelques centimes par mois |
| « Boîte aux lettres » maison sur un Raspberry Pi | Ceux qui auto-hébergent | Un seul petit programme à lancer |
| Pair-à-pair sur le réseau local | Tout le monde, automatique | **En premier.** Appareils allumés en même temps |
| ⭐ **Pair-à-pair via Internet** (iroh) | Tout le monde | **Jugé très important par Alexandre** |
| Échange manuel (fichier chiffré, AirDrop, clé USB) | Secours | — |
| ❓ Boîte aux lettres hébergée par le projet, payante | Financement | À décider plus tard |

**Ordre de développement** (revu le 17 décembre 2026,
[ADR 0081](../adr/0081-sync-first-choices.md)) : local seul → **pair-à-pair
sur le réseau local** → **dossier cloud** → S3/WebDAV → boîte aux lettres →
pair-à-pair via Internet.

### Les limites assumées

- Sur mobile, il faut un transport toujours disponible : le pair-à-pair seul
  ne suffit pas.
- Le service de stockage voit le nombre et la taille des fichiers, pas leur
  contenu.
- **Perdre tous ses appareils et sa phrase de récupération, c'est perdre ses
  données.** Le parcours de sauvegarde des clés devra être très soigné.
