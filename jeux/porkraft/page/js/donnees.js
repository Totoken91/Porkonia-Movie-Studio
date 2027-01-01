// Tous les chiffres d'équilibrage de Porkraft sont ici.
export const T = 144;            // côté de la carte du bourg, en mètres
export const ETAGE = 2.6;        // hauteur d'un niveau
export const PROF = 0.95;        // profondeur d'une tranchée
export const AXE = 0.56;         // profondeur de l'axe d'un tuyau
export const PENTE = 0.85;

// bits des ports : 1 nord (-z), 2 est (+x), 4 sud (+z), 8 ouest (-x)
export const DX = [0, 1, 0, -1], DZ = [-1, 0, 1, 0];

export const PIECES = {
  pelle:    { nom: 'Pelle', outil: 1, aide: 'Creuse. Sur une tranchée, rebouche.' },
  droit:    { nom: 'Tronçon', reseau: 1, ports: 5, cout: { cuivre: 1 }, perte: .1 },
  coude:    { nom: 'Coude', reseau: 1, ports: 3, cout: { cuivre: 1 }, perte: .14 },
  te:       { nom: 'Té', reseau: 1, ports: 7, cout: { cuivre: 2 }, perte: .2 },
  croix:    { nom: 'Croix', reseau: 1, ports: 15, cout: { cuivre: 3 }, perte: .25 },
  vanne:    { nom: 'Vanne', reseau: 1, ports: 5, cout: { cuivre: 2 }, perte: .15, aide: 'E pour ouvrir ou fermer.' },
  pompe:    { nom: 'Pompe', reseau: 1, ports: 5, cout: { cuivre: 5, groins: 20 }, perte: .1, gain: 8, aide: 'Pour monter les côtes.' },
  robinet:  { nom: 'Robinet', reseau: 1, ports: 1, cout: { cuivre: 2 }, perte: .1, aide: 'À poser contre une maison.' },
  cle:      { nom: 'Clé', outil: 1, aide: 'Resserre un raccord qui fuit.' },

  sol:      { nom: 'Dalle', bati: 'sol', cout: { pierre: 2 } },
  pierre:   { nom: 'Mur de pierre', bati: 'mur', cout: { pierre: 3 } },
  colombage:{ nom: 'Colombage', bati: 'mur', cout: { bois: 2, pierre: 1 } },
  fenetre:  { nom: 'Fenêtre', bati: 'mur', cout: { bois: 1, pierre: 2 } },
  porte:    { nom: 'Porte', bati: 'mur', cout: { bois: 3 } },
  arche:    { nom: 'Charpente ouverte', bati: 'mur', cout: { bois: 3 } },
  toit:     { nom: 'Toit', bati: 'toit', cout: { tuiles: 3, bois: 1 }, aide: 'R change le sens du faîtage.' },
  plancher: { nom: 'Plancher', bati: 'plancher', cout: { bois: 2 }, aide: 'Étage, ou pont au-dessus de l\u2019eau.' },
  escalier: { nom: 'Escalier', bati: 'escalier', cout: { bois: 4 } },

  comptoir: { nom: 'Comptoir', meuble: 1, cout: { bois: 4 }, aide: 'Change une maison en bistrot.' },
  table:    { nom: 'Table', meuble: 1, cout: { bois: 3 } },
  tonneau:  { nom: 'Tonneau', meuble: 1, cout: { bois: 2, cuivre: 1 } },
  lampadaire:{ nom: 'Lampadaire', meuble: 1, dehors: 1, cout: { cuivre: 2, bois: 1 }, aide: 'S\u2019allume à moins de 14 m d\u2019une lampe alimentée.' },
  cloture:  { nom: 'Clôture', bati: 'mur', libre: 1, cout: { bois: 1 } },
  marteau:  { nom: 'Masse', outil: 1, aide: 'Démonte et rend les matériaux.' },
};
export const RANGS = [
  ['pelle', 'droit', 'coude', 'te', 'croix', 'vanne', 'pompe', 'robinet', 'cle'],
  ['sol', 'pierre', 'colombage', 'fenetre', 'porte', 'arche', 'toit', 'plancher', 'escalier'],
  ['comptoir', 'table', 'tonneau', 'lampadaire', 'cloture', 'marteau'],
];
export const NOMS_RANGS = ['Réseau', 'Maison', 'Mobilier'];

export const RESSOURCES = { cuivre: 'Cuivre', bois: 'Bois', pierre: 'Pierre', tuiles: 'Tuiles', jambons: 'Jambons', cereales: 'Céréales', groins: 'Groins' };
export const DEPART = { cuivre: 24, bois: 20, pierre: 20, tuiles: 12, jambons: 0, cereales: 0, groins: 0 };

export const ATELIERS = {
  cuivre: { nom: 'Atelier de cuivre', res: 'cuivre', s: 3.2, max: 24 },
  bois:   { nom: 'Scierie', res: 'bois', s: 2.6, max: 30 },
  pierre: { nom: 'Maçonnerie', res: 'pierre', s: 2.6, max: 30 },
  tuiles: { nom: 'Tuilerie', res: 'tuiles', s: 2.8, max: 30 },
  fumoir: { nom: 'Fumoir', res: 'jambons', s: 14, max: 6 },
};
export const EQUILIBRE = {
  sac: [60, 120, 240, 500],
  cuve: [80, 160, 320, 640],
  tremie: [40, 80, 160, 320],
  brassin: [40, 70, 120, 200],       // litres brassés par minute
  litresParGrain: 4,
  pression: 8,
  sortie: 90,                        // litres par minute au départ de la brasserie
  parHabitant: 4, taverne: 10, lavoir: 8, libre: 1, controle: 6, fuite: 7,
  prixLitre: 2, primeMaison: 30, prixJambon: 12,
  serieMax: 240,                     // secondes sans perte pour doubler les recettes
  repousse: 70, jour: 480,
  creuse: .26, rebouche: .17,
};
export const AMELIORATIONS = {
  sac:     { nom: 'Brouette', effet: n => `Porter ${EQUILIBRE.sac[n]} de chaque matière`, prix: [60, 180, 500] },
  cuve:    { nom: 'Grande cuve', effet: n => `Stocker ${EQUILIBRE.cuve[n]} L de bière`, prix: [50, 160, 480] },
  brassin: { nom: 'Chaudière', effet: n => `Brasser ${EQUILIBRE.brassin[n]} L par minute`, prix: [60, 200, 600] },
  tremie:  { nom: 'Trémie à grain', effet: n => `Garder ${EQUILIBRE.tremie[n]} céréales d'avance`, prix: [40, 120, 360] },
  ateliers:{ nom: 'Apprentis', effet: n => `Les ateliers produisent ${['1', '1,6', '2,5', '4'][n]} fois plus vite`, prix: [80, 260, 800] },
  pelle:   { nom: 'Pelle ferrée', effet: n => `Creuser ${['1', '1,5', '2,2'][n]} fois plus vite`, prix: [70, 240] },
  meunier: { nom: 'Charrette du meunier', effet: n => `${[0, 6, 16, 40][n]} céréales livrées par minute`, prix: [150, 400, 1000] },
};
export const RANGS_BOURG = [[0, 'Campement'], [2, 'Atelier artisanal'], [5, 'Brasserie locale'], [10, 'Bourg raccordé'], [20, 'Réseau territorial']];
export const MEDAILLES = [['mog', 1, 'Twelve-raccords mogged'], ['or', 1.45, 'Or'], ['argent', 2.1, 'Argent'], ['bronze', 1e9, 'Bronze']];

export const coutDe = id => PIECES[id].cout || {};
export function alea(graine) { let a = graine >>> 0; return () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
