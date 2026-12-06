"""regles.py — Règles communes aux scripts de tools/.

Rôle : c'est la SEULE source des règles du cahier des charges côté Python
(statuts, thèmes, catégories de sources, équilibre, masquage des noms).
valider.py et chaine.py l'importent : une règle changée ici change partout.

Attention : THEMES et CATEGORIES existent aussi dans js/donnees.js (côté site).
Si vous en ajoutez un, modifiez les DEUX fichiers.
"""

import hashlib
import json
import re
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

# Racine du projet = le dossier parent de tools/.
# Path(__file__) est le chemin de CE fichier ; .parent remonte d'un cran.
RACINE = Path(__file__).resolve().parent.parent
DATA = RACINE / "data"

# --- Vocabulaire contrôlé -------------------------------------------------

# Cycle de vie d'une proposition, dans l'ordre (rejete est à part : sortie possible à tout moment).
STATUTS = ("brouillon", "sources_ok", "neutre_ok", "valide", "rejete")

# Clé du thème → préfixe des identifiants (eco-001, edu-002…).
# Les préfixes reprennent ceux des données du lot 1.
THEMES = {
    "economie": "eco",
    "travail": "trv",
    "sante": "san",
    "education": "edu",
    "ecologie": "env",
    "securite": "sec",
    "immigration": "imm",
    "institutions": "ins",
    "europe": "eur",
}

CATEGORIES = ("institutionnel", "academique", "think-tank-droite", "think-tank-gauche", "international")
THINK_TANKS = {"think-tank-droite", "think-tank-gauche"}

# Deux usages d'une source (décision du 06/12/2026) :
#   « fait » : elle VÉRIFIE un fait de l'explication (chiffre, loi existante…). Une seule
#              suffit, à condition d'être officielle ou primaire : jamais un think tank.
#   « avis » : elle JUGE la mesure. Là seulement, l'équilibre des orientations est exigé.
# Une source sans « usage » (ancien format) est lue comme un avis : c'était l'ancienne règle.
USAGES_SOURCE = ("fait", "avis")
CATEGORIES_FAIT = ("institutionnel", "academique", "international")

MOTS_MAX_EXPLICATION = 60

# Adjectifs de jugement interdits dans une explication (liste indicative, à compléter).
# On cherche le début du mot : "coûteu" attrape coûteux, coûteuse, coûteuses.
JUGEMENTS = ("coûteu", "ambitieu", "irréaliste", "démagogique", "courageu", "absurde",
             "dangereu", "généreu", "historique", "indispensable", "scandaleu")

# Vocabulaire de campagne repéré dans le texte neutre (avertissement, liste à enrichir au pilote).
MOTS_DE_CAMPAGNE = ("remigration", "planification écologique", "libérer le travail",
                    "grand remplacement", "ensauvagement", "écologie punitive", "assistanat",
                    "superprofits", "casse sociale", "submersion")

# Empreinte d'un document de programme (champ « empreinte » de partis.json), calculée par empreinte.py :
# "sha256:" suivi de 64 caractères hexadécimaux. La valeur fictive marque les partis de
# démonstration du lot 1 : la veille hebdomadaire les ignore.
EMPREINTE_FICTIVE = "sha256:fictif"
RE_EMPREINTE = re.compile(r"^sha256:[0-9a-f]{64}$")

RE_ID_PROPOSITION = re.compile(r"^[a-z]{3}-\d{3}$")
RE_ID_SIMPLE = re.compile(r"^[a-z0-9-]+$")


# --- Petits outils --------------------------------------------------------

def sortie_utf8():
    """Évite les caractères illisibles (é, →) dans la console Windows."""
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except AttributeError:
        pass  # flux déjà remplacé (ex. par un outil de test) : on laisse tel quel


def charger_json(chemin):
    """Lit un fichier JSON. En cas d'erreur, arrête le script avec un message clair
    (fichier, ligne, colonne) plutôt qu'une longue trace Python."""
    chemin = Path(chemin)
    try:
        with open(chemin, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        sys.exit(f"ERREUR : fichier introuvable : {chemin}")
    except json.JSONDecodeError as e:
        sys.exit(f"ERREUR : JSON invalide dans {chemin}, ligne {e.lineno}, colonne {e.colno} : {e.msg}")


def ecrire_json(chemin, donnees):
    """Écrit un JSON lisible (indenté, accents conservés grâce à ensure_ascii=False)."""
    with open(chemin, "w", encoding="utf-8", newline="\n") as f:
        json.dump(donnees, f, ensure_ascii=False, indent=2)
        f.write("\n")


def est_date_iso(valeur):
    """Vrai si la valeur est une date AAAA-MM-JJ valide (le 2026-02-30 est refusé)."""
    if not isinstance(valeur, str):
        return False
    try:
        date.fromisoformat(valeur)
        return len(valeur) == 10
    except ValueError:
        return False


def empreinte_tirage(graine, citation):
    """Le « dé » public du tirage (voir « tirer » dans chaine.py) : SHA-256 de la graine, d'un
    retour à la ligne et de la citation exacte. Défini ici, et nulle part ailleurs, parce que
    chaine.py tire avec et valider.py refait le calcul : deux copies pourraient diverger."""
    return hashlib.sha256(f"{graine}\n{citation}".encode("utf-8")).hexdigest()


def est_url(valeur):
    return isinstance(valeur, str) and valeur.startswith(("https://", "http://"))


def texte_non_vide(valeur):
    return isinstance(valeur, str) and valeur.strip() != ""


def compter_mots(texte):
    """Compte les mots séparés par des espaces. Simple et prévisible :
    « l'État » compte pour 1 mot. C'est un plafond indicatif, pas une règle typographique."""
    return len(texte.split())


def jugements_trouves(texte):
    """Renvoie les adjectifs de jugement repérés dans le texte (début de mot)."""
    mots = re.findall(r"\w+", texte.lower())
    return sorted({m for m in mots for j in JUGEMENTS if m.startswith(j)})


# --- Équilibre des sources ------------------------------------------------

def problemes_equilibre(categories):
    """Règles d'équilibre, appliquées aux seuls AVIS (une catégorie par avis).
    Renvoie (erreurs, avertissements), deux listes de phrases.

    Liste vide = aucun avis cité : c'est autorisé (les avis sont facultatifs).
    """
    erreurs, avertissements = [], []
    if not categories:
        return erreurs, avertissements
    if len(categories) == 1:
        erreurs.append("un seul avis : il en faut au moins 2, d'orientations différentes, ou aucun")
    elif len(set(categories)) < 2:
        erreurs.append(f"tous les avis ont la même orientation ({categories[0]})")
    presents = THINK_TANKS & set(categories)
    if len(presents) == 1:
        erreurs.append(f"un think tank est cité ({presents.pop()}) sans think tank d'une autre orientation")
    return erreurs, avertissements


def usage_de(source):
    """« fait » ou « avis » ; absent (ancien format) = avis."""
    return source.get("usage", "avis")


def problemes_sources(sources):
    """Règles complètes sur les sources d'une fiche (dictionnaires avec « categorie » et
    « usage »). Renvoie (erreurs, avertissements).
    - un fait se vérifie avec UNE source officielle ou primaire : pas d'équilibre à chercher ;
    - les avis, eux, doivent être équilibrés (problemes_equilibre)."""
    erreurs, avertissements = [], []
    for s in sources:
        if usage_de(s) not in USAGES_SOURCE:
            erreurs.append(f"usage inconnu « {s.get('usage')} » (attendu : fait ou avis)")
        elif usage_de(s) == "fait" and s.get("categorie") not in CATEGORIES_FAIT:
            erreurs.append(f"une source « {s.get('categorie')} » ne peut pas vérifier un fait "
                           "(seulement institutionnel, academique ou international) : la classer en avis")
    e, a = problemes_equilibre([s.get("categorie") for s in sources if usage_de(s) == "avis"])
    return erreurs + e, avertissements + a


# --- Masquage des partis --------------------------------------------------

def noms_des_partis(partis):
    """Liste tout ce qui peut trahir un parti : id, nom, candidat, alias.
    Pour « Parti Alpha (fictif) », on ajoute aussi la forme courte « Parti Alpha »."""
    noms = set()
    for p in partis:
        valeurs = [p.get("id"), p.get("nom"), p.get("candidat"), *p.get("alias", [])]
        for v in valeurs:
            if not texte_non_vide(v):
                continue
            noms.add(v.strip())
            if " (" in v:
                noms.add(v.split(" (")[0].strip())
    # Moins de 2 lettres : trop de faux positifs.
    return sorted((n for n in noms if len(n) >= 2), key=len, reverse=True)


def motif_des_partis(partis):
    """Expression régulière qui repère n'importe quel nom de parti dans un texte.

    - re.escape protège les caractères spéciaux (le « . » de « M. X » par exemple) ;
    - les plus longs noms d'abord, pour que « Parti Alpha (fictif) » passe avant « Parti Alpha » ;
    - (?<!\\w) et (?!\\w) = « pas collé à une lettre » : « RN » ne se déclenche pas dans « tourne ».
    """
    noms = noms_des_partis(partis)
    if not noms:
        return None
    alternatives = "|".join(re.escape(n) for n in noms)
    return re.compile(rf"(?<!\w)(?:{alternatives})(?!\w)", re.IGNORECASE)


def documents_des_partis(partis):
    """Toutes les URL de documents de programme (champ « documents » de partis.json).
    Sert à deux contrôles : une URL de programme ne doit jamais atteindre un agent à l'aveugle
    (elle trahirait le parti), et un programme n'est jamais une « source d'analyse »."""
    return [d["url"] for p in partis for d in p.get("documents", [])
            if isinstance(d, dict) and est_url(d.get("url"))]


def domaine(url):
    """« https://www.exemple.fr/a/b » → « exemple.fr ». On retire « www. » pour que
    www.exemple.fr et exemple.fr soient reconnus comme le même site."""
    hote = urlparse(url).netloc.lower()
    return hote[4:] if hote.startswith("www.") else hote


# Faux positifs CONNUS du contrôle des noms : personnes réelles sans lien avec un parti, dont
# le nom contient un alias (ex. « Philippe », alias d'Édouard Philippe). On liste le nom
# COMPLET, jamais le prénom seul : « Philippe » tout court reste détecté.
# Chaque ajout est une décision de l'éditeur (à noter au journal du lot).
NOMS_AUTORISES = [
    "Philippe François",  # Fondation iFRAP, auteur d'analyses santé (lot lfi-sante, 06/12/2026)
]


def noms_trouves(texte, motif):
    if motif is None or not isinstance(texte, str):
        return []
    # On efface les noms autorisés AVANT la recherche, sans tenir compte de la casse.
    for nom in NOMS_AUTORISES:
        texte = re.sub(re.escape(nom), " ", texte, flags=re.IGNORECASE)
    return sorted({m.group(0) for m in motif.finditer(texte)})
