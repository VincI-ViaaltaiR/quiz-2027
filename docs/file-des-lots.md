# File des lots

La liste des lots à traiter, dans l'ordre. **Une session = un lot**, voir docs/chaine-agents.md.
L'éditeur ouvre une nouvelle session dans ce dossier et colle le message d'ouverture (plus bas),
avec le premier lot « à faire » de la file. En fin de session, l'orchestrateur met à jour cette
file : statut du lot, date, nombre de fiches livrées.

## Périmètre (décidé le 05/12/2026)

- **Qui** : les candidats **officiellement déclarés** ET soutenus par un parti **représenté au
  Parlement** (Assemblée nationale, Sénat ou Parlement européen). On complète en mars 2027 avec
  la liste officielle du Conseil constitutionnel.
- **Quoi** : uniquement le programme présidentiel 2027 publié sur le **site officiel** du candidat
  ou du parti ; le document le plus récent, et tous ses documents utiles (livre, plans thématiques).
- **Programme pas encore publié** : on attend. Le parti figure dans `partis.json` avec
  `"documents": []` (ses noms sont ainsi masqués aux agents) ; le site l'affiche comme
  « programme pas encore publié ».

## Candidats retenus

À remplir lors de la session d'inventaire (étape 2 du plan). Une ligne par candidat :

| id | Candidat | Parti(s) de soutien | Représentation | Programme 2027 (URL officielle) | Publié le | Vérifié le |
| --- | --- | --- | --- | --- | --- | --- |
| `lfi` | Jean-Luc Mélenchon | La France insoumise | AN, PE | voir `partis.json` (plan santé + livre) | 2026-11 | à l'inventaire |

Chaque mois (et dès qu'une parution est annoncée) : revérifier la colonne « Programme 2027 »
des candidats sans programme. La veille hebdomadaire ne voit que les documents **déjà** traités.

## File

Statuts : `à faire` → `en cours` → `livré` (fiches dans data/, attendent l'éditeur) → `validé`.
Thèmes : economie, travail, sante, education, ecologie, securite, immigration, institutions, europe.

| # | Lot (dossier `travail/…`) | Parti | Thème | Documents (titres dans partis.json) | Statut | Date | Fiches livrées |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `lfi-sante` (pilote) | lfi | sante | Plan santé ; Livre, partie 4, ch. 4 | à faire | | |

Après le pilote et le bilan avec l'éditeur, on ajoute ici les autres thèmes de `lfi`, puis
les lots des autres candidats, à mesure que leurs programmes paraissent.

## Message d'ouverture (à coller dans une nouvelle session)

```text
Lot n° <#> de docs/file-des-lots.md : <dossier>, parti <id>, thème <theme>.
Suis docs/chaine-agents.md à la lettre, de l'étape 1 à « Fin du lot » (livrer).
Avant l'étape 1 : vérifie que les documents du lot sont bien déclarés dans data/partis.json.
N'utilise que integrer / retour / livrer pour modifier les fiches.
Arrête-toi et demande-moi si : un document est inaccessible, un agent échoue 3 fois de suite
à la même étape, ou une fiche demande un jugement que la procédure ne tranche pas.
En fin de session : mets à jour la ligne du lot dans la file, et donne-moi le récap
(fiches livrées, retours, sources écartées, points à relire en priorité).
```
