# Ne jamais rien perdre

> [Accueil](../../README.md) › [Produit](../README.fr.md) › [Fonctionnalités](README.fr.md)

- ✅ **Sauvegarde automatique à chaque modification**, sans bouton
  « Enregistrer »
- ✅ **Journal des modifications de chaque page** : on voit qui a modifié quoi
  et quand, sur chaque appareil (indispensable avec la synchro)
- ✅ **Historique des versions d'une page** : on peut revenir à une version
  précédente, comme l'historique de Google Docs. Il vient « gratuitement » du
  journal des modifications (technique CRDT, voir [§9](../storage-and-sync.fr.md))
- ✅ **Corbeille** (20 novembre 2026, [ADR 0011](../../adr/0011-trash.md)) :
  « Move to trash » dans le menu « … » d'une page (ou supprimer une ligne de
  base de données) l'y envoie avec ses sous-pages. L'entrée « Trash » en bas
  de la barre latérale ouvre la liste : ouvrir, restaurer (la page revient à
  la fin de son parent, ou au niveau principal s'il n'existe plus),
  supprimer pour de bon ou vider la corbeille, après confirmation. Une page
  de la corbeille s'ouvre avec un bandeau jaune pour la restaurer. Plus tard :
  effacement automatique après 30 jours
- ✅ **Supprimer un lien de sous-page** (24 novembre 2026) : sélectionner le
  lien d'une sous-page puis Retour arrière ou Suppr, ou « Delete » dans son
  menu (poignée ⋮⋮ ou clic droit), envoie la sous-page à la corbeille avec
  ses propres sous-pages, comme dans Notion. ⌘Z la remet
- ➕ **Sauvegarde complète** : exporter tout un workspace dans un fichier
  (chiffré), et le réimporter
- Export Markdown et HTML d'une page ou d'un workspace
- Chiffrement de toutes les pages stockées en local (voir [§8](../storage-and-sync.fr.md))
