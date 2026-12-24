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
| 3 quater | Écran « tout voir » (mesures non tirées : citation + lien, depuis `data/tirages.json`) et contrôle de ce fichier par `valider.py` | fait le 06/12/2026 : page à part `mesures.html` (lots dont une mesure tirée est validée), liens depuis la méthodologie et l'écran d'affinité ; `valider.py` refait le tirage. Test navigateur à faire par l'éditeur |
| 3 quinquies | Inventaire des documents : pour chaque lot de la file, repérer sur le site officiel les pages ou chapitres qui traitent le thème (ex. autres chapitres du livre `lfi`), les déclarer dans `partis.json` avec l'éditeur, remplir la colonne « Documents » | fait le 06/12/2026 : 45 documents déclarés (lfi 26, dlf 18, renaissance 1) + URL Glucksmann remplacée ; 59 lots documentés, 3 « sans document » ; voir « Notes de l'inventaire » |
| 4 | Extension : un lot par session, depuis la file, dans l'ordre (chaque lot : étape 1, `tirer`, étapes 2 à 8 sur 5 fiches) | en cours : lots n° 2, 3, 6, 7, 8 et 9 livrés le 07/12/2026, lots n° 4, 10, 11 (partiel), 12, 13, 14 et 15 (partiel) le 08/12/2026 ; lots n° 16, 17 (partiel), 18 (partiel), 19, 20 et 21 le 09/12/2026 ; lecture des PDF `lr` tranchée le 08/12/2026 (copie locale + pypdf, notes de l'inventaire) ; à trancher : eco-342 (journal de `lr-economie`), trv-046 (journal de `lfi-travail`) et trv-172 (journal de `horizons-travail`, avec un correctif d'outil : `retour --sobre`) ; à trancher : trv-204 (journal de `lr-travail` : doublon entre thèmes avec eco-327, piste d'outil) ; à trancher : doublons d'extraction et citations identiques (journaux de `renaissance-sante`, `horizons-sante`, `pcf-sante` et `dlf-sante`, « Notes pour le bilan ») ; thème `sante` : complet (lots n° 1 à 7 livrés ou `sans document` ; `lr` : « programme santé » annoncé, non publié, à surveiller) ; à vérifier avant chaque lot `lr` restant : documents du thème dans les 8 PDF (copies texte dans `travail/lr-sante/copies-sources/`, journal du lot n° 4) ; thème `economie` : complet (lots n° 8 à 14 livrés ; n° 11 : 4/5, eco-342 à trancher) ; thème `travail` : en cours (lot n° 15 livré, 4/5 ; lot n° 16 livré, 5/5 ; lot n° 17 livré, 4/5 ; lot n° 18 livré, 4/5 ; lot n° 19 livré, 1/1 ; lot n° 20 livré, 5/5, trv-245 à relire en priorité : SMIC revalorisé le 25/11/2026 ; lot n° 21 livré, 5/5) ; thème `travail` : complet (lots n° 15 à 21 livrés) ; doublons entre thèmes : contrôlés avant tirage au lot n° 21 (journal de `dlf-travail`, piste d'outil) ; thème `education` : en cours (lot n° 22 livré le 09/12/2026, 5/5 ; lot n° 23 livré le 10/12/2026, 5/5 ; lot n° 24 livré le 10/12/2026, 5/5 ; lot n° 25 livré le 10/12/2026, 4/5, edu-403 à trancher (fragment sans contexte, journal de `lr-education`) ; lot n° 26 livré le 10/12/2026, 1/1 (lot mince), edu-428 à relire (« cet été », journal de `place-publique-education`) ; lot n° 27 livré le 10/12/2026, 4/4, edu-431 à trancher (indice de forme contre fidélité, journal de `pcf-education`) ; lot n° 28 livré le 10/12/2026, 5/5, edu-446 et edu-488 à relire en priorité (journal de `dlf-education`) ; thème `education` : complet (lots n° 22 à 28 livrés) ; périmètre décidé par l'éditeur le 09/12/2026, valable pour les lots n° 22 à 28 : journal de `lfi-education` ; doublons entre thèmes contrôlés avant tirage par `copies-sources/doublons.py`) ; thème `ecologie` : en cours (lot n° 29 livré le 10/12/2026, 5/5, env-173 à relire en priorité (journal de `lfi-ecologie`) ; lot n° 30 livré le 11/12/2026, 5/5, env-326 à relire en priorité (journal de `renaissance-ecologie`) ; site renaissance restructuré le 10/12/2026 (URL des chantiers redirigées, à traiter en session d'outils) ; périmètre décidé par l'éditeur le 10/12/2026, valable pour les lots n° 29 à 35 : notes de l'inventaire) ; lot n° 31 livré le 13/12/2026, 5/5, env-334 à relire en priorité (journal de `horizons-ecologie`) ; doublons entre thèmes « même mesure, autre phrase » : retirés avant tirage (décision de l'éditeur du 13/12/2026, journal de `horizons-ecologie`) ; lot n° 32 livré le 13/12/2026, 4/5, env-384 à trancher (deux tours 2↔3) et env-425 à relire en priorité (journal de `lr-ecologie`) ; lot n° 33 livré le 13/12/2026, 5/5, env-461 à relire en priorité (journal de `place-publique-ecologie`) ; lot n° 34 livré le 13/12/2026, 2/2 (lot mince), env-468 à relire en priorité (journal de `pcf-ecologie`) ; lot n° 35 livré le 13/12/2026, 5/5, env-504 à relire en priorité (journal de `dlf-ecologie`) ; thème `ecologie` : complet (lots n° 29 à 35 livrés) ; thème `securite` : en cours (périmètre décidé par l'éditeur le 13/12/2026, valable pour les lots n° 36 à 42 : notes de l'inventaire) ; lot n° 36 livré le 13/12/2026, 5/5, sec-043 à relire en priorité (doublon « autre phrase » de eco-068 : consigne du 13/12 oubliée, journal de `lfi-securite`) ; lot n° 37 livré le 13/12/2026, 5/5, sec-193 à relire en priorité (forme : « dès le premier budget », « défendre ») et sec-169 à relire (« les victimes » sans contexte), journal de `renaissance-securite` ; lot n° 38 livré le 14/12/2026, 3/5, sec-199 à trancher (deux tours 5↔6), sec-201 bloquée (anomalie `integrer 7` : source ancienne sans `usage`, session d'outils) et sec-200 à relire en priorité (journal de `horizons-securite`) ; lot n° 39 livré le 14/12/2026, 5/5, sec-248 à relire en priorité (anomalie `integrer 7` après un retour vers 6 : sources retenues remplacées, session d'outils ; journal de `lr-securite`) ; lot n° 40 livré le 18/12/2026, 1/1 (lot mince), sec-253 à relire (définition sourcée par le projet de loi de 2004, journal de `place-publique-securite`) ; lot n° 41 livré le 18/12/2026, 3/3 (lot mince), sec-255 à relire (déduction sur la LPM) et sec-254 à relire (explication sobre) ; anomalie : l'auditeur cite le lot précédent (« sécurité civile », « Place publique »), fuite de contexte possible vers les agents à l'aveugle (état git ?), session d'outils, journal de `pcf-securite` ; lot n° 42 livré le 18/12/2026, 4/5, sec-335 à trancher (deux tours 2↔3 : « répondre à nos ennemis ») et sec-257 à relire en priorité (« seulement dans certaines zones » : déjà permis par la loi de 1955), journal de `dlf-securite` ; thème `securite` : complet (lots n° 36 à 42 livrés) ; thème `immigration` : en cours (périmètre décidé par l'éditeur le 18/12/2026, valable pour les lots n° 43 à 47 : notes de l'inventaire) ; lot n° 43 livré le 18/12/2026, 5/5, imm-015 à relire en priorité (explication sobre non conforme, gardée sur décision de l'éditeur ; piste d'outil `retour --sobre`), imm-035 et imm-032 à relire (journal de `lfi-immigration`) ; lot n° 44 livré le 19/12/2026, 5/5, 7 fiches déclarées, imm-046 à relire en priorité (« préférence travail » : forme contre fidélité) et imm-045 à relire (règlement « retour » adopté depuis ?), journal de `renaissance-immigration` ; lot n° 45 livré le 19/12/2026, 5/5, imm-055 à relire en priorité (« expulsion » au lieu d'« éloignement », « bien appliquée »), imm-060 (forme ; proche de imm-047, non regroupée) et imm-053 (« choisir »), journal de `horizons-immigration` ; lot n° 46 livré le 20/12/2026, 3/3 (lot mince), imm-075 à relire en priorité (« French Tech Visa » existant non nommé ; anomalie d'outil : une citation par URL dans sources.json), imm-074 et imm-073 à relire ; lr renvoie à un « projet immigration » non publié (à surveiller), journal de `lr-immigration` ; lot n° 49 livré le 21/12/2026, 5/5, imm-100 à relire en priorité (« pas pour tous » non sourcé), 3 conditions de naturalisation relevées dans aucun thème (à trancher), mesures laïcité/cultes de la page Immigration à relever au lot n° 56 (décision de l'éditeur), journal de `dlf-immigration` ; thème `immigration` : complet (lots n° 43 à 49 livrés ou `sans document`) ; thème `institutions` : en cours (périmètre décidé par l'éditeur le 21/12/2026, valable pour les lots n° 50 à 56 : notes de l'inventaire) ; lot n° 50 livré le 21/12/2026, 5/5, ins-052 à relire en priorité (« dirigé » revenu dans l'explication sobre après le tour 2↔3 sur « direction ») et ins-040 (motif ajouté par le rédacteur), journal de `lfi-institutions` ; lot n° 51 livré le 21/12/2026, 5/5, 13 fiches déclarées, ins-108 (« la plus importante depuis 1958 ») et ins-115 (« si les blocages persistent ») à relire en priorité, ins-101 à revérifier avant publication (projet de loi logement en cours), site passé à 224 fiches dont beaucoup non relevées dans les thèmes déjà livrés (session d'outils), journal de `renaissance-institutions` ; lot n° 52 livré le 21/12/2026, 4/5, ins-125 à trancher (deux tours 2↔3 : maires et encadrement des loyers), ins-116 à relire en priorité (citation de l'article 11 affichée au lieu de l'article 69 ; anomalie d'outil : une citation par URL, aussi pour ins-119) et ins-123 (« grand plan » : forme), catégorie `academique` admise par la procédure mais refusée par le vérificateur (session d'outils), journal de `horizons-institutions` ; lot n° 53 livré le 21/12/2026, 5/5, ins-129 (« militantes ou idéologiques » : forme), ins-133 (assistants IA des agents : situation en mouvement) et ins-128 (dérogation des préfets : textes en discussion) à relire en priorité, mesures européennes à relever au lot n° 60 (`lr-europe` : ajouter Produire plus et Logement aux documents), journal de `lr-institutions` ; lot n° 54 livré le 21/12/2026, 1/1 (lot mince), ins-141 à relire en priorité (citation de l'article 11 affichée au lieu des articles 1er et 89 ; anomalie d'outil : une citation par URL ; « état d'urgence écologique » non défini par le livret), journal de `place-publique-institutions` ; lot n° 55 livré le 21/12/2026, 2/2 (lot mince), ins-142 à relire en priorité (« pour plusieurs années » : lecture du rédacteur ; révision constitutionnelle nécessaire selon la source) et ins-143 à relire (réforme de l'audiovisuel public à revérifier avant publication), journal de `pcf-institutions` ; lot n° 56 livré le 21/12/2026, 5/5, ins-158 à relire en priorité (citation hors sujet affichée, sur la retraite ; « renforcer l'autorité » : forme) et ins-153 (statut de l'élu local déjà créé par la loi du 22/12/2025), citations affichées à relire pour ins-164 et ins-168 (anomalie d'outil : une citation par URL), journal de `dlf-institutions` ; thème `institutions` : complet (lots n° 50 à 56 livrés ; n° 52 : 4/5, ins-125 à trancher) ; thème `europe` : en cours (périmètre décidé par l'éditeur le 21/12/2026, valable pour les lots n° 57 à 63 : notes de l'inventaire) ; lot n° 57 livré le 21/12/2026, 4/5, eur-060 à trancher (deux tours 2↔3 : aide de l'AFD, neutralité contre fidélité) et eur-010 à relire en priorité (PAC : proche de env-116, « agriculture industrielle » non définie), journal de `lfi-europe` ; lot n° 58 livré le 21/12/2026, 5/5, 7 documents déclarés, eur-112 à relire en priorité (« dépasser », « tout bloquer » : forme), eur-119 à revérifier avant publication (avoirs russes : règlement européen de février 2026) et eur-121 à relire (loi Egalim européenne, citation elliptique), programme PDF de 72 pages découvert et déclaré, à comparer aux 8 thèmes `renaissance` déjà livrés (session d'outils), journal de `renaissance-europe` ; lot n° 59 livré le 21/12/2026, 5/5, aucun document ajouté (actualités et discours écartés par l'éditeur), eur-128 à relire en priorité (Ukraine : OTAN et UE dans une même question, « rattachement étroit »), journal de `horizons-europe` ; lot n° 60 livré le 22/12/2026, 5/5, Produire plus et Logement ajoutés aux documents (décision de l'éditeur), eur-130 (rang de la loi organique non sourcé : catégorie academique refusée par le vérificateur, 2e cas), eur-141 (ligne de tableau AGEC/PFAS, classée en europe par l'éditeur) et eur-144 (« nucléaire » ajouté, chiffre de 2016) à relire en priorité, format de date des sources à revoir (session d'outils), journal de `lr-europe` ; lot n° 61 livré le 22/12/2026, 2/2 (lot mince), eur-148 à relire en priorité (citation qui englobe eco-281 et eco-282, gardée sur décision de l'éditeur ; exonération du kérosène non sourcée) et eur-149 (« emprunt commun » ; version HTML du site plus affirmative que le PDF), journal de `place-publique-europe` ; lot n° 62 livré le 22/12/2026, 1/1 (lot mince), eur-150 à relire en priorité (« non sur l'affrontement… et la course aux armements » : forme, auditeur moyenne ; « sécurité collective » définie sans source), Plan Climat Empreinte2050 du PCF (14/12/2026) non déclaré, à traiter en session d'inventaire (décision de l'éditeur), Plan jeunesse 2027-2032 du site de campagne à examiner à la même session, journal de `pcf-europe` ; lot n° 63 livré le 22/12/2026, 4/5, eur-152 à trancher (contribution nette à l'UE : forme contre fidélité, « 10 milliards » et « pouvoir d'achat »), eur-160 à relire en priorité (corps diplomatiques : mécanisme d'option corrigé au tour 2 ; fusion de 2022 ; « Reconstruire », « professionnel » : forme) et eur-163 (« soutiendrait » contre « défendre »), page Santé entrée dans la catégorie « 2027 » de dlf le 18/12/2026 (à l'inventaire, décision de l'éditeur), journal de `dlf-europe` ; thème `europe` : complet (lots n° 57 à 63 livrés ; n° 57 : 4/5, eur-060 à trancher ; n° 63 : 4/5, eur-152 à trancher) ; extension : file complète (63 lots) ; session d'inventaire faite le 22/12/2026 : Plan Jeunesse et résumé du Plan Climat (`pcf`), page Santé (`dlf`) déclarés, 11 lots livrés touchés (8 thèmes ; notes de l'inventaire) ; session d'outils « lot complémentaire » faite le 22/12/2026 (option 1, décision de l'éditeur : tirage à part, places libres seulement, lots livrés jamais rouverts ; relevé complet aussi pour les lots pleins ; docs/chaine-agents.md, « Lot complémentaire ») : lots n° 64 à 74 ajoutés à la file ; lot n° 64 en pause le 23/12/2026 (eur-182 à trancher, journal de `pcf-europe-complement`) ; lot n° 65 livré le 24/12/2026, 3/3 (tirage c1 3/58), env-521 et env-535 à relire en priorité, journal de `pcf-ecologie-complement` ; lot n° 66 livré le 24/12/2026, 2/2 (tirage c1 2/2), san-266 à relire en priorité, journal de `pcf-sante-complement` ; suite : lots n° 67 à 74, puis bilan des points « à trancher » et autres sessions d'outils |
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
| `pcf` | Fabien Roussel | Parti communiste français | AN 14, S 17 | fabienroussel2027.fr : « Nos propositions » en 20 mesures ; Plan Jeunesse 2027-2032 et résumé du Plan Climat Empreinte2050 (déclarés le 22/12/2026) | non daté ; désignation 06/09/2026 (72,06 %) | 2026-12-05 |
| `dlf` | Nicolas Dupont-Aignan | Debout la France | AN 1, S 1 | debout-la-france.fr/notre-projet/ : programme « en cours d'actualisation » ; seules les pages de la catégorie « 2027 » sont retenues (20 à l'inventaire du 06/12/2026 ; Santé ajoutée le 22/12/2026 : 21) | non daté ; « Je suis candidat » 03/12/2026 | 2026-12-05 |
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
Statut à part : `sans document` (l'inventaire n'a trouvé aucun texte du parti sur ce thème).
Thèmes : economie, travail, sante, education, ecologie, securite, immigration, institutions, europe.

| # | Lot (dossier `travail/…`) | Parti | Thème | Documents (titres dans partis.json) | Statut | Date | Fiches livrées |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `lfi-sante` (pilote) | lfi | sante | Plan santé ; Livre, partie 4, ch. 4 | livré (plan 3 ter : tirage 5/146, étapes 5-8, `livrer`) ; attend la relecture de l'éditeur | 2026-12-06 | san-026, san-100, san-129, san-171, san-174 |
| 2 | `renaissance-sante` | renaissance | sante | Thématique santé ; page d'ensemble ; 8 fiches de mesure santé (déclarées le 07/12) | livré (tirage 5/9 ; étape 1 refaite, voir journal) ; attend la relecture de l'éditeur | 2026-12-07 | san-180, san-182, san-184, san-187, san-188 |
| 3 | `horizons-sante` | horizons | sante | Santé ; Handicap ; École ; Travail et salaires ; Finances publiques | livré (tirage 5/50 ; étape 1 refaite, voir journal) ; attend la relecture de l'éditeur | 2026-12-07 | san-222, san-227, san-228, san-231, san-237 |
| 4 | `lr-sante` | lr | sante | aucune brochure santé ; IA ; École (ajoutée le 08/12 après lecture des 8 PDF ; Famille annonce un « programme santé » non publié, voir journal) | livré (tirage 5/5 ; san-264 : deux tours 5↔6, voir journal) ; attend la relecture de l'éditeur | 2026-12-08 | san-260, san-261, san-262, san-263, san-264 |
| 5 | `place-publique-sante` | place-publique | sante | — (livret 1re partie sans mesure santé ; 2e partie annoncée, avec la santé) | sans document | 2026-12-06 | |
| 6 | `pcf-sante` | pcf | sante | 20 mesures (n° 14, 16) | livré (tirage 3/3 ; 3e extrait réduit à un fragment, voir journal) ; attend la relecture de l'éditeur | 2026-12-07 | san-239, san-240, san-241 |
| 7 | `dlf-sante` | dlf | sante | Handicap ; Famille ; Équilibre du territoire ; Combat pour les femmes ; Français de l'étranger ; IA ; Logement ; Économie et finances (m. 23) ; Immigration (AME) | livré (tirage 5/18 ; consigne de l'extracteur donnée d'emblée, voir journal) ; attend la relecture de l'éditeur | 2026-12-07 | san-244, san-250, san-254, san-257, san-258 |
| 8 | `lfi-economie` | lfi | economie | Livre P2 ch. 1-3, P1 ch. 2, P3 ch. 2, P4 ch. 3, 6, 7 ; orientations budgétaires ; pôle public bancaire ; plans d'investissement BTP-logement, automobile, textile ; plan pauvreté | livré (tirage 5/180 ; complément d'étape 1 pour les césures des PDF, eco-102 tranchée par l'éditeur, voir journal) ; attend la relecture de l'éditeur | 2026-12-07 | eco-084, eco-102, eco-117, eco-167, eco-170 |
| 9 | `renaissance-economie` | renaissance | economie | page d'ensemble ; Dette de l'État ; Frontières ; Travail et salaires ; 32 fiches de mesure « Économie » et « Finances publiques » (30 déclarées le 07/12) | livré (tirage 5/38 ; consigne de l'extracteur donnée d'emblée, voir journal) ; attend la relecture de l'éditeur | 2026-12-07 | eco-187, eco-195, eco-200, eco-207, eco-223 |
| 10 | `horizons-economie` | horizons | economie | Finances publiques ; Entreprises et industrie ; Famille ; Logement ; Retraites ; Énergie ; Adaptation climatique ; Outre-mer ; Santé ; Travail et salaires ; IA | livré (tirage 5/53 ; eco-269 et eco-249 tranchées par l'éditeur, voir journal) ; attend la relecture de l'éditeur | 2026-12-08 | eco-232, eco-236, eco-249, eco-262, eco-269 |
| 11 | `lr-economie` | lr | economie | Compétitivité et pouvoir d'achat ; Produire plus ; IA ; Logement ; Famille (PDF lus en copie locale, voir notes) | livré en partie (tirage 5/89 ; eco-342 arrêtée après deux tours 2↔3, à trancher ; eco-327 et eco-355 à relire, voir journal) ; attend la relecture de l'éditeur | 2026-12-08 | eco-327, eco-355, eco-367, eco-370 |
| 12 | `place-publique-economie` | place-publique | economie | Livret Révolution écologique (financement : patrimoines, aérien, livret A) | livré (tirage 5/18 ; consigne de l'extracteur donnée d'emblée, voir journal) ; attend la relecture de l'éditeur | 2026-12-08 | eco-277, eco-281, eco-283, eco-292, eco-294 |
| 13 | `pcf-economie` | pcf | economie | 20 mesures (n° 2, 3, 8, 10, 12, 13) | livré (tirage 5/23 ; consigne de l'extracteur donnée d'emblée, citation n° 20 corrigée, voir journal) ; attend la relecture de l'éditeur | 2026-12-08 | eco-297, eco-298, eco-299, eco-302, eco-308 |
| 14 | `dlf-economie` | dlf | economie | Économie et finances ; Produire en France ; Logement ; IA ; Famille ; Français de l'étranger ; Équilibre du territoire ; Automobilistes ; Handicap ; Culture ; Affaires étrangères | livré (tirage 5/116 ; consigne de l'extracteur donnée d'emblée, eco-450 un tour 5↔6, voir journal) ; attend la relecture de l'éditeur | 2026-12-08 | eco-429, eco-450, eco-501, eco-512, eco-522 |
| 15 | `lfi-travail` | lfi | travail | Livre P3 ch. 1, P2 ch. 1-2, P3 ch. 2, 3, P4 ch. 3, 7 ; plans pauvreté, féminisme, handicap | livré en partie (tirage 5/139 ; trv-046 arrêtée avant l'étape 2 : fragment sans son verbe « Abroger », à trancher, voir journal) ; attend la relecture de l'éditeur | 2026-12-08 | trv-007, trv-061, trv-088, trv-106 |
| 16 | `renaissance-travail` | renaissance | travail | Travail et salaires ; page d'ensemble ; IA ; 20 fiches de mesure (catégorie « Travail » + chantier, 18 déclarées le 09/12) | livré (tirage 5/16 ; retours 5↔6 décidés par l'orchestrateur pour trv-141 et trv-144, voir journal) ; attend la relecture de l'éditeur | 2026-12-09 | trv-141, trv-144, trv-145, trv-147, trv-155 |
| 17 | `horizons-travail` | horizons | travail | Travail et salaires ; Retraites ; Finances publiques ; Entreprises et industrie ; Famille ; École ; Santé ; Handicap ; Outre-mer | livré en partie (tirage 5/29 ; trv-172 arrêtée après deux tours 5↔6, à trancher, voir journal) ; attend la relecture de l'éditeur | 2026-12-09 | trv-165, trv-176, trv-178, trv-180 |
| 18 | `lr-travail` | lr | travail | Compétitivité et pouvoir d'achat ; Produire plus ; IA ; Famille ; École (PDF lus en copie locale ; Agriculture et Logement vérifiés, non retenus : décision du 09/12) | livré en partie (tirage 5/57 ; trv-204 arrêtée : même citation qu'eco-327, décision de l'éditeur ; voir journal) ; attend la relecture de l'éditeur | 2026-12-09 | trv-188, trv-189, trv-207, trv-217 |
| 19 | `place-publique-travail` | place-publique | travail | Livret Révolution écologique (1 mesure : travail et chaleur) | livré (tirage 1/1 : une seule mesure du thème dans le livret ; aucun retour, voir journal) ; attend la relecture de l'éditeur | 2026-12-09 | trv-242 |
| 20 | `pcf-travail` | pcf | travail | 20 mesures (n° 1, 4, 5, 20) | livré (tirage 5/6 ; trv-243 : retour 8→5 décidé par l'éditeur ; retours 5↔6 et 6↔7 décidés par l'orchestrateur, voir journal) ; attend la relecture de l'éditeur | 2026-12-09 | trv-243, trv-244, trv-245, trv-246, trv-247 |
| 21 | `dlf-travail` | dlf | travail | Économie et finances ; Handicap ; Famille ; Combat pour les femmes ; Français de l'étranger ; Culture | livré (tirage 5/38 ; 4 doublons entre thèmes retirés avant tirage et extrait recomposé corrigé, décisions de l'éditeur ; trv-281 un tour 2↔3, trv-268 un tour 5↔6, voir journal) ; attend la relecture de l'éditeur | 2026-12-09 | trv-257, trv-268, trv-271, trv-277, trv-281 |
| 22 | `lfi-education` | lfi | education | Livre P4 ch. 2, P3 ch. 2, 3, P4 ch. 3, 6, 7 ; plans ESR, enfance, handicap | livré (tirage 5/221 ; périmètre du thème `education` décidé par l'éditeur ; 2 doublons entre thèmes retirés avant tirage ; retours 5↔6 décidés par l'orchestrateur pour edu-015 et edu-139, 6↔7 pour edu-139 décidé par l'éditeur, voir journal) ; attend la relecture de l'éditeur | 2026-12-09 | edu-015, edu-023, edu-099, edu-114, edu-139 |
| 23 | `renaissance-education` | renaissance | education | Éducation ; IA ; Travail et salaires ; Dette écologique ; 33 fiches de mesure (catégories « Éducation » et « Protection de l'enfance » + petite enfance ; 28 déclarées le 10/12) | livré (tirage 5/37 ; edu-230 à relire en priorité : auditeur, certitude moyenne sur la forme ; voir journal) ; attend la relecture de l'éditeur | 2026-12-10 | edu-230, edu-251, edu-252, edu-254, edu-257 |
| 24 | `horizons-education` | horizons | education | École ; IA ; Handicap ; Famille ; Protection de l'enfance | livré (tirage 5/38 ; edu-284 à relire en priorité, voir journal) ; attend la relecture de l'éditeur | 2026-12-10 | edu-273, edu-276, edu-284, edu-295, edu-299 |
| 25 | `lr-education` | lr | education | École ; IA ; Produire plus ; Famille ; Agriculture ; Logement (les 3 derniers ajoutés le 10/12, périmètre du 09/12 ; PDF lus en copie locale) | livré en partie (tirage 5/127 ; edu-403 arrêtée au tour 2 du 2↔3, fragment sans contexte, à trancher : « Anomalie edu-403 » du journal) ; attend la relecture de l'éditeur | 2026-12-10 | edu-309, edu-356, edu-410, edu-411 |
| 26 | `place-publique-education` | place-publique | education | Livret Révolution écologique (rénovation des écoles) | livré (tirage 1/1 : une seule mesure du thème dans le livret ; edu-428 un tour 5↔6 décidé par l'orchestrateur, « cet été » à relire, voir journal) ; attend la relecture de l'éditeur | 2026-12-10 | edu-428 |
| 27 | `pcf-education` | pcf | education | 20 mesures (n° 6, 7, 15) | livré (tirage 4/4 : 4 mesures du thème sur la page ; edu-431 un tour 2↔3 et indice de forme à trancher, edu-430 un tour 5↔6 décidé par l'orchestrateur, edu-429 cité par l'intitulé, voir journal) ; attend la relecture de l'éditeur | 2026-12-10 | edu-429, edu-430, edu-431, edu-432 |
| 28 | `dlf-education` | dlf | education | Éducation ; Français de l'étranger ; Handicap ; Affaires étrangères ; IA ; Famille ; Culture ; Équilibre du territoire ; Immigration | livré (tirage 5/100 ; 69 doublons entre thèmes écartés d'emblée ; edu-446 un tour 2↔3 et un tour 5↔6 décidé par l'orchestrateur, edu-488 deux mesures en un extrait, voir journal) ; attend la relecture de l'éditeur | 2026-12-10 | edu-435, edu-446, edu-470, edu-488, edu-518 |
| 29 | `lfi-ecologie` | lfi | ecologie | Livre P1 ch. 1, 3, P4 ch. 1, 5, 6, 7 ; plans mer, eau, ruralités | livré (tirage 5/292 ; périmètre du thème décidé par l'éditeur ; env-051 et env-144 en explication sobre, env-100 et env-173 un tour 5↔6 décidé par l'orchestrateur ; env-173 à relire en priorité : chiffre de 40 % déduit d'une source de 2021, voir journal) ; attend la relecture de l'éditeur | 2026-12-10 | env-051, env-062, env-100, env-144, env-173 |
| 30 | `renaissance-ecologie` | renaissance | ecologie | Dette écologique ; page d'ensemble ; IA ; Frontières ; 29 fiches de mesure (catégories « Écologie », « Énergie », « Cause animale » + PAC ; déclarées le 10/12) | livré (tirage 5/32 ; env-326 à relire en priorité : auditeur, certitude moyenne sur la forme ; site restructuré le 10/12, voir journal) ; attend la relecture de l'éditeur | 2026-12-11 | env-301, env-305, env-308, env-323, env-326 |
| 31 | `horizons-ecologie` | horizons | ecologie | Énergie ; Adaptation climatique ; Entreprises et industrie ; Outre-mer ; Logement ; Défense ; Sécurité ; IA | livré (tirage 5/31 ; env-334 à relire en priorité : auditeur, certitude moyenne sur le fond, cas limite europe ; 2 doublons entre thèmes « autre phrase » retirés avant tirage, voir journal) ; attend la relecture de l'éditeur | 2026-12-13 | env-332, env-334, env-338, env-342, env-343 |
| 32 | `lr-ecologie` | lr | ecologie | Électricité ; Agriculture ; Logement ; Produire plus ; IA (ajoutée par l'éditeur : chaleur fatale) (PDF lus en copie locale, voir notes) | livré en partie (tirage 5/91 ; env-384 arrêtée après deux tours 2↔3, à trancher ; env-425 à relire en priorité, voir journal) ; attend la relecture de l'éditeur | 2026-12-13 | env-396, env-411, env-425, env-434 |
| 33 | `place-publique-ecologie` | place-publique | ecologie | Livret Révolution écologique | livré (tirage 5/16 ; Constitution et sécurité civile laissées aux lots n° 54 et 40, décision de l'éditeur ; env-453 un tour 2↔3 ; env-453 et env-455 deux tours 5↔6 (sobre), env-454 un tour et env-461 deux tours 5↔6, voir journal) ; attend la relecture de l'éditeur | 2026-12-13 | env-453, env-454, env-455, env-458, env-461 |
| 34 | `pcf-ecologie` | pcf | ecologie | 20 mesures (n° 2, 3, 8, 9, 13) | livré (tirage 2/2 : les autres mesures du thème déjà relevées en economie ; env-467 deux tours 5↔6 (sobre, définitions retirées), env-468 un tour 5↔6 et 2e réponse du chercheur refusée, voir journal) ; attend la relecture de l'éditeur | 2026-12-13 | env-467, env-468 |
| 35 | `dlf-ecologie` | dlf | ecologie | Agriculture ; Économie et finances ; Produire en France ; Logement ; Équilibre du territoire ; Automobilistes ; IA | livré (tirage 5/37 ; 2 réponses de l'extracteur refusées (doublons internes, fragments sans sujet) ; env-498 et env-504 un tour 2↔3 ; env-488, env-498, env-505 et env-504 un tour 5↔6 décidé par l'orchestrateur ; env-504 à relire en priorité (règle européenne de 2035 en révision), voir journal) ; attend la relecture de l'éditeur | 2026-12-13 | env-488, env-497, env-498, env-504, env-505 |
| 36 | `lfi-securite` | lfi | securite | Livre P5 ch. 2, P6 ch. 2, P3 ch. 2, 3, P4 ch. 3, 6, 7 ; plan féminisme | livré (tirage 5/134 ; périmètre du thème décidé par l'éditeur ; 1 réponse de l'extracteur refusée (12 doublons entre thèmes) ; sec-071 en deux tours 2↔3 (2e autorisé par l'éditeur) ; sec-090 un tour 5↔6 décidé par l'orchestrateur ; sec-043 à relire en priorité : même mesure que eco-068 avec une autre phrase, consigne du 13/12 oubliée, gardée sur décision de l'éditeur, voir journal) ; attend la relecture de l'éditeur | 2026-12-13 | sec-020, sec-043, sec-071, sec-090, sec-132 |
| 37 | `renaissance-securite` | renaissance | securite | page d'ensemble (justice, sécurité) ; Défense ; Frontières ; IA ; 44 fiches de mesure (catégories « Justice », « Sécurité et ordre public », page Défense, sous-pages 2.1 et 2.2 ; déclarées le 13/12) | livré (tirage 5/55 ; sec-193 à relire en priorité : auditeur, certitude moyenne sur la forme ; site restructuré, voir journal) ; attend la relecture de l'éditeur | 2026-12-13 | sec-144, sec-169, sec-184, sec-188, sec-193 |
| 38 | `horizons-securite` | horizons | securite | Sécurité ; Justice ; Défense ; Protection de l'enfance ; IA ; Outre-mer ; Adaptation climatique ; Logement ; Immigration | livré en partie (tirage 5/41 ; sec-199 arrêtée après deux tours 5↔6, à trancher ; sec-201 bloquée par une anomalie d'outil (source ancienne sans `usage`) ; sec-200 à relire en priorité, voir journal) ; attend la relecture de l'éditeur | 2026-12-14 | sec-200, sec-215, sec-223 |
| 39 | `lr-securite` | lr | securite | aucune brochure sécurité ; mentions : IA, Logement, Électricité (PDF lus en copie locale, voir notes ; les 5 autres brochures vérifiées : rien de neuf) | livré (tirage 5/18, toutes de la brochure IA ; 1 réponse de l'extracteur refusée (même mesure en plusieurs extraits) ; sec-248 à relire en priorité (anomalie `integrer 7` après retour vers 6 : source de la définition décrochée), voir journal) ; attend la relecture de l'éditeur | 2026-12-14 | sec-236, sec-238, sec-240, sec-244, sec-248 |
| 40 | `place-publique-securite` | place-publique | securite | Livret Révolution écologique (sécurité civile) | livré (tirage 1/1 : une seule mesure du thème dans le livret ; sec-253 un tour 2↔3 et un tour 5↔6 décidé par l'orchestrateur, définition sourcée par le projet de loi de 2004, voir journal) ; attend la relecture de l'éditeur | 2026-12-18 | sec-253 |
| 41 | `pcf-securite` | pcf | securite | 20 mesures (n° 12, 18, 19) | livré (tirage 3/3, lot mince ; sec-254 un tour 2↔3 et un tour 5↔6 décidé par l'orchestrateur (explication réduite au seul fait sourcé), sec-255 déduction sur la LPM à relire, anomalie de contexte de l'auditeur (« sécurité civile », « Place publique »), voir journal) ; attend la relecture de l'éditeur | 2026-12-18 | sec-254, sec-255, sec-256 |
| 42 | `dlf-securite` | dlf | securite | Sécurité ; Justice ; Défense nationale ; Combat pour les femmes ; Automobilistes ; Affaires étrangères ; IA ; Immigration ; Famille ; Logement ; Équilibre du territoire | livré en partie (tirage 5/105 ; 1 réponse de l'extracteur refusée (2 extraits non lisibles seuls, « Dans ce cadre… ») ; sec-335 arrêtée après deux tours 2↔3, à trancher ; sec-267 un tour 2↔3 ; sec-257 et sec-267 un tour 5↔6 décidé par l'orchestrateur ; sec-257 à relire en priorité, voir journal) ; attend la relecture de l'éditeur | 2026-12-18 | sec-257, sec-259, sec-267, sec-352 |
| 43 | `lfi-immigration` | lfi | immigration | Livre P6 ch. 3, P3 ch. 4, P3 ch. 1, 2 | livré (tirage 5/41 ; périmètre du thème décidé avant l'étape 1 ; imm-015 à relire en priorité (explication sobre non conforme, gardée par décision de l'éditeur ; voisine de citations `securite`) ; imm-035 un tour 2↔3, conflit contrôleur/auditeur sur « à grande échelle » ; imm-032 un tour 5↔6 décidé par l'orchestrateur, date de source par défaut à corriger, voir journal) ; attend la relecture de l'éditeur | 2026-12-18 | imm-011, imm-015, imm-032, imm-035, imm-037 |
| 44 | `renaissance-immigration` | renaissance | immigration | Frontières (sommaire sans mesure) ; page d'ensemble ; 8 fiches de mesure (catégorie « Immigration » + prisons et centres de rétention ; 7 déclarées le 18/12) | livré (tirage 5/10 ; imm-046 à relire en priorité : auditeur, certitude moyenne sur la forme, « préférence travail » ; imm-045 en deux tours 5↔6, voir journal) ; attend la relecture de l'éditeur | 2026-12-19 | imm-045, imm-046, imm-047, imm-049, imm-050 |
| 45 | `horizons-immigration` | horizons | immigration | Immigration ; Outre-mer ; Sécurité | livré (tirage 5/21 ; imm-056 un tour 2↔3 ; imm-055 et imm-056 un tour 5↔6 ; imm-069 sobre ; imm-055, imm-060 et imm-053 à relire en priorité : auditeur, certitude moyenne sur la forme, voir journal) ; attend la relecture de l'éditeur | 2026-12-19 | imm-053, imm-055, imm-056, imm-060, imm-069 |
| 46 | `lr-immigration` | lr | immigration | aucune brochure immigration ; mentions : Famille, Logement, IA (PDF lus en copie locale ; les 5 autres brochures vérifiées : rien) | livré (tirage 3/3, lot mince ; imm-074 un tour 5↔6 ; imm-075 un tour 5↔6 et un tour 6↔7 (citation collée de deux sections) ; imm-075 à relire en priorité (« French Tech Visa » existant non nommé ; anomalie : une seule citation gardée par URL dans sources.json), voir journal) ; attend la relecture de l'éditeur | 2026-12-20 | imm-073, imm-074, imm-075 |
| 47 | `place-publique-immigration` | place-publique | immigration | — (livret 1re partie sans mesure immigration) | sans document | 2026-12-06 | |
| 48 | `pcf-immigration` | pcf | immigration | — (aucune des 20 mesures) | sans document | 2026-12-06 | |
| 49 | `dlf-immigration` | dlf | immigration | Immigration et assimilation ; Affaires étrangères ; IA ; Économie et finances | livré (tirage 5/32 ; mesures laïcité/cultes renvoyées au lot n° 56 par l'éditeur ; 1 réponse de l'extracteur refusée (citations non contiguës) ; 3 conditions de naturalisation relevées dans aucun thème, à trancher ; imm-100 un tour 5↔6, puis étape 7 sans 2e tour sur décision de l'éditeur ; imm-080 et imm-089 sobres ; imm-100 à relire en priorité (« pas pour tous » non sourcé, modèle de Singapour), voir journal) ; attend la relecture de l'éditeur | 2026-12-21 | imm-080, imm-089, imm-100, imm-102, imm-107 |
| 50 | `lfi-institutions` | lfi | institutions | Livre P5 ch. 1, 3, P3 ch. 2, 3, P4 ch. 3, 7 | livré (tirage 5/93 ; périmètre du thème `institutions` décidé par l'éditeur avant l'étape 1 ; ins-052 un tour 2↔3, ins-062 un tour 5↔6 ; 1 réponse du chercheur refusée ; ins-052 et ins-040 à relire en priorité, voir journal) ; attend la relecture de l'éditeur | 2026-12-21 | ins-040, ins-052, ins-056, ins-061, ins-062 |
| 51 | `renaissance-institutions` | renaissance | institutions | page d'ensemble (démocratie) ; Simplification ; Dette de l'État ; 17 fiches de mesure (13 déclarées le 21/12) | livré (tirage 5/22 ; ins-098 et ins-099 explication sobre ; ins-108 et ins-115 à relire en priorité : auditeur, certitude moyenne sur la forme ; rangement de 4 cas limites à confirmer, voir journal) ; attend la relecture de l'éditeur | 2026-12-21 | ins-098, ins-099, ins-101, ins-108, ins-115 |
| 52 | `horizons-institutions` | horizons | institutions | Finances publiques ; Logement ; Justice ; Handicap ; Entreprises et industrie ; IA ; Sécurité ; Immigration ; École ; Protection de l'enfance ; Santé ; Adaptation climatique | livré (partiel 4/5, tirage 5/10 ; ins-125 arrêtée après deux tours 2↔3, à trancher ; ins-116 et ins-118 un tour 5↔6 ; ins-116 et ins-123 à relire en priorité, voir journal ; mesure « maires et logement » ajoutée, juges de paix et délais des MDPH gardés sur décision de l'éditeur) ; attend la relecture de l'éditeur | 2026-12-21 | ins-116, ins-118, ins-119, ins-123 |
| 53 | `lr-institutions` | lr | institutions | aucune brochure institutions ; mentions : Produire plus, Agriculture, Logement, IA, École (ajoutée : laïcité, décentralisation ; rien de neuf) (PDF lus en copie locale ; les 3 autres brochures vérifiées : rien) | livré (tirage 5/15 ; 3 mesures « maires et logement » ajoutées et 1 citation sans contexte retirée sur décision de l'éditeur ; ins-133 un tour 2↔3 ; ins-128 et ins-132 un tour 5↔6 ; ins-129, ins-133 et ins-128 à relire en priorité, voir journal) ; attend la relecture de l'éditeur | 2026-12-21 | ins-128, ins-129, ins-132, ins-133, ins-134 |
| 54 | `place-publique-institutions` | place-publique | institutions | Livret Révolution écologique (écologie dans la Constitution) | livré (tirage 1/1 : une seule mesure du thème dans le livret ; aucun retour ; 1 réponse du rédacteur refusée ; ins-141 à relire en priorité, voir journal) ; attend la relecture de l'éditeur | 2026-12-21 | ins-141 |
| 55 | `pcf-institutions` | pcf | institutions | 20 mesures (n° 11, audiovisuel public) | livré (tirage 2/2, lot mince ; aucun retour, aucune réponse refusée ; ins-142 à relire en priorité et ins-143 à relire, voir journal) ; attend la relecture de l'éditeur | 2026-12-21 | ins-142, ins-143 |
| 56 | `dlf-institutions` | dlf | institutions | Refonder et moraliser notre démocratie ; Équilibre du territoire ; Logement ; Français de l'étranger ; Économie et finances ; Immigration ; IA | livré (tirage 5/36 ; mesures laïcité/cultes de la page Immigration relevées, non tirées ; 1 réponse de l'extracteur refusée (mesure en double, fragments sans sujet) ; ins-158 un tour 2↔3 ; ins-153, ins-158, ins-164 et ins-168 un tour 5↔6 décidé par l'orchestrateur ; ins-158 et ins-153 à relire en priorité, voir journal) ; attend la relecture de l'éditeur | 2026-12-21 | ins-153, ins-157, ins-158, ins-164, ins-168 |
| 57 | `lfi-europe` | lfi | europe | Livre P6 ch. 1, 2, 3, P3 ch. 2, P1 ch. 1, P4 ch. 1, 5, 7 ; plans mer, enfance, féminisme | livré (partiel 4/5, tirage 5/103 ; périmètre du thème `europe` décidé par l'éditeur avant l'étape 1 ; eur-060 arrêtée après deux tours 2↔3, à trancher ; eur-010 un tour 5↔6 ; 1 réponse de l'extracteur et 1 du chercheur refusées ; eur-010 à relire en priorité, voir journal) ; attend la relecture de l'éditeur | 2026-12-21 | eur-002, eur-010, eur-050, eur-053 |
| 58 | `renaissance-europe` | renaissance | europe | page d'ensemble (politique étrangère) ; Défense ; Frontières ; IA ; programme PDF 72 pages ; 9 fiches de mesure (7 documents déclarés le 21/12) | livré (tirage 5/19 ; eur-121 un tour 2↔3 ; 1 réponse de l'extracteur refusée ; 3 citations « Ils » rétablies par l'éditeur avant tirage ; eur-112 à relire en priorité : auditeur, certitude moyenne sur la forme, voir journal) ; attend la relecture de l'éditeur | 2026-12-21 | eur-111, eur-112, eur-118, eur-119, eur-121 |
| 59 | `horizons-europe` | horizons | europe | Immigration ; Défense ; Entreprises et industrie ; IA ; Énergie ; Finances publiques ; Sécurité ; Protection de l'enfance ; Santé ; Adaptation climatique ; Outre-mer | livré (tirage 5/7 ; aucun document ajouté : actualités et discours écartés par l'éditeur ; phrase Ukraine gardée entière et fragment outre-mer retiré, décisions de l'éditeur avant tirage ; eur-123, eur-124 et eur-125 un tour 5↔6 décidé par l'orchestrateur ; 1 réponse du chercheur refusée (dates vides) ; eur-128 à relire en priorité, voir journal) ; attend la relecture de l'éditeur | 2026-12-21 | eur-123, eur-124, eur-125, eur-127, eur-128 |
| 60 | `lr-europe` | lr | europe | aucune brochure Europe ; mentions : Agriculture, Électricité, IA, Produire plus, Logement (les 2 derniers ajoutés le 22/12 : sur-transposition, veille à Bruxelles ; PDF lus en copie locale ; Compétitivité, Famille, École vérifiées : rien de neuf) | livré (tirage 5/18 ; eur-141 un tour 2↔3 ; eur-137 un tour 5↔6 (explication sobre) ; 2 réponses du chercheur refusées de suite (dates) ; eur-130, eur-141 et eur-144 à relire en priorité, voir journal) ; attend la relecture de l'éditeur | 2026-12-22 | eur-130, eur-134, eur-137, eur-141, eur-144 |
| 61 | `place-publique-europe` | place-publique | europe | Livret Révolution écologique (emprunt européen, aérien « au niveau européen » ; taxe UE sur les superprofits déjà relevée en economie ; version HTML du site et projets PS / Place publique écartés par l'éditeur le 22/12) | livré (tirage 2/2 : lot mince ; eur-148 englobe eco-281 et eco-282, gardée sur décision de l'éditeur ; eur-148 un tour 5↔6 décidé par l'orchestrateur ; eur-148 à relire en priorité, voir journal) ; attend la relecture de l'éditeur | 2026-12-22 | eur-148, eur-149 |
| 62 | `pcf-europe` | pcf | europe | 20 mesures (n° 18, sécurité européenne ; n° 8 déjà relevée en economie ; Plan Climat Empreinte2050 non déclaré, à l'inventaire : décision de l'éditeur) | livré (tirage 1/1, lot mince ; extrait gardé sur décision de l'éditeur (cas limite) ; eur-150 un tour 5↔6 (explication sobre, automatique) ; auditeur : forme, moyenne ; eur-150 à relire en priorité, voir journal) ; attend la relecture de l'éditeur | 2026-12-22 | eur-150 |
| 63 | `dlf-europe` | dlf | europe | Affaires européennes ; Économie et finances ; Affaires étrangères ; Automobilistes ; Français de l'étranger ; Logement ; Produire en France ; Refonder et moraliser notre démocratie et Intelligence artificielle (ajoutés le 22/12, décision de l'éditeur) | livré (tirage 5/31 ; étape 1 refaite une fois (doublons et fragments), cas limites gardés par l'éditeur ; eur-152 à trancher (forme contre fidélité, non livrée) ; eur-160 deux tours 5↔6 ; eur-163 et eur-170 un tour 2↔3 ; eur-163 un tour 5↔6 ; voir journal) ; attend la relecture de l'éditeur | 2026-12-22 | eur-153, eur-160, eur-163, eur-170 |
| 64 | `pcf-europe-complement` | pcf | europe | Résumé du Plan Climat Empreinte2050 (politique climatique commune, fonds international) | en pause (complément du lot n° 62 (1/1) : 4 places libres ; tirage c1 : 1/1 (eur-182), extrait « fonds international pour le climat » écarté par l'éditeur avant `creer` ; eur-182 À TRANCHER (forme contre fidélité : deux tours 2↔3, un tour 2↔8, un tour 5↔6) ; rien livré, tirage non publié ; voir journal) | 2026-12-23 | |
| 65 | `pcf-ecologie-complement` | pcf | ecologie | Résumé du Plan Climat Empreinte2050 (l'essentiel du document ; mesures seules, pas les résultats de modélisation) | livré (complément du lot n° 34 (2/2) : 3 places libres ; tirage c1 : 3/58 ; « la prime auto-social » écarté et 17 cas limites gardés par l'éditeur avant `creer` ; env-519 deux tours 5↔6 (le 2e décidé par l'éditeur) ; env-521 à relire en priorité (« Superphénix » : forme, auditeur moyenne) ; env-535 (« et de personnel » ajouté) ; empreinte du Plan Climat à poser après le dernier lot qui le lit ; voir journal) ; attend la relecture de l'éditeur | 2026-12-24 | env-519, env-521, env-535 |
| 66 | `pcf-sante-complement` | pcf | sante | Plan Jeunesse 2027-2032 (cas limite : médecin scolaire) | livré (complément du lot n° 6 (3/3) : 2 places libres ; tirage c1 : 2/2 (proposition n° 4, médecine scolaire, gardée en sante par l'extracteur comme prévu à l'inventaire) ; san-265 un tour 5↔6 (explication sobre, automatique) ; san-266 un tour 5↔6 (« 13 000 » non sourcé : décision de l'orchestrateur ; chiffre attribué aux auteurs de la mesure) ; san-266 à relire en priorité (« dépistages » confirmé indirectement ; 12 572 élèves en 2018 selon le Sénat, citation non affichée : une citation par URL) ; empreinte du Plan Jeunesse à poser après le lot n° 68 ; voir journal) ; attend la relecture de l'éditeur | 2026-12-24 | san-265, san-266 |
| 67 | `pcf-securite-complement` | pcf | securite | Résumé du Plan Climat Empreinte2050 (sécurité civile, pompiers) | à faire (complément du lot n° 41 (3/3) : 2 places libres) | | |
| 68 | `pcf-education-complement` | pcf | education | Plan Jeunesse 2027-2032 ; Résumé du Plan Climat Empreinte2050 (recherche, CFA du bâtiment, rénovation des écoles ; doublons repérés : 90 000 enseignants, Parcoursup) | à faire (complément du lot n° 27 (4/4) : 1 place libre) | | |
| 69 | `pcf-economie-complement` | pcf | economie | Résumé du Plan Climat Empreinte2050 (nationalisations, pôle public de l'assurance ; doublons repérés : EPR2 et petits réacteurs, TotalEnergies et banques, fin des exonérations) | à faire (complément du lot n° 13 (5/23) : aucune place libre, « tout voir » seulement) | | |
| 70 | `pcf-travail-complement` | pcf | travail | Résumé du Plan Climat Empreinte2050 (seuil de chaleur, comités d'entreprise, emplois publics) | à faire (complément du lot n° 20 (5/6) : aucune place libre, « tout voir » seulement) | | |
| 71 | `dlf-sante-complement` | dlf | sante | Projet 2027 : Santé (plus de 100 mesures ; doublons repérés : bourse contre installation, hôpital à 45 minutes, suppression des ARS) | à faire (complément du lot n° 7 (5/18) : aucune place libre, « tout voir » seulement) | | |
| 72 | `dlf-travail-complement` | dlf | travail | Projet 2027 : Santé (arrêts de travail) | à faire (complément du lot n° 21 (5/38) : aucune place libre, « tout voir » seulement) | | |
| 73 | `dlf-education-complement` | dlf | education | Projet 2027 : Santé (cas limites : études de médecine, médecine scolaire) | à faire (complément du lot n° 28 (5/100) : aucune place libre, « tout voir » seulement) | | |
| 74 | `dlf-immigration-complement` | dlf | immigration | Projet 2027 : Santé (AME : doublon probable) | à faire (complément du lot n° 49 (5/32) : aucune place libre, « tout voir » seulement) | | |

Décisions de l'éditeur (06/12/2026) : **tous les thèmes de chaque parti retenu**, exhaustivement ;
la file est rangée **par thème** (un thème est complet pour tous les partis avant le suivant :
on ne publie pas un thème où un seul parti aurait ses questions). Partis sans programme 2027
(`rn`, `reconquete`) et Les Écologistes (en attente) : leurs 9 lots s'ajoutent ici, en fin de
file, dès que leur programme est publié et déclaré. Un lot dont l'inventaire ne trouve aucun
document est marqué `sans document` (la veille le rouvrira), pas supprimé.

### Notes de l'inventaire (plan 3 quinquies, 06/12/2026)

- **Règle appliquée** (décision de l'éditeur) : exhaustif. Un lot reçoit tout document qui
  contient **au moins une mesure** du thème. Si l'étape 1 n'en extrait finalement aucune, le
  lot passe `sans document`. La **défense** fait partie du thème `securite`.
- **Abréviations de la colonne « Documents »** : « Livre P2 ch. 1 » = Livre-programme, partie 2,
  chapitre 1 (`lfi`) ; « 20 mesures (n° …) » = page « Nos propositions » (`pcf`), numéros
  des mesures concernées ; les autres noms sont la fin du titre dans `partis.json`.
- **`dlf`** : le badge « Projet 2027 » de debout-la-france.fr/notre-projet/ est la catégorie
  WordPress n° 925 « 2027 » (20 pages, vérifiable :
  debout-la-france.fr/wp-json/wp/v2/dt_portfolio_category/925). Les pages hors catégorie
  (santé, retraites, enseignement supérieur, environnement-énergie…) datent de 2022 et ne
  sont **pas** déclarées. La veille doit revérifier cette catégorie : des pages y entreront.
  **22/12/2026** : la page Santé (/projet/sante/, réécrite, modifiée le 18/12/2026) est entrée dans la
  catégorie (repérée au lot n° 63) : déclarée sur décision de l'éditeur.
- **`lr`** : les 8 brochures PDF contiennent du vrai texte (polices et table Unicode), mais
  l'outil de lecture web n'en tire rien, et 5 dépassent sa limite de 10 Mo. Avant le premier
  lot `lr`, **l'éditeur tranche** comment les lire : copie locale (précédent du pilote) avec
  un extracteur de texte, par exemple `pdftotext` de Poppler, qui n'est pas installé.
  Les thèmes « mention » ou « aucune brochure » n'ont donc **pas pu être vérifiés** : ils
  restent `à faire`, et c'est l'étape 1 qui dira s'ils sont `sans document`.
  **Décidé le 08/12/2026 (lot n° 11)** : copie locale des PDF dans `travail/<lot>/copies-sources/`,
  puis extraction du texte avec pypdf (`texte.py`, comme au lot n° 8 ; marqueurs
  « === PAGE n === »). Vaut pour tous les lots `lr`.
- **`place-publique`** : l'URL déclarée est désormais la **version accessible** du livret
  (même contenu ; le PDF graphique ne livre aucun texte). La 2e partie (biodiversité, eau,
  agriculture, pêche, alimentation, pollutions, santé) est annoncée « dans quelques
  semaines » : à déclarer dès sa parution, et le lot n° 5 sera rouvert.
- **`renaissance`** : la page d'ensemble donne seulement le **titre** de chaque mesure ; le
  détail est sur ~173 pages `/programme/mesures/…`, non déclarées. À l'étape 1, l'extracteur
  cite le titre, ou l'éditeur décide de déclarer les pages de mesures utiles.
  **Décidé le 07/12/2026 (lot n° 2)** : on déclare les fiches `/programme/mesures/…` du thème
  et l'extracteur cite un seul extrait par mesure, pris de la fiche (consigne ponctuelle,
  à rendre permanente ou non par l'éditeur).
  **Lot n° 9 (07/12/2026)** : même cas ; l'éditeur a fait déclarer les 30 fiches manquantes des
  catégories « Économie » et « Finances publiques » de la page d'ensemble (32 fiches en tout).
  **Lot n° 58 (21/12/2026)** : la page d'ensemble renvoie désormais à un **programme complet en PDF** (72 pages,
  créé le 10/12/2026, https://doc.attal.app/programme.pdf), déclaré sur décision de l'éditeur. Les 8 thèmes livrés
  avant n'ont pas été comparés à ce PDF : à faire en session d'outils.
- **`lfi`** : la page « accords de coalition » est un **projet de protocole LFI–Écologistes**,
  non signé, qui « n'a pas l'exhaustivité d'un programme ». Elle n'est pas déclarée : à revoir
  après le vote des adhérents écologistes (mi-décembre). L'introduction du livre (quelques
  annonces, reprises dans la partie 5) n'est pas déclarée non plus.
- **Périmètre du thème `education`** (décidé par l'éditeur le 09/12/2026, lot n° 22, vaut pour les lots
  n° 22 à 28) : école de la maternelle au lycée ; enseignants et personnels ; enseignement supérieur et
  recherche ; vie étudiante (bourses, logement) ; formation professionnelle initiale et continue ;
  apprentissage ; orientation ; scolarisation des élèves handicapés (AESH) ; petite enfance (crèches) ;
  protection de l'enfance. Hors thème : soins, salaires et droit du travail en général, culture et sport
  hors école. À rappeler dans la consigne de l'extracteur. Doublons entre thèmes : retirés avant tirage
  (décision du lot n° 21 reconduite ; script `travail/lfi-education/copies-sources/doublons.py`).
- **Périmètre du thème `ecologie`** (décidé par l'éditeur le 10/12/2026, lot n° 29, vaut pour les lots
  n° 29 à 35) : climat et planification écologique ; énergie (dont nucléaire et renouvelables) ; transports
  et mobilités ; rénovation énergétique des logements ; agriculture et alimentation ; pêche, mer et océans ;
  eau ; biodiversité ; forêts ; pollutions et déchets ; adaptation au changement climatique ; bien-être animal.
  Hors thème : services publics ruraux, numérique et spatial sauf volet environnemental explicite, fiscalité
  générale. À rappeler dans la consigne de l'extracteur. Doublons entre thèmes : retirés avant tirage
  (décision du lot n° 21 reconduite ; script `travail/lfi-ecologie/copies-sources/doublons.py`).
- **Périmètre du thème `securite`** (décidé par l'éditeur le 13/12/2026, lot n° 36, vaut pour les lots
  n° 36 à 42) : police et gendarmerie ; justice pénale, peines et prisons ; libertés publiques, état d'urgence,
  renseignement et surveillance ; terrorisme ; drogues ; violences, dont violences faites aux femmes et aux enfants
  (TOUTES les mesures contre les violences sexistes et sexuelles : prévention, plainte, justice, protection et
  accompagnement des victimes) ; défense, armées, dissuasion, alliances militaires (OTAN) ; sécurité civile et
  pompiers ; cybersécurité. Hors thème : immigration, Constitution et institutions, Europe, droit du travail en
  général, diplomatie non militaire. À rappeler dans la consigne de l'extracteur. Doublons entre thèmes : retirés
  avant tirage, y compris la même mesure avec une autre phrase (décision du 13/12/2026, lot n° 31) : donner à
  l'extracteur la liste `deja-releves.txt` des citations du parti dans data/tirages.json (oubli au lot n° 36).
- **Périmètre du thème `immigration`** (décidé par l'éditeur le 18/12/2026, lot n° 43, vaut pour les lots
  n° 43 à 49, plage corrigée le 21/12/2026) : entrée et séjour, visas et titres de séjour ; asile et réfugiés ; régularisation ; éloignement et
  rétention (CRA, mineurs) ; nationalité et naturalisation (droit du sol) ; droits propres aux étrangers (AME, travail,
  logement) ; accueil et intégration ; politique migratoire européenne (pacte sur la migration et l'asile, Frontex,
  Schengen) et accords avec les pays de départ ; droit de vote des étrangers aux élections locales (immigration, pas
  institutions) ; lutte contre le racisme et les discriminations liées à l'origine (incluse : sinon dans aucun thème).
  Hors thème : diplomatie et coopération sans lien avec les migrations, francophonie, discriminations sans lien avec
  l'origine. À rappeler dans la consigne de l'extracteur. Doublons entre thèmes : retirés avant tirage, y compris la
  même mesure avec une autre phrase (liste `deja-releves.txt`, script `travail/lfi-immigration/copies-sources/deja.py`).
- **Périmètre du thème `institutions`** (décidé par l'éditeur le 21/12/2026, lot n° 50, vaut pour les lots
  n° 50 à 56) : Constitution et changement de régime ; élections, mode de scrutin, droit de vote ; Parlement et
  gouvernement ; référendum, pétitions, participation citoyenne ; élus et mandats ; éthique de la vie publique,
  lobbying, conflits d'intérêts ; fonction publique et haute administration ; collectivités, décentralisation, statut
  des Outre-mer ; Défenseur des droits et autorités indépendantes ; laïcité et cultes ; médias (concentration,
  déontologie) et audiovisuel public ; services publics (présence, accès, accueil physique, poste) ; numérique : volet
  démocratique seul (transparence, données publiques ouvertes, numérique dans l'action publique et les procédures
  citoyennes). Hors thème : logement ; prestations sociales et droit du travail en Outre-mer ; infrastructures
  numériques, cloud, accès à Internet, IA ; droit de vote des étrangers (immigration) ; justice pénale (securite).
  À rappeler dans la consigne de l'extracteur. Doublons entre thèmes : retirés avant tirage, y compris la même mesure
  avec une autre phrase (liste `deja-releves.txt`, script `travail/lfi-institutions/copies-sources/deja.py`).
- **Périmètre du thème `europe`** (affiché « Europe / International » ; décidé par l'éditeur le 21/12/2026, lot n° 57,
  vaut pour les lots n° 57 à 63) : Union européenne (traités, institutions, budget, élargissement, primauté du droit,
  application ou refus de ses règles) ; mesures sectorielles qui visent à changer, suspendre, refuser ou créer une
  règle, un budget ou une politique de l'UE (PAC, énergie, BCE, concurrence…) ; droits garantis au niveau européen ;
  clause de défense mutuelle et Europe de la défense comme politique de l'UE ; commerce international (accords de
  libre-échange, droits de douane, taxes aux frontières de l'UE) ; international : ONU, droit et justice
  internationaux, conflits, aide au développement, relations avec les autres régions du monde, coopérations, dettes
  d'États étrangers, francophonie, réseau diplomatique. Hors thème : OTAN, armées, exportations d'armes, dissuasion
  (securite) ; pacte migration et asile, Frontex, Schengen, visas (immigration) ; référendum national sur un traité
  (institutions) ; mesure nationale qui cite seulement l'Europe. À rappeler dans la consigne de l'extracteur. Doublons
  entre thèmes : retirés avant tirage, y compris la même mesure avec une autre phrase. Avant l'étape 1, chercher les
  autres documents déclarés du parti qui parlent d'international (script `travail/lfi-europe/copies-sources/reperage.py`).
- **Inventaire du 22/12/2026** (documents repérés aux lots n° 62 et 63 ; décisions de l'éditeur) : déclarés
  `pcf` « Plan Jeunesse 2027-2032 » (PDF du site de campagne, 12/11/2026, 10 propositions) et « Résumé du Plan
  Climat Empreinte2050 » (résumé seul : c'est lui que lie le site de campagne ; hébergé sur revue-progressistes.org,
  41 Mo ; la version intégrale n'est ni déclarée ni lue) ; `dlf` « Projet 2027 : Santé ». Empreintes laissées
  fictives (elles se posent après traitement ; copies locales dans `travail/pcf-europe/copies-sources/site/` et
  `travail/dlf-europe/copies-sources/sante.*`). Le Plan Climat mêle mesures et résultats de modélisation (« la part
  du vélo sera multipliée par 6 ») : l'extracteur ne garde que les mesures.
  **Lots livrés touchés** (11 lots, 8 thèmes ; traités par les lots complémentaires n° 64 à 74, définis en session
  d'outils le 22/12/2026 : docs/chaine-agents.md, « Lot complémentaire » ; les lots livrés ne sont pas rouverts) :
  Plan Jeunesse → n° 27 (education, 4/4) et n° 6 (sante, cas limite : médecin scolaire) ; Plan Climat → n° 34
  (ecologie, 2/2 : l'essentiel), 13 (economie : nationalisations, pôle public de l'assurance), 20 (travail : seuil
  de chaleur, comités d'entreprise, emplois publics), 27 (education : recherche, CFA du bâtiment, rénovation des
  écoles), 41 (securite : sécurité civile, pompiers) et 62 (europe, 1/1 : politique climatique commune, fonds
  international) ; Santé `dlf` → n° 7 (sante, 5/18 : plus de 100 mesures), 49 (immigration : AME, doublon probable),
  21 (travail : arrêts de travail), 28 (education, cas limites : études de médecine, médecine scolaire).
  Doublons déjà repérés : 90 000 enseignants, Parcoursup, 20 EPR2 et 12 petits réacteurs, nationalisation de
  TotalEnergies et des banques, fin des exonérations (`pcf`) ; bourse contre installation, hôpital à 45 minutes,
  suppression des ARS (`dlf`).
- **À trancher par l'éditeur, pilote `lfi-sante`** : d'autres documents de 2027 contiennent
  des mesures de santé absentes du pilote : livre P3 ch. 1 (~9), P3 ch. 2 (~12), P3 ch. 3
  (~5), plan handicap. On peut compléter le lot n° 1 par un lot complémentaire, ou laisser
  le pilote en l'état.
- **À trancher par l'éditeur** : votre idée d'un agent dédié aux lots « minces » (1 à 3
  mesures, ex. `place-publique-travail`, `pcf-europe`). Ce serait un changement de
  procédure (docs/chaine-agents.md), pas fait ici.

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

## Message d'ouverture de l'inventaire (plan 3 quinquies)

```text
Plan 3 quinquies de docs/file-des-lots.md : inventaire des documents.
Pour chaque lot « à faire » de la file, cherche sur le site officiel du parti (URL dans le
tableau « Candidats retenus ») les pages, chapitres ou livrets qui traitent le thème du lot.
Propose-moi les documents à déclarer, parti par parti ; je valide avant tout ajout à
data/partis.json (empreinte : py tools/empreinte.py calculer). Remplis ensuite la colonne
« Documents » de la file ; un lot sans aucun document passe au statut « sans document ».
Lecture ciblée : CLAUDE.md, docs/file-des-lots.md, data/partis.json.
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
