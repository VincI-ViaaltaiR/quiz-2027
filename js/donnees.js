// donnees.js — Chargement et préparation des fichiers JSON.
//
// Rôle : c'est le seul fichier qui sait OÙ sont les données et à quoi elles ressemblent.
// Les autres modules reçoivent des objets déjà prêts. Comme une Resource Godot :
// le contenu vit dans data/, le code ne fait que le lire.

// Libellés lisibles des thèmes, dans l'ordre d'affichage.
// La clé (ex. "economie") est celle du champ "theme" de propositions.json.
export const THEMES = {
  economie: "Économie",
  travail: "Travail",
  sante: "Santé",
  education: "Éducation",
  ecologie: "Écologie",
  securite: "Sécurité",
  immigration: "Immigration",
  institutions: "Institutions",
  europe: "Europe / International",
};

// Libellés des catégories de sources (voir la liste des orientations dans la méthodologie).
export const CATEGORIES_SOURCES = {
  institutionnel: "Institutionnel public",
  academique: "Académique",
  "think-tank-droite": "Think tank libéral / droite",
  "think-tank-gauche": "Think tank gauche / centre-gauche",
  international: "International",
};

// Un thème inconnu de la liste ci-dessus s'affiche quand même, avec sa clé brute :
// mieux vaut un libellé moche qu'une question qui disparaît sans prévenir.
export function libelleTheme(cle) {
  return THEMES[cle] ?? cle;
}

export function libelleCategorie(cle) {
  return CATEGORIES_SOURCES[cle] ?? cle;
}

// Télécharge un fichier JSON et le convertit en objet JavaScript.
// "async" + "await" : fetch prend du temps (lecture réseau) ; await met la fonction
// en pause sans bloquer la page, un peu comme "await" sur un signal en GDScript.
async function chargerJson(chemin) {
  const reponse = await fetch(chemin);
  // fetch ne lève PAS d'erreur sur un 404 : il faut tester reponse.ok nous-mêmes.
  if (!reponse.ok) {
    throw new Error(`Impossible de charger ${chemin} (code ${reponse.status}).`);
  }
  return reponse.json();
}

// Charge les trois fichiers et renvoie un objet prêt à l'emploi.
export async function chargerDonnees() {
  // Promise.all lance les 3 téléchargements EN PARALLÈLE puis attend qu'ils soient tous finis.
  // Trois "await" à la suite marcheraient aussi, mais un par un, donc plus lentement.
  const [partis, propositions, sources] = await Promise.all([
    chargerJson("data/partis.json"),
    chargerJson("data/propositions.json"),
    chargerJson("data/sources.json"),
  ]);

  // Règle du cahier des charges : le site n'affiche QUE les propositions validées.
  // Les brouillons peuvent donc vivre dans le même fichier sans risque.
  const valides = propositions.filter((p) => p.statut === "valide");

  return {
    partis,
    propositions: valides,
    // Une Map permet de retrouver un élément par son id en une étape,
    // au lieu de parcourir tout le tableau à chaque fois (équivalent d'un Dictionary).
    partisParId: new Map(partis.map((p) => [p.id, p])),
    sourcesParId: new Map(sources.map((s) => [s.id, s])),
    dateMaj: dateDerniereMaj(valides),
  };
}

// Pour la page « tout voir » (mesures.html) : les tirages publiés et les partis.
// Même règle que pour le quiz : on n'affiche un tirage que si l'éditeur a validé au moins
// une de ses mesures tirées. Tant qu'un lot n'est pas relu, ses citations restent cachées,
// comme ses questions.
export async function chargerTirages() {
  const [partis, propositions, tirages] = await Promise.all([
    chargerJson("data/partis.json"),
    chargerJson("data/propositions.json"),
    chargerJson("data/tirages.json"),
  ]);
  // Un Set répond à « cet id est-il dedans ? » sans parcourir toute la liste.
  const idsValides = new Set(propositions.filter((p) => p.statut === "valide").map((p) => p.id));
  const releve = (t) => t.extraits.some((x) => x.tiree && idsValides.has(x.id));
  // Un tirage complémentaire sans place libre (n = 0) n'a aucune mesure tirée à valider :
  // il suit alors le premier tirage du même parti × thème, et s'affiche dès que celui-ci l'est.
  const cle = (t) => `${t.parti}|${t.theme}`;
  const pairesVisibles = new Set(tirages.filter(releve).map(cle));
  const sansTiree = (t) => !t.extraits.some((x) => x.tiree);
  return {
    partisParId: new Map(partis.map((p) => [p.id, p])),
    tirages: tirages.filter((t) => releve(t) || (sansTiree(t) && pairesVisibles.has(cle(t)))),
  };
}

// Date de mise à jour affichée à l'accueil : la plus récente date de l'historique
// des propositions publiées. Elle change donc automatiquement à chaque validation.
function dateDerniereMaj(propositions) {
  let plusRecente = "";
  for (const p of propositions) {
    for (const etape of p.historique ?? []) {
      // Les dates au format "AAAA-MM-JJ" se comparent correctement comme du texte.
      if (etape.date > plusRecente) plusRecente = etape.date;
    }
  }
  return plusRecente || null;
}

// Transforme "2026-11-27" en "27 novembre 2026".
export function formaterDate(dateIso) {
  if (!dateIso) return "date inconnue";
  const [annee, mois, jour] = dateIso.split("-").map(Number);
  // Piège classique : new Date("2026-11-27") est interprété en UTC et peut afficher
  // le 26 selon le fuseau. Construire la date avec ses 3 nombres la place en heure locale.
  const date = new Date(annee, mois - 1, jour); // les mois commencent à 0 en JS
  return date.toLocaleDateString("fr-FR", { day: "numeric", month: "long", year: "numeric" });
}
