# Manipuler les blocs et le texte

> [Accueil](../../README.md) › [Produit](../README.fr.md) › [Fonctionnalités](README.fr.md)

- Annuler / rétablir (⌘Z et ⌘⇧Z)
- Couper, copier, coller un bloc ou une page
- ➕ Coller du contenu venu d'ailleurs (page web, Markdown, Notion) en le
  convertissant en blocs
- ✅ **Indenter avec Tab et ⇧Tab** (19 novembre 2026) : Tab range le bloc
  (avec ses enfants) sous celui du dessus ; ⇧Tab le remonte d'un niveau, et
  ses frères en dessous deviennent ses enfants, comme dans Notion. Entrée
  sur une puce vide indentée la remonte d'abord ; Retour arrière au début
  d'un paragraphe indenté aussi, avant de le fusionner.
- ✅ **Entrée au début d'un bloc** (19 novembre 2026) : le bloc entier
  (son type, ses enfants) descend d'une ligne, sous un nouveau paragraphe
  vide, et le curseur reste au début du bloc, comme dans Notion. Sur le titre,
  Entrée ajoute toujours un paragraphe en dessous. **Retour arrière** au
  début du bloc fait l'inverse : si le bloc du dessus est vide (et sans
  enfants), il disparaît et le bloc remonte en gardant son type.
- ✅ **⇧Entrée** (30 octobre 2026) : revient à la ligne **dans** le bloc de
  texte, sans créer de nouveau bloc (Entrée seule crée toujours un nouveau
  bloc)
- « Transformer en… » (Turn into)
- Commandes `/` et `@`
- 🚧 **Sélection de blocs et glisser-déposer**
  ([ADR 0010](../../adr/0010-block-selection.md)) : on sélectionne des blocs
  entiers (avec leurs enfants), puis on les supprime, duplique (⌘D), indente,
  transforme ou déplace, en les glissant par la poignée ⋮⋮. Les règles sont
  dans le core (19 novembre 2026) ; la sélection dans l'éditeur et le
  glisser-déposer arrivent ensuite.
- Menu contextuel (clic droit sur le bloc, ou sur la poignée à sa gauche) :
  supprimer, déplacer, dupliquer, modifier les propriétés du bloc
- Sélectionner un bloc et appuyer sur Retour arrière pour le supprimer
- Placeholders pour guider l'utilisateur (« Tapez / pour les commandes »)

**Mise en forme du texte**

- Gras, italique, souligné, barré
- Couleur du texte
- Surlignage du bloc
- Liens
