# La qualité de l'app elle-même

> [Accueil](../../README.md) › [Produit](../README.fr.md) › [Fonctionnalités](README.fr.md)

- ➕ **Versions de l'app numérotées** (`1.4.2` : majeure, mineure, correctif)
  avec un journal des changements lisible, pour chaque dépôt
- ➕ **Format des données versionné** : quand le format change entre deux
  versions, les anciennes pages sont converties automatiquement (migrations).
  Seulement à partir de la première release : avant, un workspace d'un
  ancien prototype est refusé et on en recrée un
  ([ADR 0009](../../adr/0009-no-migrations-before-first-release.md))
- ➕ **Accessibilité** : navigation complète au clavier, compatibilité avec les
  lecteurs d'écran (VoiceOver, Orca), contrastes suffisants
- ➕ **Récupération après plantage** : aucune frappe perdue si l'app se ferme
  brutalement
