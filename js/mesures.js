// mesures.js — Page « tout voir » (mesures.html) : les mesures relevées mais non tirées.
//
// Rappel de la méthode : pour chaque parti et chaque thème, on relève TOUTES les mesures
// du programme, puis un calcul public en tire 5 au sort ; seules ces 5 deviennent des
// questions. Cette page montre les autres, telles quelles : citation exacte et lien vers
// le document, sans réécriture ni explication (elles ne sont pas passées par la chaîne).
//
// Pourquoi seulement les NON tirées ? Les tirées sont déjà dans le quiz. Les lister ici,
// avec le nom du parti, permettrait de deviner qui porte chaque question avant de jouer.
//
// Même règle de sécurité que recap.js : createElement + textContent, jamais innerHTML.

import { chargerTirages, formaterDate, libelleTheme, THEMES } from "./donnees.js";

const $ = (id) => document.getElementById(id);

function creer(balise, { classe, texte } = {}) {
  const el = document.createElement(balise);
  if (classe) el.className = classe;
  if (texte !== undefined) el.textContent = texte;
  return el;
}

// Nom lisible du lien : le titre du document déclaré dans partis.json (« Plan santé »),
// plus la page si on la connaît. À défaut, un libellé générique.
function libelleDocument(parti, extrait) {
  const doc = (parti?.documents ?? []).find((d) => d.url === extrait.url);
  const titre = doc?.titre ?? "Programme";
  return extrait.page ? `${titre}, page ${extrait.page}` : titre;
}

// Rang d'un tirage pour son parti × thème : 0 pour le premier, K pour le complément « -cK »
// (fait plus tard, quand un document a été publié ou repéré après la première livraison).
const rangComplement = (tirage) => Number(/-c(\d+)$/.exec(tirage.graine)?.[1] ?? 0);

// « 1 mesure relevée », « 3 mesures relevées » : le s s'ajoute au nom ET au participe.
const accord = (n) => (n > 1 ? "s" : "");

// Une phrase par tirage, pour que chacun puisse refaire le calcul avec la bonne graine.
function phraseTirage(tirage) {
  const r = tirage.extraits.length;
  const t = tirage.extraits.filter((x) => x.tiree).length;
  const quand = formaterDate(tirage.date_tirage);
  const graine = `(graine « ${tirage.graine} »)`;
  if (rangComplement(tirage) === 0) {
    return `${r} mesure${accord(r)} relevée${accord(r)}, ${t} tirée${accord(t)} au sort ` +
      `pour le quiz le ${quand} ${graine}.`;
  }
  const debut = `Ajout du ${quand} : ${r} mesure${accord(r)} relevée${accord(r)} ` +
    "dans un document publié ou repéré plus tard.";
  if (tirage.n === 0) {
    return `${debut} Les places du quiz étaient déjà prises : aucune n'a été tirée ${graine}.`;
  }
  const places = tirage.n > 1 ? `les ${tirage.n} places restantes` : "la place restante";
  return `${debut} ${t} tirée${accord(t)} au sort pour ${places} ${graine}.`;
}

// Un bloc repliable par parti × thème : 140 citations dépliées d'un coup seraient illisibles.
// Un même parti × thème peut avoir plusieurs tirages (le premier, puis des compléments) :
// ils forment un seul bloc, avec une phrase par tirage.
function blocTirage(tirages, parti) {
  tirages.sort((a, b) => rangComplement(a) - rangComplement(b));
  const nonTirees = tirages.flatMap((t) => t.extraits)
    .filter((x) => !x.tiree)
    // Ordre des id = ordre du relevé, donc à peu près celui du document.
    .sort((a, b) => a.id.localeCompare(b.id));

  const details = creer("details");
  const n = nonTirees.length;
  details.append(creer("summary", {
    texte: `${libelleTheme(tirages[0].theme)} : ${n} mesure${n > 1 ? "s" : ""} non tirée${n > 1 ? "s" : ""}`,
  }));
  for (const t of tirages) {
    details.append(creer("p", { classe: "discret", texte: phraseTirage(t) }));
  }

  const liste = creer("ol", { classe: "liste-mesures" });
  for (const x of nonTirees) {
    const li = creer("li");
    li.append(creer("blockquote", { texte: x.citation }));
    const lien = creer("a", { texte: `${libelleDocument(parti, x)} (nouvel onglet)` });
    lien.href = x.url;
    lien.target = "_blank";
    lien.rel = "noopener noreferrer";
    const p = creer("p", { classe: "discret" });
    p.append("Source : ", lien);
    li.append(p);
    liste.append(li);
  }
  details.append(liste);
  return details;
}

function afficher({ partisParId, tirages }) {
  const zone = $("liste-partis");
  zone.replaceChildren();
  if (tirages.length === 0) {
    zone.append(creer("p", {
      texte: "Aucune mesure à montrer pour l'instant. La liste apparaîtra ici " +
        "dès que les premières questions tirées des vrais programmes seront publiées.",
    }));
    return;
  }

  // Regroupement par parti : Map id → liste de ses tirages.
  const parParti = new Map();
  for (const t of tirages) {
    if (!parParti.has(t.parti)) parParti.set(t.parti, []);
    parParti.get(t.parti).push(t);
  }

  // Partis par ordre alphabétique (comme l'écran d'affinité) ; thèmes dans l'ordre du quiz.
  const ordreThemes = Object.keys(THEMES);
  const rang = (theme) => (ordreThemes.includes(theme) ? ordreThemes.indexOf(theme) : ordreThemes.length);
  const ids = [...parParti.keys()].sort((a, b) =>
    (partisParId.get(a)?.nom ?? a).localeCompare(partisParId.get(b)?.nom ?? b, "fr"));

  for (const id of ids) {
    const parti = partisParId.get(id);
    const section = creer("section");
    section.append(creer("h2", { texte: parti ? `${parti.nom} (${parti.candidat})` : id }));
    // Regroupement par thème : Map thème → ses tirages (le premier et ses compléments).
    const parTheme = new Map();
    for (const t of parParti.get(id)) {
      if (!parTheme.has(t.theme)) parTheme.set(t.theme, []);
      parTheme.get(t.theme).push(t);
    }
    for (const theme of [...parTheme.keys()].sort((a, b) => rang(a) - rang(b))) {
      section.append(blocTirage(parTheme.get(theme), parti));
    }
    zone.append(section);
  }
}

async function demarrer() {
  try {
    afficher(await chargerTirages());
  } catch (erreur) {
    console.error(erreur);
    const zone = $("erreur");
    zone.textContent = "La liste n'a pas pu être chargée. Essayez de recharger la page. " +
      "(Si vous avez ouvert le fichier d'un double-clic, lancez plutôt un serveur local : voir README.md.)";
    zone.hidden = false;
  }
}

demarrer();
