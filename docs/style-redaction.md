# Style des textes visibles par le visiteur

Règle décidée le 05/12/2026 : **tous les textes que lit le visiteur doivent sonner humain**,
c'est-à-dire écrits par une personne pour une personne, pas par une administration ni par une
machine. Cela vaut pour l'interface (HTML, messages du JS), la méthodologie, et les textes
produits par la chaîne d'agents (propositions neutres, explications).

## Humain ne veut pas dire engagé

La neutralité passe avant le style. « Humaniser » ne donne pas le droit d'ajouter de la
chaleur, de l'enthousiasme ou un jugement : on change la *forme* (mots, longueur, rythme),
jamais le *fond* (sens, chiffres, portée de la mesure).

## Les règles

1. **Mots de tous les jours.** « Rembourser les lunettes » plutôt que « assurer la prise en
   charge des dispositifs d'optique ». Un terme technique reste permis quand il n'a pas
   d'équivalent courant, mais il est expliqué en quelques mots.
2. **Phrases courtes.** Une idée par phrase, 25 mots au plus en général.
3. **Sigles développés** à la première apparition (« l'Assurance maladie (CNAM) »), sauf les
   très connus (TVA, SMIC).
4. **Voix active, sujet clair.** « L'État paie » plutôt que « une prise en charge serait assurée ».
5. **Pas de tics de machine** : pas de « il convient de noter », « dans un souci de »,
   « en effet » en début de phrase, ni d'énumération systématique en trois points,
   de deux-points en cascade ou de formules creuses (« un enjeu majeur »).
6. **Vouvoiement** quand on s'adresse au visiteur ; sinon, tournure impersonnelle simple.
7. **Relire à voix haute** : si une phrase ne se dit pas naturellement, la réécrire.

## Où ces règles s'appliquent

- `index.html`, `methodologie.html`, les messages des fichiers `js/` : l'éditeur et Claude
  les appliquent directement.
- Agents **neutraliseur** (étape 2) et **rédacteur** (étape 5) : les règles sont recopiées
  dans leur fichier, car ces agents n'ont aucun accès au disque et ne peuvent pas lire ce
  document. **Toute modification ici doit donc être reportée dans ces deux agents.**
