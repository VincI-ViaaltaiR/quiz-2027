"""chaine.py — Outils de la chaîne d'agents « à l'aveugle » (voir docs/chaine-agents.md).

Un LOT = un dossier travail/<nom>/ (un programme, un thème). Il contient :
    etape-1-sortie.json    réponse de l'agent extracteur (seul à connaître le parti)
    fiches.json            les fiches complètes du lot, AVEC le parti (jamais transmis tel quel)
    etape-N-entree.json    ce que l'agent N a le droit de voir (produit par « masquer »)
    etape-N-sortie.json    la réponse JSON de l'agent N (collée par la session principale)

Commandes (depuis le dossier du projet) :
    py tools/chaine.py creer       travail/lot-x            # étape 1 → fiches.json
    py tools/chaine.py tirer       travail/lot-x            # tirage des N mesures traitées → tirage.json
                                                            # (complément si le parti × thème a déjà un tirage)
    py tools/chaine.py masquer 2   travail/lot-x [--ids a,b | --retours]  # → etape-2-entree.json
    py tools/chaine.py controler 2 travail/lot-x            # vérifie etape-2-sortie.json
    py tools/chaine.py integrer 2  travail/lot-x            # contrôle PUIS verse la réponse dans fiches.json
    py tools/chaine.py retour      travail/lot-x --id san-003 --vers 5 --depuis 6 --motif "…"
    py tools/chaine.py livrer      travail/lot-x            # fin du lot : fiches neutre_ok → data/

Pourquoi « integrer » ? Recopier à la main des dizaines de réponses dans fiches.json est la
principale source d'erreur de la chaîne (champ oublié, mauvaise fiche, statut mal posé).
Le script applique toujours la même règle, et refuse une réponse qui n'a pas passé « controler ».

Pourquoi un script plutôt qu'une consigne « ne regarde pas le parti » ?
Une consigne peut être oubliée ; un champ qui n'est pas dans le fichier ne peut pas être lu.
C'est le principe de la LISTE BLANCHE : on choisit ce qu'on transmet, au lieu de
choisir ce qu'on retire (une liste noire laisse passer ce à quoi on n'a pas pensé).
"""

import argparse
import hashlib
import re
import subprocess
import sys
import unicodedata
from datetime import date
from pathlib import Path

from regles import (CATEGORIES, DATA, MOTS_DE_CAMPAGNE, MOTS_MAX_EXPLICATION, RACINE, THEMES,
                    USAGES_SOURCE, charger_json, compter_mots, documents_des_partis, domaine,
                    empreinte_tirage,
                    ecrire_json, est_date_iso, est_url,
                    jugements_trouves, motif_des_partis, noms_trouves, problemes_equilibre,
                    problemes_sources, sortie_utf8, texte_non_vide, usage_de)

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
CHAMPS_SOURCE_PROPOSEE = ("titre", "auteur", "categorie", "usage", "url", "date", "citation")

# Tirage (décision du 06/12/2026) : seules N mesures par parti et par thème passent les
# étapes 2 à 8. N = 5 parce qu'un score n'est affiché qu'à partir de 5 réponses
# (SEUIL_DONNEES_INSUFFISANTES dans js/score.js) : un seul thème suffit alors au visiteur.
N_TIRAGE = 5
REGLE_TIRAGE = ("graine = « parti-thème-date du relevé » ; pour chaque citation, "
                "empreinte = SHA-256 (UTF-8) de « graine + retour à la ligne + citation » ; "
                "on garde les N plus petites empreintes (ordre alphabétique des chiffres hexadécimaux)")
# Tirage complémentaire (décision du 22/12/2026) : un document déclaré APRÈS la livraison
# d'un parti × thème. Le premier tirage n'est jamais touché ; les nouvelles citations ont
# leur propre tirage, qui ne pourvoit que les places encore libres (N moins les déjà tirées).
REGLE_COMPLEMENT = ("tirage complémentaire : graine = « parti-thème-date du relevé-cK » "
                    "(K = rang du complément : 1, 2…) ; même calcul d'empreinte ; "
                    "n = places encore libres (N moins les mesures déjà tirées pour ce parti et ce thème), "
                    "0 si elles sont toutes prises ; les tirages précédents ne changent pas")
RE_COMPLEMENT = re.compile(r"-c[1-9]\d*$")
CHEMIN_TIRAGES = DATA / "tirages.json"

# Explication sans source (décision du 06/12/2026) : elle redevient « sobre ».
# Le motif commence par un repère fixe, reconnu par le contrôle de l'étape 5.
REPERE_SOBRE = "EXPLICATION SOBRE"
MOTIF_SOBRE = (f"{REPERE_SOBRE} : aucune source publique ne vérifie les faits de l'explication. "
               "Décris seulement la mesure, à partir du texte neutre : pas de « aujourd'hui… », "
               "rien sur ce qui existe déjà, aucun chiffre absent du texte neutre.")
# Mots qui annoncent souvent un fait sur la situation actuelle (simple alerte, pas une règle).
MOTS_EXISTANT = ("aujourd'hui", "aujourd’hui", "actuellement", "actuel", "actuelle", "déjà",
                 "depuis", "existe", "existent", "existant")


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
        # Toutes les URL de programmes, et leurs sites : ni l'une ni l'autre ne doit
        # atteindre un agent à l'aveugle, et un site de parti n'est jamais une « analyse ».
        self.urls_programmes = documents_des_partis(self.partis)
        self.domaines_programmes = {domaine(u) for u in self.urls_programmes}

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
    """Étape 1 : la seule où le parti apparaît (c'est voulu).
    Chaque extrait indique le document d'où il vient (« url ») : un parti peut avoir un livre,
    des plans thématiques, des chapitres… Ce document doit être DÉCLARÉ dans partis.json
    (« documents ») : c'est ce qui permet à la veille de le surveiller ensuite."""
    if not isinstance(sortie, dict) or not isinstance(sortie.get("extraits"), list):
        erreurs.append("format attendu : {\"parti\": …, \"extraits\": [ {\"theme\", \"citation\", \"url\", \"page\"} … ]}")
        return
    parti = ctx.partis_par_id.get(sortie.get("parti"))
    urls_du_parti = set()
    if parti is None:
        erreurs.append(f"parti inconnu « {sortie.get('parti')} » : ajoutez-le d'abord à data/partis.json")
    else:
        urls_du_parti = {d.get("url") for d in parti.get("documents", []) if isinstance(d, dict)}
        if not urls_du_parti:
            erreurs.append(f"{parti['id']} n'a aucun document dans partis.json (programme non publié ?)")
    if not sortie["extraits"]:
        erreurs.append(f"aucun extrait (remarque de l'agent : {sortie.get('remarque') or '—'})")
    for n, x in enumerate(sortie["extraits"], start=1):
        ou = f"extrait {n}"
        if not isinstance(x, dict):
            erreurs.append(f"{ou} : doit être un objet {{ … }}")
            continue
        if x.get("theme") not in THEMES:
            erreurs.append(f"{ou} : thème inconnu « {x.get('theme')} »")
        if not texte_non_vide(x.get("citation")):
            erreurs.append(f"{ou} : citation vide")
        # Ancien format (une seule URL en tête de réponse) toléré : on s'en sert par défaut.
        url = x.get("url") or sortie.get("programme_url")
        if parti is not None and urls_du_parti and url not in urls_du_parti:
            erreurs.append(f"{ou} : url « {url} » absente des documents de {parti['id']} "
                           "(déclarez le document dans partis.json, ou corrigez l'url)")
        page = x.get("page")
        if page is not None and not (isinstance(page, int) and page > 0):
            erreurs.append(f"{ou} : page doit être un entier positif ou null")


def prochains_numeros():
    """Pour chaque préfixe (eco, san…), le plus grand numéro déjà pris, dans data/
    ET dans les autres lots en cours (sinon deux lots pourraient créer le même id)."""
    fichiers = [DATA / "propositions.json", *sorted((RACINE / "travail").glob("*/fiches.json"))]
    # Les mesures NON tirées n'entrent jamais dans propositions.json, mais leur id est publié
    # dans data/tirages.json : il ne doit pas resservir à un lot suivant.
    ids = [p.get("id", "") for f in fichiers for p in charger_json(f)]
    if CHEMIN_TIRAGES.exists():
        ids += [x.get("id", "") for t in charger_json(CHEMIN_TIRAGES) for x in t.get("extraits", [])]
    maxima = {}
    for i in ids:
        m = re.match(r"^([a-z]{3})-(\d{3})$", str(i))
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
        url = x.get("url") or sortie.get("programme_url")
        origine = {"parti": sortie["parti"], "citation": x["citation"].strip(), "url": url}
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
    print(f"Étape suivante : py tools/chaine.py tirer {ctx.dossier.as_posix()}")


# --- tirer : choisir, sans intervention humaine, les N mesures traitées ----------
#
# Pourquoi un tirage ? Un programme compte parfois 150 mesures sur un thème, un autre 10 :
# tout poser rendrait le quiz interminable et déséquilibré. On pose donc AUTANT de mesures
# par parti et par thème (N_TIRAGE). Pour que personne ne les choisisse, le hasard est
# remplacé par un calcul public : chacun peut le refaire avec n'importe quel outil SHA-256.
# Une empreinte SHA-256 est imprévisible (changer une lettre change tout) mais toujours
# la même pour le même texte : c'est un « dé » que tout le monde peut relancer.
# Le calcul lui-même (empreinte_tirage) est dans regles.py : valider.py le refait.
#
# Tirage complémentaire : si ce parti × thème a DÉJÀ un tirage (publié, ou dans un autre lot),
# ce lot est un complément. Pourquoi ne pas simplement ajouter les citations au premier
# tirage ? Parce qu'en refaisant le calcul, une nouvelle citation à petite empreinte
# chasserait une mesure déjà livrée (et peut-être relue). Le premier tirage reste donc tel
# quel, et le complément ne remplit que les places libres. Rien n'est laissé au choix :
# K (rang du complément) et n (places libres) se déduisent des tirages précédents.


def tirages_connus(ctx):
    """Tirages déjà faits, tous lots confondus : ceux publiés dans data/tirages.json, plus ceux
    des AUTRES lots pas encore livrés (leur tirage.json). Une même graine n'est comptée qu'une fois."""
    connus = {}
    sources = [CHEMIN_TIRAGES] if CHEMIN_TIRAGES.exists() else []
    sources += [c for c in sorted((RACINE / "travail").glob("*/tirage.json"))
                if c.parent.resolve() != ctx.dossier.resolve()]
    for chemin in sources:
        for t in charger_json(chemin):
            connus.setdefault(t["graine"], t)
    return list(connus.values())


def commande_tirer(ctx):
    chemin = ctx.fichier("tirage.json")
    if chemin.exists():
        # Un tirage ne se refait JAMAIS : sinon on pourrait tirer jusqu'à obtenir un résultat voulu.
        sys.exit(f"ERREUR : {chemin} existe déjà (le tirage n'a lieu qu'une fois par lot).")
    fiches = charger_json(ctx.fichier("fiches.json"))
    # Les fiches déjà « rejete » (doublons regroupés, cas du pilote tiré après coup) ne
    # participent pas : la même mesure aurait sinon deux billets.
    groupes = {}
    for f in fiches:
        if f.get("statut") != "rejete":
            groupes.setdefault((f["origines"][0]["parti"], f["theme"]), []).append(f)

    connus = tirages_connus(ctx)
    tirages = []
    for (parti, theme), membres in sorted(groupes.items()):
        # Date du relevé = date de « creer », première ligne de l'historique.
        date_releve = min(f["historique"][0]["date"] for f in membres)
        graine, n, regle = f"{parti}-{theme}-{date_releve}", N_TIRAGE, REGLE_TIRAGE
        precedents = [t for t in connus if (t["parti"], t["theme"]) == (parti, theme)]
        if precedents:
            # Une citation déjà relevée aurait sinon deux billets : on la retire avant tirage.
            deja = {x["citation"] for t in precedents for x in t["extraits"]}
            doublons = [f["id"] for f in membres if f["origines"][0]["citation"] in deja]
            if doublons:
                sys.exit(f"ERREUR : {parti} × {theme} : citation(s) déjà dans un tirage précédent : "
                         f"{', '.join(doublons)}. Retirez ces extraits de l'étape 1, puis recréez le lot.")
            # Le premier tirage est celui dont la graine n'a pas de suffixe « -cK ».
            premier = next((t for t in precedents if not RE_COMPLEMENT.search(t["graine"])), None)
            if premier is None:
                sys.exit(f"ERREUR : {parti} × {theme} : tirages précédents sans premier tirage "
                         "(graine sans « -cK ») : à signaler à l'éditeur.")
            deja_tirees = sum(x["tiree"] for t in precedents for x in t["extraits"])
            graine = f"{graine}-c{len(precedents)}"
            n, regle = max(0, premier["n"] - deja_tirees), REGLE_COMPLEMENT
            print(f"{parti} × {theme} : tirage complémentaire n° {len(precedents)} "
                  f"({deja_tirees} mesure(s) déjà tirée(s) : {n} place(s) libre(s)).")
        extraits = []
        for f in membres:
            o = f["origines"][0]
            x = {"id": f["id"], "citation": o["citation"], "url": o["url"]}
            if o.get("page"):
                x["page"] = o["page"]
            x["empreinte"] = empreinte_tirage(graine, o["citation"])
            extraits.append(x)
        extraits.sort(key=lambda x: x["empreinte"])  # la plus petite empreinte en tête
        for rang, x in enumerate(extraits):
            x["tiree"] = rang < n   # moins de n mesures : toutes sont tirées ; n = 0 : aucune
        tirages.append({"lot": ctx.dossier.name, "parti": parti, "theme": theme, "graine": graine,
                        "n": n, "regle": regle, "date_tirage": date.today().isoformat(),
                        "extraits": extraits})
        tirees = [x["id"] for x in extraits if x["tiree"]]
        print(f"{parti} × {theme} : {len(tirees)} mesure(s) tirée(s) sur {len(extraits)} "
              f"(graine « {graine} ») : {', '.join(tirees)}")

    ecrire_json(chemin, tirages)
    print(f"\nTirage enregistré dans {chemin} (publié dans data/tirages.json par « livrer »).")
    print("Seules les mesures tirées passent les étapes 2 à 8 ; les autres restent dans le lot.")
    if any(x["tiree"] for t in tirages for x in t["extraits"]):
        print(f"Étape suivante : py tools/chaine.py masquer 2 {ctx.dossier.as_posix()}")
    else:
        # Complément sans place libre : rien ne passe par les agents 2 à 8.
        print("Aucune mesure tirée : pas d'étapes 2 à 8. Les citations iront à « tout voir ».")
        print(f"Étape suivante : py tools/chaine.py livrer {ctx.dossier.as_posix()}")


def ids_tires(ctx):
    """Ids des mesures tirées. Sans tirage, la chaîne s'arrête : on ne traite pas tout un programme."""
    chemin = ctx.fichier("tirage.json")
    if not chemin.exists():
        sys.exit(f"ERREUR : pas de tirage dans ce lot. Lancez d'abord : py tools/chaine.py tirer {ctx.dossier.as_posix()}")
    return {x["id"] for t in charger_json(chemin) for x in t["extraits"] if x["tiree"]}


def fiches_en_jeu(ctx, fiches):
    """Les fiches que la chaîne traite : tirées, et pas rejetées."""
    tires = ids_tires(ctx)
    return [f for f in fiches if f.get("statut") != "rejete" and f["id"] in tires]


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


def commande_masquer(ctx, etape, ids, retours=False):
    if etape not in range(2, 9):
        sys.exit("ERREUR : le masquage concerne les étapes 2 à 8 (l'étape 1 voit le parti par nature).")
    fiches = charger_json(ctx.fichier("fiches.json"))
    actives = fiches_en_jeu(ctx, fiches)  # seulement les mesures tirées (voir « tirer »)
    if retours:
        # --retours : seulement les fiches renvoyées à CETTE étape (champ « retour »).
        # Évite de recopier une liste d'ids à la main… et de se tromper d'id.
        ids = [f["id"] for f in actives if (f.get("retour") or {}).get("vers") == etape]
        if not ids:
            sys.exit(f"Aucune fiche en retour vers l'étape {etape}.")
    choisies = [f for f in actives if not ids or f["id"] in ids]
    if ids and len(choisies) != len(ids):
        inconnus = set(ids) - {f["id"] for f in choisies}
        sys.exit(f"ERREUR : id(s) absent(s), rejeté(s) ou non tiré(s) dans ce lot : {', '.join(sorted(inconnus))}")

    # Une fiche en retour vers une AUTRE étape attend cette étape-là : son contenu va changer.
    # L'envoyer ici ferait travailler l'agent sur une version périmée (cas vu au pilote :
    # « masquer 7 » reprenait deux fiches renvoyées au rédacteur). Le retour n'est levé
    # qu'à l'intégration de l'étape visée (lever_retour).
    en_attente = {f["id"]: f["retour"].get("vers") for f in choisies
                  if isinstance(f.get("retour"), dict) and f["retour"].get("vers") != etape}
    if en_attente and ids:
        # Ids choisis à la main : on refuse plutôt que d'en écarter en silence.
        detail = ", ".join(f"{i} (retour vers {v})" for i, v in sorted(en_attente.items()))
        sys.exit(f"ERREUR : fiche(s) en retour vers une autre étape : {detail}. Traitez d'abord ce retour.")
    if en_attente:
        for i, v in sorted(en_attente.items()):
            print(f"  {i} écartée : en retour vers l'étape {v} (à traiter d'abord)")
        choisies = [f for f in choisies if f["id"] not in en_attente]

    if etape == 7 and not ids:
        # Seules les fiches qui ATTENDENT une vérification : celles où le chercheur a proposé
        # des sources. Une fiche sans analyse trouvée est déjà passée en sources_ok à
        # l'intégration de l'étape 6 (sources = []) : rien à vérifier pour elle.
        choisies = [f for f in choisies if f.get("sources_proposees")]
        if not choisies:
            sys.exit("Aucune fiche à vérifier : passez directement à l'étape 8.")
    if etape == 8:
        # L'audit porte sur une fiche COMPLÈTE (texte, explication, sources vérifiées).
        pas_pretes = [f["id"] for f in choisies if f.get("statut") not in ("sources_ok", "neutre_ok")]
        if pas_pretes:
            sys.exit(f"ERREUR : pas encore au statut sources_ok : {', '.join(pas_pretes)} (étapes 6-7 à finir).")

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
    if not 1 <= phrases <= 3:
        avertissements.append(f"{f['id']} : {phrases} phrase(s) (attendu : 1 à 3)")
    if jugements_trouves(e):
        avertissements.append(f"{f['id']} : mots de jugement : {', '.join(jugements_trouves(e))}")


def controle_sobriete(f, entree, erreurs, avertissements):
    """Explication réécrite après un retour « EXPLICATION SOBRE » : elle décrit la mesure, rien de
    plus. Un chiffre absent du texte neutre est forcément un fait non vérifié → ERREUR.
    Les mots du type « aujourd'hui » ne sont qu'un indice → simple avertissement."""
    e = f.get("explication")
    if not texte_non_vide(e):
        return  # déjà signalé par controle_explication
    en_trop = set(re.findall(r"\d+", e)) - set(re.findall(r"\d+", entree.get("texte_neutre", "")))
    if en_trop:
        erreurs.append(f"{f['id']} : explication sobre, mais chiffre(s) absent(s) du texte neutre : "
                       f"{', '.join(sorted(en_trop))}")
    mots = [m for m in MOTS_EXISTANT if re.search(rf"\b{re.escape(m)}\b", e, re.IGNORECASE)]
    if mots:
        avertissements.append(f"{f['id']} : explication sobre, à relire (parle-t-elle de l'existant ?) : "
                              f"{', '.join(mots)}")


def controle_sources(f, ctx, erreurs, avertissements):
    sources = f.get("sources")
    if not isinstance(sources, list):
        erreurs.append(f"{f.get('id')} : « sources » doit être une liste (vide = aucune source trouvée)")
        return
    retenues = []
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
        if s.get("usage") not in USAGES_SOURCE:
            erreurs.append(f"{ou} : usage attendu : fait (vérifie l'explication) ou avis (juge la mesure)")
        if not est_url(s.get("url")):
            erreurs.append(f"{ou} : url invalide")
        if s.get("date") and not est_date_iso(s["date"]):
            erreurs.append(f"{ou} : date AAAA-MM-JJ attendue")
        # Règle du cahier des charges : le programme d'un parti n'est pas une source d'impact.
        # On compare le SITE (domaine) et pas seulement l'URL exacte : une autre page du site
        # de campagne (communiqué, FAQ) n'est pas plus indépendante que le programme.
        if est_url(s.get("url")) and domaine(s["url"]) in ctx.domaines_programmes:
            erreurs.append(f"{ou} : site d'un parti ou d'un candidat, pas une analyse")
        retenues.append(s)
    e, a = problemes_sources(retenues)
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
            retenues.append(proposees[v["url"]])
        else:
            print(f"Source écartée pour {f['id']} : {v['url']} ({v.get('commentaire', '')})")
    sans_verdict = set(proposees) - {v.get("url") for v in verdicts if isinstance(v, dict)}
    if sans_verdict:
        erreurs.append(f"{f['id']} : {len(sans_verdict)} source(s) sans verdict")
    # Après tri : les avis restent-ils équilibrés ? reste-t-il un fait vérifié ?
    if problemes_equilibre([s.get("categorie") for s in retenues if usage_de(s) == "avis"])[0]:
        print(f"Avis écartés pour {f['id']} : plus équilibrés après vérification")
    if not any(usage_de(s) == "fait" for s in retenues):
        print(f"RETOUR → étape 5 : {f['id']} (aucun fait vérifié : explication sobre)")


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


def verifier_sortie(ctx, etape):
    """Contrôle la réponse de l'agent N et RENVOIE (erreurs, avertissements) au lieu de quitter :
    « controler » affiche le bilan, « integrer » s'en sert pour refuser une réponse fautive."""
    erreurs, avertissements = [], []
    sortie = charger_json(ctx.fichier(f"etape-{etape}-sortie.json"))
    if etape == 1:
        controler_extraction(ctx, sortie, erreurs, avertissements)
        return erreurs, avertissements
    entree = charger_json(ctx.fichier(f"etape-{etape}-entree.json"))

    if etape == 4:
        controle_regroupement(ctx, entree, sortie, erreurs, avertissements)
        return erreurs, avertissements

    fiches = sortie.get("fiches") if isinstance(sortie, dict) else None
    if not isinstance(fiches, list):
        return ["format attendu : {\"fiches\": [ … ]}"], []
    verifier_ids(entree, fiches, erreurs)
    entree_par_id = {f["id"]: f for f in entree["fiches"]}
    for f in fiches:
        if not isinstance(f, dict) or not isinstance(f.get("id"), str) or f["id"] not in entree_par_id:
            continue  # déjà signalé par verifier_ids
        if etape == 7:
            controle_verification(f, ctx, erreurs, avertissements, entree_par_id)
        else:
            CONTROLES[etape](f, ctx, erreurs, avertissements)
        motif = entree_par_id[f["id"]].get("motif_retour") or ""
        if etape == 5 and motif.startswith(REPERE_SOBRE):
            controle_sobriete(f, entree_par_id[f["id"]], erreurs, avertissements)
    return erreurs, avertissements


def commande_controler(ctx, etape):
    erreurs, avertissements = verifier_sortie(ctx, etape)
    afficher_et_quitter(erreurs, avertissements, f"Étape {etape} ({AGENTS[etape]})")


# --- integrer : etape-N-sortie.json → fiches.json --------------------------
#
# Une fonction par étape, qui applique le tableau « Intégration dans fiches.json »
# de docs/chaine-agents.md. Elles reçoivent :
#   sortie  : la réponse de l'agent (déjà contrôlée)
#   par_id  : dictionnaire id → fiche du lot (on modifie les fiches EN PLACE)
#   journal : liste où l'on note ce qui a été fait (affichée à la fin)

def changer_statut(fiche, statut, par):
    """Tout changement de statut laisse une trace datée dans l'historique (règle du projet)."""
    fiche["statut"] = statut
    fiche["historique"].append({"date": date.today().isoformat(), "etape": statut, "par": par})


def lever_retour(fiche, etape):
    """Une fiche renvoyée à l'étape N a été retraitée par l'agent N : le renvoi est soldé."""
    if (fiche.get("retour") or {}).get("vers") == etape:
        del fiche["retour"]


def integrer_2(ctx, sortie, par_id, journal):
    for r in sortie["fiches"]:
        fiche = par_id[r["id"]]
        fiche["texte_neutre"] = r["texte_neutre"].strip()
        lever_retour(fiche, 2)
        journal.append(f"{r['id']} : texte neutre enregistré")


def integrer_3(ctx, sortie, par_id, journal):
    for r in sortie["fiches"]:
        if not r["fidele"]:
            par_id[r["id"]]["retour"] = {"vers": 2, "depuis": 3, "motif": r["ecarts"].strip()}
            journal.append(f"{r['id']} : NON fidèle → retour à l'étape 2")


def integrer_4(ctx, sortie, par_id, journal):
    """Regroupement. Si une proposition DÉJÀ EN BASE fait partie du groupe, c'est elle qui
    reçoit les origines (data/propositions.json est alors modifié) ; sinon la première fiche
    du lot. Les fiches absorbées passent en « rejete » : on n'efface rien."""
    chemin_base = DATA / "propositions.json"
    base = charger_json(chemin_base)
    base_par_id = {p["id"]: p for p in base}
    base_modifiee = False

    for groupe in sortie["groupes"]:
        en_base = [i for i in groupe if i in base_par_id and i not in par_id]
        du_lot = [i for i in groupe if i in par_id]
        if en_base:
            cible, absorbees = base_par_id[en_base[0]], du_lot
            if len(en_base) > 1:
                journal.append(f"ATTENTION : {', '.join(en_base)} semblent être des doublons en base "
                               "(non fusionnés : à trancher par l'éditeur)")
        else:
            cible, absorbees = par_id[du_lot[0]], du_lot[1:]

        ajouts = 0
        for i in absorbees:
            fiche = par_id[i]
            if fiche.get("statut") == "rejete":
                continue  # déjà absorbée (intégration relancée) : on ne double rien
            partis_cible = {o["parti"] for o in cible["origines"]}
            for origine in fiche["origines"]:
                if origine["parti"] in partis_cible:
                    # Même parti, même mesure (ex. citée dans le livre ET dans un plan) :
                    # une seule origine par parti ; la citation absorbée reste dans la fiche rejetée.
                    journal.append(f"{i} : même parti déjà dans {cible['id']}, citation non ajoutée")
                else:
                    cible["origines"].append(dict(origine))
                    partis_cible.add(origine["parti"])
                    ajouts += 1
            fiche["notes"] = f"regroupée dans {cible['id']}"
            changer_statut(fiche, "rejete", "agent-regroupeur")
            journal.append(f"{i} : regroupée dans {cible['id']}")

        if en_base and ajouts:
            base_modifiee = True
            # Une attribution modifiée doit être revue : une proposition publiée repasse en neutre_ok.
            if cible.get("statut") == "valide":
                changer_statut(cible, "neutre_ok", "agent-regroupeur")
            journal.append(f"{cible['id']} (en base) : {ajouts} origine(s) ajoutée(s), à revoir par l'éditeur")

    if base_modifiee:
        ecrire_json(chemin_base, base)
        journal.append("data/propositions.json modifié : lancez py tools/valider.py")


def integrer_5(ctx, sortie, par_id, journal):
    for r in sortie["fiches"]:
        fiche = par_id[r["id"]]
        retour = fiche.get("retour") or {}
        sobre = retour.get("vers") == 5 and retour.get("sobre")
        fiche["explication"] = r["explication"].strip()
        lever_retour(fiche, 5)
        if sobre:
            # Plus aucun fait à vérifier : on ne relance pas la recherche (étapes 6-7).
            changer_statut(fiche, "sources_ok", "agent-redacteur")
            journal.append(f"{r['id']} : explication sobre enregistrée → sources_ok (étape 8 ensuite)")
        else:
            journal.append(f"{r['id']} : explication enregistrée")


def integrer_6(ctx, sortie, par_id, journal):
    for r in sortie["fiches"]:
        fiche = par_id[r["id"]]
        lever_retour(fiche, 6)
        if r["sources"]:
            fiche["sources_proposees"] = [{c: s[c] for c in CHAMPS_SOURCE_PROPOSEE} for s in r["sources"]]
            journal.append(f"{r['id']} : {len(r['sources'])} source(s) à vérifier (étape 7)")
        else:
            # Aucune source : l'explication ne doit plus rien affirmer qu'on ne puisse vérifier.
            # Retour au rédacteur pour une version sobre ; l'étape 7 est sautée.
            fiche.pop("sources_proposees", None)
            fiche["sources"] = []
            fiche["retour"] = {"vers": 5, "depuis": 6, "motif": MOTIF_SOBRE, "sobre": True}
            journal.append(f"{r['id']} : aucune source → explication sobre (retour à l'étape 5)")
        # La remarque est un jugement (contredit-elle un chiffre ?) : on ne la tranche pas
        # automatiquement, on l'affiche pour que l'orchestrateur décide d'un retour vers 5.
        if texte_non_vide(r.get("remarque")):
            journal.append(f"REMARQUE {r['id']} : {r['remarque']}\n"
                           f"    → si elle contredit un chiffre de l'explication : py tools/chaine.py retour "
                           f"{ctx.dossier.as_posix()} --id {r['id']} --vers 5 --depuis 6 --motif \"…\"")


def identifiant_source(source, existants):
    """src-<auteur>-<AAAA>-<MM>, ex. src-cour-des-comptes-2025-03. Les accents sont retirés
    (NFKD sépare « é » en « e » + accent, que l'on jette ensuite). Si l'id est déjà pris par
    une AUTRE source, on ajoute -b, -c… pour ne jamais écraser une référence existante."""
    sans_accents = unicodedata.normalize("NFKD", source["auteur"]).encode("ascii", "ignore").decode()
    auteur = re.sub(r"[^a-z0-9]+", "-", sans_accents.lower()).strip("-")[:40].strip("-") or "inconnu"
    base = f"src-{auteur}-{source['date'][:4]}-{source['date'][5:7]}"
    candidat, suffixe = base, ord("b")
    while candidat in existants:
        candidat = f"{base}-{chr(suffixe)}"
        suffixe += 1
    return candidat


def integrer_7(ctx, sortie, par_id, journal):
    """Sources validées : chaque source qui passe les 3 tests rejoint data/sources.json
    (réutilisée si l'URL y est déjà), et la fiche ne garde que leurs identifiants.
    Deux usages, deux règles (décision du 06/12/2026) :
    - « fait » : une seule source vérifiée suffit. Aucune → explication sobre (retour à 5) ;
    - « avis » : gardés seulement s'ils restent équilibrés après tri, sinon tous écartés
      (ils sont facultatifs : on ne relance pas la recherche pour eux)."""
    chemin_sources = DATA / "sources.json"
    sources = charger_json(chemin_sources)
    par_url = {s["url"]: s for s in sources}
    ids_existants = {s["id"] for s in sources}
    aujourdhui = date.today().isoformat()
    ajoutees = 0

    for r in sortie["fiches"]:
        fiche = par_id[r["id"]]
        proposees = {s["url"]: s for s in fiche.get("sources_proposees", [])}
        retenues, ecartees = [], []
        for v in r["verdicts"]:
            if v["accessible"] and v["citation_trouvee"] and v["appuie_explication"]:
                retenues.append(proposees[v["url"]])
            else:
                ecartees.append(f"{v['url']} ({v.get('commentaire') or 'refusée'})")

        faits = [s for s in retenues if usage_de(s) == "fait"]
        avis = [s for s in retenues if usage_de(s) == "avis"]
        desequilibre, _ = problemes_equilibre([s["categorie"] for s in avis])
        if desequilibre:
            ecartees += [f"{s['url']} (avis : {'; '.join(desequilibre)})" for s in avis]
            avis = []

        ids = []
        for s in faits + avis:
            if s["url"] not in par_url:
                nouvelle = {"id": identifiant_source(s, ids_existants),
                            **{c: s[c] for c in CHAMPS_SOURCE_PROPOSEE}, "verifie_le": aujourdhui}
                sources.append(nouvelle)
                par_url[s["url"]] = nouvelle
                ids_existants.add(nouvelle["id"])
                ajoutees += 1
            elif usage_de(par_url[s["url"]]) != s["usage"]:
                # L'usage est rangé dans sources.json, une fois par source : on ne l'écrase pas.
                journal.append(f"ATTENTION {r['id']} : {s['url']} est déjà en base comme "
                               f"« {usage_de(par_url[s['url']])} », proposée ici comme « {s['usage']} » "
                               "(à trancher par l'éditeur)")
            ids.append(par_url[s["url"]]["id"])
        fiche["sources"] = list(dict.fromkeys(ids))  # sans doublon, ordre conservé
        fiche.pop("sources_proposees", None)
        detail = f", écartées : {' ; '.join(ecartees)}" if ecartees else ""

        if not faits:
            # Rien n'a vérifié les faits de l'explication : elle redevient sobre.
            fiche["retour"] = {"vers": 5, "depuis": 7, "motif": MOTIF_SOBRE, "sobre": True}
            journal.append(f"{r['id']} : aucun fait vérifié → explication sobre (retour à l'étape 5)"
                           f"{detail}")
            continue
        changer_statut(fiche, "sources_ok", "agent-verificateur")
        journal.append(f"{r['id']} : sources_ok ({len(faits)} fait(s), {len(avis)} avis){detail}")

    if ajoutees:
        ecrire_json(chemin_sources, sources)
        journal.append(f"data/sources.json : {ajoutees} source(s) ajoutée(s)")


def integrer_8(ctx, sortie, par_id, journal):
    for r in sortie["fiches"]:
        fiche = par_id[r["id"]]
        if r["certitude"] == "forte" and r.get("cause") == "forme":
            fiche["retour"] = {"vers": 2, "depuis": 8, "motif": (r.get("indice") or "").strip()
                               or "parti devinable par la formulation"}
            journal.append(f"{r['id']} : parti devinable par la forme → retour à l'étape 2 "
                           "(puis refaire 3 et 8 pour elle)")
            continue
        lever_retour(fiche, 8)
        if fiche["statut"] != "neutre_ok":
            changer_statut(fiche, "neutre_ok", "agent-auditeur-neutralite")
        journal.append(f"{r['id']} : neutre_ok (certitude {r['certitude']})")


INTEGRATIONS = {2: integrer_2, 3: integrer_3, 4: integrer_4, 5: integrer_5,
                6: integrer_6, 7: integrer_7, 8: integrer_8}


def empreinte_fichier(chemin):
    return hashlib.sha256(Path(chemin).read_bytes()).hexdigest()


def lancer_valider(*arguments):
    """Relance valider.py (même interpréteur Python) : chaque écriture est aussitôt vérifiée."""
    # flush=True : vide le tampon AVANT de lancer valider.py, sinon son affichage passerait
    # devant le nôtre quand la sortie est redirigée (ordre des messages incohérent).
    print("\n--- valider.py " + " ".join(arguments), flush=True)
    return subprocess.run([sys.executable, str(RACINE / "tools" / "valider.py"), *arguments]).returncode


def commande_integrer(ctx, etape):
    if etape not in INTEGRATIONS:
        sys.exit("ERREUR : integrer concerne les étapes 2 à 8 (l'étape 1 passe par « creer »).")
    chemin_sortie = ctx.fichier(f"etape-{etape}-sortie.json")
    chemin_entree = ctx.fichier(f"etape-{etape}-entree.json")
    # Garde-fou 1 : une réponse plus ANCIENNE que la dernière entrée masquée répond à
    # une autre question (ex. on a relancé masquer --retours sans recoller la réponse).
    if chemin_entree.stat().st_mtime > chemin_sortie.stat().st_mtime:
        sys.exit(f"ERREUR : {chemin_sortie.name} est plus ancien que {chemin_entree.name} : "
                 "enregistrez d'abord la réponse de l'agent à la DERNIÈRE entrée.")
    # Garde-fou 2 : ne jamais intégrer deux fois la même réponse (un regroupement
    # doublerait des origines). On garde l'empreinte de la réponse déjà intégrée.
    temoin = ctx.fichier(f"etape-{etape}-integree.txt")
    empreinte_sortie = empreinte_fichier(chemin_sortie)
    if temoin.exists() and temoin.read_text(encoding="utf-8").strip() == empreinte_sortie:
        sys.exit(f"ERREUR : cette réponse de l'étape {etape} est déjà intégrée.")
    # Garde-fou 3 : jamais d'intégration sans contrôle réussi.
    erreurs, avertissements = verifier_sortie(ctx, etape)
    if erreurs:
        print("Intégration REFUSÉE : relancez l'agent en lui citant ces erreurs.")
        afficher_et_quitter(erreurs, avertissements, f"Étape {etape}")
    for a in avertissements:
        print(f"AVERTISSEMENT  {a}")

    fiches = charger_json(ctx.fichier("fiches.json"))
    par_id = {f["id"]: f for f in fiches}
    journal = []
    INTEGRATIONS[etape](ctx, charger_json(chemin_sortie), par_id, journal)
    ecrire_json(ctx.fichier("fiches.json"), fiches)
    temoin.write_text(empreinte_sortie + "\n", encoding="utf-8")

    print(f"\nÉtape {etape} intégrée :")
    for ligne in journal:
        print(f"  {ligne}")
    en_retour = sorted({(f["retour"]["vers"], f["id"]) for f in fiches_en_jeu(ctx, fiches)
                        if isinstance(f.get("retour"), dict)})
    if en_retour:
        print("\nFiches en retour (à traiter AVANT d'avancer) :")
        for vers, i in en_retour:
            print(f"  {i} → étape {vers}   (py tools/chaine.py masquer {vers} {ctx.dossier.as_posix()} --retours)")
    lancer_valider("--propositions", ctx.fichier("fiches.json").as_posix())


# --- retour : renvoyer une fiche à une étape (décision de l'orchestrateur) -----

def commande_retour(ctx, fiche_id, vers, depuis, motif):
    """Pour les renvois qui demandent un jugement (ex. une remarque du chercheur qui
    contredit un chiffre). Le motif sera transmis, masqué, à l'agent concerné."""
    if not (2 <= vers < depuis <= 8):
        sys.exit("ERREUR : il faut 2 ≤ vers < depuis ≤ 8 (on ne renvoie qu'en arrière).")
    if not texte_non_vide(motif):
        sys.exit("ERREUR : motif vide : l'agent doit savoir ce qu'il doit corriger.")
    fiches = charger_json(ctx.fichier("fiches.json"))
    fiche = next((f for f in fiches_en_jeu(ctx, fiches) if f["id"] == fiche_id), None)
    if fiche is None:
        sys.exit(f"ERREUR : fiche {fiche_id} absente, rejetée ou non tirée dans ce lot.")
    fiche["retour"] = {"vers": vers, "depuis": depuis, "motif": motif.strip()}
    ecrire_json(ctx.fichier("fiches.json"), fiches)
    print(f"{fiche_id} renvoyée à l'étape {vers}. Suite : "
          f"py tools/chaine.py masquer {vers} {ctx.dossier.as_posix()} --retours")


# --- livrer : fin du lot → data/propositions.json ---------------------------

def publier_tirage(ctx):
    """Recopie le tirage du lot dans data/tirages.json (publié avec le site) : graine, règle,
    TOUTES les citations relevées (tirées ou non) et leur lien. C'est ce qui permet à chacun
    de refaire le calcul, et plus tard d'afficher les mesures non tirées (« tout voir »).
    Une entrée par parti × thème × graine : une deuxième livraison (--partiel) la remplace."""
    publies = charger_json(CHEMIN_TIRAGES) if CHEMIN_TIRAGES.exists() else []
    for t in charger_json(ctx.fichier("tirage.json")):
        cle = (t["parti"], t["theme"], t["graine"])
        publies = [p for p in publies if (p["parti"], p["theme"], p["graine"]) != cle] + [t]
    ecrire_json(CHEMIN_TIRAGES, publies)
    print("Tirage publié dans data/tirages.json.")


def commande_livrer(ctx, partiel):
    """Copie les fiches neutre_ok dans data/propositions.json, sans les champs de travail.
    Le statut « valide » reste à poser par l'éditeur, après relecture."""
    if not ids_tires(ctx):
        # Tirage complémentaire sans place libre (n = 0) : aucune fiche à livrer, mais le
        # tirage doit être publié, sinon ses citations n'apparaîtraient jamais dans « tout voir ».
        publier_tirage(ctx)
        print("Aucune mesure tirée dans ce lot : seul le tirage est publié (citations pour « tout voir »).")
        print("\nÀ faire par l'éditeur : relire les citations du tirage (citation ↔ document),")
        print("reporter l'empreinte des documents traités dans partis.json, py tools/valider.py, puis committer :")
        for url in sorted({x["url"] for t in charger_json(ctx.fichier("tirage.json")) for x in t["extraits"]}):
            print(f"  py tools/empreinte.py calculer {url}")
        sys.exit(lancer_valider())
    fiches = charger_json(ctx.fichier("fiches.json"))
    en_jeu = fiches_en_jeu(ctx, fiches)  # les mesures non tirées ne sont jamais livrées
    pretes = [f for f in en_jeu if f.get("statut") == "neutre_ok" and not f.get("retour")]
    en_cours = [f["id"] for f in en_jeu if f not in pretes]
    if en_cours and not partiel:
        sys.exit(f"ERREUR : fiches pas terminées : {', '.join(en_cours)}.\n"
                 "Finissez-les, ou relancez avec --partiel pour livrer seulement les fiches prêtes.")
    if not pretes:
        sys.exit("ERREUR : aucune fiche neutre_ok à livrer.")

    chemin_base = DATA / "propositions.json"
    base = charger_json(chemin_base)
    deja = {p["id"] for p in base} & {f["id"] for f in pretes}
    if deja:
        sys.exit(f"ERREUR : déjà dans data/propositions.json : {', '.join(sorted(deja))} (lot déjà livré ?)")
    for f in pretes:
        base.append({k: v for k, v in f.items() if k not in ("sources_proposees", "retour", "notes")})
    ecrire_json(chemin_base, base)
    print(f"{len(pretes)} fiche(s) livrée(s) dans data/propositions.json.")
    publier_tirage(ctx)
    if en_cours:
        print(f"Restent dans le lot (non livrées) : {', '.join(en_cours)}")

    documents = sorted({o["url"] for f in pretes for o in f["origines"]})
    print("\nÀ faire par l'éditeur :")
    print("  1. relire chaque fiche (citation ↔ document, texte neutre, explication, sources)")
    print("     et passer celles qu'il approuve en « valide » avec \"par\": \"editeur\" ;")
    print("  2. pour chaque document traité, calculer l'empreinte et la reporter dans partis.json")
    print("     (« empreinte » + « traite_le ») :")
    for url in documents:
        print(f"       py tools/empreinte.py calculer {url}")
    print("  3. py tools/valider.py (0 erreur), puis committer.")
    sys.exit(lancer_valider())


# --- Point d'entrée -------------------------------------------------------

def main():
    sortie_utf8()
    analyseur = argparse.ArgumentParser(description="Outils de la chaîne d'agents.")
    sous = analyseur.add_subparsers(dest="commande", required=True)

    p = sous.add_parser("creer", help="étape 1 : créer fiches.json depuis etape-1-sortie.json")
    p.add_argument("dossier")
    p = sous.add_parser("tirer", help=f"après l'étape 1 : tirer {N_TIRAGE} mesures par parti et par thème")
    p.add_argument("dossier")
    p = sous.add_parser("masquer", help="produire l'entrée masquée d'une étape (2 à 8)")
    p.add_argument("etape", type=int)
    p.add_argument("dossier")
    choix = p.add_mutually_exclusive_group()
    choix.add_argument("--ids", help="ids séparés par des virgules (par défaut : toutes les fiches)")
    choix.add_argument("--retours", action="store_true",
                       help="seulement les fiches renvoyées à cette étape")
    p = sous.add_parser("controler", help="vérifier la réponse d'un agent (1 à 8)")
    p.add_argument("etape", type=int, choices=range(1, 9))
    p.add_argument("dossier")
    p = sous.add_parser("integrer", help="contrôler puis verser la réponse d'un agent dans fiches.json (2 à 8)")
    p.add_argument("etape", type=int, choices=range(2, 9))
    p.add_argument("dossier")
    p = sous.add_parser("retour", help="renvoyer une fiche à une étape antérieure, avec un motif")
    p.add_argument("dossier")
    p.add_argument("--id", required=True, dest="fiche_id")
    p.add_argument("--vers", type=int, required=True)
    p.add_argument("--depuis", type=int, required=True)
    p.add_argument("--motif", required=True)
    p = sous.add_parser("livrer", help="fin du lot : copier les fiches neutre_ok dans data/")
    p.add_argument("dossier")
    p.add_argument("--partiel", action="store_true", help="livrer les fiches prêtes même si d'autres ne le sont pas")
    args = analyseur.parse_args()

    ctx = Contexte(args.dossier)
    if args.commande == "creer":
        commande_creer(ctx)
    elif args.commande == "tirer":
        commande_tirer(ctx)
    elif args.commande == "masquer":
        ids = [i.strip() for i in args.ids.split(",")] if args.ids else []
        commande_masquer(ctx, args.etape, ids, args.retours)
    elif args.commande == "controler":
        commande_controler(ctx, args.etape)
    elif args.commande == "integrer":
        commande_integrer(ctx, args.etape)
    elif args.commande == "retour":
        commande_retour(ctx, args.fiche_id, args.vers, args.depuis, args.motif)
    else:
        commande_livrer(ctx, args.partiel)


if __name__ == "__main__":
    main()
