# Atelier : le produit

> [Accueil](../README.md)

> Tout ce qu'on a décidé ensemble sur le produit, en français, pour
> qu'Alexandre puisse s'y référer à tout moment. Atelier s'appelait
> « Brain2 » avant le 25 octobre 2026.

**Légende**

| Signe | Sens |
|---|---|
| ✅ | Décidé |
| 🔍 | À valider (on teste ou on en discute) |
| ❓ | Question ouverte |
| 🔥 | À implémenter en premier |
| ➕ | Ajouté par Claude, **à valider par Alexandre** |

## L'idée en une phrase

Un outil de **pages et de bases de données à la Notion**, avec la **finition
de Craft**, **libre**, **natif**, qui **fonctionne entièrement en local**, et
qui **appartient à ses utilisateurs**.

## Pour qui

- ✅ **Des individus**, pas des entreprises. C'est ce qui nous distingue
  d'AppFlowy, jugé trop « business first ».
- ✅ Le partage reste ponctuel : une ou deux pages en lecture seule.
- ✅ Pas de collaboration en temps réel à plusieurs (hors périmètre pour
  l'instant).

## Les principes non négociables

| Principe | Ce que ça veut dire concrètement |
|---|---|
| ✅ **100 % open source** | Tout le code est public. Licence à choisir (❓ AGPL ou plus permissive). |
| ✅ **Natif** | Pas d'Électron, pas de page web déguisée. Démarrage instantané, peu de mémoire. |
| ✅ **Local-first** | L'app est complète sans compte ni serveur. La synchro est une option en plus. |
| ✅ **Chiffré** | Tout est chiffré sur l'appareil, y compris pendant la synchro. |
| ✅ **Rien ne se perd** | Sauvegarde automatique, historique des pages, corbeille. On peut toujours revenir en arrière. |
| ✅ **La performance fait partie du design** | Une interaction qui rame est un bug d'interface. |
| ✅ **Livrée en anglais d'abord** | L'interface est en anglais ; le français et les autres langues viendront ensuite. |

## Fait par un humain, avec l'aide de Claude

✅ Atelier est développé avec l'aide de Claude, l'IA d'Anthropic, pour la
partie technique (le code Rust) : pour tirer le meilleur parti de la
technologie et garder un développement vif. La conception et le design
restent faits par un humain autant que possible.

Alexandre, concepteur et architecte du projet, reste toujours disponible
pour discuter de l'app : sa direction, ses problèmes et ses évolutions.

## Plateformes

1. ✅ macOS
2. ✅ Linux (Wayland, GNOME, Arch…)
3. ✅ Application compagnon iOS / Android, en v2
4. ➕ Windows : retiré des plateformes visées le 29 novembre 2026, il
   revient en « gros plus » ([§ gros plus](features/big-pluses.fr.md))

## Les pages du produit

- [Le glossaire](../glossary.md) : les mots de l'app, en anglais avec leur
  équivalent français (document, page, base de données, whiteboard,
  bloc-page, bloc de vue, carte, corbeille « Bin »…)

- [Le design](design.fr.md) : entre Notion et Craft, polices, couleurs
- [Les fonctionnalités](features/README.fr.md) : essentielles, gros plus, v2
- [Stockage et synchronisation](storage-and-sync.fr.md)
- [Choix techniques et organisation](technical-choices.fr.md)
- [Où on en est](status.fr.md) : avancement, ce qui reste pour la v0, retours de test
- [Questions ouvertes](open-questions.fr.md)
- [Ressources](resources.fr.md)
