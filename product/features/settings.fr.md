# Paramètres

> [Accueil](../../README.md) › [Produit](../README.fr.md) › [Fonctionnalités](README.fr.md)

- Version de l'app, notes de version et mise à jour
  (❓ mise à jour intégrée, ou via un gestionnaire de paquets ?)
- Langue de l'interface
- Nom d'utilisateur (sert d'auteur des pages)
- Thème : clair, sombre ou système
- Gestion des workspaces (nom, couleur)
- Page d'accueil au lancement
- Gestion de la synchronisation
- Liste des raccourcis clavier
- Notifications (son, mode silencieux…)

## Paramètres et raccourcis dans un fichier de configuration

✅ Décidé le 25 octobre 2026, sur le modèle de VS Code et Zed :

- tous les paramètres et **tous les raccourcis clavier** sont dans un fichier
  de configuration lisible et modifiable à la main ;
- l'écran **Paramètres** de l'app reflète ce fichier : modifier un paramètre
  dans l'app modifie le fichier, et modifier le fichier met l'app à jour ;
- on peut **ajouter et modifier des raccourcis** dans ce fichier.

Format, emplacement et rechargement à chaud : à concevoir (ADR à venir).
