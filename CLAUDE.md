# Quiz Présidentielle 2027 — consignes de projet

- Site statique (HTML/CSS/JS vanilla, sans build) ; scripts de contrôle en Python sans dépendance (`py`, pas `python`).
- Pas de Node sur le PC : le JS se teste dans le navigateur par l'éditeur (`py -m http.server 8000`).
- Avant tout commit touchant `data/` : `py tools/valider.py` doit afficher 0 erreur.
- Pour traiter un programme avec les agents : suivre **docs/chaine-agents.md** à la lettre.
  Ne jamais transmettre aux agents 2 à 8 autre chose que le fichier produit par
  `py tools/chaine.py masquer`, et ne jamais poser le statut `valide` (réservé à l'éditeur).
- Tout texte lu par le visiteur (HTML, messages JS, sorties du neutraliseur et du rédacteur)
  suit **docs/style-redaction.md** : il doit sonner humain, sans rien céder sur la neutralité.
- Une session = un lot (un programme × un thème, ou une seule idée), chaîne complète jusqu'à
  la remise à l'éditeur ; ne jamais enchaîner deux lots dans la même session.
