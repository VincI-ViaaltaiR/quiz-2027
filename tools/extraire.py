"""Enregistre la réponse d'un agent de la chaîne, sans la recopier à la main.

Pourquoi ce script ? Sous Windows, le fichier tasks/<id>.output d'un agent lancé en
arrière-plan reste vide. La réponse se trouve dans la transcription de l'agent :
  ~/.claude/projects/<projet>/<session>/subagents/agent-<id>.jsonl
Chaque ligne y est un objet JSON (un message). La réponse finale est le champ
« message » du DERNIER appel à l'outil SubagentHandback.

Usage :
  py tools/extraire.py <id-agent> <fichier-de-sortie> [--json]

  --json : ne garde que le premier objet JSON de la réponse (un agent ajoute parfois une
           note après le JSON) ; le texte en trop est affiché, jamais perdu en silence.
"""

import json
import sys
from pathlib import Path

PROJETS = Path.home() / ".claude" / "projects"


def trouver_transcription(id_agent):
    """Cherche agent-<id>.jsonl dans toutes les sessions de tous les projets."""
    id_agent = id_agent.removeprefix("agent-")
    trouves = list(PROJETS.glob(f"*/*/subagents/agent-{id_agent}.jsonl"))
    if len(trouves) != 1:
        sys.exit(f"ERREUR : {len(trouves)} transcription(s) trouvée(s) pour agent-{id_agent}")
    return trouves[0]


def derniere_reponse(chemin):
    """Parcourt la transcription et garde le dernier SubagentHandback (le plus récent gagne,
    au cas où l'agent aurait été relancé dans la même transcription)."""
    reponse = None
    with open(chemin, encoding="utf-8") as f:
        for ligne in f:
            try:
                entree = json.loads(ligne)
            except json.JSONDecodeError:
                continue  # ligne incomplète (agent encore en cours d'écriture)
            contenu = (entree.get("message") or {}).get("content")
            if not isinstance(contenu, list):
                continue
            for bloc in contenu:
                if bloc.get("type") == "tool_use" and bloc.get("name") == "SubagentHandback":
                    reponse = bloc.get("input", {}).get("message")
    if reponse is None:
        sys.exit("ERREUR : aucun SubagentHandback (l'agent tourne-t-il encore ?)")
    return reponse


def garder_json(texte):
    """Renvoie le premier objet JSON du texte et affiche ce qui l'entoure."""
    debut = texte.find("{")
    if debut < 0:
        sys.exit("ERREUR : aucun objet JSON dans la réponse")
    objet, fin = json.JSONDecoder().raw_decode(texte, debut)
    for nom, reste in (("avant", texte[:debut]), ("après", texte[fin:])):
        if reste.strip():
            print(f"--- Texte hors JSON ({nom}), NON enregistré :\n{reste.strip()}\n---")
    return json.dumps(objet, ensure_ascii=False, indent=2)


def main():
    # La console Windows n'est pas en UTF-8 par défaut : sans cela, « é » s'affiche mal.
    sys.stdout.reconfigure(encoding="utf-8")
    args = [a for a in sys.argv[1:] if a != "--json"]
    if len(args) != 2:
        sys.exit(__doc__)
    reponse = derniere_reponse(trouver_transcription(args[0]))
    if "--json" in sys.argv:
        reponse = garder_json(reponse)
    Path(args[1]).write_text(reponse, encoding="utf-8")
    print(f"Réponse enregistrée dans {args[1]} ({len(reponse)} caractères).")


if __name__ == "__main__":
    main()
