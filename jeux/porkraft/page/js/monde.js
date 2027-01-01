// Le monde : terrain, tranchées, pièces posées. Aucun affichage ici, tout se teste avec node.
import { T, ETAGE, PROF, AXE, PIECES, DX, DZ, EQUILIBRE, VILLES, alea } from './donnees.js';

export const cle = (x, z) => x + ',' + z;
export const tourne = (m, r) => ((m << r) | (m >> (4 - r))) & 15;
const liss = t => t <= 0 ? 0 : t >= 1 ? 1 : t * t * (3 - 2 * t);

export class Monde {
  constructor(graine = 1999, mode = 'bourg') {
    this.graine = graine; this.mode = mode; this.n = mode === 'sprint' ? 64 : T;
    const n = this.n;
    this.h = new Float32Array((n + 1) * (n + 1));
    this.terre = new Float32Array((n + 1) * (n + 1)); this.pave = new Float32Array((n + 1) * (n + 1));
    this.trou = new Uint8Array(n * n); this.remue = new Uint8Array(n * n); this.roc = new Uint8Array(n * n);
    this.tuyaux = new Map(); this.sols = new Map(); this.murs = new Map(); this.toits = new Map(); this.escaliers = new Map(); this.meubles = new Map();
    this.niveaux = new Map();          // niveau de dalle par case de 2 m
    this.decors = []; this.obstacles = []; this.ble = new Map(); this.ateliers = {}; this.lieux = {};
    this.houblon = new Map(); this.champs = new Set(); this.machines = new Map(); this.tapis = new Map(); this.perdus = [];
    this.ecoute = () => {};            // (x, z, quoi) : une zone a changé
    this.version = 0;
  }
  // --- terrain
  hv(x, z) { const n = this.n; return this.h[Math.max(0, Math.min(n, z)) * (n + 1) + Math.max(0, Math.min(n, x))]; }
  terrain(x, z) {
    const xi = Math.floor(x), zi = Math.floor(z), fx = x - xi, fz = z - zi;
    return (this.hv(xi, zi) * (1 - fx) + this.hv(xi + 1, zi) * fx) * (1 - fz) + (this.hv(xi, zi + 1) * (1 - fx) + this.hv(xi + 1, zi + 1) * fx) * fz;
  }
  dans(x, z) { return x >= 1 && z >= 1 && x < this.n - 1 && z < this.n - 1; }
  troue(x, z) { const xi = Math.floor(x), zi = Math.floor(z); return this.dans(xi, zi) && this.trou[zi * this.n + xi] === 1; }
  solBrut(x, z) { return this.terrain(x, z) - (this.troue(x, z) ? PROF : 0); }
  eau(x, z) { return this.ruisseau ? this.terrain(x, z) < this.ruisseau(x, z) : false; }
  /** surface la plus haute sous les pieds, à portée de pas */
  appui(x, z, y, pas = .65) {
    let s = this.terrain(x, z); const t = this.troue(x, z); if (t) s -= PROF;
    const i = Math.floor(x / 2), j = Math.floor(z / 2), L = this.niveaux.get(cle(i, j));
    let best = s; const py = this.pontY(x, z); if (py !== null && py <= y + .9 && py > best) best = py;
    if (L !== undefined) for (let k = 0; k < 4; k++) {
      const f = this.sols.get(i + ',' + j + ',' + k), yy = L + k * ETAGE;
      if (f && yy <= y + pas && yy > best) best = yy;
      const e = this.escaliers.get(i + ',' + j + ',' + k);
      if (e) { const u = [1 - (z / 2 - j), x / 2 - i, z / 2 - j, 1 - (x / 2 - i)][e.r]; const ye = yy + Math.min(1, Math.max(0, u * 1.08)) * ETAGE; if (ye <= y + Math.max(pas, .8) && ye > best) best = ye; }
    }
    if (this.tapis.size && !t) { const T = this.tapis.get(cle(Math.floor(x), Math.floor(z))); if (T) { const yy = this.ySol(x, z) + .36; if (yy <= y + pas && yy > best) best = yy; } }
    return best;
  }
  /** dalle ou terre, pour ce qui se pose dehors comme dedans */
  ySol(x, z) { return this.niveaux.get(cle(Math.floor(x / 2), Math.floor(z / 2))) ?? this.terrain(x, z); }
  machine(x, z) { return this.machines.get(cle(Math.floor(x / 2), Math.floor(z / 2))); }
  yMachine(i, j) { const L = this.niveaux.get(cle(i, j)); if (L !== undefined) return L; let y = -1e9; for (const [a, b] of [[0, 0], [2, 0], [0, 2], [2, 2], [1, 1]]) y = Math.max(y, this.terrain(2 * i + a, 2 * j + b)); return y + .04; }
  poseMachine(t, i, j, r = 0, plus = {}) { const M = { t, i, j, r, ent: {}, sor: {}, lots: [], ...plus }; this.machines.set(cle(i, j), M); for (let a = 0; a < 2; a++) for (let b = 0; b < 2; b++) this.arrache(2 * i + a, 2 * j + b); this.marque(2 * i + 1, 2 * j + 1, 'bati'); return M; }
  poseTapis(t, x, z, r, plus = {}) { const T = { t, x, z, r, it: [], ...plus }; this.arrache(x, z); this.tapis.set(cle(x, z), T); this.marque(x, z, 'bati'); return T; }
  arrache(x, z) { const k = cle(x, z); if (this.ble.delete(k) | this.houblon.delete(k)) this.plants = true; this.champs.delete(k); }
  seme(quoi, x, z, t) { const k = cle(x, z); this[quoi].set(k, t); if (quoi === 'ble') this.champs.add(k); this.plants = true; }
  occupe(x, z) { if (this.machine(x, z)) return 'Une machine gêne'; if (this.tapis.has(cle(x, z))) return 'Un tapis gêne'; return null; }
  marque(x, z, quoi) { this.version++; this.ecoute(x, z, quoi); }

  // --- tranchées
  creusable(x, z) {
    if (!this.dans(x, z)) return 'Hors du terrain';
    if (this.roc[z * this.n + x] === 1) return 'Rocher';
    if (this.roc[z * this.n + x] === 2) return 'Racines';
    const i = x >> 1, j = z >> 1;
    if (this.sols.has(i + ',' + j + ',0')) return 'Il y a une dalle';
    return this.occupe(x, z);
  }
  creuse(x, z) { if (this.creusable(x, z) || this.trou[z * this.n + x]) return false; this.trou[z * this.n + x] = 1; this.arrache(x, z); this.marque(x, z, 'sol'); return true; }
  rebouche(x, z) { if (!this.dans(x, z) || !this.trou[z * this.n + x]) return false; this.trou[z * this.n + x] = 0; this.remue[z * this.n + x] = 1; this.marque(x, z, 'sol'); return true; }

  // --- tuyaux
  tuyau(x, z) { return this.tuyaux.get(cle(x, z)); }
  masque(p) { return tourne(p.t === 'source' ? 1 : PIECES[p.t].ports, p.r); }
  /** rotations possibles, la plus logique d'abord */
  rotations(t, x, z, regard = [0, -1]) {
    const base = PIECES[t].ports, vu = new Set(), l = [];
    for (let r = 0; r < 4; r++) {
      const m = tourne(base, r); if (vu.has(m)) continue; vu.add(m); let s = 0;
      for (let d = 0; d < 4; d++) {
        const v = this.tuyau(x + DX[d], z + DZ[d]), a = m >> d & 1, vue = (DX[d] * regard[0] + DZ[d] * regard[1]);
        if (v) { const b = this.masque(v) >> ((d + 2) & 3) & 1; if (a && b) s += 20; else if (a && !b) s -= 6; else if (!a && b) s -= 4; }
        else if (a) s += vue * (base === 1 ? -1 : 1) * .9 + (this.trou[(z + DZ[d]) * this.n + x + DX[d]] ? 1.2 : 0) - (this.creusable(x + DX[d], z + DZ[d]) ? 3 : 0);
      }
      l.push([s, r]);
    }
    return l.sort((a, b) => b[0] - a[0]).map(a => a[1]);
  }
  poseTuyau(t, x, z, r, plus = {}) { const p = { t, x, z, r, plein: 0, ...plus }; this.tuyaux.set(cle(x, z), p); this.marque(x, z, 'tuyau'); return p; }
  yTuyau(x, z) { return this.terrain(x, z) - AXE; }

  // --- bâti
  niveauPour(i, j) {
    for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const L = this.niveaux.get(cle(i + a, j + b)); if (L !== undefined) return L; }
    return null;
  }
  poseSol(i, j, t = 'sol', k = 0) {
    if (k === 0) {
      let L = this.niveauPour(i, j), m = -1e9; for (const [a, b] of [[0, 0], [1, 0], [2, 0], [0, 1], [1, 1], [2, 1], [0, 2], [1, 2], [2, 2]]) m = Math.max(m, this.hv(2 * i + a, 2 * j + b));
      if (L === null) L = Math.max(m, this.ruisseau ? this.ruisseau(2 * i + 1, 2 * j + 1) + .35 : -1e9) + .1;
      if (!this.niveaux.has(cle(i, j))) this.niveaux.set(cle(i, j), L); L = this.niveaux.get(cle(i, j));
      for (let a = 0; a < 3; a++) for (let b = 0; b < 3; b++) { const q = (2 * j + b) * (this.n + 1) + 2 * i + a; if (this.h[q] > L - .06) { this.h[q] = L - .06; this.nivele = this.nivele || {}; this.nivele[q] = this.h[q]; } }
      for (let a = 0; a < 2; a++) for (let b = 0; b < 2; b++) this.arrache(2 * i + a, 2 * j + b);
    }
    this.sols.set(i + ',' + j + ',' + k, { t }); this.marque(2 * i + 1, 2 * j + 1, 'bati');
  }
  niveauMur(i, j, d) { const a = this.niveaux.get(cle(i, j)), b = d ? this.niveaux.get(cle(i - 1, j)) : this.niveaux.get(cle(i, j - 1)); return a !== undefined ? a : b; }
  poseMur(i, j, d, k, t, L) { if (L === undefined) L = this.niveauMur(i, j, d); if (L === undefined) L = this.terrain(2 * i + (d ? 0 : 1), 2 * j + (d ? 1 : 0)); this.murs.set(i + ',' + j + ',' + d + ',' + k, { t, L }); this.marque(2 * i, 2 * j, 'bati'); }
  aretes(i, j) { return [[i, j, 0], [i, j + 1, 0], [i, j, 1], [i + 1, j, 1]]; }
  haut(i, j) { let k = -1; for (let q = 0; q < 4; q++) { if (this.sols.has(i + ',' + j + ',' + q)) k = Math.max(k, q); if (this.escaliers.has(i + ',' + j + ',' + q)) k = Math.max(k, q + 1); } return k; }
  habite(i, j, k) { return this.sols.has(i + ',' + j + ',' + k) || (k > 0 && this.escaliers.has(i + ',' + j + ',' + (k - 1))); }
  pontY(x, z) { const p = this.lieux.pont; if (!p || x < p.x0 || x > p.x1 || z < p.z0 || z > p.z1) return null; return -.12 + .85 * Math.sin(Math.PI * (x - p.x0) / (p.x1 - p.x0)); }
  poseToit(i, j, o) {
    const voisin = [[1, 0], [-1, 0], [0, 1], [0, -1]].map(([a, b]) => this.toits.get(cle(i + a, j + b))).find(Boolean);
    this.toits.set(cle(i, j), { o: o ?? (voisin ? voisin.o : 1), k: this.haut(i, j) + 1 }); this.marque(2 * i + 1, 2 * j + 1, 'toit');
  }
  /** rangée de toit qui porte la pente : [position dans la rangée, largeur en mètres] */
  travee(i, j) {
    const r = this.toits.get(cle(i, j)); if (!r) return null; const L = this.niveaux.get(cle(i, j));
    const di = r.o ? 1 : 0, dj = r.o ? 0 : 1, meme = (a, b) => { const q = this.toits.get(cle(a, b)); return q && q.o === r.o && q.k === r.k && Math.abs(this.niveaux.get(cle(a, b)) - L) < .01; };
    let a = 0, b = 0; while (a < 12 && meme(i - di * (a + 1), j - dj * (a + 1))) a++; while (b < 12 && meme(i + di * (b + 1), j + dj * (b + 1))) b++;
    return { pos: a, n: a + b + 1, o: r.o, y: L + r.k * ETAGE, k: r.k };
  }

  /** maisons : blocs de dalles voisines, avec ce qui leur manque */
  maisons() {
    if (this._mv === this.version) return this._m; const vu = new Set(), out = [];
    for (const key of this.sols.keys()) {
      const [i0, j0, k0] = key.split(',').map(Number); if (k0 || vu.has(cle(i0, j0))) continue;
      if (this.sols.get(key).t !== 'sol') continue;
      const cases = [], pile = [[i0, j0]]; vu.add(cle(i0, j0));
      while (pile.length) { const [i, j] = pile.pop(); cases.push([i, j]); for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const c = cle(i + a, j + b); if (!vu.has(c) && this.sols.get(c + ',0')?.t === 'sol') { vu.add(c); pile.push([i + a, j + b]); } } }
      const m = { cases, murs: 0, portes: 0, toits: 0, charme: new Set(), robinets: [], id: null, comptoir: false, lit: false, machines: [] };
      const dans = new Set(cases.map(c => cle(...c)));
      for (const [i, j] of cases) {
        const top = this.haut(i, j); if (!this.toits.has(cle(i, j))) m.toits++;
        for (let k = 0; k <= top; k++) { if (!this.sols.has(i + ',' + j + ',' + k)) continue;
          this.aretes(i, j).forEach(([a, b, d], q) => {
            const v = [[0, -1], [0, 1], [-1, 0], [1, 0]][q]; const w = this.murs.get(a + ',' + b + ',' + d + ',' + k);
            if (w) { if (k === 0 && (w.t === 'porte' || w.t === 'arche')) m.portes++; if (w.t !== 'arche' && w.t !== 'pierre') m.charme.add(w.t); }
            else if (!this.sols.has((i + v[0]) + ',' + (j + v[1]) + ',' + k)) m.murs++;
          }); }
        for (let a = -1; a < 3; a++) for (let b = -1; b < 3; b++) { if ((a < 0 || a > 1) && (b < 0 || b > 1)) continue; const p = this.tuyau(2 * i + a, 2 * j + b); if (p && p.t === 'robinet' && !m.robinets.includes(p)) m.robinets.push(p); }
        for (let a = 0; a < 2; a++) for (let b = 0; b < 2; b++) for (let k = 0; k <= top; k++) { const f = this.meubles.get((2 * i + a) + ',' + (2 * j + b) + ',' + k); if (f) { m.charme.add(f.t); if (f.t === 'comptoir') m.comptoir = true; if (f.t === 'lit') m.lit = true; } }
        const ma = this.machines.get(cle(i, j)); if (ma) m.machines.push(ma);
      }
      cases.sort((a, b) => a[0] - b[0] || a[1] - b[1]); m.id = cle(...cases[0]); m.complet = !m.murs && !m.toits && m.portes > 0;
      m.atelier = Object.values(this.ateliers).some(a => dans.has(cle(a.x >> 1, a.z >> 1))) || (this.lieux.brasserie && dans.has(cle(this.lieux.brasserie.x >> 1, this.lieux.brasserie.z >> 1)));
      m.usine = m.machines.length > 0; m.habitants = m.atelier || m.usine || m.lit ? 0 : Math.max(1, Math.min(6, Math.round(cases.length / 4)));
      m.x = cases.reduce((s, c) => s + c[0] * 2 + 1, 0) / cases.length; m.z = cases.reduce((s, c) => s + c[1] * 2 + 1, 0) / cases.length;
      out.push(m);
    }
    this._m = out; this._mv = this.version; return out;
  }

  // --- démontage : renvoie l'identifiant de la pièce retirée
  retire(c) {
    if (!c) return null; let t = null;
    if (c.g === 'tuyau') { const p = this.tuyau(c.x, c.z); if (!p || p.fixe) return null; t = p.t; this.tuyaux.delete(cle(c.x, c.z)); this.marque(c.x, c.z, 'tuyau'); }
    else if (c.g === 'mur') { t = this.murs.get(c.k)?.t; this.murs.delete(c.k); const [i, j] = c.k.split(',').map(Number); this.marque(2 * i, 2 * j, 'bati'); }
    else if (c.g === 'toit') { t = 'toit'; this.toits.delete(c.k); const [i, j] = c.k.split(',').map(Number); this.marque(2 * i + 1, 2 * j + 1, 'toit'); }
    else if (c.g === 'escalier') { t = 'escalier'; this.escaliers.delete(c.k); const [i, j] = c.k.split(',').map(Number); this.marque(2 * i, 2 * j, 'bati'); }
    else if (c.g === 'meuble') { t = this.meubles.get(c.k)?.t; this.meubles.delete(c.k); const [x, z] = c.k.split(',').map(Number); this.marque(x, z, 'bati'); }
    else if (c.g === 'machine') { const M = this.machines.get(c.k); if (!M || M.fixe) return null; t = M.t; for (const q of [M.ent, M.sor]) for (const r in q) this.perdus.push([r, Math.floor(q[r]), 2 * M.i + 1, 2 * M.j + 1]); this.machines.delete(c.k); this.marque(2 * M.i + 1, 2 * M.j + 1, 'bati'); }
    else if (c.g === 'tapis') { const T = this.tapis.get(c.k); if (!T) return null; t = T.t; for (const q of T.it) this.perdus.push([q.r, 1, T.x + .5, T.z + .5]); this.tapis.delete(c.k); this.marque(T.x, T.z, 'bati'); }
    else if (c.g === 'sol') {
      const [i, j, k] = c.k.split(',').map(Number); if (this.portePar(i, j, k)) return null;
      t = this.sols.get(c.k)?.t; this.sols.delete(c.k); if (k === 0) this.niveaux.delete(cle(i, j)); this.marque(2 * i + 1, 2 * j + 1, 'bati');
    }
    return t || null;
  }
  /** ce qui repose sur une dalle empêche de la retirer */
  portePar(i, j, k) {
    if (this.toits.has(cle(i, j)) && this.haut(i, j) === k) return 'le toit';
    for (const [a, b, d] of this.aretes(i, j)) if (this.murs.has(a + ',' + b + ',' + d + ',' + k)) { const autre = [[a, b], d ? [a - 1, b] : [a, b - 1]].some(([p, q]) => (p !== i || q !== j) && this.sols.has(p + ',' + q + ',' + k)); if (!autre) return 'un mur'; }
    if (this.escaliers.has(i + ',' + j + ',' + k)) return 'l\u2019escalier';
    for (let a = 0; a < 2; a++) for (let b = 0; b < 2; b++) if (this.meubles.has((2 * i + a) + ',' + (2 * j + b) + ',' + k)) return 'un meuble';
    if (k === 0) { if (this.machines.has(cle(i, j))) return 'la machine'; for (let a = 0; a < 2; a++) for (let b = 0; b < 2; b++) if (this.tapis.has(cle(2 * i + a, 2 * j + b))) return 'le tapis'; }
    for (let q = k + 1; q < 4; q++) if (this.sols.has(i + ',' + j + ',' + q)) return 'l\u2019étage';
    return null;
  }

  // --- sauvegarde
  exporte() {
    const o = m => Object.fromEntries(m);
    return { v: 1, graine: this.graine, mode: this.mode, trou: paquet(this.trou), remue: paquet(this.remue), nivele: this.nivele || {},
      tuyaux: [...this.tuyaux.values()].map(p => [p.t, p.x, p.z, p.r, +p.plein.toFixed(2), (p.ferme ? 1 : 0) | (p.fissure ? 2 : 0) | (p.fixe ? 4 : 0) | (p.ouvert ? 8 : 0), p.lieu || 0]),
      sols: o(this.sols), niveaux: o(this.niveaux), murs: o(this.murs), toits: o(this.toits), escaliers: o(this.escaliers), meubles: o(this.meubles), ble: [...this.ble].filter(b => b[1] > 0),
      champs: [...this.champs], houblon: [...this.houblon], machines: [...this.machines.values()].map(M => ({ ...M, abri: undefined, vap: undefined })), tapis: [...this.tapis.values()].map(({ t, x, z, r, it, filtre }) => ({ t, x, z, r, it: it.map(q => ({ r: q.r, p: +q.p.toFixed(3) })), ...(filtre && { filtre }) })) };
  }
  importe(s) {
    if (s.v !== 1) throw new Error('version de sauvegarde inconnue');
    deballe(s.trou, this.trou); deballe(s.remue, this.remue); this.nivele = { ...s.nivele }; for (const q in s.nivele) this.h[q] = s.nivele[q];
    const m = a => new Map(Object.entries(a)); this.sols = m(s.sols); this.niveaux = m(s.niveaux); this.murs = m(s.murs); this.toits = m(s.toits); this.escaliers = m(s.escaliers); this.meubles = m(s.meubles);
    this.tuyaux = new Map(s.tuyaux.map(([t, x, z, r, plein, f, lieu]) => [cle(x, z), { t, x, z, r, plein, ...(f & 1 && { ferme: true }), ...(f & 2 && { fissure: true }), ...(f & 4 && { fixe: true }), ...(f & 8 && { ouvert: true }), ...(lieu && { lieu }) }]));
    if (s.machines) { this.machines = new Map(s.machines.map(M => [cle(M.i, M.j), { ...M, ent: { ...M.ent }, sor: { ...M.sor }, lots: [...M.lots] }])); this.tapis = new Map(s.tapis.map(T => [cle(T.x, T.z), { ...T, it: T.it.map(q => ({ ...q })) }])); this.houblon = new Map(s.houblon); this.champs = new Set(s.champs); for (const k of s.champs) this.ble.set(k, 0); }
    for (const [k, v] of s.ble) if (this.ble.has(k)) this.ble.set(k, v);
    for (const k of [...this.ble.keys()]) { const [x, z] = k.split(',').map(Number); if (this.trou[z * this.n + x] || this.niveaux.has(cle(x >> 1, z >> 1)) || this.occupe(x, z)) this.ble.delete(k); }
    this.version++;
  }
}
function paquet(a) { const l = []; for (let i = 0; i < a.length; i++) if (a[i]) l.push(i); return l; }
function deballe(l, a) { a.fill(0); for (const i of l) a[i] = 1; }

// ------------------------------------------------------------------ génération
function bruitDe(al) { const g = new Float32Array(4096).map(al); return (x, z) => { const xi = Math.floor(x), zi = Math.floor(z), fx = liss(x - xi), fz = liss(z - zi), q = (a, b) => g[((a & 63) + (b & 63) * 64)]; return (q(xi, zi) * (1 - fx) + q(xi + 1, zi) * fx) * (1 - fz) + (q(xi, zi + 1) * (1 - fx) + q(xi + 1, zi + 1) * fx) * fz; }; }
function distSegs(x, z, pts) { let d = 1e9; for (let i = 0; i < pts.length - 1; i++) { const [a, b] = pts[i], [c, e] = pts[i + 1], vx = c - a, vz = e - b, t = Math.max(0, Math.min(1, ((x - a) * vx + (z - b) * vz) / (vx * vx + vz * vz))); d = Math.min(d, Math.hypot(x - a - vx * t, z - b - vz * t)); } return d; }

/** maison toute faite, en pièces du jeu. murs : {n,s,o,e: liste de types par case} */
function maison(m, i, j, l, p, o, murs, etages = 1, defaut = 'pierre') {
  for (let a = 0; a < l; a++) for (let b = 0; b < p; b++) for (let k = 0; k < etages; k++) m.poseSol(i + a, j + b, k ? 'plancher' : 'sol', k);
  for (let k = 0; k < etages; k++) {
    const g = (c, q) => { const s = (k ? murs[c + '1'] : murs[c]) || []; return s[q] === undefined ? (k ? 'colombage' : defaut) : s[q]; };
    for (let a = 0; a < l; a++) { const t = g('n', a), u = g('s', a); if (t) m.poseMur(i + a, j, 0, k, t); if (u) m.poseMur(i + a, j + p, 0, k, u); }
    for (let b = 0; b < p; b++) { const t = g('o', b), u = g('e', b); if (t) m.poseMur(i, j + b, 1, k, t); if (u) m.poseMur(i + l, j + b, 1, k, u); }
  }
  for (let a = 0; a < l; a++) for (let b = 0; b < p; b++) m.poseToit(i + a, j + b, o);
}
const P = 'pierre', F = 'fenetre', D = 'porte', A = 'arche', C = 'colombage';

export function creeBourg(graine = 1999) {
  const m = new Monde(graine, 'bourg'), al = alea(graine), br = bruitDe(al), n = m.n;
  const ru = [[101, -5], [105, 30], [103, 62], [106, 92], [102, 120], [104, 150]];
  const routes = [[[72, 150], [71, 120], [69, 100], [62, 88], [60, 74], [58, 60], [64, 40], [70, 24], [68, -5]], [[69, 100], [84, 99], [104, 92], [124, 94], [150, 100]], [[62, 88], [46, 90], [30, 84], [-5, 88]], [[60, 66], [78, 66], [92, 60]]];
  for (let z = 0; z <= n; z++) for (let x = 0; x <= n; x++) {
    const q = z * (n + 1) + x, dc = Math.hypot(x - 68, (z - 86) * .9), loin = liss((dc - 26) / 40);
    let h = (br(x / 17, z / 17) - .5) * 3.4 * loin + (br(x / 6 + 9, z / 6) - .5) * .35 * (.3 + loin);
    h += liss((62 - z) / 46) * 7.5 + liss((34 - x) / 34) * 4 + liss((z - 122) / 24) * 3.5;
    const bord = Math.min(x, z, n - x, n - z); h += liss((9 - bord) / 9) * 2.5;
    const dr = distSegs(x, z, ru); h = h * liss((dr - 2) / 9) + (1 - liss((dr - 2) / 9)) * (-.15) - liss((3.4 - dr) / 2.6) * 1.15;
    m.h[q] = h;
    let t = 0; for (const r of routes) t = Math.max(t, liss((3.1 - distSegs(x, z, r) + (br(x / 3, z / 3) - .5) * 1.4) / 1.6));
    const dp = Math.hypot(x - 63, z - 94); m.pave[q] = liss((8.5 - dp) / 1.6);
    t = Math.max(t, liss((6.5 - Math.hypot(x - 70, z - 82)) / 4) * .9, x > 84 && x < 99 && z > 71 && z < 85 ? 1 : 0, liss((3 - dr) / 1.2));
    m.terre[q] = t;
  }
  m.ruisseau = (x, z) => distSegs(x, z, ru) < 4.5 ? -.55 : -99;
  // brasserie, fumoir, maisons, ateliers
  maison(m, 33, 34, 3, 5, 1, { s: [A, A, A], o: [P, F, P, F, P], n: [P, F, P], e: [P, P, F, P, P] });
  m.lieux.brasserie = { x: 69, z: 74 };
  maison(m, 39, 36, 2, 2, 1, { s: [A, A], n: [P, P] }); m.ateliers.fumoir = { x: 79, z: 74, cx: 80, cz: 76.9 };
  maison(m, 27, 40, 2, 3, 1, { e: [P, D, F], s: [P, F], o: [P, F, P], n: [P, P] });                     // volets bleus
  maison(m, 39, 44, 3, 3, 0, { o: [P, D, F], s: [F, P, F], e: [P, F, P], n: [P, P, P], o1: [F, C, F], s1: [C, F, C], e1: [C, F, C], n1: [C, C, C] }, 2);
  maison(m, 25, 33, 2, 3, 1, { e: [F, D, P], o: [P, P, P], n: [C, C], s: [C, F] }, 1, C);
  maison(m, 35, 22, 3, 3, 1, { s: [F, D, F], o: [P, F, P], e: [P, F, P], n: [P, P, P] });               // en haut de la côte
  maison(m, 56, 48, 3, 3, 1, { o: [F, D, F], n: [P, F, P], s: [C, F, C], e: [P, P, P] });               // outre-ruisseau
  maison(m, 25, 47, 5, 4, 0, { e: [D, P, A, P], n: [F, P, F, P, F], s: [P, F, P, F, P], o: [P, P, P, P] }); // taverne
  m.lieux.taverne = { x: 55, z: 98 };
  [[54, 97], [54, 98], [54, 99]].forEach(([x, z]) => m.meubles.set(x + ',' + z + ',0', { t: 'comptoir', r: 1 }));
  [[57, 97], [57, 101], [51, 101]].forEach(([x, z]) => m.meubles.set(x + ',' + z + ',0', { t: 'table', r: 0 })); [[51, 95], [51, 96], [52, 95]].forEach(([x, z]) => m.meubles.set(x + ',' + z + ',0', { t: 'tonneau', r: 0 }));
  maison(m, 38, 29, 2, 2, 0, { s: [A, A], e: [P, F] }); m.ateliers.cuivre = { x: 77, z: 59, cx: 78, cz: 62.9 };
  maison(m, 44, 24, 3, 2, 0, { s: [A, A, A], n: [C, C, C], o: [C, C], e: [C, C] }, 1, C); m.ateliers.bois = { x: 89, z: 49, cx: 91, cz: 52.9 };
  maison(m, 20, 28, 2, 2, 1, { e: [A, A] }); m.ateliers.pierre = { x: 41, z: 57, cx: 44.9, cz: 58 };
  maison(m, 19, 41, 2, 2, 0, { s: [A, A], n: [F, P] }); m.ateliers.tuiles = { x: 39, z: 83, cx: 40, cz: 86.9 };
  // enclos
  for (let a = 0; a < 7; a++) { if (a !== 3) m.poseMur(42 + a, 42, 0, 0, 'cloture'); m.poseMur(42 + a, 36, 0, 0, 'cloture'); } for (let b = 0; b < 6; b++) { m.poseMur(42, 36 + b, 1, 0, 'cloture'); m.poseMur(49, 36 + b, 1, 0, 'cloture'); }
  m.poseMur(45, 42, 0, 0, 'portillon'); m.lieux.enclos = { x0: 84.8, z0: 72.8, x1: 97.2, z1: 83.2 };
  // pont, lavoir, place
  m.decors.push({ t: 'pont', x: 105.5, z: 92.5 }, { t: 'lavoir', x: 97, z: 104 }, { t: 'puits', x: 63, z: 94 }, { t: 'charrette', x: 75, z: 83, r: .5 }, { t: 'poutres', x: 67.6, z: 92.5, r: .9 }, { t: 'panneau', x: 64.6, z: 100.5, r: 0 }, { t: 'bois', x: 77, z: 76.8 });
  m.lieux.pont = { x0: 99.5, x1: 111.5, z0: 90.8, z1: 94.2, y: .55 }; m.lieux.lavoir = { x: 97, z: 104 }; m.lieux.place = { x: 63, z: 97 }; m.lieux.panneau = { x: 64.6, z: 100.5 };
  m.obstacles.push({ x: 63, z: 94, r: 1.25 }, { x: 97, z: 104, r: 2.1 }, { x: 75, z: 83, r: 1 }, { x: 69, z: 71, r: 1.45 }, { x: 77.2, z: 76.8, r: .6 });
  // réseau de départ : la tranchée laissée en plan
  m.poseTuyau('source', 66, 78, 2, { fixe: true });
  for (const z of [79, 80]) { m.trou[z * n + 66] = 1; m.poseTuyau('droit', 66, z, 0); } for (const [x, z] of [[66, 78], [66, 81], [66, 82], [66, 83], [65, 83]]) m.trou[z * n + x] = 1;
  for (const [x, z, r, lieu] of [[58, 83, 1, 'bleue'], [77, 91, 3, 'etage'], [54, 69, 1, 'colombage'], [73, 50, 2, 'cote'], [111, 99, 3, 'outre'], [60, 99, 1, 'taverne'], [94, 103, 3, 'lavoir']]) m.poseTuyau('robinet', x, z, r, { fixe: true, lieu });
  // champ de blé
  for (let z = 106; z < 120; z++) for (let x = 78; x < 96; x++) { m.ble.set(cle(x, z), 0); }
  for (let z = 105; z < 121; z++) for (let x = 77; x < 97; x++) m.terre[z * (n + 1) + x] = .8;
  // arbres, buissons, rochers, herbes
  const libre = (x, z, d) => { const q = Math.round(z) * (n + 1) + Math.round(x); if (m.terre[q] > .25 || m.pave[q] > .2 || distSegs(x, z, ru) < 4.5) return false; if (x > 75 && x < 98 && z > 103 && z < 122) return false; if (x > 83 && x < 99 && z > 70 && z < 86) return false; for (let a = -d; a <= d; a++) for (let b = -d; b <= d; b++) if (m.niveaux.has(cle((x + a) >> 1, (z + b) >> 1))) return false; for (const p of m.tuyaux.values()) if (Math.hypot(p.x - x, p.z - z) < 3) return false; return true; };
  const bord = (x, z) => Math.min(x, z, n - x, n - z);
  for (let q = 0; q < 2600; q++) {
    const x = 1.5 + al() * (n - 3), z = 1.5 + al() * (n - 3), b = bord(x, z), coeur = Math.hypot(x - 68, z - 86), foret = br(x / 11 + 20, z / 11) ;
    const dens = b < 8 ? .5 : coeur < 24 ? .012 : foret > .62 ? .3 : .03; if (al() > dens || !libre(x, z, 3)) continue;
    if (m.obstacles.some(o => Math.hypot(o.x - x, o.z - z) < (b < 8 ? 2.2 : 3.2))) continue;
    const t = z < 50 && al() < .7 || al() < .12 ? 'sapin' : 'arbre', e = .8 + al() * .6; m.decors.push({ t, x, z, e, r: al() * 6 }); m.obstacles.push({ x, z, r: .35 * e }); m.roc[Math.floor(z) * n + Math.floor(x)] = 2;
  }
  for (let q = 0; q < 900; q++) { const x = 2 + al() * (n - 4), z = 2 + al() * (n - 4); if (!libre(x, z, 1)) continue; const u = al(); if (u < .12) { m.decors.push({ t: 'buisson', x, z, e: .7 + al() * .7, r: al() * 6 }); } else if (u < .16 && Math.hypot(x - 64, z - 82) > 13) { const xi = Math.floor(x), zi = Math.floor(z); m.roc[zi * n + xi] = 1; m.decors.push({ t: 'rocher', x: xi + .5, z: zi + .5, e: .7 + al() * .5, r: al() * 6 }); m.obstacles.push({ x: xi + .5, z: zi + .5, r: .5 }); } else m.decors.push({ t: 'herbes', x, z, e: .5 + al() * .6, r: al() * 6 }); }
  // la filière du bourg : auge, charcuterie, drêches, dépôts des villes. Après les tirages, pour ne pas déplacer les arbres des anciennes parties.
  m.poseMachine('auge', 46, 37, 0, { fixe: true }); m.poseMachine('billot', 41, 39, 0, { fixe: true }); m.ateliers.dreches = { x: 69, z: 74, cx: 73.6, cz: 79.6 };
  const vide = (x, z, r) => { const g = o => ['arbre', 'sapin', 'rocher', 'buisson', 'herbes'].includes(o.t) && Math.hypot(o.x - x, o.z - z) < r; m.decors = m.decors.filter(o => !g(o)); m.obstacles = m.obstacles.filter(o => Math.hypot(o.x - x, o.z - z) >= r); for (let a = -Math.ceil(r); a <= r; a++) for (let b = -Math.ceil(r); b <= r; b++) { const X = Math.floor(x) + a, Z = Math.floor(z) + b; if (m.dans(X, Z) && Math.hypot(a, b) <= r) m.roc[Z * n + X] = 0; } };
  vide(83, 79, 1.8); for (const [k, v] of Object.entries(VILLES)) { vide(v.x, v.z, 5); m.decors.push({ t: 'depot', x: v.x, z: v.z, ville: k }); m.obstacles.push({ x: v.x + 2.1, z: v.z, r: .35 }); }
  m.depart = { x: 71.5, z: 96.5, a: .12, b: -.13 };
  m.version++; return m;
}

/** parcours du Sprint : douze cases exactement entre la brasserie et le robinet de contrôle */
export function creeSprint(graine) {
  const m = new Monde(graine, 'sprint'), al = alea(graine * 7919 + 12), br = bruitDe(al), n = m.n;
  for (let z = 0; z <= n; z++) for (let x = 0; x <= n; x++) { const q = z * (n + 1) + x, d = Math.hypot(x - 32, z - 32); m.h[q] = (br(x / 9, z / 9) - .5) * .7 * liss((d - 3) / 9) + liss((d - 20) / 12) * 5 * br(x / 13 + 5, z / 13); m.terre[q] = liss((15 - d + (br(x / 3, z / 3) - .5) * 5) / 4) * .95; }
  maison(m, 14, 9, 3, 4, 1, { s: [A, A, A], o: [P, F, P, F], n: [P, F, P], e: [P, F, P, F] }); m.lieux.brasserie = { x: 31, z: 22 }; m.obstacles.push({ x: 31, z: 20.5, r: 1.45 });
  const sx = 30 + Math.floor(al() * 2), sz = 26, sens = al() < .5 ? 1 : -1; let ch;
  do { ch = [[sx, sz]]; let x = sx, z = sz, h = 0, v = 0; for (let k = 0; k < 13; k++) { if (k === 0 || al() < (h > v ? .68 : .38)) { z++; v++; } else { x += sens; h++; } ch.push([x, z]); } } while (virages(ch) < 4 || Math.abs(ch[13][0] - sx) < 4 || Math.abs(ch[13][0] - sx) > 8);
  m.trou[sz * n + sx] = 1; m.poseTuyau('source', sx, sz, 2, { fixe: true }); const [rx, rz] = ch[13], [px, pz] = ch[12]; let d = 0; for (let q = 0; q < 4; q++) if (rx + DX[q] === px && rz + DZ[q] === pz) d = q; m.poseTuyau('robinet', rx, rz, d, { fixe: true, lieu: 'controle' });
  const sur = new Set(ch.map(c => cle(...c))); const x0 = Math.min(sx, rx) - 2, x1 = Math.max(sx, rx) + 2;
  for (let z = sz + 1; z <= rz + 1; z++) for (let x = x0; x <= x1; x++) if (!sur.has(cle(x, z)) && al() < .34) { m.roc[z * n + x] = 1; m.decors.push({ t: 'rocher', x: x + .5, z: z + .5, e: .62 + al() * .3, r: al() * 6 }); }
  for (let q = 0; q < 26; q++) { const a = q / 26 * 6.283, x = 32 + Math.cos(a) * (19 + al() * 7), z = 34 + Math.sin(a) * (17 + al() * 7); if (z < 30 && Math.abs(x - 31) < 7) continue; m.decors.push({ t: al() < .3 ? 'sapin' : 'arbre', x, z, e: .9 + al() * .5, r: al() * 6 }); m.obstacles.push({ x, z, r: .4 }); }
  for (let q = 0; q < 120; q++) { const a = al() * 6.283, r = 16 + al() * 14; m.decors.push({ t: al() < .2 ? 'buisson' : 'herbes', x: 32 + Math.cos(a) * r, z: 33 + Math.sin(a) * r, e: .6 + al() * .5, r: al() * 6 }); }
  m.decors = m.decors.filter(o => !m.niveaux.has(cle(o.x >> 1, o.z >> 1)));
  m.decors.push({ t: 'banderole', x: rx + .5, z: rz + 2.6 }); m.chemin = ch;
  m.depart = { x: sx + .5 - sens * 2.2, z: sz + 1.2, a: sens > 0 ? -2.3 : 2.3, b: -.5 }; m.lieux.place = { x: 32, z: 42 };
  m.version++; return m;
}
export function virages(c) { let v = 0; for (let i = 2; i < c.length; i++) if (c[i][0] - c[i - 1][0] !== c[i - 1][0] - c[i - 2][0]) v++; return v; }
