// Habitants, cochons et chemins.
import { cle } from './monde.js';
export class Chemins {
  constructor(m) { this.m = m; this.v = -1; }
  grille() { const m = this.m, n = m.n; if (this.v === m.version && this.g) return this.g; this.v = m.version; const g = this.g = new Uint8Array(n * n);
    for (let z = 1; z < n - 1; z++) for (let x = 1; x < n - 1; x++) { let c = 2; if (m.terre[z * (n + 1) + x] > .5 || m.pave[z * (n + 1) + x] > .5) c = 1; if (m.trou[z * n + x]) c = 7; if (m.niveaux.has(cle(x >> 1, z >> 1)) || m.roc[z * n + x] || (m.eau(x + .5, z + .5) && m.pontY(x + .5, z + .5) === null)) c = 0; const P = m.lieux.pont; if (P && x + .5 > P.x0 && x + .5 < P.x1 && (Math.abs(z + .5 - P.z0) < .6 || Math.abs(z + .5 - P.z1) < .6)) c = 0; const E = m.lieux.enclos; if (E && x > E.x0 - 2 && x < E.x1 + 1 && z > E.z0 - 2 && z < E.z1 + 1) c = 0; if (c && m.machine(x, z)) c = 0; if (c && m.tapis.size && m.tapis.has(cle(x, z))) c = 5; g[z * n + x] = c; }
    for (const P of this.parcs?.() || []) for (const k of P.cases) { const [i, j] = k.split(',').map(Number); g[2 * j * n + 2 * i] = g[2 * j * n + 2 * i + 1] = g[(2 * j + 1) * n + 2 * i] = g[(2 * j + 1) * n + 2 * i + 1] = 0; }
   
    for (const o of m.obstacles) for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) { const x = Math.floor(o.x + a * o.r * .8), z = Math.floor(o.z + b * o.r * .8); if (m.dans(x, z)) g[z * n + x] = 0; } return g; }
  route(x0, z0, x1, z1) {
    const g = this.grille(), n = this.m.n, A = Math.floor(z0) * n + Math.floor(x0), Z = Math.floor(z1) * n + Math.floor(x1); if (A === Z) return []; const d = new Map([[A, 0]]), p = new Map(), tas = [[0, A]], h = i => Math.abs(i % n - Z % n) + Math.abs((i / n | 0) - (Z / n | 0));
    const pousse = e => { let i = tas.push(e) - 1; while (i) { const q = (i - 1) >> 1; if (tas[q][0] <= e[0]) break; tas[i] = tas[q]; i = q; } tas[i] = e; }, tire = () => { const t = tas[0], e = tas.pop(); if (tas.length) { let i = 0; for (;;) { let c = 2 * i + 1; if (c >= tas.length) break; if (c + 1 < tas.length && tas[c + 1][0] < tas[c][0]) c++; if (tas[c][0] >= e[0]) break; tas[i] = tas[c]; i = c; } tas[i] = e; } return t; };
    let tours = 0; while (tas.length && tours++ < 12000) { const [, i] = tire(); if (i === Z) { const l = []; for (let q = Z; q !== A; q = p.get(q)) l.push([q % n + .5, (q / n | 0) + .5]); return l.reverse(); } const di = d.get(i); for (const k of [1, -1, n, -n]) { const j = i + k, c = j === Z ? 1 : g[j]; if (!c) continue; const nd = di + c; if (nd < (d.get(j) ?? 1e9)) { d.set(j, nd); p.set(j, i); pousse([nd + h(j), j]); } } } return null;
  }
}
/** case devant la porte d'une maison */
export function seuil(m, a) { for (const [i, j] of a.cases) for (const [q, [x, z, d]] of m.aretes(i, j).entries()) { const w = m.murs.get(x + ',' + z + ',' + d + ',0'); if (!w || (w.t !== 'porte' && w.t !== 'arche')) continue; const v = [[0, -1], [0, 1], [-1, 0], [1, 0]][q]; if (m.niveaux.has(cle(i + v[0], j + v[1]))) continue; return [2 * i + 1 + v[0] * 1.5, 2 * j + 1 + v[1] * 1.5]; } return null; }
export function anime(g, t, marche) { const s = Math.sin(t * 9) * marche; if (g.P.p) { g.P.p[0].rotation.x = s * .6; g.P.p[3].rotation.x = s * .6; g.P.p[1].rotation.x = -s * .6; g.P.p[2].rotation.x = -s * .6; } else { g.P.j[0].rotation.x = s * .7; g.P.j[1].rotation.x = -s * .7; g.P.b[0].rotation.x = -s * .6; g.P.b[1].rotation.x = s * .6; } }

export class Vie {
  constructor(jeu) { this.j = jeu; this.m = jeu.m; this.ch = new Chemins(this.m); this.gens = []; this.cochons = []; this.t = 0; this.betes = new Map(); this.ch.parcs = () => this.j.j.elevage.parcs; }
  habitant(a) { const s = seuil(this.m, a) || [a.x, a.z + 3], t = (this.gens.length * 3 + 1) % 7, g = this.j.r3.etre('citoyen', t); g.scale.setScalar(.92 + Math.random() * .14); const h = { g, maison: a.id, x: s[0], z: s[1], a: 0, route: [], att: 1.5 + Math.random() * 2, etat: 'dehors', t: Math.random() * 9, salut: 3 }; this.gens.push(h); return h; }
  but(h) {
    const m = this.m, nuit = this.j.heure < .23 || this.j.heure > .86, M = m.maisons(), chez = M.find(a => a.id === h.maison); if (!chez) { const q = M.find(a => a.complet && !a.atelier); if (q) h.maison = q.id; return null; } if (nuit) { const s = seuil(m, chez); return s && { p: s, entre: 1, duree: 30 }; }
    const u = Math.random(), bist = M.filter(a => a.comptoir && a.complet); if (u < .42 && bist.length) { const s = seuil(m, bist[Math.floor(Math.random() * bist.length)]); return s && { p: s, entre: 1, duree: 8 + Math.random() * 12 }; } if (u < .62) { const s = seuil(m, chez); return s && { p: s, entre: 1, duree: 6 + Math.random() * 8 }; } const P = m.lieux.place; return { p: [P.x + (Math.random() - .5) * 11, P.z + (Math.random() - .5) * 9], duree: 3 + Math.random() * 7 };
  }
  bouge(dt) {
    this.t += dt; const J = this.j, m = this.m; let calcul = 1;
    for (const h of this.gens) {
      h.t += dt; let marche = 0; if (h.att > 0) { h.att -= dt; if (h.att <= 0) { h.g.visible = true; } } else if (!h.route.length) { if (calcul-- > 0) { const b = this.but(h); const r = b && this.ch.route(h.x, h.z, ...b.p); if (r) { h.route = r; h.b = b; if (!r.length) h.att = b.duree; } else h.att = 3; } }
      else { const [x, z] = h.route[0], dx = x - h.x, dz = z - h.z, l = Math.hypot(dx, dz), v = 1.35 * dt; if (l < v + .05) { h.route.shift(); if (!h.route.length) { h.att = h.b?.duree || 3; if (h.b?.entre) h.g.visible = false; } } else { const pj = Math.hypot(J.p.x - h.x, J.p.z - h.z); if (pj > .7) { h.x += dx / l * v; h.z += dz / l * v; marche = 1; } } const a = Math.atan2(-dx, -dz); h.a += Math.atan2(Math.sin(a - h.a), Math.cos(a - h.a)) * Math.min(1, dt * 7); }
      if (h.salut > 0) { h.salut -= dt; h.a = Math.atan2(-(J.p.x - h.x), -(J.p.z - h.z)); }
      h.g.position.set(h.x, m.appui(h.x, h.z, h.y ?? 1, .9), h.z); h.y = h.g.position.y; h.g.rotation.y = h.a; anime(h.g, h.t, marche); if (h.salut > 0) h.g.P.b[1].rotation.x = Math.PI * .9 + Math.sin(h.t * 12) * .3;
    }
    const E = J.j.elevage, betes = new Set(E.betes); for (const [b, v] of this.betes) if (!betes.has(b)) { J.r3.dyn.remove(v.g); this.betes.delete(b); }
    for (const b of E.betes) {
      let c = this.betes.get(b); if (!c) { c = { g: J.r3.etre('cochon'), a: Math.random() * 6, but: null, att: Math.random() * 4, t: Math.random() * 9 }; this.betes.set(b, c); }
      c.t += dt; const e = .5 + b.poids * .68; c.g.scale.setScalar(e); if (b.etat === 'porte') { const s = Math.sin(J.p.a), k = Math.cos(J.p.a); b.x = J.p.x - s * .95; b.z = J.p.z - k * .95; c.g.position.set(b.x, J.p.yc - 1.05, b.z); c.g.rotation.y = J.p.a + Math.PI / 2; anime(c.g, c.t * 1.8, 1); continue; }
      const p = E.parcDe(b.x, b.z); if (b.etat === 'parc' && !p) { b.etat = 'libre'; c.but = null; } const dedans = b.etat === 'parc';
      if (c.att > 0) c.att -= dt; else if (!c.but) c.but = dedans ? this.pas(p, b) : [b.x + (Math.random() - .5) * 9, b.z + (Math.random() - .5) * 9]; let marche = 0;
      if (c.but && c.att <= 0) { const dx = c.but[0] - b.x, dz = c.but[1] - b.z, l = Math.hypot(dx, dz), v = (dedans ? .8 : 1.1) * dt; if (l < .1) { c.but = null; c.att = Math.random() < .5 ? .2 : 1 + Math.random() * 5; } else { const x = b.x + dx / l * v, z = b.z + dz / l * v; if (dedans || (m.dans(Math.floor(x), Math.floor(z)) && this.ch.grille()[Math.floor(z) * m.n + Math.floor(x)])) { b.x = x; b.z = z; marche = 1; } else { c.but = null; c.att = .5; } const a = Math.atan2(-dx, -dz); c.a += Math.atan2(Math.sin(a - c.a), Math.cos(a - c.a)) * Math.min(1, dt * 4); } }
      const d = Math.hypot(J.p.x - b.x, J.p.z - b.z); if (Math.random() < dt * .05 && d < 14) J.son.groin(1.5 - b.poids * .7 + Math.random() * .4); c.g.position.set(b.x, m.appui(b.x, b.z, 2, 1), b.z); c.g.rotation.y = c.a; anime(c.g, c.t, marche); c.g.P.tete.rotation.x = marche ? 0 : .35 + Math.sin(c.t * 1.3) * .3;
      if (b.poids >= 1 && d < 30 && Math.random() < dt * 2.2) J.r3.jette(b.x, c.g.position.y + .9, b.z, 1, { v: .6, haut: 1, g: -.3, duree: 1, e: .09, zone: .8, c: [1, .9, .4] });
    }
  }
  /** un pas dans le pré : vers une case voisine qu'aucune clôture ne sépare */
  pas(p, b) { const m = this.m, i = Math.floor(b.x / 2), j = Math.floor(b.z / 2), W = q => m.murs.has(q + ',0'), l = [[i, j]]; if (!W(`${i},${j},0`)) l.push([i, j - 1]); if (!W(`${i},${j + 1},0`)) l.push([i, j + 1]); if (!W(`${i},${j},1`)) l.push([i - 1, j]); if (!W(`${i + 1},${j},1`)) l.push([i + 1, j]); const o = l.filter(q => { const k = cle(...q); return p.cases.has(k) && !m.machines.has(k); }); if (!o.length) return null; const A = p.auges[0]; let c = o[Math.floor(Math.random() * o.length)]; if (p.nourri && Math.random() < .45) c = o.sort((u, v) => Math.hypot(u[0] - A.i, u[1] - A.j) - Math.hypot(v[0] - A.i, v[1] - A.j))[0]; return [2 * c[0] + .5 + Math.random(), 2 * c[1] + .5 + Math.random()]; }
}
