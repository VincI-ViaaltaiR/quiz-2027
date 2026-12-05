// score.js — Calcul d'affinité par parti.
//
// Formule du cahier des charges :
//   affinité(p) = moyenne, sur les propositions du parti p notées, de (note + 2) / 4 × 100
// (note + 2) / 4 ramène l'échelle -2…+2 sur 0…1 : -2 → 0, 0 → 0,5, +2 → 1.
//
// Fonction "pure" : elle ne lit rien d'autre que ses paramètres et ne modifie rien.
// Même entrée = même sortie, toujours. C'est ce qui la rend facile à vérifier à la main.

import { PASSEE } from "./quiz.js";

// En dessous de ce nombre de propositions notées, un score n'est pas parlant
// (une seule réponse « Très favorable » donnerait 100 %).
export const SEUIL_DONNEES_INSUFFISANTES = 5;

// partis    : tableau des partis (partis.json)
// questions : propositions jouées pendant la partie
// notes     : Map id → note ou PASSEE (voir quiz.js)
// Renvoie un tableau de { parti, n, pourcentage, insuffisant }, dans l'ordre reçu.
export function calculerAffinites(partis, questions, notes) {
  return partis.map((parti) => {
    // 1. Les propositions de la partie que ce parti porte.
    //    "origines" est une liste : une proposition regroupée compte pour chacun de ses partis.
    const sesQuestions = questions.filter((q) =>
      q.origines.some((origine) => origine.parti === parti.id)
    );

    // 2. Les notes données à ces propositions, sans les « Passer ».
    const sesNotes = sesQuestions
      .map((q) => notes.get(q.id))
      .filter((note) => note !== PASSEE && note !== undefined);

    const n = sesNotes.length;

    // 3. La moyenne, en pourcentage. Arrondi à la toute fin seulement,
    //    pour ne pas accumuler d'erreurs d'arrondi.
    let pourcentage = null;
    if (n > 0) {
      const somme = sesNotes.reduce((total, note) => total + (note + 2) / 4, 0);
      pourcentage = Math.round((somme / n) * 100);
    }

    return { parti, n, pourcentage, insuffisant: n < SEUIL_DONNEES_INSUFFISANTES };
  });
}
