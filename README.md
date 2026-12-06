# Quiz Présidentielle 2027

Site statique : on note des propositions anonymes des programmes 2027, puis on découvre les partis qui les portent.

> **Lot 1** : moteur du quiz avec des données **FICTIVES** (`data/`). Ne pas publier en l'état.

## Lancer en local

`fetch` ne fonctionne pas en ouvrant `index.html` par double-clic : il faut un petit serveur.

```powershell
cd C:\Users\balai\Documents\quiz-2027
py -m http.server 8000
```

Puis ouvrir <http://localhost:8000>. `Ctrl+C` dans le terminal pour arrêter.
(Sur ce PC, la commande `python` est un raccourci vers le Microsoft Store ; utiliser `py`.)

## Arborescence

| Chemin | Rôle |
| --- | --- |
| `index.html` | Les 5 écrans (accueil, thèmes, question, récapitulatif, affinité) |
| `methodologie.html` | Page publique de méthode |
| `mesures.html` | « Tout voir » : les mesures relevées mais non tirées (citation + lien) |
| `css/style.css` | Styles, mobile d'abord, mode sombre |
| `js/main.js` | Point d'entrée : navigation et boutons |
| `js/donnees.js` | Chargement des JSON, filtre `statut = valide` |
| `js/quiz.js` | État d'une partie, échelle à 5 niveaux, mélange |
| `js/score.js` | Calcul d'affinité (fonction pure) |
| `js/recap.js` | Affichage du récapitulatif et de l'affinité |
| `js/mesures.js` | Page « tout voir », construite depuis `data/tirages.json` |
| `data/*.json` | Partis, propositions, sources, tirages publiés |
| `tools/regles.py` | Règles communes (statuts, thèmes, équilibre des sources, masquage des noms) |
| `tools/valider.py` | Vérifie la cohérence des JSON, dont le recalcul du tirage (lot 2, plan 3 quater) |
| `tools/chaine.py` | Création des fiches, masquage du parti, contrôle des réponses d'agents (lot 2) |
| `.claude/agents/*.md` | Les 8 agents de la chaîne à l'aveugle (lot 2) |
| `docs/chaine-agents.md` | Procédure pas à pas de la chaîne |
| `docs/pilote-lot4.md` | Pilote réel (LFI × santé) : préalables, journal de bord, questions à trancher (lot 4) |
| `tools/empreinte.py` | Empreinte des programmes et détection des changements (lot 3) |
| `.github/workflows/veille.yml` | Veille hebdomadaire : ouvre une issue si un programme change (lot 3) |
| `.github/workflows/validation.yml` | Lance `valider.py` à chaque push / pull request (lot 3) |

## Vérifier les données

```powershell
py tools/valider.py
```

Code de sortie 0 = aucune erreur. À lancer avant chaque commit qui touche `data/`.
Champ facultatif de `partis.json` : `"alias": ["…"]`, autres noms qui trahiraient le parti
(sigle, surnom des militants) ; ils sont masqués comme le nom et le candidat.

Champ `documents` de `partis.json` : les textes officiels du programme réellement traités
(livre, plan thématique, chapitre…), chacun avec son empreinte :

```json
"documents": [
  {"titre": "Plan thématique santé (novembre 2026)", "url": "https://…/plan.pdf",
   "empreinte": "sha256:…", "traite_le": "2026-12-10"}
]
```

Liste vide = programme 2027 pas encore publié : le parti est cité à la fin du quiz, sans score.
Une citation (`origines[].url`) doit venir d'un document déclaré ici.

## Veille des programmes

Après avoir traité un document, enregistrer son empreinte dans `partis.json` :

```powershell
py tools/empreinte.py calculer https://exemple.fr/programme.pdf   # ou un fichier local : calculer travail\programme.pdf
```

Copier la valeur affichée (`sha256:…`) dans l'`empreinte` du document, et la date du jour dans son `traite_le`.
Chaque lundi, GitHub Actions recalcule les empreintes de tous les documents et ouvre une issue étiquetée
`veille-programmes` si un document a changé ou ne répond plus (une seule issue ouverte à la fois,
complétée par des commentaires). Test manuel : `py tools/empreinte.py verifier`, ou le bouton
« Run workflow » de l'onglet Actions. Les documents à empreinte `sha256:fictif` (pas encore traités) sont ignorés.
La veille ne détecte pas la **parution** d'un nouveau programme : c'est le rôle de la file des lots
(`docs/file-des-lots.md`).
