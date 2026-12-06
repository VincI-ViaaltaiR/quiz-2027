// main.js — Point d'entrée : relie les données, la logique et les écrans.
//
// Équivalent du script de la scène principale en Godot : il écoute les boutons
// (comme des signaux "pressed"), appelle la logique (quiz.js, score.js)
// et décide quel écran afficher.

import {
  chargerDonnees, formaterDate, libelleTheme, libelleCategorie, THEMES,
} from "./donnees.js";
import { Partie, NIVEAUX } from "./quiz.js";
import { calculerAffinites } from "./score.js";
import { afficherRecap, afficherAffinites, afficherSansProgramme } from "./recap.js";

// Raccourci pour récupérer un élément par son id.
const $ = (id) => document.getElementById(id);

const ECRANS = ["accueil", "themes", "question", "recap", "affinite"];

// État global, volontairement réduit à deux variables.
let donnees = null; // rempli une seule fois au démarrage
let partie = null; // recréé à chaque nouvelle partie

// ---------------------------------------------------------------------------
// Navigation entre écrans
// ---------------------------------------------------------------------------

function afficherEcran(nom) {
  for (const ecran of ECRANS) {
    $(`ecran-${ecran}`).hidden = ecran !== nom;
  }
  window.scrollTo(0, 0);
  // Accessibilité : sans cela, un lecteur d'écran resterait « sur » le bouton
  // qui vient de disparaître. On déplace le focus sur le titre du nouvel écran.
  document.querySelector(`#ecran-${nom} [data-titre-ecran]`)?.focus();
}

function afficherErreur(message) {
  const zone = $("erreur");
  zone.textContent = message;
  zone.hidden = false;
}

// ---------------------------------------------------------------------------
// Écran 2 : thèmes
// ---------------------------------------------------------------------------

function construireThemes() {
  // Compte les questions disponibles par thème.
  const compte = new Map();
  for (const p of donnees.propositions) {
    compte.set(p.theme, (compte.get(p.theme) ?? 0) + 1);
  }

  // Ordre d'affichage : celui de THEMES, puis les thèmes inconnus éventuels.
  const ordre = Object.keys(THEMES).filter((t) => compte.has(t));
  for (const t of compte.keys()) if (!ordre.includes(t)) ordre.push(t);

  const conteneur = $("liste-themes");
  conteneur.replaceChildren();
  for (const theme of ordre) {
    const n = compte.get(theme);
    // <label> autour de la case : cliquer sur le texte coche la case,
    // et la zone cliquable est plus grande (important sur téléphone).
    const label = document.createElement("label");
    label.className = "case-theme";
    const caseACocher = document.createElement("input");
    caseACocher.type = "checkbox";
    caseACocher.name = "theme";
    caseACocher.value = theme;
    caseACocher.dataset.nombre = n; // mémorisé pour calculer le total sans recompter
    label.append(caseACocher, ` ${libelleTheme(theme)} (${n} question${n > 1 ? "s" : ""})`);
    conteneur.append(label);
  }
  mettreAJourTotal();
}

function themesCoches() {
  return [...document.querySelectorAll('#liste-themes input[name="theme"]:checked')];
}

function mettreAJourTotal() {
  const total = themesCoches().reduce((somme, c) => somme + Number(c.dataset.nombre), 0);
  $("total-questions").textContent =
    total === 0 ? "Cochez au moins un thème." : `Vous aurez ${total} question${total > 1 ? "s" : ""}.`;
  $("btn-lancer").disabled = total === 0;
}

// ---------------------------------------------------------------------------
// Écran 3 : question
// ---------------------------------------------------------------------------

// Les 5 boutons sont créés une seule fois, au démarrage.
function construireBoutonsNiveaux() {
  const conteneur = $("niveaux");
  for (const { note, libelle } of NIVEAUX) {
    const bouton = document.createElement("button");
    bouton.type = "button";
    bouton.className = "btn btn-niveau";
    bouton.textContent = libelle;
    bouton.dataset.note = note; // stocké en texte : à reconvertir avec Number()
    conteneur.append(bouton);
  }
}

function afficherQuestion() {
  const q = partie.questionCourante;
  const numero = partie.index + 1;

  $("progression-texte").textContent = `Question ${numero} sur ${partie.total}`;
  $("progression").max = partie.total;
  $("progression").value = partie.index;
  $("texte-question").textContent = q.texte_neutre;

  // « En savoir plus » se replie à chaque nouvelle question (replié par défaut).
  $("en-savoir-plus").open = false;
  $("explication").textContent = q.explication;

  // Sources : on ne garde que celles qui existent vraiment dans sources.json.
  const sources = (q.sources ?? [])
    .map((id) => donnees.sourcesParId.get(id))
    .filter(Boolean); // retire les "undefined" (id introuvable)

  const liste = $("liste-sources");
  liste.replaceChildren();
  // Deux usages (voir la méthodologie) : une source « fait » vérifie l'explication (une seule
  // suffit) ; un « avis » juge la mesure (l'équilibre est contrôlé par tools/valider.py).
  // Aucune source : l'explication a été réduite à la description de la mesure, on le dit.
  if (sources.length === 0) {
    const li = document.createElement("li");
    li.textContent =
      "Nous n'avons pas trouvé de source publique pour aller plus loin : l'explication se limite donc à décrire la mesure.";
    liste.append(li);
  } else {
    for (const s of sources) {
      const li = document.createElement("li");
      const lien = document.createElement("a");
      lien.href = s.url;
      lien.target = "_blank";
      lien.rel = "noopener noreferrer";
      lien.textContent = `${s.titre} (nouvel onglet)`;
      // Sans « usage » (ancien format), la source est lue comme un avis, comme dans regles.py.
      const role = s.usage === "fait" ? "Vérifie l'explication" : "Avis sur la mesure";
      li.append(`${role} : `, lien,
        ` — ${s.auteur}, ${libelleCategorie(s.categorie)}, ${formaterDate(s.date)}`);
      liste.append(li);
    }
  }
}

// Appelée après chaque réponse ou « Passer ».
function questionSuivante() {
  if (partie.estTerminee) {
    afficherRecap($("liste-recap"), partie, donnees);
    afficherEcran("recap");
  } else {
    afficherQuestion();
    // Le focus revient sur la question : le lecteur d'écran lit la nouvelle.
    $("texte-question").focus();
  }
}

// ---------------------------------------------------------------------------
// Branchement des événements (les « signaux »)
// ---------------------------------------------------------------------------

function brancherEvenements() {
  $("btn-commencer").addEventListener("click", () => afficherEcran("themes"));

  // "change" se déclenche à chaque case cochée/décochée dans le formulaire.
  $("form-themes").addEventListener("change", mettreAJourTotal);

  $("form-themes").addEventListener("submit", (evenement) => {
    // Un formulaire recharge la page par défaut : on l'en empêche.
    evenement.preventDefault();
    const choisis = new Set(themesCoches().map((c) => c.value));
    partie = new Partie(donnees.propositions.filter((p) => choisis.has(p.theme)));
    afficherQuestion();
    afficherEcran("question");
  });

  // Délégation d'événement : UN écouteur sur le conteneur au lieu de 5 sur les boutons.
  // closest() remonte jusqu'au bouton cliqué, même si l'on clique sur son texte.
  $("niveaux").addEventListener("click", (evenement) => {
    const bouton = evenement.target.closest("button[data-note]");
    if (!bouton) return;
    partie.repondre(Number(bouton.dataset.note));
    questionSuivante();
  });

  $("btn-passer").addEventListener("click", () => {
    partie.passer();
    questionSuivante();
  });

  $("btn-voir-affinite").addEventListener("click", () => {
    // Un parti sans document (programme 2027 pas encore publié) n'a aucune proposition :
    // lui afficher un score n'aurait pas de sens. On le nomme à part, pour que
    // le visiteur sache qu'il n'a pas été oublié.
    const avecProgramme = donnees.partis.filter((p) => p.documents.length > 0);
    const sansProgramme = donnees.partis.filter((p) => p.documents.length === 0);
    const resultats = calculerAffinites(avecProgramme, partie.questions, partie.notes);
    afficherAffinites($("liste-affinites"), resultats);
    afficherSansProgramme($("partis-sans-programme"), sansProgramme);
    afficherEcran("affinite");
  });

  // Les cases cochées sont conservées : on peut rejouer les mêmes thèmes,
  // dans un nouvel ordre aléatoire.
  $("btn-recommencer").addEventListener("click", () => afficherEcran("themes"));
}

// ---------------------------------------------------------------------------
// Démarrage
// ---------------------------------------------------------------------------

async function demarrer() {
  construireBoutonsNiveaux();
  brancherEvenements();
  try {
    donnees = await chargerDonnees();
  } catch (erreur) {
    console.error(erreur);
    // Cas le plus fréquent : index.html ouvert par double-clic (adresse file://),
    // où fetch est bloqué par le navigateur.
    afficherErreur(
      "Les propositions n'ont pas pu être chargées. Essayez de recharger la page. " +
      "(Si vous avez ouvert le fichier d'un double-clic, lancez plutôt un serveur local : voir README.md.)"
    );
    return;
  }
  $("date-maj").textContent = formaterDate(donnees.dateMaj);
  $("date-maj").dateTime = donnees.dateMaj ?? "";
  construireThemes();
  // Le bouton reste désactivé tant que les données ne sont pas là :
  // impossible de lancer un quiz vide.
  $("btn-commencer").disabled = false;
}

demarrer();
