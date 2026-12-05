"""empreinte.py — Détecte si un programme publié a changé depuis son traitement.

Principe : une « empreinte » (hash SHA-256) est un résumé de 64 caractères d'un contenu.
Le même contenu donne TOUJOURS la même empreinte ; le moindre changement en donne une autre.
On stocke l'empreinte de chaque document traité dans data/partis.json (champ « empreinte »
de chaque élément de « documents »), puis on recalcule chaque semaine : si elle diffère,
le document a bougé → à retraiter. Un parti peut avoir plusieurs documents (livre, plan
thématique, chapitre) : chacun est suivi séparément.

Usage (depuis le dossier du projet) :
    py tools/empreinte.py calculer <url ou fichier>   # affiche l'empreinte à coller dans partis.json
    py tools/empreinte.py verifier                    # compare tous les documents, affiche le bilan
    py tools/empreinte.py verifier --rapport r.md     # idem + écrit r.md S'IL Y A quelque chose à signaler
                                                      # (c'est ce que fait GitHub Actions chaque semaine)

Ce que l'on hashe (choix validé au lot 3) :
- PDF  : les octets bruts. Un PDF ne bouge pas tout seul… sauf si le site le régénère
         (nouvelle date interne) : fausse alerte possible, mais rare.
- HTML : seulement le TEXTE VISIBLE, espaces normalisés. Sans ça, une date du jour, une
         bannière ou un jeton anti-robot changerait l'empreinte chaque semaine.
         Reste possible : un texte visible qui change sans toucher au programme
         (« mis à jour le… », actualités en bas de page) → l'éditeur juge.

Ce script ne modifie AUCUN fichier de data/ : mettre à jour une empreinte reste un geste humain,
APRÈS avoir retraité le programme (sinon on effacerait l'alerte sans avoir rien relu).

Bibliothèque standard uniquement (pas de pip install), comme les autres scripts de tools/.
"""

import argparse
import hashlib
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import date
from html.parser import HTMLParser
from pathlib import Path

from regles import DATA, EMPREINTE_FICTIVE, charger_json, sortie_utf8

# Nom générique envoyé aux sites : certains refusent les requêtes sans « User-Agent ».
# Volontairement anonyme (aucune donnée personnelle).
USER_AGENT = "Mozilla/5.0 (compatible; quiz-2027-veille/1.0)"
DELAI_SECONDES = 30          # au-delà, on considère le site injoignable
TAILLE_MAX = 50 * 1024**2    # 50 Mo : garde-fou contre un téléchargement sans fin
ESSAIS = 2                   # un site peut avoir un raté passager : on réessaie une fois


# --- Téléchargement -------------------------------------------------------

def telecharger(url):
    """Renvoie (octets, content_type). Lève une exception si le site ne répond pas."""
    requete = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    derniere_erreur = None
    for essai in range(ESSAIS):
        try:
            # « with » referme la connexion même en cas d'erreur.
            with urllib.request.urlopen(requete, timeout=DELAI_SECONDES) as reponse:
                octets = reponse.read(TAILLE_MAX + 1)
                if len(octets) > TAILLE_MAX:
                    raise ValueError("fichier de plus de 50 Mo")
                return octets, reponse.headers.get("Content-Type", "")
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            derniere_erreur = e
            if essai + 1 < ESSAIS:
                time.sleep(5)
    raise derniere_erreur


def lire_source(source):
    """Accepte une URL OU un chemin de fichier local (pratique pour un PDF déjà téléchargé,
    et pour tester sans réseau). Renvoie (octets, content_type)."""
    if source.startswith(("http://", "https://")):
        return telecharger(source)
    chemin = Path(source)
    if not chemin.is_file():
        sys.exit(f"ERREUR : ni une URL, ni un fichier existant : {source}")
    type_devine = "application/pdf" if chemin.suffix.lower() == ".pdf" else "text/html"
    return chemin.read_bytes(), type_devine


# --- Extraction du texte visible d'une page HTML --------------------------

class TexteVisible(HTMLParser):
    """HTMLParser lit le HTML balise par balise et appelle nos méthodes au passage.
    On garde le texte, sauf celui des balises que l'internaute ne voit pas."""

    INVISIBLES = {"script", "style", "noscript", "template", "svg", "head"}

    def __init__(self):
        # convert_charrefs=True : « &eacute; » devient « é » automatiquement.
        super().__init__(convert_charrefs=True)
        self.morceaux = []
        self.profondeur_invisible = 0  # > 0 quand on est À L'INTÉRIEUR d'une balise invisible

    def handle_starttag(self, balise, attributs):
        # Le HTML autorise à omettre </head> : sans ce garde-fou, toute la page serait
        # vue comme « dans le head », donc invisible. <body> marque toujours le début
        # du contenu visible. Sans effet sur une page qui ferme bien son </head>.
        if balise == "body":
            self.profondeur_invisible = 0
            return
        if balise in self.INVISIBLES:
            self.profondeur_invisible += 1

    def handle_endtag(self, balise):
        if balise in self.INVISIBLES and self.profondeur_invisible > 0:
            self.profondeur_invisible -= 1

    def handle_data(self, texte):
        if self.profondeur_invisible == 0:
            self.morceaux.append(texte)


def decoder_html(octets, content_type):
    """Transforme les octets en texte. L'encodage est annoncé par le serveur (en-tête
    « charset=… ») ou dans la page (<meta charset>) ; à défaut on suppose UTF-8."""
    trouve = re.search(r"charset=([\w-]+)", content_type, re.I) \
        or re.search(rb"<meta[^>]+charset=[\"']?([\w-]+)", octets[:4096], re.I)
    encodage = trouve.group(1) if trouve else "utf-8"
    if isinstance(encodage, bytes):
        encodage = encodage.decode("ascii")
    try:
        return octets.decode(encodage, errors="replace")
    except LookupError:  # encodage inconnu de Python : on se rabat sur UTF-8
        return octets.decode("utf-8", errors="replace")


def texte_normalise(html):
    """Texte visible, avec tous les blancs (espaces, retours à la ligne, tabulations)
    réduits à un seul espace : une simple ré-indentation du HTML ne compte pas comme changement."""
    lecteur = TexteVisible()
    lecteur.feed(html)
    lecteur.close()
    return " ".join(" ".join(lecteur.morceaux).split())


# --- Calcul de l'empreinte ------------------------------------------------

def est_pdf(octets, content_type):
    # Tout PDF commence par « %PDF » : plus fiable que l'en-tête du serveur, parfois faux.
    return octets[:4] == b"%PDF" or "pdf" in content_type.lower()


def empreinte(octets, content_type):
    """Renvoie (empreinte, nature) — nature vaut "pdf" ou "html" (pour l'affichage)."""
    if est_pdf(octets, content_type):
        contenu, nature = octets, "pdf"
    else:
        texte = texte_normalise(decoder_html(octets, content_type))
        if not texte:
            raise ValueError("aucun texte visible (page générée en JavaScript ?)")
        contenu, nature = texte.encode("utf-8"), "html"
    return "sha256:" + hashlib.sha256(contenu).hexdigest(), nature


# --- Commandes ------------------------------------------------------------

def commande_calculer(source):
    try:
        valeur, nature = empreinte(*lire_source(source))
    except Exception as e:  # on veut un message lisible, pas une trace Python
        sys.exit(f"ERREUR : {source} : {e}")
    print(f"Nature : {nature}")
    print(f"Empreinte : {valeur}")
    print("→ À copier dans data/partis.json (« empreinte » du document, avec « traite_le »)"
          " APRÈS traitement du document.")


def commande_verifier(chemin_rapport):
    """Compare chaque document de chaque parti à son empreinte enregistrée. Trois issues
    possibles : identique, modifié, inaccessible. Un document à empreinte fictive est ignoré
    (pas encore traité). Un parti sans document (programme non publié) n'est pas surveillé."""
    modifies, inaccessibles, ignores, identiques = [], [], [], 0

    for p in charger_json(DATA / "partis.json"):
        for d in p.get("documents", []):
            nom = f"{p['id']} — {d.get('titre', d.get('url'))}"
            if d.get("empreinte") == EMPREINTE_FICTIVE:
                ignores.append(nom)
                continue
            try:
                actuelle, nature = empreinte(*telecharger(d["url"]))
            except Exception as e:
                inaccessibles.append((p, d, str(e)))
                print(f"  ?  {nom} : inaccessible ({e})")
                continue
            if actuelle == d["empreinte"]:
                identiques += 1
                print(f"  =  {nom}")
            else:
                modifies.append((p, d, actuelle, nature))
                print(f"  ≠  {nom} : MODIFIÉ ({nature})")

    print(f"\nBilan : {identiques} identique(s), {len(modifies)} modifié(s), "
          f"{len(inaccessibles)} inaccessible(s), {len(ignores)} ignoré(s) (empreinte fictive).")

    # Le fichier rapport n'est créé QUE s'il y a quelque chose à signaler :
    # le workflow GitHub teste simplement son existence pour décider d'ouvrir une issue.
    if chemin_rapport and (modifies or inaccessibles):
        Path(chemin_rapport).write_text(rediger_rapport(modifies, inaccessibles), encoding="utf-8")
        print(f"Rapport écrit : {chemin_rapport}")


def rediger_rapport(modifies, inaccessibles):
    """Corps de l'issue GitHub, en Markdown. On n'y met que des faits (url, dates, empreintes) :
    juger si le changement est réel reste le travail de l'éditeur."""
    lignes = [f"Veille automatique du {date.today().isoformat()}.", ""]
    if modifies:
        lignes += ["## Documents modifiés", "",
                   "| Parti | Document | Traité le | URL | Nouvelle empreinte |", "|---|---|---|---|---|"]
        for p, d, actuelle, nature in modifies:
            lignes.append(f"| `{p['id']}` | {d.get('titre', '')} | {d.get('traite_le', '?')} | {d['url']} "
                          f"| `{actuelle[:19]}…` ({nature}) |")
        lignes.append("")
    if inaccessibles:
        lignes += ["## Documents inaccessibles", "",
                   "Panne passagère, ou document retiré / déplacé ? À vérifier à la main.", ""]
        for p, d, erreur in inaccessibles:
            lignes.append(f"- `{p['id']}` — {d.get('titre', '')} — {d['url']} — {erreur}")
        lignes.append("")
    lignes += ["## Que faire ?", "",
               "1. Ouvrir le document et repérer ce qui a changé (une page HTML peut changer "
               "sans que le programme change : dans ce cas, seulement mettre à jour l'empreinte).",
               "2. Si le fond a changé : retraiter les thèmes concernés en suivant `docs/chaine-agents.md`.",
               "3. Puis `py tools/empreinte.py calculer <url>` et reporter l'empreinte et la date "
               "(`traite_le`) du document dans `data/partis.json`, valider, committer, fermer cette issue.",
               "",
               "Rappel : un parti dont le programme 2027 vient de paraître n'est pas détecté ici "
               "(rien à comparer) : la file des lots (`docs/file-des-lots.md`) le suit."]
    return "\n".join(lignes) + "\n"


def main():
    sortie_utf8()
    parseur = argparse.ArgumentParser(description="Empreintes des programmes (veille des changements).")
    sous = parseur.add_subparsers(dest="commande", required=True)
    calc = sous.add_parser("calculer", help="affiche l'empreinte d'une URL ou d'un fichier")
    calc.add_argument("source")
    verif = sous.add_parser("verifier", help="compare tous les documents de data/partis.json")
    verif.add_argument("--rapport", help="fichier Markdown à écrire s'il y a quelque chose à signaler")
    args = parseur.parse_args()

    if args.commande == "calculer":
        commande_calculer(args.source)
    else:
        commande_verifier(args.rapport)


if __name__ == "__main__":
    main()
