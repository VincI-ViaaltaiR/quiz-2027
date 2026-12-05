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

`py tools/chaine.py controler N travail/<lot>` reste disponible pour contrôler une réponse sans l'intégrer.

Ce que fait `integrer` à chaque étape (pour relire le résultat, pas pour le refaire à la main) :

| Étape | Agent | Effet dans `fiches.json` |
| --- | --- | --- |
| 2 | neutraliseur | Copie `texte_neutre` ; solde un `retour` vers 2 |
| 3 | controleur-fidelite | Fiche non fidèle → `"retour": {"vers": 2, "depuis": 3, "motif": "<ecarts>"}` |
| 4 | regroupeur | Voir « Regroupement » ci-dessous |
| 5 | redacteur | Copie `explication` ; solde un `retour` vers 5 |
| 6 | chercheur-sources | Copie `sources` dans `sources_proposees`. Liste vide → `sources: []`, statut `sources_ok` (pas d'étape 7). Une `remarque` est **affichée** : si elle contredit un chiffre, c'est à l'orchestrateur de décider (commande `retour`, ci-dessous) |
| 7 | verificateur | Voir « Sources validées » ci-dessous |
| 8 | auditeur-neutralite | Certitude forte sur la **forme** → `retour` vers 2 avec l'`indice` (puis refaire 2, 3, 8 pour elle). Sinon statut `neutre_ok` |

Chaque changement de statut ajoute à `historique` :
`{"date": "AAAA-MM-JJ", "etape": "<nouveau statut>", "par": "agent-<nom>"}`.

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

### Sources validées (étape 7)

Une source est retenue si `accessible`, `citation_trouvee` et `appuie_explication` valent tous `true`.
- Si les sources retenues respectent l'équilibre : chacune est ajoutée à `data/sources.json`
  (id `src-<auteur>-<AAAA>-<MM>`, `verifie_le` = date du jour ; id réutilisé si l'URL y est déjà),
  la fiche garde leurs ids dans `sources` et passe en `sources_ok`.
- Sinon (une seule source, ou aucune, ou une seule orientation) : `retour` vers 6, avec la liste
  des sources écartées comme motif. Jamais de source isolée.

## Fin du lot : remise à l'éditeur

1. `py tools/chaine.py livrer travail/<lot>` : copie les fiches `neutre_ok` dans `data/propositions.json`
   (sans les champs de travail) et lance `valider.py`, qui doit afficher 0 erreur.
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
- Un programme volumineux se traite thème par thème : une session par lot (voir « Une session = un lot »).
