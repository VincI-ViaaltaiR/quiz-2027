# Lot 4 — Pilote réel : La France insoumise × santé

But : faire passer **un vrai programme** dans toute la chaîne (docs/chaine-agents.md),
**mesurer** ce qui coince, puis décider des ajustements. Rien n'est publié à l'issue
du pilote : le site ne sort pas avec un seul parti réel (cahier des charges).

- Parti : `lfi` (ajouté à `data/partis.json`, empreinte encore fictive : voir § 4).
- Programme : *L'Avenir en commun*, édition 2027 (publiée le 06/11/2026), sur
  <https://melenchon2027.fr/programme/laec/>.
- Thème : `sante`. Dossier du lot : `travail/lfi-sante/` (ignoré par git).
- Le pilote tient en **une session** (règle « Une session = un lot », docs/chaine-agents.md),
  ouverte une fois les préalables du § 0 réglés.

## 0. Avant de commencer (éditeur)

1. **Sources du thème santé** — tranché le 05/12/2026 : *le plus complet et le plus récent,
   les deux si nécessaire* (on veut la neutralité ET l'exhaustivité ; la taille n'est pas un frein).
   - **Plan thématique santé** (source principale, la plus détaillée, novembre 2026) :
     <https://melenchon2027.fr/programme/plans-thematiques/sante/>
     PDF : <https://melenchon2027.fr/wp-content/uploads/2026/11/plan_SANTE_lowres.pdf>
     (page de plus de 70 000 caractères : préférer le PDF pour l'extraction et l'empreinte).
   - **Livre-programme, 6e édition (2027)**, partie 4, chapitre 4 « Faire de la santé un enjeu
     global » — à extraire aussi, pour les mesures absentes du plan :
     <https://melenchon2027.fr/programme/livre/le-gout-du-futur-aux-nouvelles-frontieres-de-l-humanite/chapitre4>
   - Pourquoi le doute « 2025 / 2027 » est levé : la seule mention « édition 2025 » est un lien
     du menu ; `/programme2025/livre/` affiche la même table que `/programme/livre/`, dont la
     couverture porte « édition 2027 », et la page « Découvrir » annonce la « 6e édition ».
     Aucune date de publication n'est affichée sur ces pages (le 06/11/2026 vient d'ailleurs).
   - Deux documents pour une même mesure → l'extracteur cite les deux (`citations`), le
     regroupeur fusionnera les doublons. Si le lot déborde d'une session : sous-axes (voir § 3, q. 5).
2. **Outils des agents** : dans une session Claude Code ouverte dans ce dossier, lancer chaque
   agent 2 à 8 avec la consigne « liste tes outils, sans rien faire d'autre ». Attendu :
   - neutraliseur, contrôleur, regroupeur, rédacteur, auditeur : aucun outil de lecture
     (pas de Read, Bash, Glob, Grep, WebFetch, ni `mcp__…`) ;
   - chercheur, vérificateur : outils web seulement.
   Un écart → on s'arrête et on corrige l'agent avant d'aller plus loin.
3. Les alias de `lfi` dans `partis.json` vous semblent-ils complets ? (Un nom qui trahit le
   parti et qui manque passerait aux agents à l'aveugle.)

## 1. Déroulé

Suivre **docs/chaine-agents.md à la lettre**, étapes 1 à 8. Pour l'étape 1, donner à
l'extracteur : `lfi`, les **deux documents** déclarés dans `partis.json` (plan santé en PDF,
chapitre 4 du livre), `sante`. Chaque extrait porte l'URL de son document.

## 2. Journal de bord (à remplir pendant le pilote)

| Étape | Durée | Relances de l'agent | Erreurs `controler` | Remarques |
| --- | --- | --- | --- | --- |
| 1 extracteur | ~6 min | 1 (doc 2 tronqué, relu en copie locale) | 0 | Nb d'extraits : 174 (97 plan + 77 livre) |
| 2 neutraliseur | ~3 min | 0 | 0 | Citations en double scindées en mesures distinctes |
| 3 contrôleur fidélité | ~3 min + 3 tours de retours | 3 tours de retours (14 → 3 → 1 → 0) | 0 | Nb de fiches renvoyées en 2 : 14 (délais omis, portée élargie, erreur de définition) ; le contrôleur ne converge pas toujours (voir journal) |
| 4 regroupeur | | | | |
| 5 rédacteur | | | | |
| 6 chercheur sources | | | | Nb de fiches sans source : |
| 7 vérificateur | | | | Nb de sources rejetées : |
| 8 auditeur neutralité | | | | Nb de retours en 2 : |
| Relecture éditeur | | — | — | Nb de fiches approuvées : |

Vérification manuelle de **chaque** citation contre le programme : nombre d'erreurs
d'attribution ou de citation inexacte = `……` (objectif : 0, c'est le risque n° 1).

## 3. Questions que le pilote doit trancher

Points laissés « à réévaluer au pilote » dans les lots précédents :

1. **Seuil de 5 propositions** (`SEUIL_DONNEES_INSUFFISANTES`, js/score.js) : combien de
   propositions santé un programme complet fournit-il réellement ?
2. **Vocabulaire de campagne** (`MOTS_DE_CAMPAGNE`, tools/regles.py) : quels mots marqués
   l'auditeur ou vous avez repérés ? → liste à enrichir.
3. ~~Intégration des réponses dans `fiches.json`~~ : **réglé le 05/12/2026**, scriptée
   (`chaine.py integrer`, `retour`, `livrer`). Au pilote : noter tout cas que le script gère mal.
4. ~~Empreinte de la page d'accueil ou du chapitre~~ : **réglé le 05/12/2026**, on suit chaque
   document réellement traité (voir q. 6).
5. **Une session par lot** : le lot santé complet a-t-il tenu dans une session (durée,
   longueur du contexte, interruptions) ? Sinon, faut-il découper un thème en sous-axes ?

6. ~~Veille sur plusieurs documents~~ : **réglé le 05/12/2026**, `partis.json` porte une liste
   `documents` (une empreinte par document), et `empreinte.py verifier` les suit tous.

## 4. Fin du pilote

1. Remise à l'éditeur comme prévu (docs/chaine-agents.md, « Fin du lot »).
2. Pour **chaque document** traité, calculer l'empreinte et la recopier dans son `empreinte`
   (avec `traite_le` = date du traitement) : `py tools/empreinte.py calculer <URL>`.
   Tant que la valeur reste `sha256:fictif`, la veille ignore le document : c'est voulu, on ne
   surveille un document qu'une fois traité.
3. Me rapporter le journal (§ 2) et les réponses aux questions (§ 3) : on décide ensemble
   des ajustements avant d'ouvrir d'autres programmes.
