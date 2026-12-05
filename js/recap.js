// recap.js — Affichage des écrans de fin : récapitulatif et affinité.
//
// Règle de sécurité suivie partout ici : on construit le HTML avec createElement
// et textContent, JAMAIS avec innerHTML et du texte venant des données.
// Pourquoi : si une citation contenait "<script>…", innerHTML l'exécuterait ;
// textContent l'affiche simplement comme du texte.

import { libelleNote } from "./quiz.js";

// Petit utilitaire : crée un élément avec une classe et un texte optionnels.
function creer(balise, { classe, texte } = {}) {
  const el = document.createElement(balise);
  if (classe) el.className = classe;
  if (texte !== undefined) el.textContent = texte;
  return el;
}

// Lien ouvert dans un nouvel onglet : sinon l'utilisateur quitterait le quiz
// et perdrait ses réponses, qui ne vivent qu'en mémoire.
function lienExterne(url, texte) {
  const a = creer("a", { texte: `${texte} (nouvel onglet)` });
  a.href = url;
  a.target = "_blank";
  // noopener : la page ouverte ne peut pas manipuler la nôtre (bonne pratique de sécurité).
  a.rel = "noopener noreferrer";
  return a;
}

// ÉCRAN 4 — une entrée par question jouée, avec le ou les partis révélés.
export function afficherRecap(liste, partie, donnees) {
  liste.replaceChildren(); // vide la liste (utile si l'on rejoue)

  for (const question of partie.questions) {
    const item = creer("li", { classe: "carte" });
    item.append(creer("h3", { classe: "carte-titre", texte: question.texte_neutre }));

    const note = partie.notes.get(question.id);
    const avis = creer("p");
    avis.append("Votre avis : ", creer("strong", { texte: libelleNote(note) }));
    item.append(avis);

    // Les noms des partis, séparés par des virgules.
    const noms = question.origines.map(
      (o) => donnees.partisParId.get(o.parti)?.nom ?? `parti inconnu (${o.parti})`
    );
    const porte = creer("p");
    porte.append("Proposée par : ", creer("strong", { texte: noms.join(", ") }));
    item.append(porte);

    // Texte d'origine : affiché seulement ici, jamais pendant le quiz (règle de neutralité).
    const details = creer("details");
    details.append(creer("summary", { texte: "Ce que dit le programme" }));
    for (const origine of question.origines) {
      const parti = donnees.partisParId.get(origine.parti);
      const bloc = creer("div", { classe: "origine" });
      bloc.append(creer("p", { classe: "petit-titre", texte: parti?.nom ?? origine.parti }));
      bloc.append(creer("blockquote", { texte: `« ${origine.citation} »` }));
      const page = origine.page ? `, page ${origine.page}` : "";
      const p = creer("p");
      p.append(lienExterne(origine.url, `Programme${page}`));
      bloc.append(p);
      details.append(bloc);
    }
    item.append(details);

    liste.append(item);
  }
}

// ÉCRAN 5 — une ligne par parti.
export function afficherAffinites(liste, resultats) {
  liste.replaceChildren();

  // Ordre alphabétique et non par score : trier par score mettrait un « vainqueur »
  // en tête, ce que le cahier des charges exclut. [...resultats] copie avant de trier,
  // car sort() modifie le tableau sur place.
  const tries = [...resultats].sort((a, b) => a.parti.nom.localeCompare(b.parti.nom, "fr"));

  for (const { parti, n, pourcentage, insuffisant } of tries) {
    const item = creer("li", { classe: "carte" });
    item.append(creer("h3", { classe: "carte-titre", texte: parti.nom }));
    item.append(creer("p", { classe: "discret", texte: `Candidat : ${parti.candidat}` }));

    const pluriel = n > 1 ? "s" : "";
    const detailN = `${n} proposition${pluriel} notée${pluriel}`;

    if (insuffisant) {
      // Pas de pourcentage affiché : sur 1 ou 2 réponses il serait trompeur.
      item.append(creer("p", { texte: `Pas assez de réponses pour un score fiable (${detailN}).` }));
    } else {
      item.append(creer("p", { texte: `${pourcentage} % d'adhésion (${detailN})` }));
      // Barre purement visuelle : aria-hidden car le texte ci-dessus dit déjà tout.
      const barre = creer("div", { classe: "barre" });
      barre.setAttribute("aria-hidden", "true");
      const remplissage = creer("div", { classe: "barre-remplissage" });
      remplissage.style.width = `${pourcentage}%`;
      barre.append(remplissage);
      item.append(barre);
    }

    liste.append(item);
  }
}

// Partis retenus dont le programme 2027 n'est pas encore publié : une phrase, sans score.
// Ordre alphabétique, comme la liste des affinités. Paragraphe masqué s'il n'y en a aucun.
export function afficherSansProgramme(paragraphe, partis) {
  const noms = partis
    .map((p) => `${p.nom} (${p.candidat})`)
    .sort((a, b) => a.localeCompare(b, "fr"));
  paragraphe.hidden = noms.length === 0;
  paragraphe.textContent = noms.length
    ? `Programme 2027 pas encore publié, donc absent du quiz pour l'instant : ${noms.join(", ")}.`
    : "";
}
