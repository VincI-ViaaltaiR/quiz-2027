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

## Déroulé pas à pas

À chaque étape N (2 à 8) le cycle est identique :

1. `py tools/chaine.py masquer N travail/<lot>` (option `--ids a,b` pour ne relancer que certaines fiches) ;
2. lancer l'agent N en lui donnant **le contenu de `etape-N-entree.json` tel quel**, rien d'autre ;
3. enregistrer sa réponse brute dans `etape-N-sortie.json` ;
4. `py tools/chaine.py controler N travail/<lot>` : en cas d'ERREUR, relancer l'agent en lui citant les erreurs ;
5. intégrer la réponse dans `fiches.json` (tableau ci-dessous), puis
   `py tools/valider.py --propositions travail/<lot>/fiches.json`.

| Étape | Agent | Intégration dans `fiches.json` |
| --- | --- | --- |
| 1 | extracteur | Lui donner : id du parti, `programme_url`, thème. Puis `py tools/chaine.py creer travail/<lot>` |
| 2 | neutraliseur | Copier `texte_neutre` ; supprimer `retour` s'il existe |
| 3 | controleur-fidelite | Fiche non fidèle → `"retour": {"vers": 2, "depuis": 3, "motif": "<ecarts>"}`, refaire l'étape 2 pour elle |
| 4 | regroupeur | Voir « Regroupement » ci-dessous |
| 5 | redacteur | Copier `explication` |
| 6 | chercheur-sources | Copier `sources` dans `sources_proposees` ; une `remarque` qui contredit un chiffre → `retour` vers 5. Liste vide (aucune analyse) : `masquer 7` saute la fiche → `sources: []`, statut `sources_ok` |
| 7 | verificateur | Voir « Sources validées » ci-dessous |
| 8 | auditeur-neutralite | `RETOUR → étape 2` affiché → `retour` vers 2 avec `indice` comme motif, puis refaire 2, 3, 8. Sinon statut `neutre_ok` |

Chaque changement de statut ajoute une ligne à `historique` :
`{"date": "AAAA-MM-JJ", "etape": "<nouveau statut>", "par": "agent-<nom>"}`.

### Regroupement (étape 4)

Pour chaque groupe validé par `controler 4` :
- si le groupe contient une proposition **déjà en base** : ajouter les `origines` des fiches nouvelles
  à cette proposition dans `data/propositions.json` ; elle repasse au statut `neutre_ok`
  (l'éditeur doit revoir une attribution modifiée) ;
- sinon : garder la première fiche du groupe et lui ajouter les `origines` des autres ;
- les fiches absorbées passent en `rejete` avec `"notes": "regroupée dans <id>"` (on n'efface rien).

### Sources validées (étape 7)

`controler 7` liste les sources écartées et les fiches à renvoyer à l'étape 6.
Pour une fiche dont les sources restantes respectent l'équilibre :
1. ajouter chaque source retenue à `data/sources.json`, avec un `id` du type
   `src-<auteur>-<AAAA>-<MM>` et `"verifie_le": "<date du jour>"` (réutiliser l'id si l'URL y est déjà) ;
2. mettre ces ids dans `sources` de la fiche, supprimer `sources_proposees` ;
3. statut `sources_ok`.

Aucune source retenue et aucune trouvée : `"sources": []` est autorisé (« Aucune analyse indépendante identifiée »).
Une seule source retenue : retour à l'étape 6 (jamais une source isolée).

## Fin du lot : remise à l'éditeur

1. Copier les fiches au statut `neutre_ok` dans `data/propositions.json`.
2. `py tools/valider.py` doit afficher 0 erreur.
3. **L'éditeur** relit chaque fiche (citation ↔ programme, texte neutre, explication, sources),
   puis passe celles qu'il approuve en `valide` avec `"par": "editeur"`, et committe.

## Rappels

- Ne jamais transmettre `fiches.json`, `etape-1-sortie.json` ou `data/` à un agent 2 à 8.
- Ne jamais corriger soi-même un texte neutre ou une explication : le renvoyer à l'agent concerné.
- Un programme volumineux se traite thème par thème : une session par lot (voir « Une session = un lot »).
