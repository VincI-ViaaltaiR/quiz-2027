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
l'extracteur : `lfi`, l'URL notée au § 0, `sante`.

Si l'extracteur lit une page de chapitre au lieu de `programme_url`, `chaine.py controler 1`
affiche l'avertissement « programme_url diffère » : c'est attendu ici, à noter au journal.

## 2. Journal de bord (à remplir pendant le pilote)

| Étape | Durée | Relances de l'agent | Erreurs `controler` | Remarques |
| --- | --- | --- | --- | --- |
| 1 extracteur | | | | Nb d'extraits : |
| 2 neutraliseur | | | | |
| 3 contrôleur fidélité | | | | Nb de fiches renvoyées en 2 : |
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
3. **Intégration des réponses dans `fiches.json`** : faite à la main par l'orchestrateur.
   Combien de temps / d'erreurs ? Si c'est pénible, la scripter dans `chaine.py`.
4. **Empreinte** : une page de chapitre peut changer sans que la page d'accueil
   `programme/laec/` change. Faut-il suivre l'URL du chapitre plutôt que celle de l'accueil ?
5. **Une session par lot** : le lot santé complet a-t-il tenu dans une session (durée,
   longueur du contexte, interruptions) ? Sinon, faut-il découper un thème en sous-axes ?

6. **Veille sur plusieurs documents** : `partis.json` ne suit qu'une URL par parti
   (`programme_url`). Avec un plan thématique en plus du livre, faut-il suivre plusieurs
   empreintes par parti (une par document traité) ?

## 4. Fin du pilote

1. Remise à l'éditeur comme prévu (docs/chaine-agents.md, « Fin du lot »).
2. Calculer l'empreinte de l'URL **réellement traitée** et la recopier dans `programme_hash`
   (avec `programme_date` = date du traitement) :
   `py tools/empreinte.py calculer <URL>`.
   Tant que la valeur reste `sha256:fictif`, la veille ignore le parti : c'est voulu, on ne
   surveille un programme qu'une fois traité.
3. Me rapporter le journal (§ 2) et les réponses aux questions (§ 3) : on décide ensemble
   des ajustements avant d'ouvrir d'autres programmes.
