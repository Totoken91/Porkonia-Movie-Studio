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
  lit:      { nom: 'Lit', meuble: 1, cout: { bois: 6 }, aide: 'Fait d\u2019une maison la tienne. E pour dormir.' },
  cloture:  { nom: 'Clôture', bati: 'mur', libre: 1, cout: { bois: 1 } },
  portillon:{ nom: 'Portillon', bati: 'mur', libre: 1, cout: { bois: 2 }, aide: 'Toi tu passes, les cochons non.' },
  orge:     { nom: 'Semis d\u2019orge', champ: 'ble', cout: { cereales: 1 }, aide: 'Garde le clic et avance.' },
  houblon:  { nom: 'Pied de houblon', champ: 'houblon', cout: { bois: 1 }, aide: 'Repousse tout seul après la cueillette.' },
  auge:     { nom: 'Auge', machine: 1, cout: { bois: 6 }, aide: 'Au milieu d\u2019un pré clôturé. Nourrit et fait naître les cochons.' },

  chaudron: { nom: 'Chaudron', machine: 1, cout: { cuivre: 14, pierre: 6 }, aide: '4 céréales et 1 houblon font 1 moût et 2 drêches.' },
  fermenteur:{ nom: 'Cuve de fermentation', machine: 1, cout: { cuivre: 16, bois: 6 }, aide: '6 moûts à la fois, 40 s pour donner un fût.' },
  billot:   { nom: 'Charcuterie', machine: 1, cout: { bois: 10, pierre: 8 }, aide: '1 cochon à point fait 4 viandes.' },
  hachoir:  { nom: 'Saucisserie', machine: 1, cout: { cuivre: 10, bois: 8 }, aide: '1 viande et 1 céréale font 2 saucisses.' },
  sechoir:  { nom: 'Fumoir', machine: 1, cout: { pierre: 14, bois: 8 }, aide: '4 viandes à la fois deviennent 4 jambons.' },
  emballeuse:{ nom: 'Emballeuse', machine: 1, cout: { cuivre: 14, bois: 14 }, aide: '1 jambon, 1 saucisse et 1 fût font un panier garni.' },
  entrepot: { nom: 'Entrepôt', machine: 1, cout: { bois: 16 }, aide: 'Garde 200 marchandises et les ressort par les tapis.' },

  tapis:    { nom: 'Tapis roulant', tapis: 1, cout: { bois: 1 }, aide: 'Part d\u2019une machine ou y entre. Dans le sens du regard, R pour tourner.' },
  repartiteur:{ nom: 'Répartiteur', tapis: 1, cout: { bois: 2, cuivre: 1 }, aide: 'Partage entre l\u2019avant et les deux côtés.' },
  trieur:   { nom: 'Trieur', tapis: 1, cout: { bois: 2, cuivre: 2 }, aide: 'E choisit ce qui va tout droit. Le reste part sur les côtés.' },
  moissonneur:{ nom: 'Moissonneur', machine: 1, cout: { cuivre: 18, bois: 10 }, aide: 'Coupe l\u2019orge et le houblon à 8 m autour.' },
  sas:      { nom: 'Sas à cochons', machine: 1, cout: { cuivre: 10, bois: 10 }, aide: 'Dans un pré. Envoie les cochons à point, garde deux reproducteurs.' },
  trappe:   { nom: 'Trappe de la brasserie', machine: 1, cout: { cuivre: 16, pierre: 6 }, aide: 'Près de la brasserie. Avale céréales, houblon et fûts.' },
  quai:     { nom: 'Quai d\u2019expédition', machine: 1, cout: { bois: 20, pierre: 16 }, aide: 'Une camionnette passe vendre tout ce qui y arrive.' },
  catapulte:{ nom: 'Catapulte à jambons', machine: 1, cout: { cuivre: 20, bois: 24 }, aide: 'Livre la charcuterie aux maisons raccordées, par les airs.' },
  fusee:    { nom: 'Fusée à jambon', machine: 1, cout: { cuivre: 80, pierre: 40, groins: 1000 }, aide: '20 paniers, 20 fûts, et on lance.' },
  marteau:  { nom: 'Masse', outil: 1, aide: 'Démonte et rend les matériaux.' },
};
export const RANGS = [
  ['pelle', 'droit', 'coude', 'te', 'croix', 'vanne', 'pompe', 'robinet', 'cle'],
  ['sol', 'pierre', 'colombage', 'fenetre', 'porte', 'arche', 'toit', 'plancher', 'escalier'],
  ['orge', 'houblon', 'cloture', 'portillon', 'auge', 'marteau'],
  ['chaudron', 'fermenteur', 'billot', 'hachoir', 'sechoir', 'emballeuse', 'entrepot', 'marteau'],
  ['tapis', 'repartiteur', 'trieur', 'moissonneur', 'sas', 'trappe', 'quai', 'catapulte', 'fusee'],
  ['comptoir', 'table', 'tonneau', 'lampadaire', 'lit', 'marteau'],
];
export const NOMS_RANGS = ['Réseau', 'Maison', 'Ferme', 'Usine', 'Automate', 'Mobilier'];

export const RESSOURCES = { cuivre: 'Cuivre', bois: 'Bois', pierre: 'Pierre', tuiles: 'Tuiles', jambons: 'Jambons', cereales: 'Céréales', groins: 'Groins', houblon: 'Houblon', dreches: 'Drêches', fumier: 'Fumier', mout: 'Moût', futs: 'Fûts', cochon: 'Cochons', viande: 'Viande', saucisses: 'Saucisses', paniers: 'Paniers garnis' };
export const DEPART = { cuivre: 24, bois: 20, pierre: 20, tuiles: 12, jambons: 0, cereales: 0, groins: 0, houblon: 0, dreches: 0, fumier: 0, mout: 0, futs: 0, viande: 0, saucisses: 0, paniers: 0 };

export const ATELIERS = {
  cuivre: { nom: 'Atelier de cuivre', res: 'cuivre', s: 3.2, max: 24 },
  bois:   { nom: 'Scierie', res: 'bois', s: 2.6, max: 30 },
  pierre: { nom: 'Maçonnerie', res: 'pierre', s: 2.6, max: 30 },
  tuiles: { nom: 'Tuilerie', res: 'tuiles', s: 2.8, max: 30 },
  fumoir: { nom: 'Fumoir', res: 'jambons', s: 9, max: 8 },
  dreches:{ nom: 'Drêches', res: 'dreches', s: Infinity, max: 40 },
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
// ---- la filière : marchandises, machines, véhicules, villes, inventions
export const MATERIAUX = ['cuivre', 'bois', 'pierre', 'tuiles', 'groins'];
export const PRIX = { cereales: 1, houblon: 2, dreches: .5, viande: 5, jambons: 12, saucisses: 7, futs: 22, paniers: 75 };
export const LOURD = new Set(['mout', 'futs', 'viande', 'jambons', 'saucisses', 'paniers']);   // un cinquième du sac, d'où les véhicules
export const VENDABLE = ['viande', 'jambons', 'saucisses', 'futs', 'paniers'];
/** ent : recette ; sor : produits ; s : secondes ; places : lots en même temps ; stock : tout ou une liste, sans recette */
export const MACHINES = {
  auge:       { ent: { dreches: 24, cereales: 24 }, direct: 1, h: .6 },
  chaudron:   { ent: { cereales: 4, houblon: 1 }, sor: { mout: 1, dreches: 2 }, s: 8, h: 2 },
  fermenteur: { ent: { mout: 1 }, sor: { futs: 1 }, s: 40, places: 6, h: 3 },
  billot:     { ent: { cochon: 1 }, sor: { viande: 4 }, s: 7, h: 1.1 },
  hachoir:    { ent: { viande: 1, cereales: 1 }, sor: { saucisses: 2 }, s: 5, h: 1.7 },
  sechoir:    { ent: { viande: 1 }, sor: { jambons: 1 }, s: 20, places: 4, h: 2.4 },
  emballeuse: { ent: { jambons: 1, saucisses: 1, futs: 1 }, sor: { paniers: 1 }, s: 6, h: 1.9 },
  entrepot:   { stock: 1, max: 200, ressort: 1, h: 2.2 },
  moissonneur:{ ent: { fumier: 20 }, direct: 1, h: 2.4 },
  sas:        { ent: {}, direct: 1, h: 1.5 },
  trappe:     { ent: { cereales: 20, houblon: 10, futs: 2 }, direct: 1, h: 1 },
  quai:       { stock: VENDABLE, max: 120, h: .7 },
  catapulte:  { stock: ['jambons', 'saucisses', 'paniers', 'viande'], max: 40, h: 1.6 },
  fusee:      { ent: { paniers: 20, futs: 20 }, direct: 1, h: 6 },
};
export const FILIERE = {
  abri: 1.5, vapeur: 1.5, usine: 6,                 // machine sous un toit, puis atelier raccordé à la bière
  parGrain: 1 / 3,                                  // drêches rendues par céréale brassée au bourg
  litresHoublon: 20, houblonnee: 1.5, houblonMax: 40, fut: 20,
  faim: 9, prise: { dreches: .14, cereales: .1 }, naissance: 55, parPlace: 3, fumier: .34,
  pousseHoublon: 90, rayon: 8, vitesseTapis: 2, tournee: 32, rabais: .9, tir: 2.4, primeTir: 1.3, portee: 75,
  prime: 1.7, express: 1.4, delai: 420,
};
export const VEHICULES = {
  mobylette:  { nom: 'Mobylette à remorque', v: 8.5, tourne: 2.3, r: .55, soute: 20, l: 1.4 },
  tracteur:   { nom: 'Tracteur', v: 6.8, tourne: 1.7, r: .95, soute: 45, l: 2, moisson: 2.1 },
  camionnette:{ nom: 'Camionnette', v: 13, tourne: 1.75, r: .95, soute: 110, l: 2.4 },
};
export const VILLES = { sud: { nom: 'Arpagnon', x: 74.6, z: 134 }, ouest: { nom: 'Couennefort', x: 10, z: 90.2 }, est: { nom: 'Douzi City', x: 133, z: 99.4 } };
/** ce qu'on invente se paie en groins et en produits de la ferme */
export const INVENTIONS = {
  murs:        { nom: 'Pierre et charpente', age: 0, prix: { groins: 30 }, ouvre: ['sol', 'pierre', 'colombage', 'fenetre', 'porte', 'arche', 'toit', 'plancher', 'escalier', 'comptoir', 'table', 'tonneau', 'lampadaire'], dit: 'Bâtir maisons, bistrots et usines' },
  champs:      { nom: 'Semailles', age: 0, prix: { groins: 25 }, ouvre: ['orge', 'houblon'], dit: 'Semer l\u2019orge et planter le houblon où tu veux' },
  paturage:    { nom: 'Pâturage', age: 0, prix: { groins: 50 }, ouvre: ['cloture', 'portillon', 'auge'], dit: 'Clôturer un pré et élever tes cochons' },
  mobylette:   { nom: 'Mobylette à remorque', age: 0, prix: { groins: 90 }, vehicule: 1, dit: 'Porter 20 marchandises lourdes de plus' },
  logis:       { nom: 'Chambre à soi', age: 1, apres: ['murs'], prix: { groins: 60 }, ouvre: ['lit'], dit: 'Un lit, ta maison, et des nuits courtes' },
  brassage:    { nom: 'Brassage libre', age: 1, apres: ['champs'], prix: { groins: 120, houblon: 12 }, ouvre: ['chaudron', 'fermenteur'], dit: 'Tes chaudrons et tes cuves de fermentation' },
  charcuterie: { nom: 'Art charcutier', age: 1, apres: ['paturage'], prix: { groins: 120, jambons: 6 }, ouvre: ['billot', 'hachoir', 'sechoir'], dit: 'Charcuterie, saucisserie et fumoir à toi' },
  tracteur:    { nom: 'Tracteur', age: 1, apres: ['mobylette', 'champs'], prix: { groins: 260, futs: 6 }, vehicule: 1, dit: 'Moissonne en roulant, sème sur trois rangs' },
  entrepot:    { nom: 'Entrepôt', age: 1, apres: ['murs'], prix: { groins: 80 }, ouvre: ['entrepot'], dit: 'Stocker 200 marchandises' },
  convoyeur:   { nom: 'Tapis roulant', age: 2, apres: ['brassage', 'charcuterie'], prix: { groins: 250, saucisses: 8, futs: 6 }, ouvre: ['tapis', 'repartiteur', 'trieur'], dit: 'Les machines se servent toutes seules' },
  vapeur:      { nom: 'Vapeur de bière', age: 2, apres: ['brassage'], prix: { groins: 200, futs: 8 }, dit: 'Un robinet contre l\u2019usine, et elle tourne 1,5 fois plus vite' },
  emballage:   { nom: 'Panier garni', age: 2, apres: ['charcuterie', 'brassage'], prix: { groins: 300, saucisses: 10, jambons: 10 }, ouvre: ['emballeuse'], dit: 'Jambon, saucisse et fût dans la même caisse' },
  camionnette: { nom: 'Camionnette', age: 2, apres: ['mobylette'], prix: { groins: 500, jambons: 12 }, vehicule: 1, dit: 'Porter 110 marchandises lourdes, et vite' },
  trappe:      { nom: 'Trappe de la brasserie', age: 2, apres: ['convoyeur'], prix: { groins: 250, futs: 10 }, ouvre: ['trappe'], dit: 'Le bourg se ravitaille par tapis' },
  moissonneur: { nom: 'Moissonneur mécanique', age: 3, apres: ['convoyeur'], prix: { groins: 450, futs: 15 }, ouvre: ['moissonneur'], dit: 'Les champs se récoltent seuls' },
  sas:         { nom: 'Sas à cochons', age: 3, apres: ['convoyeur'], prix: { groins: 450, saucisses: 15 }, ouvre: ['sas'], dit: 'Les cochons prennent le tapis tout seuls' },
  quai:        { nom: 'Tournées automatiques', age: 3, apres: ['camionnette', 'convoyeur'], prix: { groins: 700, paniers: 6 }, ouvre: ['quai'], dit: 'Une camionnette vient chercher et vendre' },
  catapulte:   { nom: 'Distribution aérienne', age: 3, apres: ['emballage', 'convoyeur'], prix: { groins: 800, paniers: 8 }, ouvre: ['catapulte'], dit: 'Le jambon arrive chez les gens par la fenêtre' },
  fusee:       { nom: 'Fusée à jambon', age: 3, apres: ['quai', 'catapulte'], prix: { groins: 1500, paniers: 20 }, ouvre: ['fusee'], dit: 'Parce qu\u2019on peut' },
};
export const AGES = ['La ferme', 'La manufacture', 'L\u2019usine', 'L\u2019automate'];
export const OUVRE = Object.fromEntries(Object.entries(INVENTIONS).flatMap(([k, I]) => (I.ouvre || []).map(t => [t, k])));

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
