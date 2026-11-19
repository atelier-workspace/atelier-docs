# Bases de données

> [Accueil](../../README.md) › [Produit](../README.fr.md) › [Fonctionnalités](README.fr.md)

✅ Décidé le 17 novembre 2026 : voir l'[ADR 0008](../../adr/0008-databases.md).

## Le principe, comme dans Notion

- Une base de données est un **document** du workspace, comme une page : elle
  apparaît dans la barre latérale et peut être rangée dans une page.
- On définit des **propriétés** une seule fois, au niveau de la base. Elles
  sont alors disponibles dans **chaque page** de la base.
- **Chaque ligne est une vraie page** : on peut l'ouvrir et écrire dedans. Ses
  propriétés s'affichent en haut, au-dessus de son contenu.
- La propriété **Titre** (« Name ») est toujours là, en premier : c'est le
  titre de chaque page. On peut la renommer, pas la supprimer.
- La barre latérale montre les bases, pas leurs lignes (il peut y en avoir
  des milliers).

## Les types de propriétés

| Type | Réglages dans la base | Quand |
|---|---|---|
| Titre (« Name ») | — | ✅ Dès le départ |
| Text | — | ✅ Dès le départ |
| Number | Format d'affichage : entier, décimal (nombre de décimales), pourcentage, monnaie (€, $, £…). Le format ne change que l'affichage, jamais la valeur | ✅ Dès le départ |
| Select | Options (nom, couleur) | ✅ Dès le départ |
| Multi-select | Options (nom, couleur) | ✅ Dès le départ |
| Status | Options rangées en trois groupes : *To-do*, *In progress*, *Complete* | ✅ Dès le départ |
| Checkbox | — | ✅ Dès le départ |
| URL | — | ✅ Dès le départ |
| Email | — | ✅ Dès le départ |
| Phone | — | ✅ Dès le départ |
| Created time | Format de date. Lecture seule : c'est la date de création de la page | ✅ Dès le départ |
| Last edited time | Format de date. Lecture seule : mise à jour à chaque modification | ✅ Dès le départ |
| Date | Format de date (avec heure et date de fin possibles) | Plus tard, avec l'objet Date |
| Files | — | Plus tard, avec les médias chiffrés |
| Relation, rollup, formule | — | Plus tard : ils relient les bases entre elles |

- Renommer une propriété ou une option garde toutes les valeurs.
- Supprimer une propriété supprime ses valeurs dans toutes les pages (⌘Z
  ramène tout).
- Changer le type d'une propriété convertit ce qui peut l'être et vide le
  reste, après confirmation.

## Les vues

Chaque vue a un nom, un type, et ses propres colonnes visibles (ordre,
largeur), tris et filtres. Ordre de développement :

1. **Tableau** (comme la capture de Notion du 17 novembre 2026) ;
2. **Galerie** : des cartes en grille ;
3. **Board** : des colonnes par sélection ou statut (kanban) ;
4. les autres (liste, calendrier, chronologie) ensuite.

## Où apparaissent les bases

1. **En pleine page** d'abord, avec leurs vues en onglets ;
2. **dans une page** ensuite : un bloc qui affiche une vue d'une base, créée
   là ou déjà existante ailleurs (« vue liée »).

## Performances

- Ouvrir une base charge les valeurs de propriétés de toutes ses lignes en
  une fois (quelques Mo pour 10 000 lignes), triées et filtrées en
  quelques millisecondes.
- Le contenu d'une ligne (ses blocs) n'est chargé que si on l'ouvre.
- Le tableau ne dessine que les lignes visibles.

## Ressources

Voir les [ressources](../resources.fr.md) : l'aide de Notion sur les bases et
les vues.
