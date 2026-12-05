// quiz.js — L'état d'une partie : quelles questions, dans quel ordre, quelles réponses.
//
// Ce fichier ne touche JAMAIS au HTML. Il ne fait que de la logique.
// Avantage : on peut le relire et le tester sans navigateur, et l'affichage
// (main.js, recap.js) peut changer sans casser les règles du quiz.

// Les 5 niveaux de l'échelle, du cahier des charges.
// "note" est la valeur utilisée par le calcul d'affinité (score.js).
export const NIVEAUX = [
  { note: -2, libelle: "Défavorable" },
  { note: -1, libelle: "Peu favorable" },
  { note: 0, libelle: "Indifférent" },
  { note: 1, libelle: "Favorable" },
  { note: 2, libelle: "Très favorable" },
];

// Valeur enregistrée quand l'utilisateur clique sur « Passer ».
// null (et non 0) : 0 veut dire « Indifférent », ce qui compterait dans le score.
export const PASSEE = null;

export function libelleNote(note) {
  if (note === PASSEE) return "Passée";
  return NIVEAUX.find((n) => n.note === note)?.libelle ?? "Inconnue";
}

// Mélange de Fisher-Yates : chaque ordre possible a exactement la même probabilité.
// L'astuce répandue "tableau.sort(() => Math.random() - 0.5)" est BIAISÉE :
// certaines questions sortiraient plus souvent en premier, ce qui nuirait à la neutralité.
export function melanger(tableau) {
  const copie = [...tableau]; // on ne modifie pas le tableau reçu
  for (let i = copie.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1)); // index au hasard entre 0 et i
    [copie[i], copie[j]] = [copie[j], copie[i]]; // échange des deux cases
  }
  return copie;
}

// Une partie = une liste de questions mélangée + les réponses données.
// Une classe JS ressemble à un script GDScript avec "class_name" :
// des propriétés (this.xxx) et des méthodes.
export class Partie {
  constructor(propositions) {
    this.questions = melanger(propositions);
    this.index = 0; // position de la question courante
    // Map : id de proposition → note (-2 à 2) ou PASSEE.
    this.notes = new Map();
  }

  // "get" : se lit comme une propriété (partie.questionCourante), sans parenthèses.
  get questionCourante() {
    return this.questions[this.index];
  }

  get estTerminee() {
    return this.index >= this.questions.length;
  }

  get total() {
    return this.questions.length;
  }

  repondre(note) {
    this.notes.set(this.questionCourante.id, note);
    this.index++;
  }

  passer() {
    this.repondre(PASSEE);
  }
}
