# File des lots

La liste des lots à traiter, dans l'ordre. **Une session = un lot**, voir docs/chaine-agents.md.
L'éditeur ouvre une nouvelle session dans ce dossier et colle le message d'ouverture (plus bas),
avec le premier lot « à faire » de la file. En fin de session, l'orchestrateur suit la
« Clôture d'une session » (en bas de ce document).

## Plan d'ensemble (décidé le 05/12/2026)

| # | Étape | Statut |
| --- | --- | --- |
| 1 | Fiabiliser la chaîne : `integrer` / `retour` / `livrer`, plusieurs documents par parti, affichage « programme non publié » | fait le 05/12/2026 |
| 2 | Inventaire des candidats (tableau ci-dessous), avec URL officielles et alias proposés | fait le 05/12/2026 (validé par l'éditeur, intégré à `partis.json`) |
| 3 | Pilote `lfi-sante`, puis bilan des questions du § 3 de docs/pilote-lot4.md avec l'éditeur | en pause : étapes 1-5 faites sur les 146 fiches, étapes 6-7 : paquets 1-4 sur 6 (06/12/2026). Arrêté après deux points d'étape (procédé jugé trop lent) : voir 3 bis |
| 3 bis | Appliquer les décisions du 06/12/2026 (§ 10 de travail/point-projet-2026-12-06-bis.md) : tirage de 5 mesures par parti et par thème, sources « fait » / « avis », explication sobre sans source, consignes du rédacteur, deux tours au maximum | fait le 06/12/2026 (docs, agents, `chaine.py`, `regles.py`, `valider.py`, méthodologie, `main.js`) |
| 3 ter | Reprise du pilote avec la nouvelle méthode : `tirer`, puis étape 5 refaite sur les 5 fiches tirées, étapes 6 à 8, `livrer` (premier `data/tirages.json`) | fait le 06/12/2026 : 5/5 fiches livrées (san-026, 100, 129, 171, 174), `data/tirages.json` publié ; relecture éditeur à faire (journal du lot). Correctif `masquer` (fiches en retour) fait le même jour |
| 3 quater | Écran « tout voir » (mesures non tirées : citation + lien, depuis `data/tirages.json`) et contrôle de ce fichier par `valider.py` | **prochaine session** (le tirage du pilote est publié) |
| 4 | Extension : un lot par session, depuis la file (chaque lot : étape 1, `tirer`, étapes 2 à 8 sur 5 fiches) | à faire |
| 5 | Mars 2027 : liste du Conseil constitutionnel, retrait des partis fictifs avant mise en ligne | à faire |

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

Inventaire du 05/12/2026 (étape 2 du plan). Règles appliquées, décidées avec l'éditeur ce jour-là :

- **Représenté au Parlement** = critère strict, vérifiable sur texte officiel : parti présent dans
  l'annexe II du décret n° 2026-149 du 3 mars 2026 (JO du 4 mars 2026 ; députés et sénateurs
  rattachés), ou parti national affiché pour un député européen sur europarl.europa.eu.
  Conséquence : Delphine Batho (Génération écologie) et David Lisnard (Nouvelle Énergie) sont
  écartés jusqu'à la liste du Conseil constitutionnel (mars 2027).
- **Programme partiel** : on déclare tout ce qui est publié sur le site officiel pour 2027
  (livre, plans, chapitres, livrets) ; la veille repère les ajouts.
- **Repérage** des candidatures via la liste franceinfo au 03/12/2026 (37 déclarés), puis chaque
  ligne retenue est vérifiée sur un site officiel. Rien n'est noté sans vérification ; les
  réserves sont écrites en clair.

Abréviations : AN = Assemblée nationale, S = Sénat, PE = Parlement européen ; les nombres
d'élus viennent de l'annexe II du décret (AN/S).

| id | Candidat | Parti(s) de soutien | Représentation | Programme 2027 (URL officielle) | Publié le | Vérifié le |
| --- | --- | --- | --- | --- | --- | --- |
| `lfi` | Jean-Luc Mélenchon | La France insoumise | AN 68 | melenchon2027.fr/programme/ : livre « L'Avenir en commun », 6e éd. 2027, et 9 plans thématiques | livre non daté ; plans mer et féminisme 25/11/2026 ; autres non datés | 2026-12-05 |
| `rn` | Marine Le Pen | Rassemblement national | AN 123, S 3 | aucun programme 2027 trouvé : mlafrance.fr est le site de **2022** | — | 2026-12-05 (*) |
| `renaissance` | Gabriel Attal | Renaissance | AN/S via « Ensemble ! » (122/18) ; PE (V. Hayer) | attalpresident.fr/programme : « en construction, complété au fil de la campagne », 173 mesures | MAJ 27/11/2026 ; candidature 22/05/2026 | 2026-12-05 |
| `horizons` | Édouard Philippe | Horizons | AN 34, S 21 | edouardphilippe.fr/programme : 18 chapitres, « s'écrit tout au long de la campagne » ; livret vol. 1 derrière formulaire (non déclaré) | MAJ 30/11/2026 | 2026-12-05 |
| `lr` | Bruno Retailleau | Les Républicains | AN 45, S 124 | republicains.fr/nos-propositions/ : 8 brochures PDF du parti | non datées (dossiers de janv. à sept. 2026) ; candidature affirmée le 31/05/2026 | 2026-12-05 |
| `place-publique` | Raphaël Glucksmann | Place publique ; Parti socialiste (vainqueur de la primaire) | PE (R. Glucksmann) ; PS : AN 64, S 64 | glucks2027.fr : livret « Révolution écologique », 1re partie | 9 nov. (2026, dossier 2026/11) ; candidature 25/08/2026 ; soutien PS publié le 16/11/2026 | 2026-12-05 |
| `pcf` | Fabien Roussel | Parti communiste français | AN 14, S 17 | fabienroussel2027.fr : « Nos propositions » en 20 mesures | non daté ; désignation 06/09/2026 (72,06 %) | 2026-12-05 |
| `dlf` | Nicolas Dupont-Aignan | Debout la France | AN 1, S 1 | debout-la-france.fr/projet/ : économie (30 mesures) et immigration (« projet présidentiel 2027 ») ; autres pages projet non vérifiées | non daté ; « Je suis candidat » 03/12/2026 | 2026-12-05 |
| `reconquete` | Éric Zemmour | Reconquête | PE (S. Knafo) ; AN/S : 0 | aucun programme : 5 « priorités » non datées et consultation en ligne | — | 2026-12-05 (**) |
| *en attente* | Marine Tondelier | Les Écologistes | AN 33, S 16 | marinetondelier.fr/livrets-thematiques : 9 livrets « rejoints par de nouveaux » | non datés | 2026-12-05 (***) |

(*) Candidature de Marine Le Pen : rassemblementnational.fr refuse la lecture automatique (307).
Elle est attestée par les extraits officiels du site (« équipe de campagne de Marine Le Pen » ;
Julien Sanchez nommé directeur de campagne, communiqué du 27/05/2026). La presse annonce une
décision de la Cour de cassation sur son éligibilité début janvier 2027 : à revérifier alors.
(Jordan Bardella figure dans les alias.)
(**) Candidature déclarée le 10/11/2026 selon la presse ; le site officiel (ericzemmour.fr)
affiche « Parrainer le candidat », sans déclaration datée. À confirmer.
(***) Vote des adhérents « mi-décembre » sur un protocole d'accord avec LFI (marinetondelier.fr,
01/12/2026) ; s'il est adopté, elle n'est plus candidate. Aucune entrée `partis.json` avant le
résultat ; lesecologistes.fr refuse la lecture automatique (403).

Écartés (critère strict) : candidats sans parti représenté, dont Batho, Lisnard, Villepin,
Philippot, Lassalle, Arthaud, Asselineau, Becht (sans parti), et 19 autres de la liste franceinfo.

Chaque mois (et dès qu'une parution est annoncée) : revérifier la colonne « Programme 2027 »
des candidats sans programme. La veille hebdomadaire ne voit que les documents **déjà** traités.

## File

Statuts : `à faire` → `en cours` → `livré` (fiches dans data/, attendent l'éditeur) → `validé`.
Thèmes : economie, travail, sante, education, ecologie, securite, immigration, institutions, europe.

| # | Lot (dossier `travail/…`) | Parti | Thème | Documents (titres dans partis.json) | Statut | Date | Fiches livrées |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `lfi-sante` (pilote) | lfi | sante | Plan santé ; Livre, partie 4, ch. 4 | livré (plan 3 ter : tirage 5/146, étapes 5-8, `livrer`) ; attend la relecture de l'éditeur | 2026-12-06 | san-026, san-100, san-129, san-171, san-174 |

Après le pilote et le bilan avec l'éditeur, on ajoute ici les autres thèmes de `lfi`, puis
les lots des autres candidats, à mesure que leurs programmes paraissent.

## Message d'ouverture (à coller dans une nouvelle session)

```text
Lot n° <#> de docs/file-des-lots.md : <dossier>, parti <id>, thème <theme>.
Suis docs/chaine-agents.md à la lettre, de l'étape 1 à « Fin du lot » (livrer).
Avant l'étape 1 : vérifie que les documents du lot sont bien déclarés dans data/partis.json.
Juste après l'étape 1 : py tools/chaine.py tirer (une seule fois) ; seules les 5 mesures tirées
passent les étapes 2 à 8.
N'utilise que integrer / retour / livrer pour modifier les fiches.
Arrête-toi et demande-moi si : un document est inaccessible, un agent rend 3 réponses
refusées de suite à la même étape, une fiche atteint deux tours de retour à la même étape,
ou une fiche demande un jugement que la procédure ne tranche pas.
En fin de session : suis « Clôture d'une session » dans docs/file-des-lots.md.
```

## Clôture d'une session

Toute session (lot de programme ou session de travail sur les outils) se termine ainsi,
**sans committer** : l'éditeur relit, teste et committe lui-même.

1. **Arrêt propre** : la dernière étape lancée est intégrée (`integrer` sans erreur) ou pas
   commencée ; rien ne reste à moitié collé dans un `etape-N-sortie.json`.
2. **Contrôle** : `py tools/valider.py` affiche 0 erreur (obligatoire si `data/` a changé).
3. **Journal du lot** (`travail/<lot>/journal.md`) : dernière étape terminée, fiches en retour
   et leur nombre de tours, points « à trancher par l'éditeur ».
4. **Ce document** : ligne du lot dans la file (statut, date, fiches livrées) et, si besoin,
   ligne du plan d'ensemble.
5. **Récap à l'éditeur**, fichier par fichier : ce qui a changé, ce qui a été testé et comment,
   ce qui ne l'a pas été, points à relire en priorité (fiches livrées, retours, sources écartées).
6. **Suite** : la prochaine session prévue (ligne du plan ou de la file) et son message
   d'ouverture prêt à coller.
7. **Nom de commit proposé**, au format des précédents (`étape <n> : <objet> (<pause|fin>)`).
   L'orchestrateur ne lance jamais `git commit`.
