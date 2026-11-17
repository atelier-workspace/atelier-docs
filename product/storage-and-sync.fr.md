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
- **Une clé, plusieurs serrures** (décidé le 17 novembre 2026, [ADR 0007](../adr/0007-saving-pages.md)) :
  le workspace est chiffré avec une seule clé, rangée plusieurs fois dans des
  « enveloppes » qui s'ouvrent chacune d'une façon différente :
  - **🔒 l'ordinateur**, tous les jours : **Touch ID ou le mot de passe du
    Mac**, comme pour Bitwarden (Secret Service sous Linux, Windows Hello
    sous Windows) ;
  - **📝 la phrase de récupération** de 24 mots, affichée une fois à la
    création : on la range dans un ou plusieurs gestionnaires de mots de
    passe (Apple Mots de passe, Bitwarden, 1Password…) ou sur papier. Elle
    sert sur un autre ordinateur, après une réinstallation, ou pour ouvrir
    une sauvegarde ;
  - **🔑 des passkeys** (plus tard, en option) : une par gestionnaire, pour
    déverrouiller sans taper la phrase.

  Ajouter ou retirer une serrure ne rechiffre rien. Touch ID demande une app
  signée par Apple : en attendant, la clé est dans le Trousseau sans Touch ID.

### Sauvegarder et déplacer un workspace

- Un workspace est **un simple dossier**, qu'on peut copier, déplacer ou
  sauvegarder à la main, sans l'app (sur Mac :
  `~/Library/Application Support/Atelier/workspaces/`). Time Machine le
  sauvegarde automatiquement. Le copier de préférence app fermée.
- **Ouvrir une copie** sur un autre ordinateur : l'app demande la phrase de
  récupération (ou une passkey).
- Un menu **« Afficher dans le Finder »** ouvre ce dossier, caché par défaut.
- Plus tard : **« Exporter une sauvegarde »** (un seul fichier chiffré,
  ouvrable partout avec la phrase), puis les exports dans d'autres formats
  (Markdown avec images, HTML, PDF, JSON).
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
  « CRDT »). C'est ce même journal qui donne l'historique des pages ([§6.7](features/history-and-safety.fr.md)).
- ✅ Les moyens de transport sont **interchangeables et cumulables**.
- ✅ Un nouvel appareil se connecte par **QR code** ou avec la **phrase de
  récupération**.

### Les moyens de transport prévus

| Transport | Pour qui | Remarque |
|---|---|---|
| Dossier cloud (iCloud, Google Drive, Dropbox, Syncthing) | Tout le monde | Le plus simple, à faire en premier |
| Stockage S3 / WebDAV (Nextcloud, NAS, B2…) | Utilisateurs à l'aise | Quelques centimes par mois |
| « Boîte aux lettres » maison sur un Raspberry Pi | Ceux qui auto-hébergent | Un seul petit programme à lancer |
| Pair-à-pair sur le réseau local | Tout le monde, automatique | Appareils allumés en même temps |
| ⭐ **Pair-à-pair via Internet** (iroh) | Tout le monde | **Jugé très important par Alexandre** |
| Échange manuel (fichier chiffré, AirDrop, clé USB) | Secours | — |
| ❓ Boîte aux lettres hébergée par le projet, payante | Financement | À décider plus tard |

**Ordre de développement :** local seul → dossier cloud → S3/WebDAV → boîte
aux lettres → pair-à-pair (réseau local, puis Internet).

### Les limites assumées

- Sur mobile, il faut un transport toujours disponible : le pair-à-pair seul
  ne suffit pas.
- Le service de stockage voit le nombre et la taille des fichiers, pas leur
  contenu.
- **Perdre tous ses appareils et sa phrase de récupération, c'est perdre ses
  données.** Le parcours de sauvegarde des clés devra être très soigné.
