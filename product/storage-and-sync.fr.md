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
- **La clé** de déchiffrement vient de la phrase de récupération et reste dans
  le trousseau du système (Trousseau macOS, Secret Service sous Linux).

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
