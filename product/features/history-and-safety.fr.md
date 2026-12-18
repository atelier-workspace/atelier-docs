# Ne jamais rien perdre

> [Accueil](../../README.md) › [Produit](../README.fr.md) › [Fonctionnalités](README.fr.md)

- ✅ **Sauvegarde automatique à chaque modification**, sans bouton
  « Enregistrer »
- ✅ **Journal des modifications de chaque page** : on voit qui a modifié quoi
  et quand, sur chaque appareil (indispensable avec la synchro)
- ✅ **Historique des versions d'une page** (17 décembre 2026,
  [ADR 0079](../../adr/0079-page-history.md)) : on peut revenir à une version
  précédente, comme l'historique de Google Docs. Une version est une copie
  complète de la page, gardée quand une séance d'écriture se termine (5
  minutes d'inactivité, toutes les 30 minutes d'une longue séance, ou une
  grosse suppression). On garde tout ce qui a moins de 24 heures (50 au plus),
  puis la dernière de chaque jour pendant 30 jours, puis la dernière de
  chaque semaine pendant 6 mois, dans la limite de 20 Mo par page.
  **« Save a version… »** nomme l'état actuel : une version nommée n'est
  jamais effacée par ces limites. La fenêtre « Page history » (commande
  `OpenPageHistory`, que le bouton du menu « … » appellera) liste les
  versions avec le moment et l'auteur (vous, un import, un agent), montre
  celle qu'on choisit en lecture seule, et **« Restore this version »** la
  remet dans la page : l'état remplacé devient lui-même une version, et ⌘Z
  annule la restauration. Les sous-pages sont réconciliées (un lien vers une
  sous-page supprimée disparaît, une sous-page nouvelle reste liée à la fin).
  Pas encore : l'historique des bases de données (la base elle-même) et des
  whiteboards, la comparaison entre deux versions. L'historique complète les
  sauvegardes : celles-ci restent le filet en cas de désastre, et une
  prochaine modification pourra en garder moins
- ✅ **Corbeille** (20 novembre 2026, [ADR 0011](../../adr/0011-trash.md)) :
  « Move to Bin » dans le menu « … » d'une page (ou supprimer une ligne de
  base de données) l'y envoie avec ses sous-pages. L'entrée « Bin » en bas
  de la barre latérale ouvre la liste : ouvrir, restaurer (la page revient à
  la fin de son parent, ou au niveau principal s'il n'existe plus),
  supprimer pour de bon ou vider la corbeille, après confirmation. Une page
  de la corbeille s'ouvre avec un bandeau jaune pour la restaurer. Plus tard :
  effacement automatique après 30 jours
- ✅ **Supprimer un lien de sous-page** (24 novembre 2026) : sélectionner le
  lien d'une sous-page puis Retour arrière ou Suppr, ou « Delete » dans son
  menu (poignée ⋮⋮ ou clic droit), envoie la sous-page à la corbeille avec
  ses propres sous-pages, comme dans Notion. ⌘Z la remet
- ✅ **Sauvegardes automatiques** (29 novembre 2026,
  [ADR 0032](../../adr/0032-never-lose-anything.md)) : chaque jour, un
  fichier chiffré `Atelier 2026-11-29 14-30-05.atelierbackup` (une copie
  complète du workspace, images comprises) que la phrase de récupération
  ouvre sur n'importe quel ordinateur. Rangées dans
  `Atelier/backups/<id du workspace>/`, hors du dossier du workspace. On
  garde la plus récente de chacun des 7 derniers jours, des 4 dernières
  semaines et des 6 derniers mois. Settings › Backups : « Back up now »,
  les dernières sauvegardes avec « Restore… », « Restore from a file… »,
  « Show in Finder ». Restaurer redémarre l'app ; l'état d'avant est
  gardé comme sauvegarde « before restore », pour revenir en arrière.
  L'écran « Les pages de ce workspace manquent » propose aussi
  « Restore from a backup… »
- ✅ **Export Markdown et HTML** (29 novembre 2026, ADR 0032) : « Export… »
  dans le menu d'un document (avec tout ce qu'il contient), dans le menu
  des cartes d'un whiteboard, et « Export workspace… » dans Settings. Les
  bases de données donnent aussi un fichier CSV, les images et les
  fichiers sont déchiffrés dans `attachments/`, les mentions et les liens
  deviennent des liens relatifs. Compatible Obsidian. La fenêtre prévient
  que l'export n'est pas chiffré. La corbeille n'est jamais exportée
- Chiffrement de toutes les pages stockées en local (voir [§8](../storage-and-sync.fr.md))
