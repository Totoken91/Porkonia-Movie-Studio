// La plomberie : un graphe de pièces, la pression, la bière qui avance, les débits. Rien ne sort de nulle part.
import { PIECES, DX, DZ, EQUILIBRE as E } from './donnees.js';
import { cle } from './monde.js';

export class Reseau {
  constructor(monde) { this.m = monde; this.ordre = []; this.v = -1; this.fuites = []; this.perdu = 0; this.servi = 0; this.total = 0; this.demande = () => 0; }
  /** parcours depuis la brasserie : premier arrivé, premier servi */
  calcule() {
    const m = this.m; this.v = m.version; this.ordre = []; const vu = new Set();
    for (const p of m.tuyaux.values()) { p.p = 0; p.parent = null; p.lie = false; p.debit = 0; p.ouverts = null; }
    const file = [...m.tuyaux.values()].filter(p => p.t === 'source'); for (const s of file) { s.p = E.pression; s.lie = true; vu.add(s); }
    for (let q = 0; q < file.length; q++) {
      const p = file[q]; this.ordre.push(p); p.ouverts = [];
      if (p.ferme) continue;
      const k = m.masque(p), y = m.terrain(p.x + .5, p.z + .5);
      for (let d = 0; d < 4; d++) { if (!(k >> d & 1)) continue;
        const v = m.tuyau(p.x + DX[d], p.z + DZ[d]);
        if (!v || !(m.masque(v) >> ((d + 2) & 3) & 1)) { p.ouverts.push(d); continue; }
        if (vu.has(v)) continue;
        const g = PIECES[v.t] || { perte: 0 }; const pr = Math.min(24, p.p - g.perte - (m.terrain(v.x + .5, v.z + .5) - y) + (g.gain || 0));
        vu.add(v); v.parent = p; v.p = Math.max(0, pr); v.lie = pr > 0; if (pr > 0) file.push(v); else v.sec = true;
      }
    }
  }
  /** avance de dt secondes ; cuve : {v, max}. Renvoie les litres servis par robinet. */
  tic(dt, cuve) {
    if (this.v !== this.m.version) this.calcule();
    const arrive = []; this.fuites = [];
    for (const p of this.m.tuyaux.values()) {
      const a = p.plein;
      if (p.t === 'source') p.plein = cuve.v > 0 ? 1 : 0;
      else if (p.lie && p.parent.plein >= 1 && !p.parent.ferme) p.plein = Math.min(1, a + dt * 6.5); else p.plein = Math.max(0, a - dt * 2.5);
      if (a < 1 && p.plein >= 1) arrive.push(p); p.debit = 0;
    }
    const besoins = []; let somme = 0;
    for (const p of this.ordre) { if (p.plein < 1 || p.p <= 0) continue;
      if (p.t === 'robinet') { const q = this.demande(p) * Math.min(1, .35 + p.p / 3); if (q > 0) { besoins.push([p, q, 0]); somme += q; } }
      const f = (p.ouverts ? p.ouverts.length : 0) + (p.fissure ? 1 : 0); if (f) { besoins.push([p, f * E.fuite, 1]); somme += f * E.fuite; this.fuites.push(p); }
    }
    const veut = somme * dt / 60, peut = Math.min(veut, E.sortie * (this.puissance || 1) * dt / 60, cuve.v), k = veut > 0 ? peut / veut : 0; const servis = new Map(); this.perdu = 0; this.servi = 0;
    for (const [p, q, fuite] of besoins) { const l = q * k; if (fuite) this.perdu += l; else { this.servi += l; servis.set(p, l * dt / 60); } for (let a = p; a; a = a.parent) a.debit += l; }
    cuve.v = Math.max(0, cuve.v - peut); this.total += peut; this.taux = k;
    return { servis, arrive };
  }
  manque() { return [...this.m.tuyaux.values()].filter(p => p.t === 'robinet' && !p.lie); }
}
export { cle };
