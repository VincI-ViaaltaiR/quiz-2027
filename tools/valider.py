"""valider.py — Vérifie la cohérence des fichiers JSON du dossier data/.

Usage (depuis le dossier du projet) :
    py tools/valider.py                                  # valide data/
    py tools/valider.py --propositions travail/x/fiches.json   # valide un lot en cours

Deux niveaux de message :
- ERREUR        : règle du cahier des charges violée → le script se termine avec le code 1
                  (GitHub Actions s'en servira au lot 3 pour bloquer une publication) ;
- AVERTISSEMENT : à regarder, mais pas bloquant.

Ce script ne modifie AUCUN fichier : il lit et rapporte.
"""

import argparse
import re
import sys

from regles import (CATEGORIES, DATA, EMPREINTE_FICTIVE, MOTS_MAX_EXPLICATION, RE_EMPREINTE,
                    empreinte_tirage,
                    RE_ID_PROPOSITION, RE_ID_SIMPLE,
                    STATUTS, THEMES, charger_json, compter_mots, est_date_iso, est_url,
                    jugements_trouves, motif_des_partis, noms_trouves, problemes_sources,
                    sortie_utf8, USAGES_SOURCE, texte_non_vide)

CHAMPS_PARTI = ("id", "nom", "candidat", "documents")
CHAMPS_DOCUMENT = ("titre", "url", "empreinte")
CHAMPS_SOURCE = ("id", "titre", "auteur", "categorie", "url", "date", "citation", "verifie_le")
# « usage » (fait ou avis) : facultatif, une source sans usage est lue comme un avis (ancien format).
CHAMPS_SOURCE_FACULTATIFS = ("usage",)
CHAMPS_PROPOSITION = ("id", "theme", "texte_neutre", "origines", "explication", "sources",
                      "statut", "historique")
# Champs tolérés en plus, uniquement dans un fichier de travail de la chaîne d'agents.
CHAMPS_TRAVAIL = ("sources_proposees", "retour", "notes")


class Rapport:
    """Accumule les messages au lieu de s'arrêter à la première erreur :
    on veut TOUT voir en une seule exécution."""

    def __init__(self):
        self.erreurs = []
        self.avertissements = []
        self.fictives = []  # propositions de démonstration (lot 1), signalées en bloc

    def erreur(self, ou, message):
        self.erreurs.append(f"{ou} : {message}")

    def avertir(self, ou, message):
        self.avertissements.append(f"{ou} : {message}")


def verifier_liste(donnees, nom_fichier, rapport):
    """Chaque fichier doit contenir une liste d'objets. Renvoie la liste (ou [] si invalide)."""
    if not isinstance(donnees, list):
        rapport.erreur(nom_fichier, "le fichier doit contenir une liste [ … ]")
        return []
    objets = [x for x in donnees if isinstance(x, dict)]
    if len(objets) != len(donnees):
        rapport.erreur(nom_fichier, "chaque élément de la liste doit être un objet { … }")
    return objets


def verifier_champs(objet, champs, ou, rapport, tolères=()):
    """Champs obligatoires présents ; champs inconnus signalés (souvent une faute de frappe)."""
    for champ in champs:
        if champ not in objet:
            rapport.erreur(ou, f"champ obligatoire manquant : « {champ} »")
    for champ in objet:
        if champ not in champs and champ not in tolères:
            rapport.avertir(ou, f"champ inconnu : « {champ} » (faute de frappe ?)")


def verifier_ids_uniques(objets, nom_fichier, rapport):
    vus = set()
    for o in objets:
        i = o.get("id")
        # Un id qui n'est pas du texte (liste, nombre…) est déjà signalé ailleurs ;
        # on l'ignore ici, sinon « i in vus » planterait (une liste ne va pas dans un set).
        if not isinstance(i, str):
            continue
        if i in vus:
            rapport.erreur(nom_fichier, f"identifiant en double : {i}")
        vus.add(i)
    return vus


# --- partis.json ----------------------------------------------------------

def valider_documents(p, ou, rapport):
    """« documents » : les textes officiels du programme réellement traités (plan, livre, chapitre…).
    Liste vide = programme 2027 pas encore publié : le parti figure dans le quiz (ses noms sont
    masqués) mais n'a ni proposition ni score. Chaque document a sa propre empreinte, suivie
    par la veille : un chapitre peut changer sans que la page d'accueil du programme bouge."""
    documents = p.get("documents")
    if not isinstance(documents, list):
        rapport.erreur(ou, "documents doit être une liste (vide = programme non publié)")
        return
    urls = set()
    for n, d in enumerate(documents, start=1):
        ou_d = f"{ou} document {n}"
        if not isinstance(d, dict):
            rapport.erreur(ou_d, "doit être un objet { … }")
            continue
        verifier_champs(d, CHAMPS_DOCUMENT, ou_d, rapport, tolères=("traite_le",))
        if not texte_non_vide(d.get("titre")):
            rapport.erreur(ou_d, "« titre » est vide")
        if not est_url(d.get("url")):
            rapport.erreur(ou_d, "url doit commencer par http:// ou https://")
        elif d["url"] in urls:
            rapport.erreur(ou_d, "même url que le document précédent")
        else:
            urls.add(d["url"])
        # Empreinte : soit la valeur fictive (document pas encore traité, ignoré par la veille),
        # soit un vrai SHA-256 produit par « py tools/empreinte.py calculer ». Un format faux casserait la veille.
        empreinte = d.get("empreinte")
        if empreinte == EMPREINTE_FICTIVE:
            rapport.avertir(ou_d, "empreinte fictive : la veille hebdomadaire ignore ce document")
        elif not (isinstance(empreinte, str) and RE_EMPREINTE.match(empreinte)):
            rapport.erreur(ou_d, "empreinte doit être « sha256: » + 64 caractères hexadécimaux "
                                 "(voir py tools/empreinte.py calculer)")
        elif not est_date_iso(d.get("traite_le")):
            # Une vraie empreinte n'a de sens qu'avec la date où on l'a prise.
            rapport.erreur(ou_d, "traite_le (AAAA-MM-JJ) obligatoire dès que l'empreinte est réelle")
        if "traite_le" in d and not est_date_iso(d["traite_le"]):
            rapport.erreur(ou_d, "traite_le doit être une date AAAA-MM-JJ")


def valider_partis(partis, rapport):
    for p in partis:
        ou = f"partis.json [{p.get('id', '?')}]"
        verifier_champs(p, CHAMPS_PARTI, ou, rapport, tolères=("alias",))
        if not (isinstance(p.get("id"), str) and RE_ID_SIMPLE.match(p["id"])):
            rapport.erreur(ou, "id invalide (minuscules, chiffres et tirets uniquement)")
        for champ in ("nom", "candidat"):
            if champ in p and not texte_non_vide(p[champ]):
                rapport.erreur(ou, f"« {champ} » est vide")
        if "documents" in p:
            valider_documents(p, ou, rapport)
        alias = p.get("alias", [])
        if not (isinstance(alias, list) and all(texte_non_vide(a) for a in alias)):
            rapport.erreur(ou, "alias doit être une liste de textes non vides")
    return verifier_ids_uniques(partis, "partis.json", rapport)


def origines_hors_documents(propositions, partis, rapport, nom_fichier):
    """Une citation doit venir d'un document déclaré du parti : sinon la veille ne
    surveillerait pas le texte dont elle est tirée, et l'éditeur ne saurait où la relire."""
    urls_par_parti = {p.get("id"): {d.get("url") for d in p.get("documents", []) if isinstance(d, dict)}
                      for p in partis if isinstance(p.get("documents"), list)}
    for prop in propositions:
        if prop.get("statut") == "rejete":
            continue
        for o in prop.get("origines") or []:
            if not isinstance(o, dict) or o.get("parti") not in urls_par_parti:
                continue  # parti inconnu : déjà signalé par valider_origines
            if o.get("url") not in urls_par_parti[o["parti"]]:
                rapport.avertir(f"{nom_fichier} [{prop.get('id', '?')}]",
                                f"url d'origine absente des documents de {o['parti']} dans partis.json")


# --- sources.json ---------------------------------------------------------

def valider_sources(sources, rapport):
    for s in sources:
        ou = f"sources.json [{s.get('id', '?')}]"
        verifier_champs(s, CHAMPS_SOURCE, ou, rapport, tolères=CHAMPS_SOURCE_FACULTATIFS)
        if "usage" in s and s["usage"] not in USAGES_SOURCE:
            rapport.erreur(ou, f"usage inconnu « {s['usage']} » (attendu : fait ou avis)")
        for champ in ("id", "titre", "auteur", "citation"):
            if champ in s and not texte_non_vide(s[champ]):
                rapport.erreur(ou, f"« {champ} » est vide")
        if "categorie" in s and s["categorie"] not in CATEGORIES:
            rapport.erreur(ou, f"catégorie inconnue « {s['categorie']} » (attendu : {', '.join(CATEGORIES)})")
        if "url" in s and not est_url(s["url"]):
            rapport.erreur(ou, "url doit commencer par http:// ou https://")
        for champ in ("date", "verifie_le"):
            if champ in s and not est_date_iso(s[champ]):
                rapport.erreur(ou, f"« {champ} » doit être une date AAAA-MM-JJ")
    verifier_ids_uniques(sources, "sources.json", rapport)
    # Dictionnaire id → source, pratique pour retrouver la catégorie d'une source citée.
    return {s["id"]: s for s in sources if isinstance(s.get("id"), str)}


# --- propositions.json ----------------------------------------------------

def valider_origines(prop, ou, ids_partis, rapport):
    origines = prop.get("origines")
    if not isinstance(origines, list) or not origines:
        rapport.erreur(ou, "origines doit être une liste non vide (au moins un parti)")
        return
    partis_vus = set()
    for n, o in enumerate(origines, start=1):
        ou_o = f"{ou} origine {n}"
        if not isinstance(o, dict):
            rapport.erreur(ou_o, "doit être un objet { … }")
            continue
        parti = o.get("parti")
        if not isinstance(parti, str) or parti not in ids_partis:
            rapport.erreur(ou_o, f"parti inconnu « {parti} » (absent de partis.json)")
        elif parti in partis_vus:
            rapport.erreur(ou_o, f"le parti {parti} apparaît deux fois")
        else:
            partis_vus.add(parti)
        # La citation EXACTE est la parade principale contre l'erreur d'attribution.
        if not texte_non_vide(o.get("citation")):
            rapport.erreur(ou_o, "citation exacte du programme manquante")
        if not est_url(o.get("url")):
            rapport.erreur(ou_o, "url du programme manquante ou invalide")
        page = o.get("page")
        if page is not None and not (isinstance(page, int) and page > 0):
            rapport.erreur(ou_o, "page doit être un nombre entier positif (ou absente)")


def valider_contenu(prop, ou, sources_par_id, motif, rapport):
    """Règles qui ne s'appliquent qu'une fois le brouillon dépassé."""
    texte = prop.get("texte_neutre")
    explication = prop.get("explication")
    if not texte_non_vide(texte):
        rapport.erreur(ou, "texte_neutre est vide")
    if not texte_non_vide(explication):
        rapport.erreur(ou, "explication est vide")
    else:
        mots = compter_mots(explication)
        if mots > MOTS_MAX_EXPLICATION:
            rapport.erreur(ou, f"explication trop longue : {mots} mots (maximum {MOTS_MAX_EXPLICATION})")
        jugements = jugements_trouves(explication)
        if jugements:
            rapport.avertir(ou, f"mots de jugement dans l'explication : {', '.join(jugements)}")

    # Fuite d'anonymat : le texte affiché PENDANT le quiz ne doit nommer aucun parti.
    for champ, valeur in (("texte_neutre", texte), ("explication", explication)):
        trouves = noms_trouves(valeur, motif)
        if trouves:
            rapport.erreur(ou, f"{champ} cite un parti ou un candidat : {', '.join(trouves)}")

    ids_sources = prop.get("sources")
    if not isinstance(ids_sources, list):
        rapport.erreur(ou, "sources doit être une liste d'identifiants (vide = aucune analyse)")
        return
    citees = []
    ids_texte = [i for i in ids_sources if isinstance(i, str)]
    for i in ids_sources:
        if not isinstance(i, str) or i not in sources_par_id:
            rapport.erreur(ou, f"source inconnue « {i} » (absente de sources.json)")
        else:
            citees.append(sources_par_id[i])
    if len(set(ids_texte)) != len(ids_texte):
        rapport.erreur(ou, "la même source est citée deux fois")
    # Un fait : une source officielle suffit. Des avis : équilibre exigé (voir regles.py).
    erreurs, avertissements = problemes_sources(citees)
    for e in erreurs:
        rapport.erreur(ou, e)
    for a in avertissements:
        rapport.avertir(ou, a)


def valider_historique(prop, ou, rapport):
    historique = prop.get("historique")
    if not isinstance(historique, list) or not historique:
        rapport.erreur(ou, "historique doit être une liste non vide")
        return
    date_precedente = ""
    for n, h in enumerate(historique, start=1):
        ou_h = f"{ou} historique {n}"
        if not isinstance(h, dict):
            rapport.erreur(ou_h, "doit être un objet { … }")
            continue
        if not est_date_iso(h.get("date")):
            rapport.erreur(ou_h, "date AAAA-MM-JJ invalide")
        elif h["date"] < date_precedente:  # les dates ISO se comparent comme du texte
            rapport.erreur(ou_h, "date antérieure à l'étape précédente")
        else:
            date_precedente = h["date"]
        if h.get("etape") not in STATUTS:
            rapport.erreur(ou_h, f"étape inconnue « {h.get('etape')} »")
        if not texte_non_vide(h.get("par")):
            rapport.erreur(ou_h, "« par » est vide (qui a fait cette étape ?)")

    dernier = historique[-1] if isinstance(historique[-1], dict) else {}
    if dernier.get("etape") != prop.get("statut"):
        rapport.erreur(ou, f"le statut « {prop.get('statut')} » ne correspond pas à la dernière "
                           f"étape de l'historique « {dernier.get('etape')} »")
    # Garde-fou central : seul l'humain publie.
    if prop.get("statut") == "valide":
        par = dernier.get("par")
        if par == "donnees-fictives":
            rapport.fictives.append(prop.get("id"))  # résumé en une ligne à la fin
        elif par != "editeur":
            rapport.erreur(ou, f"statut valide posé par « {par} » : seul « editeur » (vous) peut valider")


def valider_propositions(propositions, ids_partis, sources_par_id, motif, rapport,
                         nom_fichier="propositions.json", travail=False):
    tolères = CHAMPS_TRAVAIL if travail else ()
    for prop in propositions:
        ou = f"{nom_fichier} [{prop.get('id', '?')}]"
        verifier_champs(prop, CHAMPS_PROPOSITION, ou, rapport, tolères)
        pid, theme = prop.get("id"), prop.get("theme")
        if not (isinstance(pid, str) and RE_ID_PROPOSITION.match(pid)):
            rapport.erreur(ou, "id invalide (format attendu : abc-001)")
        if not isinstance(theme, str) or theme not in THEMES:
            rapport.erreur(ou, f"thème inconnu « {theme} » (attendu : {', '.join(THEMES)})")
        elif isinstance(pid, str) and not pid.startswith(THEMES[theme] + "-"):
            rapport.avertir(ou, f"le préfixe de l'id ne correspond pas au thème (attendu {THEMES[theme]}-…)")
        if prop.get("statut") not in STATUTS:
            rapport.erreur(ou, f"statut inconnu « {prop.get('statut')} » (attendu : {', '.join(STATUTS)})")

        valider_origines(prop, ou, ids_partis, rapport)
        valider_historique(prop, ou, rapport)
        # Un brouillon peut être incomplet ; une proposition rejetée n'est plus affichée.
        if prop.get("statut") in ("sources_ok", "neutre_ok", "valide"):
            valider_contenu(prop, ou, sources_par_id, motif, rapport)
    verifier_ids_uniques(propositions, nom_fichier, rapport)


# --- tirages.json ---------------------------------------------------------

# Fin de graine : la date du relevé, puis « -cK » pour un tirage complémentaire (K ≥ 1).
RE_SUITE_GRAINE = re.compile(r"^(\d{4}-\d{2}-\d{2})(?:-c([1-9]\d*))?$")
CHAMPS_TIRAGE = ("lot", "parti", "theme", "graine", "n", "regle", "date_tirage", "extraits")
CHAMPS_EXTRAIT = ("id", "citation", "url", "empreinte", "tiree")


def valider_extraits(t, ou, urls_du_parti, rapport):
    """Les citations d'un tirage : format de chaque ligne, puis on REFAIT le tirage.
    Renvoie les extraits bien formés (les autres sont déjà signalés)."""
    extraits = t.get("extraits")
    if not (isinstance(extraits, list) and extraits):
        rapport.erreur(ou, "extraits doit être une liste non vide")
        return []
    bons = []
    for x in extraits:
        ou_x = f"{ou} [{x.get('id', '?') if isinstance(x, dict) else '?'}]"
        if not isinstance(x, dict):
            rapport.erreur(ou, "chaque extrait doit être un objet { … }")
            continue
        verifier_champs(x, CHAMPS_EXTRAIT, ou_x, rapport, tolères=("page",))
        if not (isinstance(x.get("id"), str) and RE_ID_PROPOSITION.match(x["id"])):
            rapport.erreur(ou_x, "id invalide (format attendu : abc-001)")
        if not texte_non_vide(x.get("citation")):
            rapport.erreur(ou_x, "citation vide")
            continue
        if not isinstance(x.get("tiree"), bool):
            rapport.erreur(ou_x, "tiree doit valoir true ou false")
        page = x.get("page")
        if page is not None and not (isinstance(page, int) and page > 0):
            rapport.erreur(ou_x, "page doit être un entier positif")
        # Le lien est montré au visiteur en « tout voir » : il doit mener à un document déclaré.
        if urls_du_parti is not None and x.get("url") not in urls_du_parti:
            rapport.avertir(ou_x, f"url absente des documents de {t.get('parti')} dans partis.json")
        # L'empreinte doit être celle que chacun recalculera : sinon la citation a été retouchée
        # après le tirage (ou la graine changée), et le tirage n'est plus vérifiable.
        if x.get("empreinte") != empreinte_tirage(t.get("graine"), x["citation"]):
            rapport.erreur(ou_x, "empreinte fausse : citation ou graine modifiée après le tirage")
        bons.append(x)

    # On refait le tirage : les n plus petites empreintes, et elles seules, sont « tiree ».
    n = t.get("n")  # 0 possible : complément sans place libre, aucune mesure tirée
    if isinstance(n, int) and n >= 0 and len(bons) == len(extraits):
        # On trie sur l'empreinte RECALCULÉE, pas sur celle écrite dans le fichier.
        recalcul = lambda x: empreinte_tirage(t["graine"], x["citation"])  # noqa: E731
        attendues = {x["id"] for x in sorted(bons, key=recalcul)[:n]}
        declarees = {x["id"] for x in bons if x.get("tiree") is True}
        if attendues != declarees:
            rapport.erreur(ou, "les mesures marquées « tiree » ne sont pas les "
                               f"{n} plus petites empreintes (attendu : {', '.join(sorted(attendues))})")
    return bons


def valider_tirages(tirages, partis, propositions, rapport):
    """data/tirages.json : le tirage publié doit être refaisable par n'importe qui, et cohérent
    avec propositions.json (une mesure non tirée n'est JAMAIS une question du quiz)."""
    urls_par_parti = {p.get("id"): {d.get("url") for d in p.get("documents", []) if isinstance(d, dict)}
                      for p in partis if isinstance(p.get("documents"), list)}
    props_par_id = {p.get("id"): p for p in propositions}
    vus = set()
    par_paire = {}  # (parti, thème) → [(tirage, rang du complément ou 0)], contrôlés après la boucle
    for t in tirages:
        ou = f"tirages.json [{t.get('parti', '?')} × {t.get('theme', '?')}]"
        verifier_champs(t, CHAMPS_TIRAGE, ou, rapport)
        parti, theme, graine = t.get("parti"), t.get("theme"), t.get("graine")
        if parti not in urls_par_parti:
            rapport.erreur(ou, f"parti inconnu « {parti} »")
        if theme not in THEMES:
            rapport.erreur(ou, f"thème inconnu « {theme} »")
        # Graine = « parti-thème-date du relevé », suivie de « -cK » pour le K-ième tirage
        # complémentaire : rien d'autre, pour qu'on ne puisse pas essayer plusieurs graines
        # jusqu'à obtenir le tirage voulu (K lui-même est contrôlé plus bas : 1, 2… sans trou).
        prefixe = f"{parti}-{theme}-"
        m = (RE_SUITE_GRAINE.match(graine[len(prefixe):])
             if isinstance(graine, str) and graine.startswith(prefixe) else None)
        if not (m and est_date_iso(m[1])):
            rapport.erreur(ou, f"graine « {graine} » : format attendu {prefixe}AAAA-MM-JJ "
                               "(ou …-AAAA-MM-JJ-cK pour un tirage complémentaire)")
            continue  # sans graine fiable, recalculer les empreintes n'aurait pas de sens
        rang = int(m[2] or 0)
        if not (isinstance(t.get("n"), int) and t["n"] >= (1 if rang == 0 else 0)):
            rapport.erreur(ou, "n doit être un entier positif (0 admis pour un tirage complémentaire)")
        if not est_date_iso(t.get("date_tirage")):
            rapport.erreur(ou, "date_tirage doit être une date AAAA-MM-JJ")
        par_paire.setdefault((parti, theme), []).append((t, rang))

        for x in valider_extraits(t, ou, urls_par_parti.get(parti), rapport):
            ou_x = f"{ou} [{x.get('id')}]"
            if x.get("id") in vus:
                rapport.erreur(ou_x, "id déjà présent dans un autre extrait de tirages.json")
            vus.add(x.get("id"))
            prop = props_par_id.get(x.get("id"))
            if x.get("tiree") is not True:
                # Le cœur de la règle : seules les mesures tirées deviennent des questions.
                if prop is not None and prop.get("statut") != "rejete":
                    rapport.erreur(ou_x, "mesure NON tirée présente dans propositions.json")
            elif prop is None:
                # Possible sans faute (livraison partielle, mesure regroupée avec une autre),
                # mais l'éditeur doit savoir pourquoi.
                rapport.avertir(ou_x, "mesure tirée absente de propositions.json")
            elif not any(isinstance(o, dict) and o.get("citation") == x.get("citation")
                         for o in prop.get("origines") or []):
                rapport.avertir(ou_x, "la citation tirée ne figure pas dans les origines de la proposition")

    for (parti, theme), liste in par_paire.items():
        valider_complements(parti, theme, liste, rapport)


def valider_complements(parti, theme, liste, rapport):
    """Plusieurs tirages pour un même parti × thème : un premier, puis des compléments (documents
    déclarés après la livraison). Le premier ne change jamais ; chaque complément ne pourvoit que
    les places encore libres. Tout se déduit des tirages précédents : rien n'est laissé au choix."""
    ou = f"tirages.json [{parti} × {theme}]"
    liste = sorted(liste, key=lambda paire: paire[1])
    rangs = [rang for _, rang in liste]
    if rangs != list(range(len(liste))):
        rapport.erreur(ou, f"tirages attendus : un premier (graine sans « -cK »), puis -c1, -c2… "
                           f"sans trou ni doublon (trouvés : {rangs})")
        return
    premier = liste[0][0]
    tirees, citations = 0, set()
    for t, rang in liste:
        extraits = [x for x in t.get("extraits") or [] if isinstance(x, dict)]
        if rang > 0:
            date_premier, date_ici = premier["graine"][-10:], t["graine"].rsplit("-c", 1)[0][-10:]
            if date_ici < date_premier:
                rapport.erreur(ou, f"complément « {t['graine']} » : relevé antérieur au premier tirage")
            libres = max(0, premier.get("n", 0) - tirees) if isinstance(premier.get("n"), int) else None
            if libres is not None and t.get("n") != libres:
                rapport.erreur(ou, f"complément « {t['graine']} » : n = {t.get('n')}, attendu {libres} "
                                   "(places encore libres après les tirages précédents)")
        # Une même citation dans deux tirages aurait deux chances d'être tirée. (Deux citations
        # identiques DANS un même tirage sont un autre problème, déjà connu du pilote.)
        for x in extraits:
            if x.get("citation") in citations:
                rapport.erreur(f"{ou} [{x.get('id')}]", "citation déjà présente dans un tirage "
                                                         "précédent de ce parti et de ce thème")
        citations |= {x.get("citation") for x in extraits}
        tirees += sum(1 for x in extraits if x.get("tiree") is True)


def sources_orphelines(propositions, sources_par_id, rapport):
    """Une source que plus personne ne cite n'est pas une faute, mais mérite un ménage."""
    citees = {i for p in propositions for i in (p.get("sources") or []) if isinstance(i, str)}
    for i in sources_par_id:
        if i not in citees:
            rapport.avertir(f"sources.json [{i}]", "source citée par aucune proposition")


def main():
    sortie_utf8()
    analyseur = argparse.ArgumentParser(description="Valide les fichiers JSON du quiz.")
    analyseur.add_argument("--propositions", help="valider ce fichier de propositions "
                           "(lot de travail) au lieu de data/propositions.json")
    args = analyseur.parse_args()

    rapport = Rapport()
    partis = verifier_liste(charger_json(DATA / "partis.json"), "partis.json", rapport)
    sources = verifier_liste(charger_json(DATA / "sources.json"), "sources.json", rapport)
    ids_partis = valider_partis(partis, rapport)
    sources_par_id = valider_sources(sources, rapport)
    motif = motif_des_partis(partis)

    if args.propositions:
        nom = args.propositions
        props = verifier_liste(charger_json(nom), nom, rapport)
        valider_propositions(props, ids_partis, sources_par_id, motif, rapport, nom, travail=True)
        origines_hors_documents(props, partis, rapport, nom)
    else:
        props = verifier_liste(charger_json(DATA / "propositions.json"), "propositions.json", rapport)
        valider_propositions(props, ids_partis, sources_par_id, motif, rapport)
        origines_hors_documents(props, partis, rapport, "propositions.json")
        sources_orphelines(props, sources_par_id, rapport)
        # Fichier absent = aucun lot livré encore : rien à contrôler.
        if (DATA / "tirages.json").exists():
            tirages = verifier_liste(charger_json(DATA / "tirages.json"), "tirages.json", rapport)
            valider_tirages(tirages, partis, props, rapport)

    if rapport.fictives:
        rapport.avertir("propositions", f"{len(rapport.fictives)} proposition(s) validée(s) par "
                        "« donnees-fictives » : données de démonstration, NE PAS PUBLIER")
    for message in rapport.avertissements:
        print(f"AVERTISSEMENT  {message}")
    for message in rapport.erreurs:
        print(f"ERREUR         {message}")
    print(f"\n{len(props)} propositions, {len(partis)} partis, {len(sources)} sources : "
          f"{len(rapport.erreurs)} erreur(s), {len(rapport.avertissements)} avertissement(s).")
    # Code de sortie : 0 = tout va bien, 1 = au moins une erreur.
    sys.exit(1 if rapport.erreurs else 0)


if __name__ == "__main__":
    main()
