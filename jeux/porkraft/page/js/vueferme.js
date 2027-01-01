// Affichage de la filière : machines animées, marchandises sur les tapis, champs, véhicules, tournées, tirs de jambon.
import * as THREE from './three.module.min.js';
import { Maille, mat } from './modeles.js';
import { objet, MOBILES, AXES, ENGINS, houblon, pousse } from './machines.js';
import { MACHINES, VEHICULES, VILLES, LOURD, FILIERE as F, DX, DZ } from './donnees.js';
import { cle } from './monde.js'; import { Chemins } from './vie.js';
const BIENS = ['cereales', 'houblon', 'dreches', 'fumier', 'mout', 'futs', 'viande', 'jambons', 'saucisses', 'paniers', 'cochon'], MAX = 420;
const vers = a => Math.atan2(Math.sin(a), Math.cos(a));

export class VueFerme {
  constructor(r) {
    this.r = r; this.biens = {}; this.nb = {}; for (const k of BIENS) { const M = new Maille(); objet(M, k); const me = this.biens[k] = new THREE.InstancedMesh(M.geo(), r.mObj, MAX); me.frustumCulled = false; me.count = 0; r.s.add(me); }
    const pied = g => { const me = new THREE.InstancedMesh(g, r.mObj, 700); me.frustumCulled = false; me.count = 0; r.s.add(me); return me; }; this.hMur = pied(houblon()); this.hPousse = pied(pousse()); this.gE = {}; this.gM = {}; this.vide();
  }
  vide() { for (const q of [this.mob, this.veh, this.vans]) for (const g of q?.values() || []) this.r.dyn.remove(g.g || g); this.mob = new Map(); this.veh = new Map(); this.vans = new Map(); this.vol = []; this.ch = null; this.pilote = null; }
  monte(J) { this.vide(); this.J = J; this.m = J.m; this.ch = new Chemins(this.m); this.pilote = null; for (const o of this.m.decors) if (o.t === 'depot') this.enseigne(o); this.plantes(); }
  enseigne(o) {
    const c = document.createElement('canvas'); c.width = 128; c.height = 40; const g = c.getContext('2d'); g.fillStyle = '#e9dcb4'; g.fillRect(0, 0, 128, 40); g.fillStyle = '#7d2c20'; g.fillRect(0, 0, 128, 5); g.fillRect(0, 35, 128, 5); g.fillStyle = '#2b1a10'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = '800 21px "Fira Sans Condensed","Arial Narrow",sans-serif'; g.fillText(o.nom || VILLES[o.ville].nom, 64, 21, 120);
    const t = new THREE.CanvasTexture(c); t.magFilter = THREE.NearestFilter; t.minFilter = THREE.LinearFilter; t.generateMipmaps = false; this.mEns = this.mEns || []; const ma = new THREE.MeshBasicMaterial({ map: t }); this.mEns.push(ma); const y = this.m.terrain(o.x, o.z); for (const s of [1, -1]) { const me = new THREE.Mesh(new THREE.PlaneGeometry(2.1, .68), ma); me.position.set(o.x + 2.1, y + 2.575, o.z + s * .06); me.rotation.y = s > 0 ? 0 : Math.PI; this.r.dyn.add(me); }
  }
  plantes() { const m = this.m; if (!m) return; this.hIdx = [...m.houblon.keys()].slice(0, 700).map(k => k.split(',').map(Number)); this.majHoublon(); }
  majHoublon() { const m = this.m; let a = 0, b = 0; for (const [x, z] of this.hIdx) { const mur = m.houblon.get(cle(x, z)) === 0, M = mat(x + .5, m.terrain(x + .5, z + .5) - .05, z + .5, (x * 7 + z * 3) % 6, .92 + (x * 5 + z) % 4 * .04); mur ? this.hMur.setMatrixAt(a++, M) : this.hPousse.setMatrixAt(b++, M); } this.hMur.count = a; this.hPousse.count = b; this.hMur.instanceMatrix.needsUpdate = this.hPousse.instanceMatrix.needsUpdate = true; }
  pose(k, x, y, z, a = 0, e = 1, rx = 0, rz = 0) { const n = this.nb[k] || 0; if (n >= MAX) return; this.biens[k].setMatrixAt(n, mat(x, y, z, a, e, rx, rz)); this.nb[k] = n + 1; }
  // ---------------------------------------------------------------- véhicules
  engin(t) { const E = ENGINS[t], G = this.gE[t] || (this.gE[t] = { c: E.corps(), r: E.roue() }), g = new THREE.Group(), c = new THREE.Mesh(G.c, this.r.mObj); g.rotation.order = 'YXZ'; g.add(c); g.R = E.roues.map(([x, y, z, r, dir, l]) => { const p = new THREE.Group(), w = new THREE.Mesh(G.r, this.r.mObj); p.position.set(x, y, z); w.scale.set(l, r, r); p.add(w); g.add(p); return { p, w, r, dir }; }); g.t = t; this.r.dyn.add(g); return g; }
  roule(g, d, dir) { for (const q of g.R) { q.w.rotation.x -= d / q.r; if (q.dir) q.p.rotation.y = -dir * .45; } }
  charge(g, liste) { const [px, py, pz, l, L] = ENGINS[g.t].plateau; g.updateMatrix(); const nx = Math.max(2, Math.round(l / .42)), nz = Math.max(2, Math.round(L / .46)), v = new THREE.Vector3(); liste.slice(0, nx * nz * 2).forEach((r, k) => { const c = k % (nx * nz), e = k / (nx * nz) | 0; v.set(px + (c % nx + .5) / nx * l - l / 2, py + e * .34, pz + ((c / nx | 0) + .5) / nz * L - L / 2).applyMatrix4(g.matrix); this.pose(r, v.x, v.y, v.z, g.rotation.y + (k * 7 % 5) * .1, 1); }); }
  // ---------------------------------------------------------------- image
  tir({ M, a, r }) { const m = this.m, x = 2 * M.i + 1, z = 2 * M.j + 1, y = m.yMachine(M.i, M.j) + 2; M.anim = 0; this.vol.push({ r, x, y, z, a, t: 0, d: 1.1 + Math.hypot(a.x - x, a.z - z) / 34, ya: (m.niveaux.get(a.id) ?? m.terrain(a.x, a.z)) + 1.6 }); }
  decolle(M) { M.vol = 0; }
  image(dt, frac) {
    const J = this.J, m = this.m, r = this.r, j = J.j, p = J.p; this.nb = {};
    // champs
    if (m.plants) { m.plants = false; r.plantes(); this.plantes(); }
    // machines mobiles
    for (const [M, g] of this.mob) if (m.machines.get(cle(M.i, M.j)) !== M) { r.dyn.remove(g); this.mob.delete(M); }
    this.tf = (this.tf || 0) + dt; const fume = this.tf > .3; if (fume) this.tf = 0;
    for (const M of m.machines.values()) {
      const x = 2 * M.i + 1, z = 2 * M.j + 1, y = m.yMachine(M.i, M.j), a = M.r * Math.PI / 2, loin = Math.hypot(x - p.x, z - p.z);
      if (MOBILES[M.t]) { let g = this.mob.get(M); if (!g) { g = new THREE.Mesh(this.gM[M.t] || (this.gM[M.t] = MOBILES[M.t]()), r.mObj); g.rotation.order = 'YXZ'; g.rotation.y = a; this.mob.set(M, g); r.dyn.add(g); } const A = AXES[M.t]; g.position.set(x, y + A[1], z);
        if (M.t === 'moissonneur' && M.vise) { const c = Math.atan2(M.vise[0] + .5 - x, M.vise[1] + .5 - z); g.rotation.y += vers(c - g.rotation.y) * Math.min(1, dt * 9); }
        if (M.t === 'catapulte') { M.anim = Math.min(1, (M.anim ?? 1) + dt / .9); const q = M.anim; g.rotation.x = q < .12 ? .8 - q / .12 * 2.3 : -1.5 + Math.min(1, (q - .12) / .7) * 2.3; if (q >= .85) { const s = Object.keys(M.ent).find(k => M.ent[k] >= 1); if (s) this.pose(s, x + Math.sin(a) * .8, y + .78, z + Math.cos(a) * .8, a); } }
        if (M.t === 'fusee') { g.rotation.x = 0; g.visible = M.vol === undefined || M.vol < 14; if (M.vol !== undefined) { M.vol += dt; const h = M.vol < 1.6 ? 0 : (M.vol - 1.6) ** 2 * 2.2; g.position.y += h; g.position.x += M.vol < 1.6 ? Math.sin(M.vol * 70) * .03 : 0; if (M.vol < 12) r.jette(x, g.position.y + .2, z, 5, { v: 4, haut: -.5, g: h < 2 ? 1 : 0, zone: .5, ecart: 1, e: .3, grandit: .3, duree: 2.2, c: M.vol % .2 < .1 ? [1, .6, .25] : [.95, .9, .88] }); if (M.vol > 22) M.vol = undefined; } } }
      if (fume && M.marche && loin < 55) { if (M.t === 'chaudron') r.jette(x, y + 2.1, z, 2, { v: .7, haut: 1, g: -.1, duree: 2, e: .2, grandit: .1, c: [.95, .95, .98] }); if (M.t === 'sechoir') r.jette(x + Math.cos(a) * .4 - Math.sin(a) * .3, y + 3, z - Math.sin(a) * .4 - Math.cos(a) * .3, 2, { v: .7, haut: 1, g: -.15, duree: 3, e: .22, grandit: .14, c: [.72, .7, .72] }); if (M.t === 'fermenteur') r.jette(x, y + 2.9, z, 1, { v: .4, haut: 1, g: 0, duree: .9, e: .1, c: [1, .95, .8] }); if (M.t === 'hachoir' || M.t === 'emballeuse') r.jette(x, y + 1.4, z, 1, { v: 1, duree: .5, e: .05, c: [1, .85, .6] }); }
      if (loin < 40) { if (M.t === 'quai') { const l = []; for (const k in M.ent) for (let q = 0; q < M.ent[k] && l.length < 16; q++) l.push(k); l.forEach((k, q) => this.pose(k, x - .6 + q % 4 * .4, y + .7 + (q >> 3) * .35, z - .25 + ((q >> 2) & 1) * .5, q)); } else if (M.t === 'auge' && (M.ent.dreches || M.ent.cereales)) { const n = Math.min(4, Math.ceil(((M.ent.dreches || 0) + (M.ent.cereales || 0)) / 6)); for (let q = 0; q < n; q++) { const u = -.6 + q * .4; this.pose('dreches', x + Math.cos(a) * u, y + .22, z - Math.sin(a) * u, q); } } else if (M.t === 'billot' && M.lots.length) this.pose('cochon', x, y + 1, z, a + Math.PI / 2, .85, 0, 1.3); }
    }
    // tapis : on avance entre deux tics pour rester fluide
    const av = F.vitesseTapis * frac; for (const T of m.tapis.values()) { if (!T.it.length || Math.abs(T.x - p.x) + Math.abs(T.z - p.z) > 90) continue; for (const q of T.it) { const u = Math.min(1, q.p + (q.va ? av : 0)) - .5, x = T.x + .5 + DX[T.r] * u, z = T.z + .5 + DZ[T.r] * u; this.pose(q.r, x, m.ySol(x, z) + .36, z, -T.r * Math.PI / 2); } }
    // véhicules
    for (const c of j.vehicules) { let g = this.veh.get(c); if (!g) { g = this.engin(c.t); this.veh.set(c, g); } g.position.set(c.x, c.y + (c.trou && Math.abs(c.v) > 1 ? Math.random() * .06 : 0), c.z); g.rotation.set(c.tang || 0, c.a, J.veh === c ? -(c.dir || 0) * Math.min(1, Math.abs(c.v) / 9) * .09 : 0); this.roule(g, (c.v || 0) * dt, c.dir || 0); }
    const pr = j.vehicules.filter(c => Math.hypot(c.x - p.x, c.z - p.z) < 12).sort((a, b) => VEHICULES[b.t].soute - VEHICULES[a.t].soute)[0]; if (pr) { const l = []; for (const k of BIENS) if (k !== 'cochon' && j.stock[k] >= 1) { const n = Math.ceil(j.creatif ? 2 : j.stock[k] / (LOURD.has(k) ? 2 : 12)); for (let q = 0; q < n && l.length < 40; q++) l.push(k); } this.charge(this.veh.get(pr), l); }
    if (J.veh && ENGINS[J.veh.t].siege) { const g = this.pilote || (this.pilote = r.etre('citoyen', 0)), s = ENGINS[J.veh.t].siege, v = new THREE.Vector3(s[0], s[1], s[2]), c = this.veh.get(J.veh); c.updateMatrix(); v.applyMatrix4(c.matrix); g.visible = true; g.position.copy(v); g.rotation.y = J.veh.a; g.P.j[0].rotation.x = g.P.j[1].rotation.x = 1.25; g.P.b[0].rotation.x = g.P.b[1].rotation.x = 1.15; } else if (this.pilote) this.pilote.visible = false;
    // tournées du quai
    for (const M of m.machines.values()) { if (M.t !== 'quai') continue; let V = this.vans.get(M); const P = M.phase || 'attend'; if (P === 'attend') { if (V) V.g.visible = false; continue; } if (!V) { V = { g: this.engin('camionnette'), d: 0 }; this.vans.set(M, V); } if (!V.l || V.v !== m.version) { V.v = m.version; const f = M.r * Math.PI / 2, qx = 2 * M.i + 1 + Math.sin(f) * 2.6, qz = 2 * M.j + 1 + Math.cos(f) * 2.6; let b = null; for (const k in VILLES) { const e = VILLES[k], d = Math.hypot(e.x - qx, e.z - qz); if (!b || d < b[1]) b = [e, d]; } const ro = this.ch.route(b[0].x, b[0].z, qx, qz); V.l = ro ? [[b[0].x, b[0].z], ...ro] : [[qx + Math.sin(f) * 30, qz + Math.cos(f) * 30], [qx, qz]]; }
      const u = Math.min(1, ((M.t0 || 0) + frac) / 9), k = (P === 'vient' ? 1 - (1 - u) ** 2 : 1 - u * u) * (V.l.length - 1), i = Math.min(V.l.length - 2, Math.floor(k)), A = V.l[i], B = V.l[i + 1] || A, q = k - i, x = A[0] + (B[0] - A[0]) * q, z = A[1] + (B[1] - A[1]) * q, g = V.g, dx = x - g.position.x, dz = z - g.position.z, d = Math.hypot(dx, dz); if (!g.visible || d > 8) g.position.set(x, 0, z); else { g.position.x += dx * Math.min(1, dt * 9); g.position.z += dz * Math.min(1, dt * 9); if (d > .05) g.rotation.y += vers(Math.atan2(-dx, -dz) - g.rotation.y) * Math.min(1, dt * 7); } g.visible = true; g.position.y = m.appui(g.position.x, g.position.z, (g.position.y || m.terrain(x, z)) + .5, 1); this.roule(g, d * .2, 0); if (P === 'part') this.charge(g, ['jambons', 'futs', 'viande', 'futs', 'saucisses', 'paniers', 'jambons', 'futs']); }
    // charcuterie volante
    this.vol = this.vol.filter(v => { v.t += dt / v.d; if (v.t >= 1) { r.jette(v.a.x, v.ya + .5, v.a.z, 14, { v: 3, e: .08, c: [1, .7, .5] }); J.arriveTir?.(v); return false; } const x = v.x + (v.a.x - v.x) * v.t, z = v.z + (v.a.z - v.z) * v.t, y = v.y + (v.ya - v.y) * v.t + 4 * v.t * (1 - v.t) * (5 + v.d * 2.5); this.pose(v.r, x, y, z, v.t * 6, 1.4, v.t * 15); return true; });
    for (const k of BIENS) { const me = this.biens[k]; me.count = this.nb[k] || 0; if (me.count) me.instanceMatrix.needsUpdate = true; }
    if (this.mEns) { const q = Math.max(.3, r.jour ?? 1); for (const t of this.mEns) t.color.setScalar(q); }
  }
}
void MACHINES;
