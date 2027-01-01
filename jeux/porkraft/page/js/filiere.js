// La filière : machines, tapis roulants, élevage, commandes des villes, inventions. Aucun affichage, tout se teste avec node.
import { MACHINES, FILIERE as F, VENDABLE, PRIX, INVENTIONS, VILLES, VEHICULES, EQUILIBRE as E, DX, DZ } from './donnees.js';
import { cle } from './monde.js';
const somme = o => { let n = 0; for (const k in o) n += o[k]; return n; };

// ------------------------------------------------------------------ machines et tapis
export class Usine {
  constructor(j) { this.j = j; this.m = j.m; this.v = -1; this.sorties = new Map(); }
  /** place libre pour une marchandise. main : on peut en mettre plus à la main que par tapis */
  place(M, r, main) {
    const D = MACHINES[M.t]; if (D.stock) return D.stock === 1 && r === 'cochon' || D.stock !== 1 && !D.stock.includes(r) ? 0 : D.max - somme(M.ent);
    const q = D.ent[r]; if (!q) return 0; return Math.max(0, Math.floor((D.direct ? q : q * (main ? 12 : 4)) - (M.ent[r] || 0)));
  }
  met(M, r, n = 1) { M.ent[r] = (M.ent[r] || 0) + n; }
  /** ce que la machine propose aux tapis et à la main */
  produits(M) { return MACHINES[M.t].ressort ? M.ent : M.sor; }
  lie() {
    const m = this.m; this.v = m.version; this.sorties.clear(); const maisons = m.maisons();
    for (const M of m.machines.values()) {
      M.abri = maisons.find(a => a.complet && !a.atelier && a.machines.includes(M))?.id || null; const l = [];
      for (const [x, z] of [[0, -1], [1, -1], [2, 0], [2, 1], [1, 2], [0, 2], [-1, 1], [-1, 0]]) { const T = m.tapis.get(cle(2 * M.i + x, 2 * M.j + z)); if (T && m.machine(T.x - DX[T.r], T.z - DZ[T.r]) === M) l.push(T); } this.sorties.set(M, l);
    }
  }
  vitesse(M) { return (M.abri ? F.abri : 1) * (M.vap ? F.vapeur : 1); }
  tic(dt) {
    const j = this.j, m = this.m; if (this.v !== m.version) this.lie();
    for (const M of m.machines.values()) {
      const D = MACHINES[M.t]; M.vap = !!(M.abri && j.inv.vapeur && j.vapeur?.has(M.abri)); const d = dt * this.vitesse(M); M.marche = false;
      if (D.sor) {
        const plein = Object.keys(D.sor).some(r => (M.sor[r] || 0) + D.sor[r] * (M.lots.length + 1) > Math.max(12, D.sor[r] * 4));
        if (M.lots.length < (D.places || 1) && !plein && Object.keys(D.ent).every(r => (M.ent[r] || 0) >= D.ent[r])) { for (const r in D.ent) M.ent[r] -= D.ent[r]; M.lots.push(0); }
        for (let k = M.lots.length - 1; k >= 0; k--) { M.marche = true; M.lots[k] += d / D.s; if (M.lots[k] >= 1) { M.lots.splice(k, 1); for (const r in D.sor) { M.sor[r] = (M.sor[r] || 0) + D.sor[r]; j.stats['f_' + r] = (j.stats['f_' + r] || 0) + D.sor[r]; } j.ev('fait', M); } }
      } else this[M.t]?.(M, d, dt);
      M.pousse = (M.pousse || 0) + dt; if (M.pousse >= .35) { M.pousse = 0; this.sort(M); }
    }
    this.avance(dt);
  }
  sort(M) {
    const l = this.sorties.get(M); if (!l?.length) return; const P = this.produits(M), dispo = Object.keys(P).filter(r => P[r] >= 1).sort(); if (!dispo.length) return; const tous = MACHINES[M.t].sor ? Object.keys(MACHINES[M.t].sor).sort() : null;
    l.forEach((T, k) => { const choix = tous && tous.length > 1 && l.length > 1 ? dispo.filter(r => r === tous[k % tous.length]) : dispo; if (!choix.length) return; M.tourS = (M.tourS || 0) + 1; const r = choix[M.tourS % choix.length]; if (P[r] >= 1 && this.entre(T, r, 0)) P[r]--; });
  }
  /** pose une marchandise sur un tapis, à la hauteur p */
  entre(T, r, p) { const l = T.it; for (const q of l) if (Math.abs(q.p - p) < .32) return false; let k = 0; while (k < l.length && l[k].p > p) k++; l.splice(k, 0, { r, p }); return true; }
  passe(T, r, d) {
    const x = T.x + DX[d], z = T.z + DZ[d], V = this.m.tapis.get(cle(x, z)); if (V) return V.r === ((d + 2) & 3) ? false : this.entre(V, r, V.r === d ? 0 : .4);
    const M = this.m.machine(x, z); if (M && this.place(M, r) >= 1) { this.met(M, r); this.j.stats.tapis = (this.j.stats.tapis || 0) + 1; return true; } return false;
  }
  avance(dt) {
    const v = F.vitesseTapis * dt;
    for (const T of this.m.tapis.values()) { const l = T.it; for (let k = 0; k < l.length; k++) { const q = l[k], lim = k ? l[k - 1].p - .33 : 1, a = q.p; q.p = Math.max(a, Math.min(lim, a + v)); q.va = q.p > a + 1e-4; }
      const q = l[0]; if (!q || q.p < 1) continue; let ds = [T.r];
      if (T.t === 'repartiteur') { T.n = (T.n || 0) + 1; ds = [0, 1, 3].map((_, k, A) => (T.r + A[(k + T.n) % 3]) & 3); } if (T.t === 'trieur') { T.n = (T.n || 0) + 1; ds = q.r === (T.filtre || 'mout') ? [T.r] : T.n % 2 ? [(T.r + 1) & 3, (T.r + 3) & 3] : [(T.r + 3) & 3, (T.r + 1) & 3]; }
      for (const d of ds) if (this.passe(T, q.r, d)) { l.shift(); break; } }
  }
  // ---- machines sans recette
  moissonneur(M, d) { M.att = (M.att || 0) - d; if (M.att > 0) return; M.att = .5; if (somme(M.sor) >= 16) return; const m = this.m, cx = 2 * M.i + 1, cz = 2 * M.j + 1, R = F.rayon; let b = null, bd = 1e9; for (let z = Math.floor(cz - R); z <= cz + R; z++) for (let x = Math.floor(cx - R); x <= cx + R; x++) { const k = cle(x, z), q = Math.hypot(x + .5 - cx, z + .5 - cz); if (q < bd && q <= R && (m.ble.get(k) === 0 || m.houblon.get(k) === 0)) { bd = q; b = [x, z]; } } if (!b) return; M.marche = true; M.vise = b; const r = this.j.coupe(...b, M.ent); M.sor[r] = (M.sor[r] || 0) + 1; this.j.stats.moisson = (this.j.stats.moisson || 0) + 1; this.j.ev('coupe', { M, x: b[0], z: b[1], r }); }
  sas(M, d) { M.att = (M.att ?? 3) - d; if (M.att > 0) return; M.att = 4; const e = this.j.elevage, p = e.parcDe(2 * M.i + 1, 2 * M.j + 1); if (!p || (M.sor.cochon || 0) >= 3) return; const l = e.dans(p), b = l.length > 2 && l.find(b => b.poids >= 1); if (b) { e.ote(b); M.sor.cochon = (M.sor.cochon || 0) + 1; M.marche = true; this.j.ev('sas', M); } }
  trappe(M) { const j = this.j; if (j.creatif) { M.ent = {}; return; } const a = Math.min(M.ent.cereales || 0, Math.max(0, E.tremie[j.niv.tremie] - j.tremie)); if (a >= 1) { M.ent.cereales -= Math.floor(a); j.tremie += Math.floor(a); } const h = Math.min(M.ent.houblon || 0, Math.floor(F.houblonMax - j.houblonB)); if (h >= 1) { M.ent.houblon -= h; j.houblonB += h; j.stats.houblonne = (j.stats.houblonne || 0) + h; } if (M.ent.futs >= 1 && j.cuve.max - j.cuve.v >= F.fut) { M.ent.futs--; j.cuve.v += F.fut; M.marche = true; } }
  quai(M, d, dt) { M.t0 = (M.t0 || 0) + dt; const P = M.phase || 'attend'; if (P === 'attend' && M.t0 > F.tournee && somme(M.ent) >= 4) { M.phase = 'vient'; M.t0 = 0; this.j.ev('camion', M); } else if (P === 'vient' && M.t0 > 9) { let g = 0; for (const r in M.ent) { g += M.ent[r] * PRIX[r] * F.rabais; if (r === 'paniers') this.j.stats.paniers = (this.j.stats.paniers || 0) + M.ent[r]; } M.ent = {}; g = Math.round(g); this.j.stock.groins += g; this.j.stats.tournees = (this.j.stats.tournees || 0) + 1; M.phase = 'part'; M.t0 = 0; this.j.ev('vendu', { M, g }); } else if (P === 'part' && M.t0 > 9) { M.phase = 'attend'; M.t0 = 0; } }
  catapulte(M, d) { M.att = (M.att ?? 1) - d; if (M.att > 0) return; const r = Object.keys(M.ent).find(r => M.ent[r] >= 1); if (!r) return; const j = this.j, x = 2 * M.i + 1, z = 2 * M.j + 1, l = [...j.foyers.keys()].map(id => j.M?.get(id)).filter(a => a && Math.hypot(a.x - x, a.z - z) < F.portee); if (!l.length) return; M.att = F.tir; M.ent[r]--; M.tirs = (M.tirs || 0) + 1; const a = l[M.tirs % l.length], g = Math.round(PRIX[r] * F.primeTir * j.multi()); j.stock.groins += g; j.stats.tirs = (j.stats.tirs || 0) + 1; if (r === 'paniers') j.stats.paniers = (j.stats.paniers || 0) + 1; M.marche = true; j.ev('tir', { M, a, r, g }); }
  // ---- à la main
  /** ce qu'on peut déposer et reprendre */
  offre(M) { const j = this.j, dep = {}, rep = {}; for (const r in j.stock) { if (r === 'groins') continue; if (MACHINES[M.t].stock === 1 && ['cuivre', 'bois', 'pierre', 'tuiles'].includes(r)) continue; const n = Math.min(Math.floor(j.creatif ? 40 : j.stock[r]), this.place(M, r, true)); if (n > 0) dep[r] = n; } if (M.t === 'auge' && dep.dreches) delete dep.cereales; if (M.t !== 'quai') { const P = MACHINES[M.t].ressort ? M.ent : M.sor; for (const r in P) if (r !== 'cochon' && P[r] >= 1) rep[r] = Math.floor(P[r]); } return { dep, rep }; }
  depose(M) { const j = this.j, { dep } = this.offre(M); let n = 0; for (const r in dep) { const q = Math.min(dep[r], this.place(M, r, true)); if (q <= 0) continue; if (!j.creatif) j.stock[r] -= q; this.met(M, r, q); n += q; if (M.t === 'auge') j.stats.nourris = (j.stats.nourris || 0) + q; } return n; }
  reprend(M) { const j = this.j, { rep } = this.offre(M), P = this.produits(M); let n = 0; for (const r in rep) { const q = j.gagne(r, rep[r]); P[r] -= q; n += q; } return n; }
}

// ------------------------------------------------------------------ élevage
export class Elevage {
  constructor(j) { this.j = j; this.m = j.m; this.betes = []; this.parcs = []; this.v = -1; this.n = 0; const e = this.m.lieux.enclos; if (e) [1, .9, .7, .55, .45].forEach((p, k) => this.naitre(e.x0 + 3 + k * 1.6, e.z0 + 5 + (k % 3) * 1.6, p)); }
  naitre(x, z, poids = .12) { const b = { id: ++this.n, x, z, poids, faim: 2 + this.n % 5, etat: 'parc' }; this.betes.push(b); return b; }
  ote(b) { this.betes.splice(this.betes.indexOf(b), 1); }
  /** un pré : tout ce qu'on atteint depuis l'auge sans franchir une clôture ou un mur */
  lie() {
    const m = this.m; this.v = m.version; this.parcs = []; const bloque = (i, j, d) => m.murs.has(i + ',' + j + ',' + d + ',0');
    for (const M of m.machines.values()) { if (M.t !== 'auge') continue; const d = this.parcs.find(p => p.cases.has(cle(M.i, M.j))); if (d) { d.auges.push(M); continue; } const vu = new Set([cle(M.i, M.j)]), pile = [[M.i, M.j]]; let ouvert = false;
      while (pile.length) { const [i, j] = pile.pop(); if (vu.size > 220 || !m.dans(2 * i, 2 * j) || !m.dans(2 * i + 1, 2 * j + 1)) { ouvert = true; break; } for (const [a, b, mur] of [[i, j - 1, [i, j, 0]], [i, j + 1, [i, j + 1, 0]], [i - 1, j, [i, j, 1]], [i + 1, j, [i + 1, j, 1]]]) { const k = cle(a, b); if (vu.has(k) || bloque(...mur)) continue; vu.add(k); pile.push([a, b]); } }
      M.ouvert = ouvert; if (ouvert) continue; const libres = [...vu].filter(k => !m.machines.has(k)); this.parcs.push({ id: cle(M.i, M.j), cases: vu, libres, auges: [M], max: Math.max(2, Math.floor(libres.length / F.parPlace)), fixe: !!M.fixe }); }
  }
  parcDe(x, z) { if (this.v !== this.m.version) this.lie(); const k = cle(Math.floor(x / 2), Math.floor(z / 2)); return this.parcs.find(p => p.cases.has(k)); }
  dans(p) { return this.betes.filter(b => b.etat === 'parc' && p.cases.has(cle(Math.floor(b.x / 2), Math.floor(b.z / 2)))); }
  tic(dt) {
    if (this.v !== this.m.version) this.lie();
    for (const p of this.parcs) { const l = this.dans(p); p.n = l.length; const A = p.auges.find(a => (a.ent.dreches || 0) >= 1 || (a.ent.cereales || 0) >= 1); p.nourri = !!A;
      for (const b of l) { b.faim -= dt; if (b.faim > 0) continue; const a = p.auges.find(a => a.ent.dreches >= 1 || a.ent.cereales >= 1); if (!a) { b.faim = .5; continue; } const r = a.ent.dreches >= 1 ? 'dreches' : 'cereales'; a.ent[r]--; a.sor.fumier = Math.min(30, (a.sor.fumier || 0) + F.fumier); b.poids = Math.min(1, b.poids + F.prise[r]); b.faim = b.poids >= 1 ? F.faim * 4 : F.faim; this.j.ev('mange', b); }
      const M = p.auges[0]; if (A && l.filter(b => b.poids >= .6).length >= 2 && l.length < p.max) { M.repro = (M.repro || 0) + dt; if (M.repro >= F.naissance) { M.repro = 0; const b = l.find(b => b.poids >= .6); this.j.stats.naissances = (this.j.stats.naissances || 0) + 1; this.j.ev('naissance', this.naitre(b.x, b.z)); } } }
  }
}

// ------------------------------------------------------------------ commandes des villes
const LOTS = [['jambons', 2, 0], ['viande', 4, 0], ['saucisses', 6, 'charcuterie'], ['futs', 3, 'brassage'], ['paniers', 2, 'emballage']];
export class Commandes {
  constructor(j) { this.j = j; this.l = {}; this.rep = { sud: 0, ouest: 0, est: 0 }; this.suivie = null; }
  tic(dt) { for (const v in VILLES) { const c = this.l[v]; if (!c) this.l[v] = this.tire(v); else c.t = Math.max(0, c.t - dt); } }
  tire(v) { const j = this.j, r = this.rep[v], pool = LOTS.filter(q => !q[2] || j.inv[q[2]]), n = Math.min(pool.length, 1 + (r > 2) + (r > 6)), b = {}; let p = 0; for (let k = 0; k < n; k++) { const i = Math.floor(Math.random() * pool.length), [res, q] = pool.splice(Math.max(i, pool.length - 2 - (r < 2 ? 9 : 0)), 1)[0]; b[res] = Math.round(q * (1 + r * .45) * (.8 + Math.random() * .5)) || 1; p += b[res] * PRIX[res]; } return { besoin: b, recu: {}, prix: Math.round(p * F.prime + 15), t: F.delai }; }
  reste(v) { const c = this.l[v], o = {}; for (const r in c.besoin) { const n = c.besoin[r] - (c.recu[r] || 0); if (n > 0) o[r] = n; } return o; }
  /** dépose ce qu'on a ; renvoie la prime si tout y est */
  livre(v) { const j = this.j, c = this.l[v], R = this.reste(v); let n = 0; for (const r in R) { const q = Math.min(R[r], Math.floor(j.creatif ? 99 : j.stock[r] || 0)); if (q <= 0) continue; if (!j.creatif) j.stock[r] -= q; c.recu[r] = (c.recu[r] || 0) + q; n += q; if (r === 'paniers') j.stats.paniers = (j.stats.paniers || 0) + q; } if (somme(this.reste(v))) return { n, g: 0 }; const express = c.t > 0, g = Math.round(c.prix * (express ? F.express : 1)); j.stock.groins += g; this.rep[v]++; j.stats.commandes = (j.stats.commandes || 0) + 1; this.l[v] = this.tire(v); return { n, g, express }; }
  peut(v) { const R = this.reste(v); let n = 0; for (const r in R) n += Math.min(R[r], Math.floor(this.j.creatif ? 99 : this.j.stock[r] || 0)); return n; }
  /** vente au détail de ce que la commande ne demande pas */
  vrac() { const j = this.j; if (j.creatif) return 0; return Math.round(VENDABLE.reduce((s, r) => s + Math.floor(j.stock[r]) * PRIX[r], 0)); }
  vend() { const g = this.vrac(), j = this.j; if (!g) return 0; j.stats.paniers = (j.stats.paniers || 0) + Math.floor(j.stock.paniers); for (const r of VENDABLE) j.stock[r] -= Math.floor(j.stock[r]); j.stock.groins += g; return g; }
}

// ------------------------------------------------------------------ inventions
export const invStat = (j, k) => { const I = INVENTIONS[k]; if (j.inv[k]) return 'su'; if ((I.apres || []).some(a => !j.inv[a])) return 'loin'; return Object.keys(I.prix).every(r => j.creatif || j.stock[r] >= I.prix[r]) ? 'pret' : 'cher'; };
export function invente(j, k) { if (invStat(j, k) !== 'pret') return false; const I = INVENTIONS[k]; if (!j.creatif) for (const r in I.prix) j.stock[r] -= I.prix[r]; j.inv[k] = 1; if (I.vehicule) j.vehicule(k); j.ev('invention', k); return true; }
export { somme, VEHICULES };
