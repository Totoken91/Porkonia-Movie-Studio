// Règles d'une partie : économie du bourg, foyers, objectifs, et le Sprint. Aucun affichage : tout passe par j.dit, j.son, j.r3 quand ils existent.
import { PIECES, DEPART, ATELIERS, EQUILIBRE as E, AMELIORATIONS, RANGS_BOURG, MEDAILLES, FILIERE as F, LOURD, OUVRE, VEHICULES, VILLES, coutDe } from './donnees.js';
import { cle } from './monde.js';
import { Reseau } from './reseau.js'; import { Usine, Elevage, Commandes } from './filiere.js';

const st = (j, k) => j.stats[k] || 0, inv = (k, t, a, g) => ({ t, a, menu: 1, ok: j => !!j.inv[k], g });
const cochonOu = j => { const b = j.elevage?.betes.find(b => b.poids >= 1 && b.etat === 'parc'); return b ? [b.x, b.z] : [93, 75]; };
export const OBJECTIFS = [
  { t: 'Raccorde la maison aux volets bleus', a: 'Suis la tranchée, pose tronçons et coudes jusqu’au robinet.', ou: () => [58.5, 83.5], ok: j => j.lieuServi('bleue'), g: { groins: 20, cuivre: 10 } },
  { t: 'Referme la voirie', a: 'Prends la pelle (1) et repasse sur chaque tranchée ouverte.', ou: j => j.trancheeProche(), ok: j => !j.ouvertes, g: { groins: 15 } },
  { t: 'Rapporte 20 céréales à la brasserie', a: 'Traverse le champ d’orge, puis reviens près de la chaudière.', ou: j => j.stock.cereales > 11 || j.stats.depose ? [69, 79] : [86, 108], ok: j => j.stats.depose >= 20, n: j => [j.stats.depose, 20], g: { groins: 20 } },
  { t: 'Ramasse 8 drêches', a: 'C’est le grain cuit que la brasserie rejette. Les cochons en raffolent.', ou: () => [73.6, 79.6], ok: j => st(j, 'dreches') >= 8, n: j => [st(j, 'dreches'), 8], g: { groins: 10 } },
  { t: 'Engraisse les cochons du bourg', a: 'Verse 8 drêches dans l’auge de l’enclos.', ou: () => [93, 73.5], ok: j => st(j, 'nourris') >= 8, n: j => [st(j, 'nourris'), 8], g: { groins: 15 } },
  { t: 'Porte un cochon à point à la charcuterie', a: 'Il brille quand il est prêt. Passe par le portillon.', ou: j => j.porte ? [83, 79] : cochonOu(j), ok: j => st(j, 'f_viande') >= 4, g: { groins: 20 } },
  { t: 'Mets 4 viandes à fumer', a: 'Récupère-les à la charcuterie, le fumoir est juste derrière.', ou: j => j.stock.viande >= 1 ? [80, 76.9] : [83, 79], ok: j => st(j, 'fumees') >= 4, n: j => [st(j, 'fumees'), 4], g: { groins: 20 } },
  { t: 'Raccorde la taverne', a: 'Un té branche une deuxième ligne sur la première. Le cuivre est à l’atelier.', ou: j => j.stock.cuivre < 6 ? [78, 62.9] : [60.5, 99.5], ok: j => j.lieuServi('taverne'), g: { groins: 40, tuiles: 20 } },
  { t: 'Livre 2 jambons à la taverne', a: 'Attends-les devant le fumoir.', ou: j => j.stock.jambons >= 2 ? [61, 97] : [80, 76.9], ok: j => j.stats.livres >= 2, n: j => [j.stats.livres, 2], g: { groins: 30 } },
  inv('champs', 'Invente les semailles', 'Ouvre l’atelier, puis Inventions.', { bois: 20 }),
  { t: 'Plante 12 pieds de houblon', a: 'Boîte Ferme, pièce 2. Là où tu veux, hors des chemins.', ok: j => j.m.houblon.size >= 12, n: j => [j.m.houblon.size, 12], g: { groins: 20 } },
  { t: 'Porte 10 houblons à la brasserie', a: 'La bière houblonnée se vend moitié plus cher.', ou: j => j.stock.houblon >= 5 ? [69, 79] : null, ok: j => st(j, 'houblonne') >= 10, n: j => [st(j, 'houblonne'), 10], g: { groins: 40 } },
  inv('mobylette', 'Invente la mobylette', 'À pied, on ne porte que 12 jambons.', { groins: 20 }),
  { t: 'Honore la commande d’une ville', a: 'Elles sont dans l’atelier. Les dépôts sont au bout des trois routes.', ok: j => st(j, 'commandes') >= 1, g: { groins: 40 } },
  inv('paturage', 'Invente le pâturage', 'Clôtures, portillon et auge.', { bois: 30 }),
  { t: 'Élève 3 cochons dans ton pré', a: 'Ferme la clôture, pose une auge, amènes-en deux. Bien nourris, ils font des petits.', ok: j => j.mesCochons() >= 3, n: j => [j.mesCochons(), 3], g: { groins: 60 } },
  inv('brassage', 'Invente le brassage libre', 'Tes propres chaudrons et cuves.', { cuivre: 30 }),
  { t: 'Brasse 4 fûts', a: 'Le chaudron fait du moût, la cuve en fait de la bière.', ok: j => st(j, 'f_futs') >= 4, n: j => [st(j, 'f_futs'), 4], g: { groins: 60 } },
  inv('murs', 'Invente pierre et charpente', 'Pour bâtir à toi.', { bois: 30, pierre: 40, tuiles: 20 }),
  { t: 'Mets une machine sous un toit', a: 'Dalles, murs, porte et toit autour. À l’abri, elle va moitié plus vite.', ok: j => [...j.m.machines.values()].some(M => M.abri), g: { groins: 80 } },
  { t: 'Passe une nuit chez toi', a: 'Invente la chambre, pose un lit dans une maison complète, et dors.', ok: j => st(j, 'nuits') >= 1, g: { groins: 60 } },
  inv('convoyeur', 'Invente le tapis roulant', 'Il demande l’art charcutier, des saucisses et des fûts.', { bois: 60 }),
  { t: 'Fais voyager 30 marchandises par tapis', a: 'Un tapis part d’une machine et entre dans une autre.', ok: j => st(j, 'tapis') >= 30, n: j => [st(j, 'tapis'), 30], g: { groins: 100 } },
  { t: 'Monte la bière en haut de la côte', a: 'La pression baisse avec la hauteur. Une pompe la relance.', ou: () => [73.5, 50.5], ok: j => j.lieuServi('cote'), g: { groins: 60 } },
  { t: 'Loge 10 habitants', a: 'Une maison complète et un robinet contre son mur. Huit dalles logent deux habitants.', ok: j => j.habitants >= 10, n: j => [j.habitants, 10], g: { groins: 150 } },
  { t: 'Vends 10 paniers garnis', a: 'Jambon, saucisse et fût réunis par l’emballeuse.', ok: j => st(j, 'paniers') >= 10, n: j => [st(j, 'paniers'), 10], g: { groins: 200 } },
  { t: 'Laisse un moissonneur couper 50 épis', a: 'Un tapis emporte la récolte.', ok: j => st(j, 'moisson') >= 50, n: j => [st(j, 'moisson'), 50], g: { groins: 200 } },
  { t: 'Catapulte 20 charcuteries', a: 'Les maisons raccordées ouvrent leurs fenêtres.', ok: j => st(j, 'tirs') >= 20, n: j => [st(j, 'tirs'), 20], g: { groins: 300 } },
  { t: 'Passe le ruisseau', a: 'Une maison attend la bière sur l’autre rive.', ou: () => [111.5, 99.5], ok: j => j.lieuServi('outre'), g: { groins: 80 } },
  { t: 'Loge 20 habitants', a: 'Le bourg devient un réseau territorial.', ok: j => j.habitants >= 20, n: j => [j.habitants, 20], g: { groins: 300 } },
  { t: 'Lance la fusée à jambon', a: 'Vingt paniers, vingt fûts, et un peu de recul.', ok: j => st(j, 'fusees') >= 1, g: { groins: 2000 } },
];

export class Partie {
  constructor(m, o = {}) {
    this.m = m; this.r = new Reseau(m); this.creatif = !!o.creatif; this.sprint = m.mode === 'sprint'; this.niv = { sac: 0, cuve: 0, brassin: 0, tremie: 0, ateliers: 0, pelle: 0, meunier: 0 };
    this.stock = { ...DEPART }; this.cuve = { v: 80, max: 80 }; this.tremie = 12; this.temps = 0; this.heure = .36; this.serie = 0; this.foyers = new Map(); this.obj = 0; this.stats = { depose: 0, livres: 0, litres: 0, raccords: 0, reparations: 0 }; this.secrets = {}; this.caisses = Object.fromEntries(Object.keys(ATELIERS).map(k => [k, k === 'fumoir' ? 1 : 12])); this.reste = 0; this.lampes = 0; this.habitants = 0; this.ouvertes = 0; this.panne = 200; this.inv = {}; this.houblonB = 0; this.fumoirV = 2; this.vehicules = []; this.soute = 0; this.repos = 0;
    this.r.demande = p => this.demande(p); this.ev = () => {}; this.vMaj = -1; this.acc = 0; this.usine = new Usine(this); this.elevage = new Elevage(this); this.commandes = new Commandes(this);
    if (this.sprint) { this.etat = 'pret'; this.chrono = 0; this.lot = { droit: 14, coude: 12 }; this.poses = 0; }
  }
  sac() { return this.creatif ? 999 : E.sac[this.niv.sac]; }
  /** ce que tu portes, plus la remorque si elle est à côté */
  cap(res, seul) { if (this.creatif) return 999; const l = LOURD.has(res); return (l ? this.sac() / 5 : this.sac()) + (seul ? 0 : this.soute * (l ? 1 : 3)); }
  gagne(res, n) { const a = this.stock[res] || 0; this.stock[res] = res === 'groins' ? a + n : Math.min(Math.max(a, this.cap(res)), a + n); return this.stock[res] - a; }
  surcharge() { for (const r of LOURD) if (this.stock[r] > this.cap(r)) return true; return false; }
  mesCochons() { return this.elevage.parcs.filter(p => !p.fixe).reduce((n, p) => n + (p.n || 0), 0); }
  vehicule(t) { const x = 72 + this.vehicules.length * 3.4, v = { t, x, z: 89, a: 0, v: 0, y: this.m.terrain(x, 89) }; this.vehicules.push(v); return v; }
  /** coupe un pied mûr ; le fumier, s'il y en a, fait repousser deux fois plus vite */
  coupe(x, z, src = this.stock) { const m = this.m, k = cle(x, z), h = m.houblon.has(k), M = h ? m.houblon : m.ble; let t = (h ? F.pousseHoublon : E.repousse) * (.8 + Math.random() * .4); if (src.fumier >= .25) { src.fumier -= .25; t *= .5; } M.set(k, t); this.bleSale = true; return h ? 'houblon' : 'cereales'; }
  enfume(n) { const q = Math.min(n, Math.floor(this.creatif ? n : this.stock.viande), 16 - this.fumoirV); if (q <= 0) return 0; if (!this.creatif) this.stock.viande -= q; this.fumoirV += q; this.stats.fumees = (this.stats.fumees || 0) + q; return q; }
  dort() { this.heure = .27; this.repos = 240; this.stats.nuits = (this.stats.nuits || 0) + 1; this.ev('matin'); }
  lance(M) { if (!this.creatif && (M.ent.paniers < 20 || M.ent.futs < 20 || !M.ent.paniers)) return false; M.ent = {}; this.stats.fusees = (this.stats.fusees || 0) + 1; this.stock.groins += 1000; this.ev('fusee', M); return true; }
  peut(t) { if (this.creatif) return true; if (this.sprint) return !PIECES[t].reseau || this.lot[t] > 0; const c = coutDe(t); return Object.keys(c).every(k => this.stock[k] >= c[k]); }
  paie(t) { if (this.creatif) return; if (this.sprint) { if (t in this.lot) this.lot[t]--; return; } const c = coutDe(t); for (const k in c) this.stock[k] -= c[k]; }
  rend(t) { if (this.creatif) return; if (this.sprint) { if (t in this.lot) this.lot[t]++; return; } const c = coutDe(t); for (const k in c) this.stock[k] += c[k]; }
  ouvert(t) { if (this.sprint) return ['pelle', 'droit', 'coude', 'marteau'].includes(t); if (this.creatif) return true; const o = this.obj; if (['pelle', 'droit', 'coude'].includes(t)) return true; if (PIECES[t].reseau || t === 'cle' || t === 'marteau') return o >= 1; return OUVRE[t] ? !!this.inv[OUVRE[t]] : true; }
  multi() { return 1 + Math.min(1, this.serie / E.serieMax); }

  /** à refaire quand une pièce change : qui dessert qui, lampes, tranchées */
  majLiens() {
    const m = this.m; this.vMaj = m.version; this.ouvertes = 0; this.premiere = null; for (let i = 0; i < m.trou.length; i++) if (m.trou[i]) { this.ouvertes++; }
    for (const p of m.tuyaux.values()) if (p.t === 'robinet') p.maison = null; const M = m.maisons(); for (const a of M) for (const p of a.robinets) if (!p.maison && !a.atelier) p.maison = a; this.M = new Map(M.map(a => [a.id, a]));
    for (const id of [...this.foyers.keys()]) if (!this.M.has(id)) this.foyers.delete(id);
    // lampadaires alimentés de proche en proche
    const B = m.lieux.brasserie, l = []; for (const [k, f] of m.meubles) if (f.t === 'lampadaire') { const [x, z] = k.split(',').map(Number); l.push({ k, f, x: x + .5, z: z + .5 }); } const file = [{ x: B.x, z: B.z + 4 }]; const vu = new Set(); let change = false; for (let q = 0; q < file.length; q++) for (const a of l) if (!vu.has(a.k) && Math.hypot(a.x - file[q].x, a.z - file[q].z) < 14) { vu.add(a.k); a.de = file[q]; file.push(a); } for (const a of l) { const on = vu.has(a.k); if (!!a.f.allume !== on) { a.f.allume = on; change = true; } } this.lampes = vu.size; this.lamp = l; if (change) this.ev('lampes');
  }
  trancheeProche() { let b = null, d = 1e9; const m = this.m, p = this.pos || { x: 66, z: 83 }; for (let i = 0; i < m.trou.length; i++) if (m.trou[i]) { const x = i % m.n + .5, z = (i / m.n | 0) + .5, q = Math.hypot(x - p.x, z - p.z); if (q < d) { d = q; b = [x, z]; } } return b; }
  demande(p) {
    if (p.lieu === 'controle') return p.ouvert ? E.controle : 0; if (p.lieu === 'lavoir') return E.lavoir; const a = p.maison; if (!a || !a.complet) return E.libre; if (a.usine) return this.inv.vapeur ? F.usine : 0; if (a.lit) return E.parHabitant; if (a.comptoir) return E.taverne + a.cases.length * .5; return a.habitants * E.parHabitant;
  }
  lieuServi(l) { for (const p of this.m.tuyaux.values()) if (p.lieu === l) return !!p.servi; return false; }

  tic(dt) {
    const m = this.m; if (this.vMaj !== m.version) this.majLiens(); this.temps += dt;
    if (this.sprint) return this.ticSprint(dt);
    this.heure = (this.heure + dt / E.jour) % 1; const ap = [1, 1.6, 2.5, 4][this.niv.ateliers];
    const fu = this.caisses.fumoir;
    for (const k in ATELIERS) this.caisses[k] = Math.min(ATELIERS[k].max * (1 + this.niv.ateliers * .5), this.caisses[k] + dt / ATELIERS[k].s * ap);
    const pris = Math.min(this.fumoirV, this.caisses.fumoir - fu); this.caisses.fumoir = fu + pris; this.fumoirV -= pris; const tr0 = this.tremie;
    this.cuve.max = E.cuve[this.niv.cuve]; const tm = E.tremie[this.niv.tremie]; if (this.niv.meunier) this.tremie = Math.min(Math.max(tm, this.tremie), this.tremie + [0, 6, 16, 40][this.niv.meunier] / 60 * dt);
    if (this.creatif) { this.cuve.v = this.cuve.max; this.brasse = true; } else { const l = Math.min(E.brassin[this.niv.brassin] / 60 * dt, this.cuve.max - this.cuve.v, this.tremie * E.litresParGrain); this.brasse = l > .0001; this.cuve.v += l; this.tremie = Math.max(0, this.tremie - l / E.litresParGrain); this.caisses.dreches = Math.min(ATELIERS.dreches.max * (1 + this.niv.ateliers * .5), this.caisses.dreches + l / E.litresParGrain * F.parGrain); } void tr0;
    this.repos = Math.max(0, this.repos - dt); { const p = this.pos; let s = 0; if (p) for (const v of this.vehicules) if (Math.hypot(v.x - p.x, v.z - p.z) < 12) s = Math.max(s, VEHICULES[v.t].soute); this.soute = s; }
    for (const [r, n, x, z] of m.perdus.splice(0)) { if (r === 'cochon') for (let k = 0; k < n; k++) this.elevage.naitre(x, z, 1); else if (n && !this.creatif) this.stock[r] = (this.stock[r] || 0) + n; }
    this.usine.tic(dt); this.elevage.tic(dt); this.commandes.tic(dt);
    for (const [k, v] of m.houblon) if (v > 0) { const q = Math.max(0, v - dt); m.houblon.set(k, q); if (q === 0) this.bleSale = true; }
    for (const [k, v] of m.ble) if (v > 0) { const q = Math.max(0, v - dt); m.ble.set(k, q); if (q === 0) this.bleSale = true; }
    const { servis, arrive } = this.r.tic(dt, this.cuve); for (const p of arrive) this.ev('arrive', p);
    let gain = 0; this.vapeur = new Set(); const hb = this.houblonB > 0 || this.creatif ? F.houblonnee : 1; for (const p of m.tuyaux.values()) if (p.t === 'robinet') p.servi = servis.has(p) ? .6 : Math.max(0, (p.servi || 0) - dt);
    for (const [p, l] of servis) { this.stats.litres += l; if (p.lieu === 'lavoir') { if (!this.secrets.lavoir) this.secret('lavoir', 'Le lavoir mousse', 30); continue; } const a = p.maison;
      if (!a) { if (!this.secrets.village && p.p > 0) { this.secret('village', 'Le Village sans village', 50); } continue; } if (!a.complet) continue; if (a.usine) { this.vapeur.add(a.id); continue; } if (this.houblonB > 0) this.houblonB = Math.max(0, this.houblonB - l / F.litresHoublon); gain += l * E.prixLitre * hb * this.multi() * (1 + Math.min(5, a.charme.size) * .1); this.foyer(a); }
    this.habitants = 0; let manque = false; for (const [id, f] of this.foyers) { const a = this.M.get(id); if (!a) continue; const s = a.robinets.some(p => p.servi > 0); f.servi = s; if (a.complet && !a.comptoir) this.habitants += a.habitants; if (!s) manque = true; }
    this.reste += gain; if (this.reste >= 1) { const n = Math.floor(this.reste); this.reste -= n; this.stock.groins += n; this.recette = (this.recette || 0) + n; }
    if (this.foyers.size) { if (this.r.perdu > 0) this.serie = Math.max(0, this.serie - dt * 5); else if (manque || this.r.taux < .9) this.serie = Math.max(0, this.serie - dt * 2); else this.serie += dt; }
    if (this.obj >= 9 && !this.creatif) { this.panne -= dt; if (this.panne <= 0) { const l = [...m.tuyaux.values()].filter(p => p.plein >= 1 && !p.fixe && !p.fissure && p.t !== 'robinet' && !m.trou[p.z * m.n + p.x]); this.panne = 170 + Math.random() * 120; if (l.length > 8) { const p = l[Math.floor(Math.random() * l.length)]; p.fissure = true; m.marque(p.x, p.z, 'tuyau'); this.ev('fuite', p); } } }
    const o = OBJECTIFS[this.obj]; if (o && !this.creatif && o.ok(this)) { this.obj++; for (const k in o.g) k === 'groins' ? this.stock.groins += o.g[k] : this.gagne(k, o.g[k]); this.ev('objectif', o); }
  }
  foyer(a) { if (this.foyers.has(a.id)) return; const neuf = !a.robinets.some(p => p.lieu); this.foyers.set(a.id, { neuf }); const g = a.comptoir ? E.primeMaison * 2 : E.primeMaison * a.habitants; this.stock.groins += g; for (const [i, j] of a.cases) for (const [x, z, d] of this.m.aretes(i, j)) for (let k = 0; k < 4; k++) { const w = this.m.murs.get(x + ',' + z + ',' + d + ',' + k); if (w && w.t === 'fenetre') w.vie = 1; } this.ev('foyer', { a, g }); }
  secret(k, nom, g) { this.secrets[k] = 1; this.stock.groins += g; this.ev('secret', { nom, g }); }
  rang() { let r = RANGS_BOURG[0]; for (const q of RANGS_BOURG) if (this.habitants >= q[0]) r = q; return r[1]; }
  achete(k) { const A = AMELIORATIONS[k], p = A.prix[this.niv[k]]; if (p === undefined || (!this.creatif && this.stock.groins < p)) return false; if (!this.creatif) this.stock.groins -= p; this.niv[k]++; return true; }
  repare(p) { p.fissure = false; this.stats.reparations++; this.stock.groins += 15; this.m.marque(p.x, p.z, 'tuyau'); }

  // ---- Sprint de la Brasserie
  ticSprint(dt) {
    this.heure = .42; if (this.etat === 'course') this.chrono += dt; const { arrive } = this.r.tic(dt, this.cuve); this.cuve.v = 80; for (const p of arrive) this.ev('arrive', p);
    this.poses = 0; for (const p of this.m.tuyaux.values()) if (!p.fixe) this.poses++; const c = this.controle(); c.servi = c.ouvert && c.debit > 0 ? 1 : 0; if (this.etat === 'course' && this.valide()) { this.etat = 'fini'; this.ev('fini'); }
  }
  controle() { return [...this.m.tuyaux.values()].find(p => p.lieu === 'controle'); }
  conditions() { const c = this.controle(); return [['Douze raccords posés', this.poses >= 12, `${Math.min(99, this.poses)}/12`], ['Robinet de contrôle ouvert', c.ouvert && c.debit > 0, c.plein >= 1 ? 'E' : ''], ['Voirie refermée', this.ouvertes === 0 && this.poses > 0, this.ouvertes ? String(this.ouvertes) : '']]; }
  valide() { return this.conditions().every(c => c[1]) && !this.r.fuites.length; }

  exporte() { return { v: 1, le: Date.now(), monde: this.m.exporte(), creatif: this.creatif, niv: this.niv, stock: this.stock, cuve: this.cuve, tremie: this.tremie, temps: this.temps, heure: this.heure, serie: this.serie, foyers: [...this.foyers], obj: this.obj, stats: this.stats, secrets: this.secrets, caisses: this.caisses, reste: this.reste, panne: this.panne, pos: this.pos && [this.pos.x, this.pos.y, this.pos.z, this.pos.a, this.pos.b], filiere: 1, inv: this.inv, houblonB: this.houblonB, fumoirV: this.fumoirV, betes: this.elevage.betes.map(b => ({ ...b, x: +b.x.toFixed(2), z: +b.z.toFixed(2), etat: b.etat === 'porte' ? 'libre' : b.etat })), nBetes: this.elevage.n, vehicules: this.vehicules, commandes: { l: this.commandes.l, rep: this.commandes.rep, suivie: this.commandes.suivie }, repos: this.repos }; }
  importe(s) { this.m.importe(s.monde); for (const k of ['creatif', 'tremie', 'temps', 'heure', 'serie', 'obj', 'reste', 'panne']) this[k] = s[k]; this.niv = { ...this.niv, ...s.niv }; this.stock = { ...this.stock, ...s.stock }; this.cuve = { ...s.cuve }; this.stats = { ...this.stats, ...s.stats }; this.secrets = { ...s.secrets }; this.caisses = { ...this.caisses, ...s.caisses }; this.foyers = new Map(s.foyers); this.posDepart = s.pos;
    if (s.filiere) { this.inv = { ...s.inv }; this.houblonB = s.houblonB; this.fumoirV = s.fumoirV; this.repos = s.repos; this.elevage.betes = s.betes.map(b => ({ ...b })); this.elevage.n = s.nBetes; this.vehicules = s.vehicules.map(v => ({ ...v, v: 0 })); const c = JSON.parse(JSON.stringify(s.commandes)); Object.assign(this.commandes, c); }
    else { if (s.obj >= 6) this.inv.murs = 1; if (s.obj >= 7) this.inv.paturage = 1; this.obj = Math.min(s.obj, 3); } }
}

// ---- Chad Mog Fuck et les médailles. Ses temps sont des réglages du jeu, pas du canon.
export function courseChad(m) {
  const C = m.chemin, l = [[0, m.depart.x, m.depart.z]], pas = [1, 0]; void pas; let t = 1.1; const cote = ([x, z], k) => { const a = C[Math.max(0, k - 1)], b = C[Math.min(13, k + 1)], dx = b[0] - a[0], dz = b[1] - a[1], n = Math.hypot(dx, dz) || 1; return [x + .5 - dz / n * .95, z + .5 + dx / n * .95]; };
  for (let k = 1; k <= 12; k++) { const d = C[k - 1][0] === C[k + 1][0] || C[k - 1][1] === C[k + 1][1]; l.push([t, ...cote(C[k], k)]); t += d ? 1.55 : 2; } l.push([t, ...cote(C[13], 13)]); t += 1.3; for (let k = 12; k >= 0; k--) { l.push([t, ...cote(C[k], k)]); t += .6; } return { t: +t.toFixed(2), l };
}
export const medaille = (t, chad) => MEDAILLES.find(q => t <= chad * q[1]);
export const temps = t => `${Math.floor(t / 60)}:${(t % 60).toFixed(2).padStart(5, '0')}`.replace('.', ',');
export function grainesDuJour(d = new Date()) { return d.getFullYear() * 10000 + (d.getMonth() + 1) * 100 + d.getDate(); }
export { cle };
