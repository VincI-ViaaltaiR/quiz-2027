# Chaîne d'agents à l'aveugle — procédure

Ce document décrit comment un programme devient des questions du quiz.
Il s'adresse à la **session Claude Code principale** (l'orchestrateur) et à **l'éditeur** (vous).

## Principe

- Huit agents (`.claude/agents/`), chacun avec un rôle étroit et un minimum d'informations.
- **Seul l'extracteur (étape 1) connaît le parti.** Les agents 2 à 8 reçoivent uniquement
  le fichier produit par `tools/chaine.py masquer` (liste blanche de champs, noms remplacés
  par « [parti masqué] », refus si une fuite subsiste).
- Les agents 2 à 8 n'ont **aucun accès au disque** : ils ne peuvent pas ouvrir `data/` ni
  `fiches.json`. Le chercheur et le vérificateur n'ont que des outils web.
  Limite connue : Claude Code ne permet pas un agent « zéro outil ». Les agents 2 à 5 et 8
  fonctionnent donc par **liste noire** (`disallowedTools`, dont `mcp__*` pour tous
  les outils MCP) : un futur outil de Claude Code ne serait pas bloqué d'office. La vraie
  protection reste le masquage ; la liste noire est une seconde ceinture.
  Vérification (avant le pilote, et après chaque mise à jour de Claude Code) : dans une
  session ouverte dans ce dossier, lancer l'agent et lui demander de lister ses outils.
- Les agents **ne modifient aucun fichier** : ils répondent en JSON, l'orchestrateur enregistre
  la réponse, `tools/chaine.py controler` la vérifie, puis l'orchestrateur l'intègre.
- **Rien n'est publié sans l'éditeur** : seul `"par": "editeur"` peut poser le statut `valide`
  (vérifié par `tools/valider.py`).

Limite connue : l'orchestrateur (la session principale) voit tout. Il n'écrit aucun contenu,
il transporte des fichiers ; la neutralité repose sur les agents à l'aveugle et sur l'éditeur.

## Organisation d'un lot

Un lot = **un programme + un thème**, dans `travail/<parti>-<theme>/` (dossier ignoré par git).

### Une session = un lot

Une session Claude Code traite **un seul lot**, de l'étape 1 à la remise à l'éditeur :
- soit **un axe** d'un programme (= un thème) : cas normal ;
- soit **une seule idée** (une proposition, ex. ajout ponctuel ou reprise) : dossier
  `travail/<parti>-<theme>-<mot-clé>/`, et l'on demande à l'extracteur de ne garder que cette
  proposition. (L'option `--ids` de `masquer` sert aux relances, pas à ce cas.)

Pourquoi : un contexte court coûte moins de jetons et de mémoire, chaque session se termine
sur un résultat relisable, et l'orchestrateur ne mélange pas deux programmes. De plus,
`chaine.py creer` numérote les fiches d'après `data/propositions.json` : deux lots ouverts
en parallèle produiraient les **mêmes identifiants**. On termine donc un lot (copie dans
`data/`) avant d'ouvrir le suivant.

- **Ouverture** : nouvelle session dans ce dossier ; ne lire que `CLAUDE.md` et ce document.
- **Clôture** : la session s'achève par « Fin du lot » (plus bas). Si elle doit s'interrompre,
  noter dans `travail/<lot>/journal.md` la dernière étape terminée (après son `controler`)
  et reprendre **dans une nouvelle session** à l'étape suivante.

| Fichier | Qui l'écrit | Contient le parti ? |
| --- | --- | --- |
| `etape-1-sortie.json` | orchestrateur (réponse de l'extracteur) | oui |
| `fiches.json` | `chaine.py creer`, puis orchestrateur | oui |
| `tirage.json` | `chaine.py tirer` (une seule fois) | oui |
| `etape-N-entree.json` | `chaine.py masquer N` | **non** |
| `etape-N-sortie.json` | orchestrateur (réponse de l'agent N) | non |
| `etape-N-integree.txt` | `chaine.py integrer` (empreinte de la réponse intégrée) | non |

## Déroulé pas à pas

### Étape 1 (extracteur)

1. Vérifier que les documents à lire sont **déclarés** dans `data/partis.json` (`documents` :
   titre, url, `"empreinte": "sha256:fictif"` tant qu'ils ne sont pas traités). Un extrait tiré
   d'un document non déclaré est refusé : sinon la veille ne le surveillerait pas.
2. Lancer l'extracteur en lui donnant : l'id du parti, **la liste des documents (titre + url)**, le thème.
3. Enregistrer sa réponse dans `etape-1-sortie.json`, puis `py tools/chaine.py controler 1 travail/<lot>`.
4. `py tools/chaine.py creer travail/<lot>`.

### Tirage (juste après l'étape 1)

`py tools/chaine.py tirer travail/<lot>`

Seules **5 mesures par parti et par thème** passent les étapes 2 à 8 (décision du 06/12/2026).
Pourquoi 5 : un score n'est affiché qu'à partir de 5 réponses (`js/score.js`), donc un seul
thème coché suffit au visiteur ; et le quiz reste autour de 30 à 45 questions par thème.

- **Règle** (personne ne choisit) : graine = `parti-thème-date du relevé` ; pour chaque citation,
  empreinte SHA-256 de `graine + retour à la ligne + citation` ; on garde les 5 plus petites.
  Moins de 5 mesures : toutes sont gardées. Le calcul se refait avec n'importe quel outil SHA-256.
- **Une seule fois** : `tirer` refuse un lot qui a déjà son `tirage.json`. Ne jamais l'effacer pour retirer.
- Les mesures non tirées restent dans `fiches.json` ; `masquer`, `retour` et `livrer` les ignorent.
- `livrer` publie le tirage dans `data/tirages.json` (graine, règle, toutes les citations relevées
  avec leur lien, tirées ou non) : le visiteur en lit les mesures non tirées sur `mesures.html` (« tout voir »), une fois au moins une
  mesure tirée du lot validée. `valider.py` refait le tirage et refuse qu'une mesure non tirée
  figure dans `propositions.json`.
- Pas de remplacement : si deux mesures tirées sont regroupées à l'étape 4, le parti en garde 4.
- Les fiches déjà `rejete` (doublons regroupés, cas du pilote tiré après coup) ne participent pas.

### Lot complémentaire (décision du 22/12/2026)

Pour un document déclaré **après** la livraison d'un parti × thème. Le lot livré n'est jamais rouvert :
son `tirage.json` et ses fiches ne bougent pas.

- **Dossier** : `travail/<lot>-complement` (puis `-complement-2`…), un parti × thème comme tout lot.
- **Étape 1** : l'extracteur ne reçoit **que les nouveaux documents**. Avant `creer`, retirer de
  `etape-1-sortie.json` les mesures déjà relevées pour ce parti et ce thème, ou relevées dans un autre
  thème (même règle des doublons, y compris la même mesure avec une autre phrase).
- **`tirer`** (une seule fois, comme toujours) repère seul le complément : graine
  `parti-thème-date du relevé-cK` (K = 1, 2…), n = places libres = 5 moins les mesures déjà tirées
  pour ce parti et ce thème. Une citation déjà présente dans un tirage précédent est refusée.
- **Places libres** : les mesures tirées passent les étapes 2 à 8 comme dans un lot ordinaire.
- **Aucune place libre** (n = 0) : rien n'est tiré, pas d'étapes 2 à 8 ; `livrer` publie seulement
  le tirage. Ses citations apparaissent dans « tout voir » dès qu'une mesure du premier tirage est validée.
- `valider.py` contrôle les rangs (un premier tirage, puis -c1, -c2… sans trou), le n de chaque
  complément et l'absence de citation en double d'un tirage à l'autre.

### Étapes 2 à 8 : un cycle identique

1. `py tools/chaine.py masquer N travail/<lot>` ;
2. lancer l'agent N en lui donnant **le contenu de `etape-N-entree.json` tel quel**, rien d'autre ;
3. enregistrer sa réponse brute dans `etape-N-sortie.json` ;
4. `py tools/chaine.py integrer N travail/<lot>`.
   Cette commande **contrôle** d'abord la réponse (comme `controler N`) et refuse tout en cas
   d'ERREUR : relancer alors l'agent en lui citant les erreurs. Sinon elle verse la réponse dans
   `fiches.json` (et si besoin dans `data/`), trace chaque changement de statut dans `historique`,
   puis relance `valider.py` sur le lot. Elle refuse aussi une réponse déjà intégrée, ou plus
   ancienne que la dernière entrée masquée.
5. **Retours** : si `integrer` affiche « Fiches en retour », les traiter avant d'avancer :
   `py tools/chaine.py masquer <vers> travail/<lot> --retours`, puis reprendre le cycle à partir
   de cette étape, pour ces fiches seulement (`--ids` aux étapes suivantes).
   Tant qu'une fiche porte un retour vers une étape, `masquer` ne la sort à aucune autre :
   sans `--ids`, il l'écarte en le disant ; avec `--ids`, il refuse.
6. **Deux tours au maximum** (décision du 06/12/2026) : une fiche renvoyée deux fois à la même
   étape (ex. neutraliseur ↔ contrôleur de fidélité) n'y retourne pas une troisième fois. Elle
   s'arrête et l'orchestrateur la note au journal, « à trancher par l'éditeur », avec les deux
   motifs. Raison : au pilote, le contrôleur ne convergeait pas toujours (il soulevait de
   nouveaux écarts, voire rejetait sa propre suggestion). Le script ne compte pas les tours :
   c'est à l'orchestrateur de les suivre dans le journal.

`py tools/chaine.py controler N travail/<lot>` reste disponible pour contrôler une réponse sans l'intégrer.

Ce que fait `integrer` à chaque étape (pour relire le résultat, pas pour le refaire à la main) :

| Étape | Agent | Effet dans `fiches.json` |
| --- | --- | --- |
| 2 | neutraliseur | Copie `texte_neutre` ; solde un `retour` vers 2 |
| 3 | controleur-fidelite | Fiche non fidèle → `"retour": {"vers": 2, "depuis": 3, "motif": "<ecarts>"}` |
| 4 | regroupeur | Voir « Regroupement » ci-dessous |
| 5 | redacteur | Copie `explication` ; solde un `retour` vers 5. Retour « explication sobre » → statut `sources_ok` directement (plus rien à vérifier : pas d'étapes 6-7) |
| 6 | chercheur-sources | Copie `sources` dans `sources_proposees`. Liste vide → `sources: []` et retour vers 5 « explication sobre » (pas d'étape 7). Une `remarque` est **affichée** : fait non vérifié ou contredit → c'est à l'orchestrateur de décider (commande `retour`, ci-dessous) |
| 7 | verificateur | Voir « Sources : deux usages » ci-dessous |
| 8 | auditeur-neutralite | Certitude forte sur la **forme** → `retour` vers 2 avec l'`indice` (puis refaire 2, 3, 8 pour elle). Sinon statut `neutre_ok` |

Chaque changement de statut ajoute à `historique` :
`{"date": "AAAA-MM-JJ", "etape": "<nouveau statut>", "par": "agent-<nom>"}`.

### Explication sobre

Une explication ne garde un fait (chiffre, dispositif existant…) que si une source **« fait »**
vérifiée le confirme. Sinon, `integrer` (étape 6 ou 7) renvoie la fiche au rédacteur avec un motif
fixe qui commence par « EXPLICATION SOBRE » : il décrit alors seulement la mesure. Au contrôle de
l'étape 5, un chiffre absent du texte neutre est une ERREUR ; un mot comme « aujourd'hui » ou
« déjà » est un avertissement, à relire. La fiche passe ensuite directement à l'étape 8.

Renvoi décidé par l'orchestrateur (ex. remarque du chercheur qui contredit un chiffre) :
`py tools/chaine.py retour travail/<lot> --id san-003 --vers 5 --depuis 6 --motif "…"`.
Le motif est transmis (masqué) à l'agent : il doit dire **quoi** corriger, pas proposer un texte.

### Regroupement (étape 4)

Pour chaque groupe validé :
- si le groupe contient une proposition **déjà en base** : les `origines` des fiches nouvelles sont
  ajoutées à cette proposition dans `data/propositions.json` ; une proposition `valide` repasse
  au statut `neutre_ok` (l'éditeur doit revoir une attribution modifiée) ;
- sinon : la première fiche du groupe reçoit les `origines` des autres ;
- les fiches absorbées passent en `rejete` avec `"notes": "regroupée dans <id>"` (on n'efface rien) ;
- une seule origine par parti : si le même parti cite la mesure dans deux documents, la première
  citation est gardée, l'autre reste lisible dans la fiche rejetée.

### Sources : deux usages (étapes 6-7)

Décision du 06/12/2026 : chaque source porte un `usage`, et chaque usage a sa règle.

| Usage | Sert à | Règle |
| --- | --- | --- |
| `fait` | vérifier un fait de l'explication | **une** source officielle ou primaire suffit (catégorie `institutionnel`, `academique` ou `international`, jamais un think tank) |
| `avis` | montrer des analyses qui jugent la mesure | facultatif ; si présents : au moins 2, de catégories différentes, et un think tank d'un bord exige un think tank de l'autre |

Une source est retenue si `accessible`, `citation_trouvee` et `appuie_explication` valent tous `true`.
À l'intégration de l'étape 7 :
- les sources retenues sont ajoutées à `data/sources.json` avec leur `usage` (id
  `src-<auteur>-<AAAA>-<MM>`, `verifie_le` = date du jour ; id réutilisé si l'URL y est déjà) ;
- avis plus équilibrés après tri → **tous les avis sont écartés** (ils sont facultatifs, on ne
  relance pas la recherche pour eux) ;
- au moins un `fait` retenu → `sources_ok` ;
- aucun `fait` retenu → retour vers 5, « explication sobre ». Si une source « fait » a été écartée
  pour une raison réparable (lien mort, citation mal recopiée), l'orchestrateur peut préférer
  `retour --vers 6`, dans la limite des deux tours.

Une source de `data/sources.json` sans `usage` (ancien format) est lue comme un avis.

## Fin du lot : remise à l'éditeur

1. `py tools/chaine.py livrer travail/<lot>` : copie les fiches tirées `neutre_ok` dans
   `data/propositions.json` (sans les champs de travail), publie le tirage dans `data/tirages.json`,
   et lance `valider.py`, qui doit afficher 0 erreur.
   Refusé si une fiche n'est pas terminée ; `--partiel` livre seulement les fiches prêtes
   (à noter au journal : les autres attendent une prochaine session).
2. **L'éditeur** relit chaque fiche (citation ↔ document, texte neutre, explication, sources),
   puis passe celles qu'il approuve en `valide` avec `"par": "editeur"`.
3. Pour chaque document traité : `py tools/empreinte.py calculer <url>`, et reporter `empreinte`
   et `traite_le` dans `data/partis.json` (la commande `livrer` affiche la liste des URL).
4. `py tools/valider.py` (0 erreur), puis commit par l'éditeur.

## Rappels

- Ne jamais transmettre `fiches.json`, `etape-1-sortie.json` ou `data/` à un agent 2 à 8.
- Ne jamais corriger soi-même un texte neutre ou une explication : le renvoyer à l'agent concerné.
- Ne jamais modifier `fiches.json` à la main : passer par `integrer`, `retour` ou `livrer`.
- Ne jamais refaire un tirage (ni effacer `tirage.json`) ; ne jamais traiter une mesure non tirée.
- Deux tours au maximum par étape et par fiche ; au-delà, l'éditeur tranche.
- Un programme volumineux se traite thème par thème : une session par lot (voir « Une session = un lot »).
