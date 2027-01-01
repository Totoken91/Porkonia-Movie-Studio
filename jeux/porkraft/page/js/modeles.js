// Toutes les formes du jeu, en peu de polygones. Une maille = positions, normales, texture (couche), teinte, lueur.
import * as THREE from './three.module.min.js';
import { TEX as X } from './textures.js';
import { ETAGE, AXE, PROF, PENTE, PIECES, DX, DZ } from './donnees.js';
import { cle } from './monde.js';
import { machineEntiere, tapis, lit } from './machines.js';
const V = (x, y, z) => new THREE.Vector3(x, y, z), B = [1, 1, 1];

export class Maille {
  constructor() { this.p = []; this.n = []; this.u = []; this.l = []; this.c = []; this.i = []; this.t = null; }
  s(p, n, u, v, l, c, e) { const k = this.p.length / 3; if (this.t) { p = p.clone().applyMatrix4(this.t); n = n.clone().transformDirection(this.t); } this.p.push(p.x, p.y, p.z); this.n.push(n.x, n.y, n.z); this.u.push(u, v); this.l.push(l, e); this.c.push(c[0], c[1], c[2]); return k; }
  /** a,b,c,d dans le sens inverse des aiguilles ; uv en rectangle [u0,v0,u1,v1] : a=bas gauche, c=haut droite */
  quad(a, b, c, d, l, uv = [0, 0, 1, 1], col = B, e = 0, n) { n = n || b.clone().sub(a).cross(d.clone().sub(a)).normalize(); if (!isFinite(n.x) || n.lengthSq() < .5) n = c.clone().sub(b).cross(d.clone().sub(b)).normalize(); const cc = Array.isArray(col[0]) ? col : [col, col, col, col]; const q = [this.s(a, n, uv[0], uv[1], l, cc[0], e), this.s(b, n, uv[2], uv[1], l, cc[1], e), this.s(c, n, uv[2], uv[3], l, cc[2], e), this.s(d, n, uv[0], uv[3], l, cc[3], e)]; this.i.push(q[0], q[1], q[2], q[0], q[2], q[3]); }
  /** pavé ; fil = axe du fil du bois (0 x, 1 y, 2 z) ; plein : une image entière par face */
  boite(x0, y0, z0, x1, y1, z1, l, { c = B, fil = 1, plein = 0, e = 0, sauf = '', ech = .5, haut, bas = 1 } = {}) {
    const f = (a, b, cc, d, U, Vv, ax, ay, teinte) => { let uv; if (plein) uv = [0, 0, 1, 1]; else if (fil === ax) uv = null; else uv = [0, 0, 0, 0]; const o = p => [[p.x, p.y, p.z][ax] * ech, [p.x, p.y, p.z][ay] * ech]; const col = teinte === 1 ? c : Array.isArray(teinte) ? teinte : c.map(v => v * teinte);
      if (plein) return this.quad(a, b, cc, d, l, uv, col, e); const n = b.clone().sub(a).cross(d.clone().sub(a)).normalize(), q = [a, b, cc, d].map((p, k) => { const [g, h] = o(p); const bo = k < 2 ? bas : 1; return this.s(p, n, fil === ax ? h : g, fil === ax ? g : h, l, bo === 1 || ay !== 1 ? col : col.map(v => v * bo), e); }); this.i.push(q[0], q[1], q[2], q[0], q[2], q[3]); };
    const a = V(x0, y0, z0), b = V(x1, y0, z0), cc = V(x1, y0, z1), d = V(x0, y0, z1), E = V(x0, y1, z0), F = V(x1, y1, z0), G = V(x1, y1, z1), H = V(x0, y1, z1);
    if (!sauf.includes('s')) f(d, cc, G, H, 1, 1, 0, 1, 1); if (!sauf.includes('n')) f(b, a, E, F, 1, 1, 0, 1, 1); if (!sauf.includes('e')) f(cc, b, F, G, 1, 1, 2, 1, 1); if (!sauf.includes('o')) f(a, d, H, E, 1, 1, 2, 1, 1); if (!sauf.includes('h')) f(H, G, F, E, 1, 1, 0, 2, haut || 1); if (!sauf.includes('b')) f(a, b, cc, d, 1, 1, 0, 2, .6);
  }
  /** tube le long de points ; rayons : nombre ou liste */
  tube(pts, r, n, l, { c = B, e = 0, bouts = 0, ech = .5, tour = 1, lisse = 1 } = {}) {
    let prev = null, L = 0, N0 = null; const dirs = pts.map((p, k) => (pts[Math.min(k + 1, pts.length - 1)].clone().sub(pts[Math.max(k - 1, 0)])).normalize());
    pts.forEach((p, k) => { const t = dirs[k]; if (!N0) { N0 = Math.abs(t.y) > .9 ? V(1, 0, 0) : V(0, 1, 0); } N0 = N0.clone().addScaledVector(t, -N0.dot(t)).normalize(); const Bn = t.clone().cross(N0), R = Array.isArray(r) ? r[k] : r; if (k) L += p.distanceTo(pts[k - 1]); const ring = [];
      for (let a = 0; a <= n; a++) { const w = a / n * 6.28319, nn = N0.clone().multiplyScalar(Math.cos(w)).addScaledVector(Bn, Math.sin(w)); ring.push(this.s(p.clone().addScaledVector(nn, R), nn, L * ech, a / n * tour, l, c, e)); }
      if (prev) for (let a = 0; a < n; a++) this.i.push(prev[a], prev[a + 1], ring[a + 1], prev[a], ring[a + 1], ring[a]);
      if (bouts && (k === 0 || k === pts.length - 1)) { const s = k ? 1 : -1, nn = t.clone().multiplyScalar(s), q = ring.slice(0, n).map((_, a) => { const w = a / n * 6.28319; return this.s(p.clone().addScaledVector(N0, Math.cos(w) * R).addScaledVector(Bn, Math.sin(w) * R), nn, .5 + Math.cos(w) * .4, .5 + Math.sin(w) * .4, l, c.map(v => v * .8), e); }); for (let a = 1; a < n - 1; a++) s > 0 ? this.i.push(q[0], q[a], q[a + 1]) : this.i.push(q[0], q[a + 1], q[a]); }
      prev = ring; });
  }
  croix(x, y, z, w, h, l, { c = B, r = 0, n = 2 } = {}) { const up = V(0, 1, 0); for (let k = 0; k < n; k++) { const a = r + k * Math.PI / n, dx = Math.cos(a) * w / 2, dz = Math.sin(a) * w / 2, bas = c.map(v => v * .72); this.quad(V(x - dx, y, z - dz), V(x + dx, y, z + dz), V(x + dx, y + h, z + dz), V(x - dx, y + h, z - dz), l, [0, 1, 1, 0], [bas, bas, c, c], 0, up); } }
  geo() { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(this.u, 2)); g.setAttribute('couche', new THREE.Float32BufferAttribute(this.l, 2)); g.setAttribute('teinte', new THREE.Float32BufferAttribute(this.c, 3)); g.setIndex(this.i); return g; }
  avec(mat, f) { const t = this.t; this.t = t ? t.clone().multiply(mat) : mat; f(); this.t = t; }
}
export const mat = (x, y, z, ry = 0, e = 1, rx = 0, rz = 0) => new THREE.Matrix4().compose(V(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz, 'YXZ')), typeof e === 'number' ? V(e, e, e) : V(...e));
const gris = v => [v, v, v];
const laiton = [1.35, 1.15, .62];

// ---------------------------------------------------------------- réseau
function bride(M, x, y, z, d, k = 1) { const a = V(x + DX[d] * .41, y, z + DZ[d] * .41), b = V(x + DX[d] * .5, y, z + DZ[d] * .5); M.tube([a, b], .265 * k, 8, X.cuivre, { c: [.95, .9, .9], bouts: 1 }); }
export function tuyau(M, m, p) {
  const k = m.masque(p), cx = p.x + .5, cz = p.z + .5, y = m.terrain(cx, cz) - AXE, bord = d => V(cx + DX[d] * .5, m.terrain(cx + DX[d] * .5, cz + DZ[d] * .5) - AXE, cz + DZ[d] * .5), C = V(cx, y, cz);
  const ds = [0, 1, 2, 3].filter(d => k >> d & 1); const R = .19, o = { ech: .5 };
  if (p.t === 'coude') { const a = bord(ds[0]), b = bord(ds[1]), pts = []; for (let q = 0; q <= 6; q++) { const t = q / 6, u = 1 - t; pts.push(V(0, 0, 0).addScaledVector(a, u * u).addScaledVector(C, 2 * u * t).addScaledVector(b, t * t)); } M.tube(pts, R + .01, 8, X.cuivre, o); }
  else if (ds.length === 2) M.tube([bord(ds[0]), C, bord(ds[1])], R, 8, X.cuivre, o);
  else for (const d of ds) M.tube([bord(d), C], R, 8, X.cuivre, o);
  if (ds.length > 2) M.tube([V(cx, y - .24, cz), V(cx, y + .24, cz)], .26, 8, X.cuivre, { c: [1.05, .95, .85], bouts: 1 });
  for (const d of ds) bride(M, cx, bord(d).y, cz, d);
  const sol = y + AXE;
  if (p.t === 'source') { M.tube([C, V(cx, sol + .5, cz), V(cx, sol + 1.2, cz - .3), V(cx, sol + 1.2, cz - 1.4)], .19, 8, X.cuivre, o); M.tube([V(cx, sol + .12, cz), V(cx, sol + .22, cz)], .27, 8, X.cuivre, { bouts: 1 }); }
  if (p.t === 'vanne') { M.boite(cx - .24, y - .24, cz - .24, cx + .24, y + .26, cz + .24, X.cuivre, { c: laiton }); M.tube([C, V(cx, sol + .3, cz)], .05, 5, X.metal); M.avec(mat(cx, sol + .3, cz, p.ferme ? .78 : 0, 1, p.ferme ? 0 : .35), () => volant(M, .24, p.ferme ? [1.5, .55, .4] : laiton)); }
  if (p.t === 'pompe') { M.boite(cx - .3, y - .25, cz - .3, cx + .3, sol + .12, cz + .3, X.metal, { c: [.62, .82, .7] }); M.tube([V(cx - .2, sol + .36, cz), V(cx + .32, sol + .36, cz)], .23, 8, X.metal, { c: [.62, .9, .74], bouts: 1 }); M.tube([V(cx - .34, sol + .36, cz), V(cx - .2, sol + .36, cz)], .15, 8, X.cuivre, { bouts: 1 }); M.tube([V(cx + .1, sol + .5, cz), V(cx + .1, sol + .78, cz)], .05, 5, X.metal); }
  if (p.t === 'robinet') {
    const d = ds[0], ox = -DX[d], oz = -DZ[d]; M.tube([C, V(cx, sol + 1.02, cz)], .1, 7, X.cuivre, o); M.tube([V(cx, sol + .02, cz), V(cx, sol + .1, cz)], .2, 8, X.cuivre, { bouts: 1 });
    const s = p.lieu === 'controle' ? 1.35 : 1; M.tube([V(cx, sol + 1, cz), V(cx + ox * .2, sol + 1.02, cz + oz * .2), V(cx + ox * .3, sol + .9, cz + oz * .3)], .07 * s, 6, X.cuivre, { c: laiton, bouts: 1 }); M.tube([V(cx, sol + 1, cz), V(cx, sol + 1.14, cz)], .05, 5, X.metal); M.boite(cx - .14 * s, sol + 1.13, cz - .035, cx + .14 * s, sol + 1.19, cz + .035, X.cuivre, { c: [1.5, .5, .4] });
    M.tube([V(cx + ox * .3, sol, cz + oz * .3), V(cx + ox * .3, sol + .2, cz + oz * .3), V(cx + ox * .3, sol + .42, cz + oz * .3)], [.17, .2, .18], 8, X.planche, { c: [.9, .8, .7] }); M.tube([V(cx + ox * .3, sol + .3, cz + oz * .3), V(cx + ox * .3, sol + .34, cz + oz * .3)], .21, 8, X.metal, { c: gris(.6) });
  }
  if (p.fissure) for (let q = 0; q < 5; q++) M.boite(cx - .1 + q * .05, y + .12, cz - .1 + (q % 2) * .1, cx - .05 + q * .05, y + .215, cz - .02 + (q % 2) * .1, X.neutre, { c: gris(.06) });
}
function volant(M, r, c) { const n = 8; for (let a = 0; a < n; a++) { const w = a / n * 6.2832, v = (a + 1) / n * 6.2832; M.tube([V(Math.cos(w) * r, 0, Math.sin(w) * r), V(Math.cos(v) * r, 0, Math.sin(v) * r)], .035, 4, X.cuivre, { c }); } for (const w of [0, 1.57]) M.boite(-r * Math.abs(Math.cos(w)) - .02, -.02, -r * Math.abs(Math.sin(w)) - .02, r * Math.abs(Math.cos(w)) + .02, .02, r * Math.abs(Math.sin(w)) + .02, X.cuivre, { c }); }

// ---------------------------------------------------------------- bâti
const INT = .66;
export function mur(M, m, key, w, apercu) {
  const [i, j, d, k] = key.split(',').map(Number), y = w.L + k * ETAGE;
  const dedans = (a, b) => !apercu && m.habite(a, b, k), A = dedans(i, j), O = d ? dedans(i - 1, j) : dedans(i, j - 1); // A : côté +, O : côté -
  const cA = A ? INT : 1, cO = O ? INT : 1;
  // repère local : x le long du mur de 0 à 2, z + vers la case (i,j)
  M.avec(d ? mat(2 * i, y, 2 * j + 2, Math.PI / 2) : mat(2 * i, y, 2 * j), () => {
    const a = d ? cA : cA, face = (x0, y0, x1, y1, e, l, o = {}) => { const dec = (d ? 2 * j + 2 : 2 * i); M.boite(x0, y0, -e, x1, y1, e, l, { sauf: 'sn', ...o }); const s = (z, c, sens) => { const u0 = (dec + (d ? -x0 : x0)) * .5, u1 = (dec + (d ? -x1 : x1)) * .5, q = [V(x0, y0, z), V(x1, y0, z), V(x1, y1, z), V(x0, y1, z)], uv = [u0, (y + y0) * .5, u1, (y + y1) * .5], b = gris(c * (y0 < .05 && k === 0 ? .72 : 1)), h = gris(c); sens ? M.quad(q[0], q[1], q[2], q[3], l, uv, [b, b, h, h]) : M.quad(q[1], q[0], q[3], q[2], l, [uv[2], uv[1], uv[0], uv[3]], [b, b, h, h]); }; s(e, cA, 1); s(-e, cO, 0); };
    const bois = (x0, y0, x1, y1, e, fil = 1, c = 1) => M.boite(x0, y0, -e, x1, y1, e, X.poutre, { fil, c: gris(c) });
    const E = .15;
    const voisin = s => m.murs.get((d ? i : i + s) + ',' + (d ? j - s : j) + ',' + d + ',' + k)?.t;
    if (w.t === 'portillon') { M.boite(-.07, -.4, -.07, .07, 1.3, .07, X.poutre); M.boite(1.93, -.4, -.07, 2.07, 1.3, .07, X.poutre); if (apercu) M.boite(.15, .3, -.03, 1.85, 1, .03, X.planche, { fil: 0 }); return; }
    if (w.t === 'cloture') { M.boite(-.07, -.4, -.07, .07, 1.15, .07, X.poutre); M.boite(1.93, -.4, -.07, 2.07, 1.12, .07, X.poutre); const h0 = 0; M.boite(0, .42 + h0, -.04, 2, .56, .04, X.poutre, { fil: 0, c: [1.1, 1.1, 1.1] }); M.boite(0, .82, -.04, 2, .95, .04, X.poutre, { fil: 0, c: [1.1, 1.1, 1.1] }); return; }
    if (w.t === 'pierre') face(0, 0, 2, ETAGE, E, X.pierre);
    if (w.t === 'colombage') { face(0, 0, 2, ETAGE, .1, X.torchis, { c: [1, .98, .92] }); bois(0, 0, 2, .18, .15, 0); bois(0, 1.2, 2, 1.36, .14, 0); bois(0, .1, .16, 2.5, .15); bois(1.84, .1, 2, 2.5, .15); bois(.93, .1, 1.07, 2.5, .135);
      const s = (i + j) % 2; for (const q of [0, 1]) { const x = q ? 1.07 : .16, x2 = q ? 1.84 : .93, inv = (q + s) % 2; for (const [z, sens] of [[.125, 1], [-.125, 0]]) { const l = .13, p0 = inv ? V(x2 - l, .18, z) : V(x, .18, z), p1 = inv ? V(x2, .18, z) : V(x + l, .18, z), p2 = inv ? V(x + l, 1.2, z) : V(x2, 1.2, z), p3 = inv ? V(x, 1.2, z) : V(x2 - l, 1.2, z); sens ? M.quad(p0, p1, p2, p3, X.poutre, [0, 0, .1, .5], gris(sens ? cA : cO)) : M.quad(p1, p0, p3, p2, X.poutre, [0, 0, .1, .5], gris(cO)); } } }
    if (w.t === 'fenetre') { const a0 = .58, a1 = 1.42, b0 = .95, b1 = 2.05; face(0, 0, 2, b0, E, X.pierre); face(0, b1, 2, ETAGE, E, X.pierre); face(0, b0, a0, b1, E, X.pierre); face(a1, b0, 2, b1, E, X.pierre); bois(a0 - .06, b1 - .04, a1 + .06, b1 + .12, E + .02, 0); M.boite(a0 - .06, b0 - .07, -E - .05, a1 + .06, b0 + .02, E + .05, X.pierre, { c: [1.1, 1.1, 1.1] });
      M.quad(V(a0, b0, .02), V(a1, b0, .02), V(a1, b1, .02), V(a0, b1, .02), X.fenetre, [0, 1, 1, 0], gris(1), w.vie ? 2 : 0); M.quad(V(a1, b0, -.02), V(a0, b0, -.02), V(a0, b1, -.02), V(a1, b1, -.02), X.fenetre, [0, 1, 1, 0], gris(1), w.vie ? 2 : 0);
      for (const [dd, z, sens] of [[A, E, 1], [O, -E, -1]]) if (!dd) for (const [x0, x1] of [[a0 - .47, a0 - .03], [a1 + .03, a1 + .47]]) { const z1 = z + sens * .05; M.boite(x0, b0 - .04, Math.min(z, z1), x1, b1 + .04, Math.max(z, z1), X.volet, { plein: 1, c: [1.12, 1.12, 1.12] }); } }
    if (w.t === 'porte') { const a0 = .5, a1 = 1.5, b1 = 2.12; face(0, 0, a0, ETAGE, E, X.pierre); face(a1, 0, 2, ETAGE, E, X.pierre); face(a0, b1, a1, ETAGE, E, X.pierre); bois(a0 - .1, b1, a1 + .1, b1 + .18, E + .03, 0); bois(a0 - .09, 0, a0 + .02, b1, E + .02); bois(a1 - .02, 0, a1 + .09, b1, E + .02); if (apercu) M.boite(a0, 0, -.04, a1, b1, .04, X.porte, { plein: 1 }); }
    if (w.t === 'arche') { for (const s of [-1, 1]) if (voisin(s) !== 'arche') { const x = s < 0 ? 0 : 1.78; bois(x, 0, x + .22, ETAGE, .16); M.avec(mat(s < 0 ? .16 : 1.84, 1.62, 0, 0, 1, 0, s < 0 ? -.8 : .8), () => M.boite(-.07, 0, -.08, .07, 1.12, .08, X.poutre)); } bois(0, 2.28, 2, 2.6, .18, 0); }
    if (w.t !== 'arche') bois(0, ETAGE - .17, 2, ETAGE, .19, 0, 1);
  });
}
/** poteau d'angle là où deux murs se croisent ou changent */
export function poteau(M, m, i, j, k) {
  const g = (a, b, d) => m.murs.get(a + ',' + b + ',' + d + ',' + k), e = g(i, j, 0), o = g(i - 1, j, 0), s = g(i, j, 1), n = g(i, j - 1, 1), l = [e, o, s, n].filter(w => w && w.t !== 'cloture' && w.t !== 'portillon'); if (!l.length) return;
  const droit = l.length === 2 && ((l.includes(e) && l.includes(o)) || (l.includes(s) && l.includes(n))), dur = t => t !== 'colombage' && t !== 'arche';
  if (droit && (l[0].t === l[1].t || (dur(l[0].t) && dur(l[1].t)))) return; const y = l[0].L + k * ETAGE; M.boite(2 * i - .2, y, 2 * j - .2, 2 * i + .2, y + ETAGE, 2 * j + .2, X.poutre, { bas: .8 });
}
export function sol(M, m, key, f) {
  const [i, j, k] = key.split(',').map(Number), L = m.niveaux.get(cle(i, j)), y = L + k * ETAGE, x = 2 * i, z = 2 * j, c = m.toits.has(cle(i, j)) ? .7 : 1;
  if (f.t === 'sol') { let s = ''; for (const [a, b, q] of [[0, -1, 'n'], [0, 1, 's'], [1, 0, 'e'], [-1, 0, 'o']]) if (m.sols.has((i + a) + ',' + (j + b) + ',0')) s += q; M.boite(x - (s.includes('o') ? 0 : .17), y - 1.5, z - (s.includes('n') ? 0 : .17), x + 2 + (s.includes('e') ? 0 : .17), y, z + 2 + (s.includes('s') ? 0 : .17), X.pierre, { sauf: s + 'hb', c: gris(.8) }); M.quad(V(x - .17, y, z + 2.17), V(x + 2.17, y, z + 2.17), V(x + 2.17, y, z - .17), V(x - .17, y, z - .17), X.pave, [x / 2, z / 2 + 1, x / 2 + 1, z / 2], gris(c)); }
  else { M.boite(x, y - .1, z, x + 2, y, z + 2, X.planche, { fil: 2, c: gris(c * .95), haut: gris(c) }); for (const q of [.3, 1.7]) M.boite(x + q - .08, y - .26, z, x + q + .08, y - .1, z + 2, X.poutre, { fil: 2, c: gris(.7) }); if (k === 0) for (const a of [.12, 1.88]) for (const b of [.12, 1.88]) { const h = m.terrain(x + a, z + b); if (h < y - .2) M.boite(x + a - .1, h - .3, z + b - .1, x + a + .1, y - .1, z + b + .1, X.poutre); } }
}
export function hauteurToit(t, u) { const W = t.n * 2; return PENTE * Math.min(u, W - u); }
export function toit(M, m, i, j) {
  const t = m.travee(i, j), W = t.n * 2, u0 = t.pos * 2, mil = W / 2, r = m.toits.get(cle(i, j)), L = m.niveaux.get(cle(i, j));
  const suite = s => { const a = r.o ? i : i + s, b = r.o ? j + s : j, q = m.toits.get(cle(a, b)); if (!q || q.o !== r.o || q.k !== r.k) return false; const v = m.travee(a, b); return v.pos === t.pos && v.n === t.n && Math.abs(v.y - t.y) < .01; };
  const s0 = suite(-1), s1 = suite(1), w0 = s0 ? 0 : -.34, w1 = s1 ? 2 : 2.34, P = r.o ? (u, h, w) => V(2 * i - u0 + u, t.y + h, 2 * j + w) : (u, h, w) => V(2 * i + w, t.y + h, 2 * j - u0 + u), inv = !r.o;
  const q = (a, b, c, d, l, uv, col, e) => inv ? M.quad(b, a, d, c, l, [uv[2], uv[1], uv[0], uv[3]], col, e) : M.quad(a, b, c, d, l, uv, col, e);
  const H = u => PENTE * Math.min(u, W - u) + .16, ep = .14; const coupes = [u0, u0 + 2]; if (mil > u0 && mil < u0 + 2) coupes.splice(1, 0, mil);
  for (let g = 0; g < coupes.length - 1; g++) {
    let a = coupes[g], b = coupes[g + 1]; const gauche = b <= mil + .01; const A = a <= .01 ? -.42 : a, Bb = b >= W - .01 ? W + .42 : b, k = Math.hypot(1, PENTE) * .5, ww = (r.o ? 2 * j : 2 * i), uv = gauche ? [(ww + w1) / 2, -A * k, (ww + w0) / 2, -Bb * k] : [(ww + w0) / 2, -(W - Bb) * k, (ww + w1) / 2, -(W - A) * k];
    if (gauche) q(P(A, H(A), w0), P(A, H(A), w1), P(Bb, H(Bb), w1), P(Bb, H(Bb), w0), X.toit, [uv[2], uv[1], uv[0], uv[3]], B); else q(P(Bb, H(Bb), w1), P(Bb, H(Bb), w0), P(A, H(A), w0), P(A, H(A), w1), X.toit, uv, B);
    const s = gris(.42); if (gauche) q(P(A, H(A) - ep, w1), P(A, H(A) - ep, w0), P(Bb, H(Bb) - ep, w0), P(Bb, H(Bb) - ep, w1), X.planche, [0, 0, 1, 1], s); else q(P(Bb, H(Bb) - ep, w0), P(Bb, H(Bb) - ep, w1), P(A, H(A) - ep, w1), P(A, H(A) - ep, w0), X.planche, [0, 0, 1, 1], s);
    if (A < 0) q(P(A, H(A) - ep, w0), P(A, H(A) - ep, w1), P(A, H(A), w1), P(A, H(A), w0), X.toit, [0, .9, 1, 1], gris(.8)); if (Bb > W) q(P(Bb, H(Bb) - ep, w1), P(Bb, H(Bb) - ep, w0), P(Bb, H(Bb), w0), P(Bb, H(Bb), w1), X.toit, [0, .9, 1, 1], gris(.8));
    for (const [w, bord, sens] of [[w0, !s0, 0], [w1, !s1, 1]]) if (bord) {
      const e = [P(A, H(A) - .2, w), P(Bb, H(Bb) - .2, w), P(Bb, H(Bb) + .02, w), P(A, H(A) + .02, w)]; sens ? q(...e, X.poutre, [0, 0, .12, 1], B) : q(e[1], e[0], e[3], e[2], X.poutre, [0, 0, .12, 1], B);
      // pignon
      const ww2 = sens ? 2 : 0, cote = r.o ? [i, j + (sens ? 1 : 0), 0] : [i + (sens ? 1 : 0), j, 1], sous = m.murs.get([...cote, r.k - 1].join()); if (!sous || sous.t === 'cloture' || sous.t === 'portillon') continue; const l = sous.t === 'colombage' ? X.torchis : X.pierre;
      for (const [dec, sn, col] of [[sens ? .12 : -.12, sens, 1], [sens ? -.1 : .1, !sens, .5]]) { const z = ww2 + dec, f = [P(a, -.02, z), P(b, -.02, z), P(b, H(b) - .1, z), P(a, H(a) - .1, z)], n = inv ? V(sn ? 1 : -1, 0, 0) : V(0, 0, sn ? 1 : -1), ids = f.map((p, qq) => M.s(p, n, [a, b, b, a][qq] / 2, [0, 0, H(b), H(a)][qq] / 2, l, gris(col), 0)); (!!sn !== inv) ? M.i.push(ids[0], ids[1], ids[2], ids[0], ids[2], ids[3]) : M.i.push(ids[0], ids[2], ids[1], ids[0], ids[3], ids[2]); }
      const pz = ww2 + (sens ? .15 : -.15), bo = (u, h0, h1, g) => { const p = P(u, 0, pz); M.boite(p.x - (inv ? .05 : g), t.y + h0, p.z - (inv ? g : .05), p.x + (inv ? .05 : g), t.y + h1, p.z + (inv ? g : .05), X.poutre); }; if (Math.abs(a - mil) < .01 || (g === 0 && coupes.length === 3)) bo(mil, 0, H(mil) - .15, .11); if (a > .01 && a < W && Math.abs(a - mil) > .5) bo(a, 0, H(a) - .15, .09);
    }
  }
  if (mil >= u0 && mil <= u0 + 2 && (mil < u0 + 2 || mil === W / 2)) M.tube([P(mil, H(mil) + .01, w0), P(mil, H(mil) + .01, w1)], .11, 6, X.toit, { c: [.92, .9, .9] });
  if (!r.nu) { const p = P(Math.min(Math.max(mil, u0), u0 + 2), 0, 1); void p; void L; }
}
export function escalier(M, i, j, k, L, r, c = .75) { const n = 8; M.avec(mat(2 * i + 1, L + k * ETAGE, 2 * j + 1, -r * Math.PI / 2), () => { for (let a = 0; a < n; a++) M.boite(-.8, a * ETAGE / n + .1, .98 - (a + 1) * 1.96 / n, .8, (a + 1) * ETAGE / n, .98 - a * 1.96 / n + .05, X.planche, { fil: 0, c: gris(c), haut: gris(c * 1.2) }); for (const s of [-.82, .76]) M.quad(V(s, 0, .98), V(s, 0, .7), V(s, ETAGE, -.98), V(s, ETAGE - .3, -.98), X.poutre, [0, 0, .2, 1], gris(c)); }); }
export function tonneau(M, x, y, z, e = 1, couche = 0) { const h = .95 * e, r = .36 * e, f = (o) => { M.tube([V(0, 0, 0), V(0, h * .5, 0), V(0, h, 0)], [r * .82, r, r * .82], 10, X.planche, { c: [.72, .6, .5], bouts: 1 }); for (const q of [.14, .36, .64, .86]) { const rr = r * (.82 + .18 * Math.sin(q * Math.PI)) + .012; M.tube([V(0, h * q - .03, 0), V(0, h * q + .03, 0)], rr, 10, X.metal, { c: gris(.55) }); } }; M.avec(couche ? mat(x, y + r, z + h / 2, 0, 1, -Math.PI / 2) : mat(x, y, z), f); }
export function meuble(M, t, x, y, z, r, allume, c = .9) {
  const g = gris(c); M.avec(mat(x + .5, y, z + .5, r * Math.PI / 2), () => {
    if (t === 'comptoir') { M.boite(-.5, 0, -.28, .5, .95, .28, X.planche, { c: g.map(v => v * .8) }); M.boite(-.5, .95, -.38, .5, 1.04, .38, X.poutre, { fil: 0, c: g }); M.tube([V(0, 1.04, 0), V(0, 1.36, 0), V(0, 1.42, .18), V(0, 1.34, .22)], .045, 6, X.cuivre, { c: laiton }); M.boite(-.3, 1.04, .08, -.18, 1.2, .2, X.biere); M.boite(-.3, 1.2, .08, -.18, 1.25, .2, X.mousse); }
    if (t === 'lit') lit(M);
    if (t === 'table') { M.boite(-.48, .7, -.34, .48, .78, .34, X.planche, { fil: 0, c: g }); for (const a of [-.38, .38]) M.boite(a - .05, 0, -.26, a + .05, .7, .26, X.poutre, { c: g }); for (const s of [-.46, .46]) M.boite(-.45, .38, s - .09, .45, .44, s + .09, X.planche, { fil: 0, c: g }); M.boite(.1, .78, -.1, .2, .92, 0, X.biere); M.boite(.1, .92, -.1, .2, .96, 0, X.mousse); }
    if (t === 'lampadaire') { M.boite(-.13, 0, -.13, .13, .22, .13, X.metal, { c: gris(.6) }); M.tube([V(0, .2, 0), V(0, 2.5, 0)], .045, 6, X.metal, { c: gris(.5) }); M.boite(-.13, 2.5, -.13, .13, 2.82, .13, X.fenetre, { plein: 1, e: allume ? 3 : 0 }); M.tube([V(0, 2.82, 0), V(0, 3, 0)], [.2, .02], 4, X.metal, { c: gris(.5) }); }
  }); if (t === 'tonneau') tonneau(M, x + .5, y, z + .5);
}

// ---------------------------------------------------------------- décor
export function decor(M, m, o) {
  const y = m.terrain(o.x, o.z), e = o.e || 1, r = o.r || 0, ve = .86 + (Math.sin(o.x * 7 + o.z * 3) + 1) * .12;
  if (o.t === 'arbre') { const h = 2.1 * e; M.tube([V(o.x, y - .2, o.z), V(o.x + .1, y + h * .6, o.z), V(o.x, y + h * 1.3, o.z + .1)], [.26 * e, .17 * e, .09 * e], 6, X.poutre, { c: gris(.85), ech: 1 }); for (const [a, b, s, k] of [[0, .78, 3.7, 1.06], [.9, .62, 2.5, .92], [-.8, .7, 2.6, .98], [.1, 1.25, 2.6, 1.16]]) M.croix(o.x + Math.cos(r + k) * a * e, y + h * b, o.z + Math.sin(r + k * 2) * a * e, s * e, s * e * .92, X.feuillage, { r: r + k * 3, n: 2, c: gris(ve * k) }); }
  if (o.t === 'sapin') { M.tube([V(o.x, y - .2, o.z), V(o.x, y + 1.6 * e, o.z)], [.2 * e, .1 * e], 5, X.poutre, { c: gris(.7) }); M.croix(o.x, y + .45, o.z, 3.1 * e, 5.6 * e, X.sapin, { r, n: 3, c: gris(ve * 1.1) }); }
  if (o.t === 'buisson') M.croix(o.x, y - .12, o.z, 2 * e, 1.5 * e, X.buisson, { r, n: 3, c: gris(ve) });
  if (o.t === 'herbes') M.croix(o.x, y - .04, o.z, .9 * e, .62 * e, X.herbes, { r, c: gris(ve * 1.15) });
  if (o.t === 'rocher') { const n = 7, al = k => .75 + ((Math.sin(o.x * 12.9 + k * 78.2 + o.z * 4.1) * 437.5) % 1 + 1) % 1 * .45; const an = (h, rr, q) => Array.from({ length: n }, (_, a) => { const w = a / n * 6.283 + r; return V(o.x + Math.cos(w) * rr * al(a + q), y + h * (a % 2 ? .86 : 1), o.z + Math.sin(w) * rr * al(a + q)); }); const A = an(-.2, .62 * e, 0), Bb = an(.34 * e, .56 * e, 9), C = V(o.x + .06, y + .62 * e, o.z); for (let a = 0; a < n; a++) { const b = (a + 1) % n; M.quad(A[b], A[a], Bb[a], Bb[b], X.rocher, [0, 0, .4, .4], gris(.9)); M.quad(Bb[b], Bb[a], C, C, X.rocher, [0, 0, .4, .4], gris(1.1)); } }
  if (o.t === 'puits') { const n = 8; for (let a = 0; a < n; a++) { const w = (a + .5) / n * 6.283; M.avec(mat(o.x, y, o.z, -w), () => M.boite(.72, -.2, -.43, 1.02, .78, .43, X.pierre, { bas: .75 })); } M.quad(V(o.x - .8, y + .4, o.z + .8), V(o.x + .8, y + .4, o.z + .8), V(o.x + .8, y + .4, o.z - .8), V(o.x - .8, y + .4, o.z - .8), X.eau, [0, 0, .8, .8]); M.boite(o.x - 1, y + .7, o.z - .08, o.x - .84, y + 2.2, o.z + .08, X.poutre); M.boite(o.x + .84, y + .7, o.z - .08, o.x + 1, y + 2.2, o.z + .08, X.poutre); M.tube([V(o.x - 1, y + 1.9, o.z), V(o.x + 1, y + 1.9, o.z)], .09, 6, X.poutre); for (const s of [1, -1]) { const p = [V(o.x - 1.25, y + 2.05, o.z + s * .85), V(o.x + 1.25, y + 2.05, o.z + s * .85), V(o.x + 1.25, y + 2.75, o.z), V(o.x - 1.25, y + 2.75, o.z)]; s > 0 ? M.quad(...p, X.toit, [0, 1, 1.25, .45]) : M.quad(p[1], p[0], p[3], p[2], X.toit, [0, 1, 1.25, .45]); s < 0 ? M.quad(...p, X.planche, [0, 0, 1, .5], gris(.45)) : M.quad(p[1], p[0], p[3], p[2], X.planche, [0, 0, 1, .5], gris(.45)); } }
  if (o.t === 'lavoir') { const x0 = o.x - 2, x1 = o.x + 2, z0 = o.z - 1.4, z1 = o.z + 1.4; M.boite(x0, y - .5, z0, x1, y + .5, z0 + .3, X.pierre); M.boite(x0, y - .5, z1 - .3, x1, y + .5, z1, X.pierre); M.boite(x0, y - .5, z0, x0 + .3, y + .5, z1, X.pierre); M.boite(x1 - .3, y - .5, z0, x1, y + .5, z1, X.pierre); M.quad(V(x0, y + .36, z1), V(x1, y + .36, z1), V(x1, y + .36, z0), V(x0, y + .36, z0), X.eau, [0, 0, 2, 1.4]); for (const a of [x0 + .05, x1 - .2]) for (const b of [z0 + .05, z1 - .2]) M.boite(a, y + .5, b, a + .15, y + 2.3, b + .15, X.poutre); for (const s of [1, -1]) { const p = [V(x0 - .3, y + 2.2, o.z + s * 1.8), V(x1 + .3, y + 2.2, o.z + s * 1.8), V(x1 + .3, y + 3.3, o.z), V(x0 - .3, y + 3.3, o.z)]; s > 0 ? M.quad(...p, X.toit, [0, 1, 2.3, 0]) : M.quad(p[1], p[0], p[3], p[2], X.toit, [0, 1, 2.3, 0]); s < 0 ? M.quad(...p, X.planche, [0, 0, 2, 1], gris(.45)) : M.quad(p[1], p[0], p[3], p[2], X.planche, [0, 0, 2, 1], gris(.45)); } }
  if (o.t === 'pont') { const P = m.lieux.pont, n = 12; for (let a = 0; a < n; a++) { const xa = P.x0 + (P.x1 - P.x0) * a / n, xb = P.x0 + (P.x1 - P.x0) * (a + 1) / n, ya = m.pontY(xa + .001, P.z0 + 1), yb = m.pontY(xb - .001, P.z0 + 1), ch = x => { const t = (x - (P.x0 + P.x1) / 2) / 3.2; return Math.abs(t) < 1 ? -1.5 + Math.sqrt(1 - t * t) * 1.75 : -2.2; }; M.quad(V(xa, ya, P.z1), V(xb, yb, P.z1), V(xb, yb, P.z0), V(xa, ya, P.z0), X.pave, [xa / 2, 0, xb / 2, 1.7]); for (const [z, s] of [[P.z1, 1], [P.z0, 0]]) { const q = [V(xa, ch(xa), z), V(xb, ch(xb), z), V(xb, yb + .75, z), V(xa, ya + .75, z)], uv = [xa / 2, 0, xb / 2, 1]; s ? M.quad(...q, X.pierre, uv) : M.quad(q[1], q[0], q[3], q[2], X.pierre, uv); const zi = z + (s ? -.3 : .3), w = [V(xa, ya, zi), V(xb, yb, zi), V(xb, yb + .75, zi), V(xa, ya + .75, zi)]; s ? M.quad(w[1], w[0], w[3], w[2], X.pierre, [0, 0, .5, .4], gris(.85)) : M.quad(...w, X.pierre, [0, 0, .5, .4], gris(.85)); const a0 = Math.min(z, zi), a1 = Math.max(z, zi); M.quad(V(xa, ya + .75, a1), V(xb, yb + .75, a1), V(xb, yb + .75, a0), V(xa, ya + .75, a0), X.pierre, [0, 0, .5, .15], gris(1.15)); } M.quad(V(xa, ch(xa), P.z0), V(xb, ch(xb), P.z0), V(xb, ch(xb), P.z1), V(xa, ch(xa), P.z1), X.pierre, [0, 0, .5, 1.7], gris(.5)); } }
  if (o.t === 'poutres') M.avec(mat(o.x, y, o.z, r), () => { for (const [a, b, h, w, l] of [[0, 0, 0, .15, 2.6], [.42, .1, 0, -.1, 2.2], [.2, 0, .24, .5, 2.4]]) M.avec(mat(a, h + .02, b, w), () => M.boite(-.17, 0, -l / 2, .17, .22, l / 2, X.planche, { fil: 2, haut: [1.15, 1.1, 1] })); });
  if (o.t === 'bois') for (let a = 0; a < 4; a++) for (let b = 0; b < 4 - a; b++) M.tube([V(o.x - .25, y + .12 + a * .2, o.z - .4 + b * .23 + a * .115), V(o.x + .3, y + .12 + a * .2, o.z - .4 + b * .23 + a * .115)], .115, 6, X.planche, { c: [.95, .85, .75], bouts: 1 });
  if (o.t === 'auge') { M.boite(o.x - 1, y, o.z - .3, o.x + 1, y + .38, o.z + .3, X.planche, { fil: 0, sauf: 'h', c: gris(.75) }); M.boite(o.x - .92, y + .2, o.z - .22, o.x + .92, y + .28, o.z + .22, X.paille); }
  if (o.t === 'charrette') M.avec(mat(o.x, y, o.z, r), () => { M.boite(-.6, .55, -1, .6, .65, 1, X.planche, { fil: 2 }); M.boite(-.6, .65, -1, -.53, 1, 1, X.planche, { fil: 2 }); M.boite(.53, .65, -1, .6, 1, 1, X.planche, { fil: 2 }); M.boite(-.5, .65, -.9, .5, .92, .9, X.paille); for (const s of [-.72, .72]) M.avec(mat(s, .48, 0, 0, 1, 0, Math.PI / 2), () => { M.tube([V(0, -.05, 0), V(0, .05, 0)], .48, 12, X.poutre, { bouts: 1 }); M.tube([V(0, -.09, 0), V(0, .09, 0)], .09, 6, X.metal, { bouts: 1 }); }); for (const s of [-.35, .35]) M.boite(s - .04, .5, 1, s + .04, .58, 2.1, X.poutre, { fil: 2 }); });
  if (o.t === 'panneau') M.avec(mat(o.x, y, o.z, r), () => { for (const a of [-.62, .62]) M.boite(a - .06, 0, -.06, a + .06, 1.9, .06, X.poutre); M.boite(-.75, .9, -.03, .75, 1.75, .05, X.planche, { fil: 0 }); M.boite(-.85, 1.75, -.16, .85, 1.85, .18, X.toit); for (const [a, b, w, h, c] of [[-.5, 1.1, .4, .5, 1], [0, 1.2, .3, .42, .92], [.38, 1.05, .28, .4, 1]]) M.boite(a - w / 2 + .05, b, .05, a + w / 2, b + h, .07, X.neutre, { c: [1.15 * c, 1.1 * c, .9 * c] }); });
  if (o.t === 'banderole') { for (const s of [-2.4, 2.4]) M.boite(o.x + s - .07, y - .2, o.z - .07, o.x + s + .07, y + 3.3, o.z + .07, X.poutre); for (let a = 0; a < 8; a++) for (let b = 0; b < 2; b++) M.boite(o.x - 2.4 + a * .6, y + 2.5 + b * .3, o.z - .02, o.x - 1.8 + a * .6, y + 2.8 + b * .3, o.z + .02, X.neutre, { c: (a + b) % 2 ? [1.2, 1.2, 1.15] : [.13, .12, .14] }); }
}
export function caisse(M, x, y, z, e = .62, r = 0) { M.avec(mat(x, y, z, r), () => M.boite(-e / 2, 0, -e / 2, e / 2, e, e / 2, X.caisse, { plein: 1 })); }
/** la brasserie et le fumoir ont leur mobilier fixe */
export function brasserie(M, m, b) {
  const y = m.niveaux.get(cle(b.x >> 1, b.z >> 1)), x = b.x, z = b.z - 2.6; const P = [[.0, .42], [.62, .46], [1.05, .75], [1.12, 1.5], [.98, 1.85], [.5, 2.25], [.24, 2.5], [.2, 3.3]];
  M.tube(P.map(p => V(x, y + p[1], z)), P.map(p => p[0]), 12, X.cuivre, { tour: 2, c: [1.18, 1.05, 1] }); for (const h of [.78, 1.5]) M.tube([V(x, y + h, z), V(x, y + h + .1, z)], 1.15, 12, X.cuivre, { c: laiton, tour: 2 }); for (let a = 0; a < 4; a++) M.boite(x + Math.cos(a * 1.57 + .78) * .75 - .07, y, z + Math.sin(a * 1.57 + .78) * .75 - .07, x + Math.cos(a * 1.57 + .78) * .75 + .07, y + .7, z + Math.sin(a * 1.57 + .78) * .75 + .07, X.metal, { c: gris(.5) });
  M.tube([V(x + .15, y + 2.9, z), V(x + 1.2, y + 2.9, z), V(x + 1.6, y + 2.6, z), V(x + 1.6, y + 1.3, z)], .13, 8, X.cuivre); M.tube([V(x + 1.6, y, z), V(x + 1.6, y + 1.3, z)], .42, 10, X.cuivre, { bouts: 1, tour: 2 });
  M.tube([V(x - .9, y + .9, z + .6), V(x - 1.9, y + .9, z + .6), V(x - 2.35, y + .9, z + 1), V(x - 2.35, y + .95, b.z + 3.2), V(x - 2.35, y + .95, b.z + 4)], .14, 8, X.cuivre); M.quad(V(x - .35, y + 1, z + 1.13), V(x + .35, y + 1, z + 1.13), V(x + .35, y + 1.4, z + 1.05), V(x - .35, y + 1.4, z + 1.05), X.metal, [0, 0, .3, .2], gris(.5));
  for (const [a, c, h] of [[2.1, 1, 0], [2.1, 2, 0], [1.3, .6, 0], [2.1, 1.5, .9], [-1.9, -3.6, 0], [-1.1, -3.8, 0]]) tonneau(M, x + a, y + h, b.z + c, 1);
  M.boite(x + 1.9 - .5, y + .02, b.z + 3, x + 2.5, y + .5, b.z + 3.5, X.paille, { c: [.95, .9, .8] }); M.tube([V(x + .2, y + 4, b.z + 1), V(x + .2, y + 2.7, b.z + 1)], .015, 3, X.metal, { c: gris(.2) }); M.tube([V(x + .2, y + 2.5, b.z + 1), V(x + .2, y + 2.6, b.z + 1), V(x + .2, y + 2.72, b.z + 1)], [.02, .08, .04], 6, X.mousse, { c: [1, .85, .5], e: 1 });
  const ex = x - 3.1, ez = b.z + 4.2, h = y + 2.15; M.boite(ex - .03, h + .55, ez, ex + .03, h + .62, ez + 1, X.metal, { c: gris(.35) }); M.boite(ex - .03, h + .4, ez + .2, ex + .03, h + .56, ez + .24, X.metal, { c: gris(.35) }); M.boite(ex - .03, h + .4, ez + .8, ex + .03, h + .56, ez + .84, X.metal, { c: gris(.35) });
  M.quad(V(ex + .03, h - .3, ez + .9), V(ex + .03, h - .3, ez + .14), V(ex + .03, h + .42, ez + .14), V(ex + .03, h + .42, ez + .9), X.enseigne, [0, 1, 1, 0]); M.quad(V(ex - .03, h - .3, ez + .14), V(ex - .03, h - .3, ez + .9), V(ex - .03, h + .42, ez + .9), V(ex - .03, h + .42, ez + .14), X.enseigne, [0, 1, 1, 0]);
}
export function fumoir(M, m, a) { const x = a.x + 1, z = a.z + 1, y = m.niveaux.get(cle(a.x >> 1, a.z >> 1)); M.boite(x - 1.2, y, z - 1.7, x + 1.2, y + .3, z - .9, X.rocher, { c: gris(.4) }); M.boite(x - .8, y + .3, z - 1.6, x + .8, y + .5, z - 1, X.braise, { e: 1 }); M.boite(x - 1.8, y + 2.05, z + .9, x + 1.8, y + 2.15, z + 1, X.poutre, { fil: 0 }); cheminee(M, x, y + ETAGE + .7, z - .6, .42, 2.3); }
export function jambon(M, x, y, z, e = 1) { M.tube([V(x, y, z), V(x, y - .12 * e, z)], .018 * e, 4, X.neutre, { c: [.8, .75, .6] }); M.tube([V(x, y - .1 * e, z), V(x, y - .28 * e, z), V(x, y - .5 * e, z), V(x, y - .66 * e, z), V(x, y - .74 * e, z)], [.03 * e, .06 * e, .16 * e, .15 * e, .04 * e], 7, X.neutre, { c: [.78, .36, .24], bouts: 1 }); }
export function cheminee(M, x, y, z, r = .32, h = 1.5) { M.boite(x - r, y, z - r, x + r, y + h, z + r, X.pierre, { c: gris(.95) }); M.boite(x - r - .07, y + h, z - r - .07, x + r + .07, y + h + .12, z + r + .07, X.toit); }
export const PILES = {
  cuivre: M => { for (const [a, b] of [[-.3, .12], [0, .12], [.3, .12], [-.15, .36], [.15, .36]]) M.tube([V(a, b, -.5), V(a, b, .5)], .12, 7, X.cuivre, { bouts: 1 }); },
  bois: M => { for (let k = 0; k < 4; k++) for (let a = 0; a < 3; a++) M.boite(-.45 + a * .31, k * .13, -.7, -.17 + a * .31, k * .13 + .11, .7, X.planche, { fil: 2 }); },
  pierre: M => { for (const [a, b, c, e] of [[-.3, 0, -.2, .36], [.15, 0, -.25, .4], [-.1, 0, .25, .38], [.33, 0, .2, .3], [0, .34, 0, .34]]) M.boite(a - e / 2, b, c - e / 2, a + e / 2, b + e * .85, c + e / 2, X.pierre, { c: gris(1.05) }); },
  tuiles: M => { for (let k = 0; k < 4; k++) for (const a of [-.25, .25]) M.boite(a - .22, k * .13, -.35, a + .22, k * .13 + .1, .35, X.toit, { c: gris(k % 2 ? 1 : .85) }); },
  dreches: M => { M.tube([V(0, 0, 0), V(0, .25, 0), V(0, .6, 0)], [.75, .5, .08], 9, X.paille, { c: [.75, .52, .3], tour: 2 }); },
  jambons: M => { for (const [a, b] of [[-.25, 0], [.1, .1], [.3, -.2]]) M.avec(mat(a, .2, b, a * 5, 1, 1.4), () => jambon(M, 0, .4, 0, 1)); },
};

// ---------------------------------------------------------------- êtres vivants (parties séparées pour l'animation)
const un = f => { const M = new Maille(); f(M); return M.geo(); };
const ROSE = [1.12, .72, .72];
export const COCHON = {
  corps: () => un(M => { M.tube([V(0, .5, .52), V(0, .5, .38), V(0, .52, 0), V(0, .5, -.38), V(0, .5, -.5)], [.1, .26, .3, .27, .12], 8, X.neutre, { c: ROSE, bouts: 1, tour: 2 }); M.tube([V(0, .6, .5), V(.05, .68, .58), V(-.03, .7, .62)], .02, 4, X.neutre, { c: ROSE }); }),
  tete: () => un(M => { M.tube([V(0, 0, .1), V(0, 0, -.05), V(0, -.02, -.24), V(0, -.05, -.34)], [.16, .21, .14, .09], 8, X.neutre, { c: ROSE, tour: 2 }); M.tube([V(0, -.05, -.32), V(0, -.05, -.4)], .095, 8, X.neutre, { c: [1.1, .58, .6], bouts: 1 }); for (const s of [-1, 1]) { M.boite(s * .035 - .015, -.07, -.41, s * .035 + .015, -.03, -.4, X.neutre, { c: gris(.2) }); M.boite(s * .12 - .02, .05, -.2, s * .12 + .02, .09, -.17, X.neutre, { c: gris(.08) }); M.avec(mat(s * .12, .15, -.04, 0, 1, .5, -s * .5), () => M.quad(V(-.08, 0, 0), V(.08, 0, 0), V(.02, .17, -.04), V(-.02, .17, -.04), X.neutre, [0, 0, .2, .2], [1, .58, .6])); M.avec(mat(s * .12, .15, -.04, Math.PI, 1, -.5, s * .5), () => M.quad(V(-.08, 0, 0), V(.08, 0, 0), V(.02, .17, .04), V(-.02, .17, .04), X.neutre, [0, 0, .2, .2], [1, .58, .6])); } }),
  patte: () => un(M => { M.boite(-.06, -.3, -.06, .06, .04, .06, X.neutre, { c: ROSE }); M.boite(-.065, -.34, -.065, .065, -.28, .065, X.neutre, { c: [.5, .32, .3] }); }),
};
/** porko-citoyen debout ; tenue : {haut, bas, coiffe, jupe} */
export const CITOYEN = {
  corps: t => un(M => { M.tube([V(0, .78, 0), V(0, .95, 0), V(0, 1.2, 0), V(0, 1.36, 0)], [.24, .27, .23, .12], 8, X.neutre, { c: t.haut, bouts: 1, tour: 2 }); if (t.jupe) M.tube([V(0, .32, 0), V(0, .82, 0)], [.34, .24], 8, X.neutre, { c: t.bas, tour: 2 }); else M.tube([V(0, .68, 0), V(0, .84, 0)], .235, 8, X.neutre, { c: t.bas, bouts: 1 }); if (t.tablier) M.boite(-.15, .5, -.285, .15, 1.1, -.25, X.neutre, { c: [1.05, 1.02, .95] }); }),
  tete: t => un(M => { M.tube([V(0, -.02, 0), V(0, .1, 0), V(0, .26, 0), V(0, .36, 0)], [.12, .2, .2, .1], 8, X.neutre, { c: ROSE, bouts: 1, tour: 2 }); M.tube([V(0, .13, -.15), V(0, .12, -.27)], [.1, .085], 7, X.neutre, { c: [1.1, .58, .6], bouts: 1 }); for (const s of [-1, 1]) { M.boite(s * .03 - .013, .1, -.28, s * .03 + .013, .14, -.268, X.neutre, { c: gris(.2) }); M.boite(s * .09 - .022, .21, -.195, s * .09 + .022, .255, -.17, X.neutre, { c: gris(.06) }); M.avec(mat(s * .16, .28, 0, 0, 1, .3, -s * .7), () => { M.quad(V(-.07, 0, 0), V(.07, 0, 0), V(.02, .15, -.02), V(-.02, .15, -.02), X.neutre, [0, 0, .2, .2], [1, .58, .6]); M.quad(V(.07, 0, 0), V(-.07, 0, 0), V(-.02, .15, -.02), V(.02, .15, -.02), X.neutre, [0, 0, .2, .2], [1, .6, .6]); }); } if (t.coiffe === 'beret') { M.tube([V(0, .32, 0), V(.03, .4, 0), V(.05, .44, 0)], [.19, .25, .1], 8, X.neutre, { c: [.16, .16, .24], bouts: 1 }); } if (t.coiffe === 'casquette') { M.tube([V(0, .28, 0), V(0, .4, 0)], [.215, .16], 8, X.neutre, { c: t.bas, bouts: 1 }); M.boite(-.13, .28, -.36, .13, .31, -.12, X.neutre, { c: t.bas }); } if (t.coiffe === 'fichu') M.tube([V(0, .2, .05), V(0, .36, .03), V(0, .43, .03)], [.225, .2, .06], 8, X.neutre, { c: t.bas, bouts: 1 }); if (t.coiffe === 'paille') { M.tube([V(0, .31, 0), V(0, .33, 0)], [.4, .38], 9, X.paille, { bouts: 1 }); M.tube([V(0, .33, 0), V(0, .46, 0)], [.2, .16], 8, X.paille, { bouts: 1 }); } }),
  bras: t => un(M => { M.tube([V(0, 0, 0), V(0, -.38, 0)], [.07, .06], 6, X.neutre, { c: t.haut }); M.boite(-.055, -.5, -.06, .055, -.37, .06, X.neutre, { c: ROSE }); }),
  jambe: t => un(M => { M.tube([V(0, 0, 0), V(0, -.62, 0)], [.1, .075], 6, X.neutre, { c: t.jupe ? ROSE : t.bas }); M.boite(-.08, -.74, -.15, .08, -.6, .08, X.neutre, { c: [.28, .2, .16] }); }),
};
export const TENUES = [{ haut: [.35, .45, .75], bas: [.28, .28, .36], coiffe: 'beret' }, { haut: [1, .95, .85], bas: [.42, .32, .25], coiffe: 'paille' }, { haut: [.72, .28, .26], bas: [.3, .36, .56], coiffe: 'casquette' }, { haut: [.5, .62, .4], bas: [.7, .3, .32], coiffe: 'fichu', jupe: 1, tablier: 1 }, { haut: [.85, .8, .9], bas: [.36, .42, .68], coiffe: 'fichu', jupe: 1 }, { haut: [.95, .7, .3], bas: [.35, .3, .3], coiffe: null }, { haut: [.3, .5, .42], bas: [.5, .42, .32], coiffe: 'casquette' }];
const PEAU = [1.15, .82, .66], SWEAT = [.3, .66, .64];
/** Chad Mog Fuck en fantôme de course : la mâchoire d'abord */
export const CHAD = {
  corps: () => un(M => { M.boite(-.33, .8, -.17, .33, 1.42, .17, X.neutre, { c: SWEAT }); M.boite(-.24, .7, -.15, .24, .82, .15, X.neutre, { c: [.25, .25, .32] }); M.tube([V(0, 1.38, .06), V(0, 1.5, .08)], [.2, .14], 7, X.neutre, { c: SWEAT }); }),
  tete: () => un(M => { M.boite(-.15, .1, -.16, .15, .42, .14, X.neutre, { c: PEAU }); M.boite(-.2, -.05, -.2, .2, .13, .1, X.neutre, { c: PEAU }); M.boite(-.07, -.1, -.22, -.01, .02, -.15, X.neutre, { c: PEAU }); M.boite(.01, -.1, -.22, .07, .02, -.15, X.neutre, { c: PEAU }); M.boite(-.17, .36, -.18, .17, .52, .17, X.neutre, { c: [.22, .15, .11] }); M.boite(-.12, .26, -.17, -.03, .29, -.155, X.neutre, { c: gris(.1) }); M.boite(.03, .26, -.17, .12, .29, -.155, X.neutre, { c: gris(.1) }); M.boite(-.08, .07, -.21, .08, .09, -.2, X.neutre, { c: [.7, .35, .32] }); for (const s of [-1, 1]) M.boite(s * .19 - .05, .14, -.07, s * .19 + .05, .34, .07, X.neutre, { c: gris(.12) }); M.boite(-.2, .5, -.03, .2, .56, .03, X.neutre, { c: gris(.12) }); }),
  bras: () => un(M => { M.boite(-.1, -.4, -.1, .1, .04, .1, X.neutre, { c: SWEAT }); M.boite(-.07, -.55, -.08, .07, -.4, .08, X.neutre, { c: PEAU }); }),
  jambe: () => un(M => { M.boite(-.11, -.64, -.11, .11, 0, .11, X.neutre, { c: [.25, .25, .32] }); M.boite(-.11, -.76, -.2, .11, -.64, .11, X.neutre, { c: gris(1.1) }); }),
};

// ---------------------------------------------------------------- outil en main (repère caméra)
function main(M) {
  const P = [1.16, .71, .58], f = k => P.map(v => v * k), arc = (z, r, a0, a1, e) => { const l = []; for (let q = 0; q <= 4; q++) { const a = a0 + (a1 - a0) * q / 4; l.push(V(Math.cos(a) * r, Math.sin(a) * r, z + q * e)); } return l; };
  for (let k = 0; k < 4; k++) M.tube(arc(-.052 + k * .035, .037 + (k === 1 ? .003 : 0), .5, 4.3, -.001), [.02, .021, .02, .018, .013], 5, X.neutre, { c: f(1 - k * .035), bouts: 1 });           // doigts refermés sur le manche
  M.tube([V(.045, .012, -.07), V(.056, .0, -.01), V(.066, -.025, .07), V(.085, -.06, .15)], [.03, .046, .05, .036], 6, X.neutre, { c: f(1.02), bouts: 1 });                                         // dos de la main
  M.tube([V(.055, .02, .03), V(.03, .055, -.02), V(-.005, .05, -.065)], [.026, .021, .014], 5, X.neutre, { c: f(1.06), bouts: 1 });                                                                // pouce
  M.tube([V(.08, -.052, .13), V(.2, -.2, .5)], [.06, .1], 7, X.neutre, { c: [1, .95, .8], tour: 2, bouts: 1 }); M.tube([V(.077, -.05, .12), V(.09, -.064, .155)], [.064, .066], 7, X.neutre, { c: [1.1, 1.05, .9], bouts: 1 });
}
export const OUTILS = {
  truelle: () => un(M => { main(M); M.tube([V(0, .0, .09), V(0, .03, -.15)], .024, 6, X.poutre, { ech: 3 }); M.tube([V(0, .03, -.15), V(0, .075, -.2), V(0, .05, -.25)], .014, 5, X.metal); const a = V(0, .05, -.55), b = V(-.1, .05, -.24), c = V(.1, .05, -.24), t = .012; M.quad(b, c, a, a, X.metal, [0, 0, .5, .5], [1.1, 1.1, 1.2]); M.quad(c.clone().setY(.05 - t), b.clone().setY(.05 - t), a.clone().setY(.05 - t), a, X.metal, [0, 0, .5, .5], gris(.6)); M.quad(b.clone().setY(.05 - t), c.clone().setY(.05 - t), c, b, X.metal, [0, 0, .3, .1], gris(.8)); }),
  pelle: () => un(M => { main(M); M.tube([V(0, -.06, .3), V(0, .05, -.42)], .019, 6, X.planche, { ech: 2 }); M.avec(mat(0, .055, -.42, 0, 1, .18), () => { M.boite(-.085, -.01, -.2, .085, .008, 0, X.metal); M.quad(V(-.085, .008, -.2), V(.085, .008, -.2), V(.03, .008, -.27), V(-.03, .008, -.27), X.metal, [0, 0, .3, .2], gris(1.05)); M.boite(-.02, 0, -.06, .02, .03, .05, X.metal, { c: gris(.8) }); }); }),
  marteau: () => un(M => { main(M); M.tube([V(0, -.1, .06), V(0, .27, -.1)], .02, 6, X.poutre, { ech: 3 }); M.avec(mat(0, .27, -.1, 0, 1, -.4), () => { M.boite(-.026, -.026, -.08, .026, .028, .07, X.metal, { c: gris(1.1) }); M.boite(-.033, -.033, -.105, .033, .035, -.075, X.metal, { c: gris(.85) }); }); }),
  cle: () => un(M => { main(M); M.avec(mat(0, .0, 0, 0, 1, -.95), () => { M.boite(-.02, -.1, -.012, .02, .3, .012, X.metal, { c: gris(1.1) }); M.boite(-.055, .28, -.016, .055, .33, .016, X.metal, { c: gris(1.15) }); M.boite(-.055, .33, -.016, -.022, .4, .016, X.metal, { c: gris(1.15) }); M.boite(.022, .33, -.016, .055, .4, .016, X.metal, { c: gris(1.15) }); }); }),
  piece: () => un(M => { main(M); M.avec(mat(.0, .07, -.05, .9, .13, .5), () => { const pts = []; for (let q = 0; q <= 6; q++) { const t = q / 6, u = 1 - t; pts.push(V(-.5 * u * u, 0, -.5 * t * t)); } const o = { c: [2.1, 2, 1.9] }; M.tube(pts, .19, 8, X.cuivre, o); M.tube([V(-.5, 0, 0), V(-.41, 0, 0)], .26, 8, X.cuivre, { bouts: 1, ...o }); M.tube([V(0, 0, -.41), V(0, 0, -.5)], .26, 8, X.cuivre, { bouts: 1, ...o }); }); }),
};
/** forme d'une pièce pour l'aperçu et les icônes, dans un petit monde factice */
export function apercu(m, v) {
  const M = new Maille(), P = PIECES[v.t];
  if (v.t === 'pelle' && v.fond) { const y = m.terrain(v.x + .5, v.z + .5); M.boite(v.x + .03, y - .95, v.z + .03, v.x + .97, y + .03, v.z + .97, X.neutre); }
  else if (v.t === 'pelle') { const y = m.terrain(v.x + .5, v.z + .5) + .03; M.boite(v.x + .03, y - .05, v.z + .03, v.x + .97, y + .05, v.z + .97, X.neutre); }
  else if (P.reseau) tuyau(M, m, v);
  else if (P.bati === 'mur') mur(M, m, v.i + ',' + v.j + ',' + v.d + ',' + v.k, v, true);
  else if (P.bati === 'sol') M.boite(2 * v.i, v.L - .16, 2 * v.j, 2 * v.i + 2, v.L + .01, 2 * v.j + 2, X.pave);
  else if (P.bati === 'plancher') M.boite(2 * v.i, v.L + v.k * ETAGE - .12, 2 * v.j, 2 * v.i + 2, v.L + v.k * ETAGE, 2 * v.j + 2, X.planche);
  else if (P.bati === 'escalier') escalier(M, v.i, v.j, v.k, v.L, v.r);
  else if (P.bati === 'toit') { const y = v.L + v.k * ETAGE, x = 2 * v.i, z = 2 * v.j, T = [V(x, y, z + 2), V(x + 2, y, z + 2), V(x + 2, y + .9, z + 1), V(x, y + .9, z + 1)], S = [V(x + 2, y, z), V(x, y, z), T[3], T[2]]; M.quad(...T, X.toit, [0, 1, 1, .5]); M.quad(...S, X.toit, [0, 1, 1, .5]); }
  else if (P.machine) machineEntiere(M, v.t, 2 * v.i + 1, v.L, 2 * v.j + 1, v.r);
  else if (P.tapis) tapis(M, m, v, true);
  else if (P.champ === 'houblon') M.avec(mat(v.x + .5, v.y, v.z + .5), () => { M.boite(-.05, 0, -.05, .05, 2.4, .05, X.poutre); for (let k = 0; k < 3; k++) M.croix(0, .2 + k * .7, 0, .9, .9, X.feuillage, { r: k, n: 2, c: [.95, 1.25, .6] }); });
  else if (P.champ) M.avec(mat(v.x + .5, v.y, v.z + .5), () => { M.boite(-.47, -.03, -.47, .47, .05, .47, X.terre); M.croix(0, 0, 0, .9, .8, X.ble, { n: 2, r: .5 }); });
  else if (P.meuble) meuble(M, v.t, v.x, v.y, v.z, v.r);
  return M;
}
