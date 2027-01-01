// Règles d'une partie : économie du bourg, foyers, objectifs, et le Sprint. Aucun affichage : tout passe par j.dit, j.son, j.r3 quand ils existent.
import { PIECES, DEPART, ATELIERS, EQUILIBRE as E, AMELIORATIONS, RANGS_BOURG, MEDAILLES, coutDe } from './donnees.js';
import { cle } from './monde.js';
import { Reseau } from './reseau.js';

const ch = l => ({ x: 69, z: 80, ...l });
export const OBJECTIFS = [
  { t: 'Raccorde la maison aux volets bleus', a: 'Suis la tranchée, pose tronçons et coudes jusqu\u2019au robinet.', ou: () => [58.5, 83.5], ok: j => j.lieuServi('bleue'), g: { groins: 20, cuivre: 10 } },
  { t: 'Referme la voirie', a: 'Prends la pelle (1) et repasse sur chaque tranchée ouverte.', ou: j => j.trancheeProche(), ok: j => !j.ouvertes, g: { groins: 15 } },
  { t: 'Rapporte 20 céréales à la brasserie', a: 'Traverse le champ de blé, puis reviens près de la chaudière.', ou: j => j.stock.cereales > 11 || j.stats.depose ? [69, 79] : [86, 108], ok: j => j.stats.depose >= 20, n: j => [j.stats.depose, 20], g: { groins: 20 } },
  { t: 'Va chercher du cuivre à l\u2019atelier', a: 'Passe devant les caisses : tout saute dans le sac.', ou: () => [78, 62.9], ok: j => (j.stats.cuivre || 0) >= 12, n: j => [j.stats.cuivre || 0, 12], g: { groins: 10 } },
  { t: 'Raccorde la taverne', a: 'Un té branche une deuxième ligne sur la première.', ou: () => [60.5, 99.5], ok: j => j.lieuServi('taverne'), g: { groins: 40, tuiles: 20 } },
  { t: 'Livre 2 jambons à la taverne', a: 'Le fumoir en sort un toutes les quatorze secondes.', ou: j => j.stock.jambons >= 2 ? [61, 97] : [80, 76.9], ok: j => j.stats.livres >= 2, n: j => [j.stats.livres, 2], g: { groins: 20 } },
  { t: 'Achète une amélioration', a: 'Ouvre l\u2019atelier avec Tab.', ok: j => Object.values(j.niv).some(v => v > 0), g: { bois: 20, pierre: 20 } },
  { t: 'Bâtis une maison et raccorde-la', a: 'Dalles, murs, une porte, un toit, et un robinet contre le mur.', ok: j => [...j.foyers.values()].some(f => f.neuf), g: { groins: 80 } },
  { t: 'Monte la bière en haut de la côte', a: 'La pression baisse avec la hauteur. Une pompe la relance.', ou: () => [73.5, 50.5], ok: j => j.lieuServi('cote'), g: { groins: 60 } },
  { t: 'Allume trois lampadaires', a: 'Chacun à moins de 14 m d\u2019une lampe allumée ou de la brasserie.', ok: j => j.lampes >= 3, n: j => [j.lampes, 3], g: { groins: 40 } },
  { t: 'Passe le ruisseau', a: 'Une maison attend sur l\u2019autre rive.', ou: () => [111.5, 99.5], ok: j => j.lieuServi('outre'), g: { groins: 80 } },
  { t: 'Loge 10 habitants', a: 'Quatre dalles logent un habitant, huit en logent deux.', ok: j => j.habitants >= 10, n: j => [j.habitants, 10], g: { groins: 150 } },
  { t: 'Ouvre un bistrot trop grand', a: 'Seize dalles sous un toit, un comptoir, et la bière au mur.', ok: j => j.m.maisons().some(a => a.comptoir && a.complet && a.cases.length >= 16 && j.foyers.get(a.id)?.neuf), g: { groins: 200 } },
  { t: 'Loge 20 habitants', a: 'Le bourg devient un réseau territorial.', ok: j => j.habitants >= 20, n: j => [j.habitants, 20], g: { groins: 300 } },
];
void ch;

export class Partie {
  constructor(m, o = {}) {
    this.m = m; this.r = new Reseau(m); this.creatif = !!o.creatif; this.sprint = m.mode === 'sprint'; this.niv = { sac: 0, cuve: 0, brassin: 0, tremie: 0, ateliers: 0, pelle: 0, meunier: 0 };
    this.stock = { ...DEPART }; this.cuve = { v: 80, max: 80 }; this.tremie = 12; this.temps = 0; this.heure = .36; this.serie = 0; this.foyers = new Map(); this.obj = 0; this.stats = { depose: 0, livres: 0, litres: 0, raccords: 0, reparations: 0 }; this.secrets = {}; this.caisses = Object.fromEntries(Object.keys(ATELIERS).map(k => [k, k === 'fumoir' ? 1 : 12])); this.reste = 0; this.lampes = 0; this.habitants = 0; this.ouvertes = 0; this.panne = 200; this.commande = null;
    this.r.demande = p => this.demande(p); this.ev = () => {}; this.vMaj = -1; this.acc = 0;
    if (this.sprint) { this.etat = 'pret'; this.chrono = 0; this.lot = { droit: 14, coude: 12 }; this.poses = 0; }
  }
  sac() { return this.creatif ? 999 : E.sac[this.niv.sac]; }
  gagne(res, n) { const a = this.stock[res]; this.stock[res] = res === 'groins' ? a + n : Math.min(Math.max(a, this.sac()), a + n); return this.stock[res] - a; }
  peut(t) { if (this.creatif) return true; if (this.sprint) return !PIECES[t].reseau || this.lot[t] > 0; const c = coutDe(t); return Object.keys(c).every(k => this.stock[k] >= c[k]); }
  paie(t) { if (this.creatif) return; if (this.sprint) { if (t in this.lot) this.lot[t]--; return; } const c = coutDe(t); for (const k in c) this.stock[k] -= c[k]; }
  rend(t) { if (this.creatif) return; if (this.sprint) { if (t in this.lot) this.lot[t]++; return; } const c = coutDe(t); for (const k in c) this.stock[k] += c[k]; }
  ouvert(t) { if (this.sprint) return ['pelle', 'droit', 'coude', 'marteau'].includes(t); if (this.creatif) return true; const o = this.obj; if (['pelle', 'droit', 'coude'].includes(t)) return true; if (PIECES[t].reseau || t === 'cle' || t === 'marteau') return o >= 1; if (PIECES[t].bati && t !== 'cloture') return o >= 6; return o >= 7; }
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
    if (p.lieu === 'controle') return p.ouvert ? E.controle : 0; if (p.lieu === 'lavoir') return E.lavoir; const a = p.maison; if (!a || !a.complet) return E.libre; if (a.comptoir) return E.taverne + a.cases.length * .5; return a.habitants * E.parHabitant;
  }
  lieuServi(l) { for (const p of this.m.tuyaux.values()) if (p.lieu === l) return !!p.servi; return false; }

  tic(dt) {
    const m = this.m; if (this.vMaj !== m.version) this.majLiens(); this.temps += dt;
    if (this.sprint) return this.ticSprint(dt);
    this.heure = (this.heure + dt / E.jour) % 1; const ap = [1, 1.6, 2.5, 4][this.niv.ateliers];
    for (const k in ATELIERS) this.caisses[k] = Math.min(ATELIERS[k].max * (1 + this.niv.ateliers * .5), this.caisses[k] + dt / ATELIERS[k].s * ap);
    this.cuve.max = E.cuve[this.niv.cuve]; const tm = E.tremie[this.niv.tremie]; if (this.niv.meunier) this.tremie = Math.min(Math.max(tm, this.tremie), this.tremie + [0, 6, 16, 40][this.niv.meunier] / 60 * dt);
    if (this.creatif) { this.cuve.v = this.cuve.max; this.brasse = true; } else { const l = Math.min(E.brassin[this.niv.brassin] / 60 * dt, this.cuve.max - this.cuve.v, this.tremie * E.litresParGrain); this.brasse = l > .0001; this.cuve.v += l; this.tremie = Math.max(0, this.tremie - l / E.litresParGrain); }
    for (const [k, v] of m.ble) if (v > 0) { const q = Math.max(0, v - dt); m.ble.set(k, q); if (q === 0) this.bleSale = true; }
    const { servis, arrive } = this.r.tic(dt, this.cuve); for (const p of arrive) this.ev('arrive', p);
    let gain = 0; for (const p of m.tuyaux.values()) if (p.t === 'robinet') p.servi = servis.has(p) ? .6 : Math.max(0, (p.servi || 0) - dt);
    for (const [p, l] of servis) { this.stats.litres += l; if (p.lieu === 'lavoir') { if (!this.secrets.lavoir) this.secret('lavoir', 'Le lavoir mousse', 30); continue; } const a = p.maison;
      if (!a) { if (!this.secrets.village && p.p > 0) { this.secret('village', 'Le Village sans village', 50); } continue; } if (!a.complet) continue; gain += l * E.prixLitre * this.multi() * (1 + Math.min(5, a.charme.size) * .1); this.foyer(a); }
    this.habitants = 0; let manque = false; for (const [id, f] of this.foyers) { const a = this.M.get(id); if (!a) continue; const s = a.robinets.some(p => p.servi > 0); f.servi = s; if (a.complet && !a.comptoir) this.habitants += a.habitants; if (!s) manque = true; }
    this.reste += gain; if (this.reste >= 1) { const n = Math.floor(this.reste); this.reste -= n; this.stock.groins += n; this.recette = (this.recette || 0) + n; }
    if (this.foyers.size) { if (this.r.perdu > 0) this.serie = Math.max(0, this.serie - dt * 5); else if (manque || this.r.taux < .9) this.serie = Math.max(0, this.serie - dt * 2); else this.serie += dt; }
    if (this.obj >= 5 && !this.creatif) { this.panne -= dt; if (this.panne <= 0) { const l = [...m.tuyaux.values()].filter(p => p.plein >= 1 && !p.fixe && !p.fissure && p.t !== 'robinet' && !m.trou[p.z * m.n + p.x]); this.panne = 170 + Math.random() * 120; if (l.length > 8) { const p = l[Math.floor(Math.random() * l.length)]; p.fissure = true; m.marque(p.x, p.z, 'tuyau'); this.ev('fuite', p); } } }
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

  exporte() { return { v: 1, le: Date.now(), monde: this.m.exporte(), creatif: this.creatif, niv: this.niv, stock: this.stock, cuve: this.cuve, tremie: this.tremie, temps: this.temps, heure: this.heure, serie: this.serie, foyers: [...this.foyers], obj: this.obj, stats: this.stats, secrets: this.secrets, caisses: this.caisses, reste: this.reste, panne: this.panne, pos: this.pos && [this.pos.x, this.pos.y, this.pos.z, this.pos.a, this.pos.b], cochons: this.cochons }; }
  importe(s) { this.m.importe(s.monde); for (const k of ['creatif', 'tremie', 'temps', 'heure', 'serie', 'obj', 'reste', 'panne', 'cochons']) this[k] = s[k]; this.niv = { ...this.niv, ...s.niv }; this.stock = { ...this.stock, ...s.stock }; this.cuve = { ...s.cuve }; this.stats = { ...this.stats, ...s.stats }; this.secrets = { ...s.secrets }; this.caisses = { ...this.caisses, ...s.caisses }; this.foyers = new Map(s.foyers); this.posDepart = s.pos; }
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
