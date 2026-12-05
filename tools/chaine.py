"""chaine.py — Outils de la chaîne d'agents « à l'aveugle » (voir docs/chaine-agents.md).

Un LOT = un dossier travail/<nom>/ (un programme, un thème). Il contient :
    etape-1-sortie.json    réponse de l'agent extracteur (seul à connaître le parti)
    fiches.json            les fiches complètes du lot, AVEC le parti (jamais transmis tel quel)
    etape-N-entree.json    ce que l'agent N a le droit de voir (produit par « masquer »)
    etape-N-sortie.json    la réponse JSON de l'agent N (collée par la session principale)

Commandes (depuis le dossier du projet) :
    py tools/chaine.py creer     travail/lot-x            # étape 1 → fiches.json
    py tools/chaine.py masquer 2 travail/lot-x [--ids a,b] # fiches.json → etape-2-entree.json
    py tools/chaine.py controler 2 travail/lot-x           # vérifie etape-2-sortie.json

Pourquoi un script plutôt qu'une consigne « ne regarde pas le parti » ?
Une consigne peut être oubliée ; un champ qui n'est pas dans le fichier ne peut pas être lu.
C'est le principe de la LISTE BLANCHE : on choisit ce qu'on transmet, au lieu de
choisir ce qu'on retire (une liste noire laisse passer ce à quoi on n'a pas pensé).
"""

import argparse
import re
import sys
from datetime import date
from pathlib import Path

from regles import (CATEGORIES, DATA, MOTS_DE_CAMPAGNE, MOTS_MAX_EXPLICATION, RACINE, THEMES,
                    charger_json, compter_mots, ecrire_json, est_date_iso, est_url,
                    jugements_trouves, motif_des_partis, noms_trouves, problemes_equilibre,
                    sortie_utf8, texte_non_vide)

AGENTS = {
    1: "extracteur",
    2: "neutraliseur",
    3: "controleur-fidelite",
    4: "regroupeur",
    5: "redacteur",
    6: "chercheur-sources",
    7: "verificateur",
    8: "auditeur-neutralite",
}
MASQUE = "[parti masqué]"
CHAMPS_SOURCE_PROPOSEE = ("titre", "auteur", "categorie", "url", "date", "citation")


# --- Contexte commun ------------------------------------------------------

class Contexte:
    """Charge une seule fois ce dont toutes les commandes ont besoin."""

    def __init__(self, dossier):
        self.dossier = Path(dossier)
        if not self.dossier.is_dir():
            sys.exit(f"ERREUR : dossier introuvable : {self.dossier}")
        self.partis = charger_json(DATA / "partis.json")
        self.partis_par_id = {p["id"]: p for p in self.partis}
        self.motif = motif_des_partis(self.partis)
        self.urls_programmes = [p["programme_url"] for p in self.partis]

    def fichier(self, nom):
        return self.dossier / nom

    def masquer_texte(self, texte):
        """Remplace tout nom de parti ou de candidat par [parti masqué]."""
        if self.motif is None or not isinstance(texte, str):
            return texte
        return self.motif.sub(MASQUE, texte)


def afficher_et_quitter(erreurs, avertissements, resume):
    for a in avertissements:
        print(f"AVERTISSEMENT  {a}")
    for e in erreurs:
        print(f"ERREUR         {e}")
    print(f"\n{resume} : {len(erreurs)} erreur(s), {len(avertissements)} avertissement(s).")
    sys.exit(1 if erreurs else 0)


# --- creer : sortie de l'extracteur → fiches.json -------------------------

def controler_extraction(ctx, sortie, erreurs, avertissements):
    """Étape 1 : la seule où le parti apparaît (c'est voulu)."""
    if not isinstance(sortie, dict) or not isinstance(sortie.get("extraits"), list):
        erreurs.append("format attendu : {\"parti\": …, \"programme_url\": …, \"extraits\": [ … ]}")
        return
    parti = ctx.partis_par_id.get(sortie.get("parti"))
    if parti is None:
        erreurs.append(f"parti inconnu « {sortie.get('parti')} » : ajoutez-le d'abord à data/partis.json")
    elif sortie.get("programme_url") != parti["programme_url"]:
        avertissements.append("programme_url diffère de celle de partis.json : est-ce le bon document ?")
    if not sortie["extraits"]:
        erreurs.append("aucun extrait")
    for n, x in enumerate(sortie["extraits"], start=1):
        ou = f"extrait {n}"
        if not isinstance(x, dict):
            erreurs.append(f"{ou} : doit être un objet {{ … }}")
            continue
        if x.get("theme") not in THEMES:
            erreurs.append(f"{ou} : thème inconnu « {x.get('theme')} »")
        if not texte_non_vide(x.get("citation")):
            erreurs.append(f"{ou} : citation vide")
        page = x.get("page")
        if page is not None and not (isinstance(page, int) and page > 0):
            erreurs.append(f"{ou} : page doit être un entier positif ou null")


def prochains_numeros():
    """Pour chaque préfixe (eco, san…), le plus grand numéro déjà pris, dans data/
    ET dans les autres lots en cours (sinon deux lots pourraient créer le même id)."""
    fichiers = [DATA / "propositions.json", *sorted((RACINE / "travail").glob("*/fiches.json"))]
    maxima = {}
    for f in fichiers:
        for p in charger_json(f):
            m = re.match(r"^([a-z]{3})-(\d{3})$", str(p.get("id", "")))
            if m:
                maxima[m[1]] = max(maxima.get(m[1], 0), int(m[2]))
    return maxima


def commande_creer(ctx):
    sortie = charger_json(ctx.fichier("etape-1-sortie.json"))
    erreurs, avertissements = [], []
    controler_extraction(ctx, sortie, erreurs, avertissements)
    if erreurs:
        afficher_et_quitter(erreurs, avertissements, "Extraction refusée")
    if ctx.fichier("fiches.json").exists():
        sys.exit("ERREUR : fiches.json existe déjà dans ce lot (on n'écrase jamais un lot en cours).")

    maxima = prochains_numeros()
    aujourdhui = date.today().isoformat()
    fiches = []
    for x in sortie["extraits"]:
        prefixe = THEMES[x["theme"]]
        maxima[prefixe] = maxima.get(prefixe, 0) + 1
        origine = {"parti": sortie["parti"], "citation": x["citation"], "url": sortie["programme_url"]}
        if x.get("page"):
            origine["page"] = x["page"]
        fiches.append({
            "id": f"{prefixe}-{maxima[prefixe]:03d}",  # :03d = sur 3 chiffres, avec des zéros
            "theme": x["theme"],
            "texte_neutre": "",
            "origines": [origine],
            "explication": "",
            "sources": [],
            "statut": "brouillon",
            "historique": [{"date": aujourdhui, "etape": "brouillon", "par": "agent-extracteur"}],
        })
    ecrire_json(ctx.fichier("fiches.json"), fiches)
    print(f"{len(fiches)} fiche(s) créée(s) dans {ctx.fichier('fiches.json')}")
    print(f"Étape suivante : py tools/chaine.py masquer 2 {ctx.dossier.as_posix()}")


# --- masquer : fiches.json → etape-N-entree.json --------------------------

def retour_pour(fiche, etape, ctx):
    """Si une fiche revient en arrière (boucle du schéma), l'agent doit savoir POURQUOI."""
    retour = fiche.get("retour")
    if isinstance(retour, dict) and retour.get("vers") == etape:
        return ctx.masquer_texte(retour.get("motif", ""))
    return None


def contenu_autorise(etape, fiche, ctx):
    """LA LISTE BLANCHE : pour chaque étape, les seuls champs que l'agent recevra.
    Ni « parti », ni « origines », ni URL de programme (le domaine trahirait le parti)."""
    citations = [ctx.masquer_texte(o.get("citation", "")) for o in fiche.get("origines", [])]
    if etape == 2:
        entree = {"id": fiche["id"], "citations": citations}
        if fiche.get("texte_neutre"):
            entree["texte_neutre_precedent"] = fiche["texte_neutre"]
    elif etape == 3:
        entree = {"id": fiche["id"], "citations": citations, "texte_neutre": fiche["texte_neutre"]}
    elif etape == 4:
        entree = {"id": fiche["id"], "theme": fiche["theme"], "texte_neutre": fiche["texte_neutre"]}
    elif etape == 5:
        entree = {"id": fiche["id"], "texte_neutre": fiche["texte_neutre"]}
    elif etape == 6:
        entree = {"id": fiche["id"], "texte_neutre": fiche["texte_neutre"],
                  "explication": fiche["explication"]}
    elif etape == 7:
        entree = {"id": fiche["id"], "explication": fiche["explication"],
                  "sources_proposees": fiche.get("sources_proposees", [])}
    elif etape == 8:
        entree = {"id": fiche["id"], "texte_neutre": fiche["texte_neutre"],
                  "explication": fiche["explication"]}
    motif = retour_pour(fiche, etape, ctx)
    if motif:
        entree["motif_retour"] = motif
    return entree


# Champ qui doit être rempli AVANT de pouvoir lancer l'étape.
PREREQUIS = {3: "texte_neutre", 4: "texte_neutre", 5: "texte_neutre", 6: "explication",
             7: "sources_proposees", 8: "explication"}


def fuites(objet, ctx, chemin="entree"):
    """Parcourt TOUT l'objet (récursivement) à la recherche d'un indice du parti.
    Deuxième ceinture de sécurité : même si la liste blanche avait un trou, on le verrait ici."""
    trouvees = []
    if isinstance(objet, dict):
        for cle, valeur in objet.items():
            if cle in ("parti", "origines", "url_programme"):
                trouvees.append(f"{chemin}.{cle} : champ interdit")
            trouvees += fuites(valeur, ctx, f"{chemin}.{cle}")
    elif isinstance(objet, list):
        for i, valeur in enumerate(objet):
            trouvees += fuites(valeur, ctx, f"{chemin}[{i}]")
    elif isinstance(objet, str):
        noms = noms_trouves(objet, ctx.motif)
        if noms:
            trouvees.append(f"{chemin} : nomme {', '.join(noms)}")
        for url in ctx.urls_programmes:
            if url and url in objet:
                trouvees.append(f"{chemin} : contient l'URL d'un programme")
    return trouvees


def commande_masquer(ctx, etape, ids):
    if etape not in range(2, 9):
        sys.exit("ERREUR : le masquage concerne les étapes 2 à 8 (l'étape 1 voit le parti par nature).")
    fiches = charger_json(ctx.fichier("fiches.json"))
    choisies = [f for f in fiches if f.get("statut") != "rejete" and (not ids or f["id"] in ids)]
    if ids and len(choisies) != len(ids):
        inconnus = set(ids) - {f["id"] for f in choisies}
        sys.exit(f"ERREUR : id(s) absent(s) ou rejeté(s) dans ce lot : {', '.join(sorted(inconnus))}")

    if etape == 7:
        # Cas AUTORISÉ par le cahier des charges : le chercheur n'a trouvé aucune analyse
        # (sources_proposees = [] ). Il n'y a alors rien à vérifier : la fiche saute l'étape 7.
        # Attention : [] (liste vide, étape 6 faite) ≠ champ absent (étape 6 pas faite).
        sans_source = [f["id"] for f in choisies if f.get("sources_proposees") == []]
        if sans_source:
            print(f"Sans source (« aucune analyse indépendante »), pas d'étape 7 : {', '.join(sans_source)}")
            print("→ pour elles : sources = [], supprimer sources_proposees, statut sources_ok.")
            choisies = [f for f in choisies if f["id"] not in sans_source]
            if not choisies:
                sys.exit("Aucune autre fiche à vérifier : passez directement à l'étape 8.")

    if not choisies:
        sys.exit("ERREUR : aucune fiche à traiter.")

    champ = PREREQUIS.get(etape)
    incompletes = [f["id"] for f in choisies if champ and not f.get(champ)]
    if incompletes:
        sys.exit(f"ERREUR : « {champ} » vide pour {', '.join(incompletes)} : étape précédente à faire.")

    entree = {"etape": etape, "agent": AGENTS[etape],
              "fiches": [contenu_autorise(etape, f, ctx) for f in choisies]}
    if etape == 4:
        # Le regroupeur compare aussi avec les propositions déjà en base, des mêmes thèmes.
        themes = {f["theme"] for f in choisies}
        entree["existantes"] = [
            {"id": p["id"], "theme": p["theme"], "texte_neutre": p["texte_neutre"]}
            for p in charger_json(DATA / "propositions.json")
            if p.get("theme") in themes and p.get("statut") != "rejete" and p.get("texte_neutre")
        ]

    problemes = fuites(entree, ctx)
    if problemes:
        print("Masquage REFUSÉ : l'entrée laisserait deviner le parti.")
        print("(Un texte_neutre ou une explication qui nomme un parti doit être réécrit avant.)")
        afficher_et_quitter(problemes, [], "Fuites")

    chemin = ctx.fichier(f"etape-{etape}-entree.json")
    ecrire_json(chemin, entree)
    print(f"{len(choisies)} fiche(s) masquée(s) → {chemin}")
    print(f"Transmettez le contenu de ce fichier TEL QUEL à l'agent « {AGENTS[etape]} »,")
    print(f"puis enregistrez sa réponse JSON dans {ctx.fichier(f'etape-{etape}-sortie.json')}")


# --- controler : vérifie etape-N-sortie.json ------------------------------

def verifier_ids(entree, sortie_fiches, erreurs):
    """L'agent doit répondre pour CHAQUE fiche reçue, et seulement pour elles."""
    attendus = {f["id"] for f in entree["fiches"]}
    # On ne garde que les ids TEXTE : une IA peut répondre "id": ["eco-001"] (une liste),
    # qui ferait planter set() plus bas (« unhashable type ») au lieu d'un message clair.
    recus = [f.get("id") for f in sortie_fiches if isinstance(f, dict) and isinstance(f.get("id"), str)]
    if len(recus) != len(sortie_fiches):
        erreurs.append("chaque élément de « fiches » doit être un objet { … } avec un « id » texte")
    if len(set(recus)) != len(recus):
        erreurs.append("un même id apparaît plusieurs fois dans la réponse")
    if attendus - set(recus):
        erreurs.append(f"fiches sans réponse : {', '.join(sorted(attendus - set(recus)))}")
    if set(recus) - attendus:
        erreurs.append(f"ids inventés (absents de l'entrée) : {', '.join(sorted(set(recus) - attendus))}")


def controle_texte_neutre(f, ctx, erreurs, avertissements):
    t = f.get("texte_neutre")
    if not texte_non_vide(t):
        erreurs.append(f"{f.get('id')} : texte_neutre vide")
        return
    if noms_trouves(t, ctx.motif):
        erreurs.append(f"{f['id']} : texte_neutre nomme un parti ({', '.join(noms_trouves(t, ctx.motif))})")
    campagne = [m for m in MOTS_DE_CAMPAGNE if m in t.lower()]
    if campagne:
        avertissements.append(f"{f['id']} : vocabulaire de campagne : {', '.join(campagne)}")
    if "!" in t:
        avertissements.append(f"{f['id']} : point d'exclamation dans un texte censé être neutre")


def controle_fidelite(f, ctx, erreurs, avertissements):
    if not isinstance(f.get("fidele"), bool):
        erreurs.append(f"{f.get('id')} : « fidele » doit valoir true ou false")
    elif not f["fidele"]:
        if not texte_non_vide(f.get("ecarts")):
            erreurs.append(f"{f['id']} : non fidèle mais « ecarts » ne dit pas pourquoi")
        else:
            print(f"RETOUR → étape 2 : {f['id']} ({f['ecarts']})")


def controle_explication(f, ctx, erreurs, avertissements):
    e = f.get("explication")
    if not texte_non_vide(e):
        erreurs.append(f"{f.get('id')} : explication vide")
        return
    if compter_mots(e) > MOTS_MAX_EXPLICATION:
        erreurs.append(f"{f['id']} : {compter_mots(e)} mots (maximum {MOTS_MAX_EXPLICATION})")
    if noms_trouves(e, ctx.motif):
        erreurs.append(f"{f['id']} : l'explication nomme un parti")
    phrases = len(re.findall(r"[.!?](\s|$)", e))
    if not 2 <= phrases <= 3:
        avertissements.append(f"{f['id']} : {phrases} phrase(s) (attendu : 2 à 3)")
    if jugements_trouves(e):
        avertissements.append(f"{f['id']} : mots de jugement : {', '.join(jugements_trouves(e))}")


def controle_sources(f, ctx, erreurs, avertissements):
    sources = f.get("sources")
    if not isinstance(sources, list):
        erreurs.append(f"{f.get('id')} : « sources » doit être une liste (vide = aucune analyse trouvée)")
        return
    categories = []
    for n, s in enumerate(sources, start=1):
        ou = f"{f['id']} source {n}"
        if not isinstance(s, dict):
            erreurs.append(f"{ou} : doit être un objet")
            continue
        manquants = [c for c in CHAMPS_SOURCE_PROPOSEE if not texte_non_vide(s.get(c))]
        if manquants:
            erreurs.append(f"{ou} : champ(s) vide(s) : {', '.join(manquants)}")
        if s.get("categorie") not in CATEGORIES:
            erreurs.append(f"{ou} : catégorie inconnue « {s.get('categorie')} »")
        if not est_url(s.get("url")):
            erreurs.append(f"{ou} : url invalide")
        if s.get("date") and not est_date_iso(s["date"]):
            erreurs.append(f"{ou} : date AAAA-MM-JJ attendue")
        # Règle du cahier des charges : le programme d'un parti n'est pas une source d'impact.
        if any(u and str(s.get("url", "")).startswith(u) for u in ctx.urls_programmes):
            erreurs.append(f"{ou} : c'est un programme de parti, pas une analyse")
        categories.append(s.get("categorie"))
    e, a = problemes_equilibre(categories)
    erreurs += [f"{f['id']} : {x}" for x in e]
    avertissements += [f"{f['id']} : {x}" for x in a]


def controle_verification(f, ctx, erreurs, avertissements, entree_par_id):
    proposees = {s.get("url"): s for s in entree_par_id[f["id"]].get("sources_proposees", [])}
    verdicts = f.get("verdicts")
    if not isinstance(verdicts, list):
        erreurs.append(f"{f['id']} : « verdicts » doit être une liste")
        return
    retenues = []
    for v in verdicts:
        if not isinstance(v, dict) or v.get("url") not in proposees:
            erreurs.append(f"{f['id']} : verdict sur une URL qui n'était pas proposée")
            continue
        drapeaux = ("accessible", "citation_trouvee", "appuie_explication")
        if not all(isinstance(v.get(d), bool) for d in drapeaux):
            erreurs.append(f"{f['id']} : {', '.join(drapeaux)} doivent valoir true ou false")
        elif all(v[d] for d in drapeaux):
            retenues.append(proposees[v["url"]].get("categorie"))
        else:
            print(f"Source écartée pour {f['id']} : {v['url']} ({v.get('commentaire', '')})")
    sans_verdict = set(proposees) - {v.get("url") for v in verdicts if isinstance(v, dict)}
    if sans_verdict:
        erreurs.append(f"{f['id']} : {len(sans_verdict)} source(s) sans verdict")
    # Après tri, l'équilibre tient-il encore ? Sinon, retour au chercheur (étape 6).
    e, _ = problemes_equilibre(retenues)
    if e:
        print(f"RETOUR → étape 6 : {f['id']} (après vérification : {'; '.join(e)})")


def controle_audit(f, ctx, erreurs, avertissements):
    if f.get("certitude") not in ("aucune", "faible", "moyenne", "forte"):
        erreurs.append(f"{f.get('id')} : certitude attendue : aucune, faible, moyenne ou forte")
        return
    if f["certitude"] != "aucune" and f.get("cause") not in ("forme", "fond"):
        erreurs.append(f"{f['id']} : cause attendue : forme ou fond")
    if f["certitude"] == "forte" and f.get("cause") == "forme":
        print(f"RETOUR → étape 2 : {f['id']} (parti devinable par la formulation : {f.get('indice', '')})")
    elif f["certitude"] == "forte":
        avertissements.append(f"{f['id']} : identifiable sur le fond, accepté (« on neutralise la forme, pas le fond »)")


def controle_regroupement(ctx, entree, sortie, erreurs, avertissements):
    nouvelles = {f["id"] for f in entree["fiches"]}
    existantes = {p["id"] for p in entree.get("existantes", [])}
    groupes = sortie.get("groupes") if isinstance(sortie, dict) else None
    if not isinstance(groupes, list):
        erreurs.append("format attendu : {\"groupes\": [[\"id1\", \"id2\"], …]} (liste vide si aucun)")
        return
    deja = set()
    for n, g in enumerate(groupes, start=1):
        if not isinstance(g, list) or len(g) < 2:
            erreurs.append(f"groupe {n} : une liste d'au moins 2 ids")
            continue
        # Même garde-fou que dans verifier_ids : un id non texte ferait planter set() plus bas.
        if not all(isinstance(i, str) for i in g):
            erreurs.append(f"groupe {n} : chaque id doit être un texte")
            continue
        for i in g:
            if i not in nouvelles | existantes:
                erreurs.append(f"groupe {n} : id inconnu « {i} »")
            if i in deja:
                erreurs.append(f"groupe {n} : « {i} » est déjà dans un autre groupe")
            deja.add(i)
        if not set(g) & nouvelles:
            erreurs.append(f"groupe {n} : ne contient aucune fiche du lot")
        if len(set(g) & existantes) > 1:
            avertissements.append(f"groupe {n} : plusieurs propositions déjà en base seraient des doublons")
        print(f"Regroupement proposé : {' + '.join(g)}")


CONTROLES = {2: controle_texte_neutre, 3: controle_fidelite, 5: controle_explication,
             6: controle_sources, 8: controle_audit}


def commande_controler(ctx, etape):
    erreurs, avertissements = [], []
    sortie = charger_json(ctx.fichier(f"etape-{etape}-sortie.json"))
    if etape == 1:
        controler_extraction(ctx, sortie, erreurs, avertissements)
        afficher_et_quitter(erreurs, avertissements, "Étape 1")
    entree = charger_json(ctx.fichier(f"etape-{etape}-entree.json"))

    if etape == 4:
        controle_regroupement(ctx, entree, sortie, erreurs, avertissements)
        afficher_et_quitter(erreurs, avertissements, "Étape 4")

    fiches = sortie.get("fiches") if isinstance(sortie, dict) else None
    if not isinstance(fiches, list):
        afficher_et_quitter(["format attendu : {\"fiches\": [ … ]}"], [], f"Étape {etape}")
    verifier_ids(entree, fiches, erreurs)
    entree_par_id = {f["id"]: f for f in entree["fiches"]}
    for f in fiches:
        if not isinstance(f, dict) or not isinstance(f.get("id"), str) or f["id"] not in entree_par_id:
            continue  # déjà signalé par verifier_ids
        if etape == 7:
            controle_verification(f, ctx, erreurs, avertissements, entree_par_id)
        else:
            CONTROLES[etape](f, ctx, erreurs, avertissements)
    afficher_et_quitter(erreurs, avertissements, f"Étape {etape} ({AGENTS[etape]})")


# --- Point d'entrée -------------------------------------------------------

def main():
    sortie_utf8()
    analyseur = argparse.ArgumentParser(description="Outils de la chaîne d'agents.")
    sous = analyseur.add_subparsers(dest="commande", required=True)

    p = sous.add_parser("creer", help="étape 1 : créer fiches.json depuis etape-1-sortie.json")
    p.add_argument("dossier")
    p = sous.add_parser("masquer", help="produire l'entrée masquée d'une étape (2 à 8)")
    p.add_argument("etape", type=int)
    p.add_argument("dossier")
    p.add_argument("--ids", help="ids séparés par des virgules (par défaut : toutes les fiches)")
    p = sous.add_parser("controler", help="vérifier la réponse d'un agent (1 à 8)")
    p.add_argument("etape", type=int, choices=range(1, 9))
    p.add_argument("dossier")
    args = analyseur.parse_args()

    ctx = Contexte(args.dossier)
    if args.commande == "creer":
        commande_creer(ctx)
    elif args.commande == "masquer":
        ids = [i.strip() for i in args.ids.split(",")] if args.ids else []
        commande_masquer(ctx, args.etape, ids)
    else:
        commande_controler(ctx, args.etape)


if __name__ == "__main__":
    main()
