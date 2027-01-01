// Le Guichet Zéro, sans fin : plan, collisions et lumière d'un morceau de 8 m, calculés depuis le seul numéro de relevé.
// Aucun affichage ici : le même fichier sert à la page, au calcul en arrière-plan (ouvrier.js) et aux essais (outils/essai.mjs).
// Trame : 20 cm (celle des groins). Un morceau = 40 × 40 cases ; les cloisons suivent des nœuds espacés de 2 m.
export const PAS = .2, CASES = 40, COTE = 8, HAUT = 2.5, LMAX = 2.2;
const DX = [1, 0, -1, 0], DZ = [0, -1, 0, 1];      // est, nord, ouest, sud : l'ordre des quarts de tour autour de y
const mod = (a, n) => ((a % n) + n) % n;

export class Monde {
  constructor(graine = 1) { this.g = graine | 0; this.plans = new Map(); this.directs = new Map() }

  // --- hasard : toujours le même pour le même endroit
  h(x, z, k = 0) { let a = Math.imul(x | 0, 374761393) ^ Math.imul(z | 0, 668265263) ^ Math.imul(k + this.g * 31 | 0, 1274126177); a = Math.imul(a ^ a >>> 15, 2246822519); a = Math.imul(a ^ a >>> 13, 3266489917); return ((a ^ a >>> 16) >>> 0) / 4294967296 }
  doux(x, z, k) { const i = Math.floor(x), j = Math.floor(z), f = x - i, g = z - j, u = f * f * (3 - 2 * f), v = g * g * (3 - 2 * g), a = this.h(i, j, k), b = this.h(i + 1, j, k), c = this.h(i, j + 1, k), d = this.h(i + 1, j + 1, k); return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v }
  zone(x, z) { return .7 * this.doux(x / 34, z / 34, 11) + .3 * this.doux(x / 13, z / 13, 12) }      // du hall vide au dédale
  eau(x, z) { return .6 * this.doux(x / 19, z / 19, 21) + .4 * this.doux(x / 7, z / 7, 22) }
  panne(x, z) { const d = Math.hypot(x - 4, z - 4); return d < 26 ? 0 : this.doux(x / 30, z / 30, 31) }      // les coins où presque tout est éteint ; jamais au départ

  // --- ce qu'un morceau a de particulier : guichet, porte, passage
  trait(cx, cz) {
    if (cx === 0 && cz === 0) return { t: 'guichet', v: 0, j: 1, s: 1 };
    if (Math.abs(cx) < 2 && Math.abs(cz) < 2) return null;
    const r = this.h(cx, cz, 41), v = +(this.h(cx, cz, 42) < .5), j = this.h(cx, cz, 43) < .5 ? 1 : 2, s = this.h(cx, cz, 44) < .5 ? 1 : -1;
    return r < .15 ? { t: 'guichet', v, j, s } : r < .205 ? { t: 'porte', v, j, s } : r < .52 ? { t: 'passage', v, j, s } : null;
  }
  // une arête du plan : v = 0 le long de x, du nœud (i, j) au suivant ; v = 1 le long de z
  arete(v, i, j) {
    const cx = i >> 2, cz = j >> 2, f = this.trait(cx, cz);
    if (f) {      // dans le repère du trait : a le long de la cloison, b en travers
      const a = f.v ? j & 3 : i & 3, b = f.v ? i & 3 : j & 3, long = v === f.v, boite = f.t !== 'passage', fond = f.j - f.s;
      if (long && a < 3 && (b === f.j || (boite && b === fond))) return true;
      if (!long && boite && b === Math.min(f.j, fond) && (a === 0 || a === 3)) return true;
      if (!long && (a === 1 || a === 2)) return false;      // rien ne vient buter dans l'ouverture
      if (long && a < 3 && b === f.j + f.s) return false;      // et on laisse de la place devant
    } else if (Math.abs(cx) < 2 && Math.abs(cz) < 2 && Math.hypot(i - 1.5, j - 2.5) < 3.2) return false;
    for (let k = 0; k < 4; k++) {
      const a = v ? i : i - k, b = v ? j - k : j, z = this.zone(a * 2, b * 2), p = z < .38 ? .06 : z < .64 ? .20 : .34;
      if (this.h(a, b, 51 + v) < p * .56 && 1 + Math.floor(this.h(a, b, 53 + v) ** 1.3 * 4) > k) return true;
    }
    return false;
  }
  noeud(i, j) { return [this.arete(0, i, j), this.arete(1, i, j - 1), this.arete(0, i - 1, j), this.arete(1, i, j)] }      // est, nord, ouest, sud
  forme(i, j) { const c = this.noeud(i, j), n = c[0] + c[1] + c[2] + c[3]; if (!n) return { k: this.pilier(i, j) ? 'pilier' : 'vide' }; if (n === 1) return { k: 'bout', d: c.indexOf(true) }; if (n === 2) for (let d = 0; d < 4; d++) if (c[d] && c[(d + 1) & 3]) return { k: 'angle', d }; return { k: 'droit' } }
  pilier(i, j) { if (Math.hypot(i - 1.5, j - 3) < 2.6) return false; const f = this.trait(i >> 2, j >> 2); return !f && this.h(i, j, 61) < (this.zone(i * 2, j * 2) < .40 ? .42 : .10) }

  // --- un pavé lumineux par module de plafond de 4 m, au plus
  neon(a, b) {
    const x = a * 4 + 1, z = b * 4 + 1, r = this.h(a, b, 71), p = this.panne(x, z); let vide = this.h(a, b, 72) < .70 || (a === 0 && b === 0) || (a === 0 && b === 1);
    const cx = a >> 1, cz = b >> 1, f = this.trait(cx, cz); let cache = false;
    if (f && f.t !== 'passage') { const u = f.v ? z - cz * 8 : x - cx * 8, w = f.v ? x - cx * 8 : z + .33 - cz * 8, lo = Math.min(f.j, f.j - f.s) * 2; cache = u > 0 && u < 6 && w > lo && w < lo + 2 }
    if (!vide) return { vide: false }; const depart = Math.hypot(x, z) < 12;
    let etat = cache ? (f.t === 'guichet' ? 1 : 0) : depart ? 1 : p > .66 ? +(r < .10) : r < .09 ? 0 : 1, cli = etat && !depart && this.h(a, b, 73) < (p > .5 ? .30 : .075) ? 1 + +(this.h(a, b, 74) < .5) : 0;
    return { vide: true, x, z: z + 1 / 3, etat, cli };
  }

  // --- le plan d'un morceau : cases pleines, pièces à poser, choses à toucher
  plan(cx, cz) {
    const cle = cx + ',' + cz, deja = this.plans.get(cle); if (deja) return deja;
    const X = cx * COTE, Z = cz * COTE, sol = new Uint8Array(CASES * CASES), P = [], C = [], i0 = cx * 4, j0 = cz * 4, f = this.trait(cx, cz), pose = (n, x, z, r = 0, y = 0, v = 0) => P.push([n, x, y, z, r, v]);
    const plein = (x, z, c = 1) => { if (x >= 0 && z >= 0 && x < CASES && z < CASES) sol[z * CASES + x] = c };
    // cases : chaque arête qui touche ce morceau, chaque pilier
    for (let j = 0; j < 4; j++) for (let i = 0; i < 4; i++) for (const v of [0, 1]) if (this.arete(v, i0 + i, j0 + j)) for (let k = 0; k <= 10; k++) plein(i * 10 + (v ? 0 : k), j * 10 + (v ? k : 0));
    for (let k = 0; k < 4; k++) { if (this.arete(0, i0 - 1, j0 + k)) plein(0, k * 10); if (this.arete(1, i0 + k, j0 - 1)) plein(k * 10, 0) }
    for (let j = 0; j <= 4; j++) for (let i = 0; i <= 4; i++) if (this.forme(i0 + i, j0 + j).k === 'pilier') for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) plein(i * 10 + a, j * 10 + b);
    // sol et plafond
    for (let b = 0; b < 4; b++) for (let a = 0; a < 4; a++) { const x = X + a * 2 + 1, z = Z + b * 2 + 1, e = this.eau(x, z) + .12 * (this.h(x, z, 81) - .5); pose(e > .66 ? 'moquette-trempee' : e > .40 ? 'moquette-humide' : 'moquette', x, z, Math.floor(this.h(x, z, 82) * 4)) }
    const neons = []; for (let b = 0; b < 2; b++) for (let a = 0; a < 2; a++) { const A = cx * 2 + a, B = cz * 2 + b, n = this.neon(A, B), x = A * 4 + 1, z = B * 4 + 1; if (n.vide) { pose('faux-plafond-vide-neon', x, z, 0, HAUT); pose(n.etat ? 'neon-allume' : 'neon-eteint', n.x, n.z, 0, HAUT - .0015, n.cli); if (n.etat) neons.push(n) } else pose(this.eau(x, z) > .52 ? 'faux-plafond-taches' : 'faux-plafond', x, z, Math.floor(this.h(A, B, 75) * 2) * 2, HAUT) }
    // cloisons : chaque arête est faite de deux moitiés de 1 m, que les bouts, les angles et les ouvertures peuvent prendre
    const humide = (x, z) => this.eau(x, z) + .25 * (this.h(x * 2, z * 2, 83) - .5) > .56, vers = (x, z) => Math.floor(this.h(x * 2, z * 2, 84) * 2) * 2;
    const prise = (v, a, b, moitie) => { const q = this.trait(a >> 2, b >> 2); if (!q || q.v !== v) return false; const u = v ? b & 3 : a & 3, w = v ? a & 3 : b & 3; return w === q.j && u < 3 && [1, 2, 3].includes(u * 2 + moitie) };
    for (let j = 0; j < 4; j++) for (let i = 0; i < 4; i++) {
      const a = i0 + i, b = j0 + j, n = this.forme(a, b), x = a * 2, z = b * 2;
      if (n.k === 'pilier') pose('pilier-groins', x, z, Math.floor(this.h(a, b, 62) * 4)); else if (n.k === 'bout') pose('cloison-groins-bout', x + DX[n.d] * .5, z + DZ[n.d] * .5, (n.d + 2) & 3); else if (n.k === 'angle') pose('cloison-groins-angle', x, z, n.d);
      for (const v of [0, 1]) if (this.arete(v, a, b)) {
        const d = v ? 3 : 0, m = v ? this.forme(a, b + 1) : this.forme(a + 1, b), dx = v ? 0 : 1, dz = v ? 1 : 0, L = !(n.k === 'bout' || n.k === 'angle' || prise(v, a, b, 0)), M = !(m.k === 'bout' || m.k === 'angle' || prise(v, a, b, 1)), cxm = x + dx, czm = z + dz;
        if (L && M) pose(humide(cxm, czm) ? 'cloison-groins-humide' : 'cloison-groins', cxm, czm, (v + vers(cxm, czm)) & 3); else if (L) pose('cloison-groins-courte', x + dx * .5, z + dz * .5, (v + vers(cxm, czm)) & 3); else if (M) pose('cloison-groins-courte', x + dx * 1.5, z + dz * 1.5, (v + vers(cxm, czm)) & 3);
      }
    }
    // le trait : x le long de la cloison, devant = sens s
    if (f) {
      const u0 = (f.v ? Z : X), w0 = (f.v ? X : Z) + f.j * 2, xy = (u, w) => f.v ? [w0 + w * f.s, u0 + u] : [u0 + u, w0 + w * f.s], rot = f.v ? (f.s > 0 ? 1 : 3) : (f.s > 0 ? 0 : 2), cell = (c, lo = 10, hi = 15) => { for (let k = lo; k <= hi; k++) f.v ? plein(f.j * 10, k, c) : plein(k, f.j * 10, c) }, [x, z] = xy(2.5, 0), r = k => this.h(cx, cz, 90 + k), loc = (lx, lz) => { const c = [[1, 0, 0, 1], [0, 1, -1, 0], [-1, 0, 0, -1], [0, -1, 1, 0]][rot]; return [x + lx * c[0] + lz * c[1], z + lx * c[2] + lz * c[3]] };
      const obj = (n, lx, y, lz, a = 0, v = 0) => { const [px, pz] = loc(lx, lz); pose(n, px, pz, rot + a, y, v); return [px, pz] };
      if (f.t === 'guichet') {
        cell(2); pose('guichet-zero', x, z, rot); const g = { k: 'guichet', id: cle + ':g', x, z, rot, y: 1.1 }; C.push(g); const [mx, mz] = obj('machine-a-jetons-vide', -.36, 1.0025, .04); g.m = [mx, mz]; g.j = loc(-.36, .135); g.b = loc(.34, .06); g.devant = loc(0, .8);
        if (r(1) < .75 || !cx && !cz) obj('pile-de-jetons', .14, 1.0025, .05, r(2)); if (r(3) < .34 && (cx || cz)) { const [px, pz] = loc(-.02, .12); C.push({ k: 'bordereau', id: cle + ':p', x: px, z: pz, y: 1.004, rot: rot + r(4) - .5 }) }
        if (r(5) < .55 && (cx || cz)) { const n = r(6) < .5 ? 2 : 3; for (let k = 0; k < n; k++) for (const e of [-1, 1]) { const lx = e * .62, lz = .75 + k * .0; if (k === 0) { const q = loc(lx, .72), t = loc(lx, 2.72); pose('potelet-de-file', q[0], q[1], rot); pose('potelet-de-file', t[0], t[1], rot); const s = loc(lx, 1.72); pose('sangle-de-file', s[0], s[1], rot + 1); C.push({ k: 'obstacle', x: q[0], z: q[1], r: .13 }, { k: 'obstacle', x: t[0], z: t[1], r: .13 }, { k: 'sangle', a: q, b: t }) } } }
      } else {
        pose('cloison-groins-passage', x, z, rot);
        if (f.t === 'passage') cell(0); else { cell(3); pose('huisserie-de-bureau', x, z, rot); const [gx, gz] = loc(-.5365, .018); C.push({ k: 'porte', id: cle + ':d', x, z, rot, y: 1.05, gond: [gx, gz], devant: loc(0, 1.1), fond: loc(0, -1.85) }); if (r(1) < .7) { const e = r(2) < .5 ? -1 : 1, q = loc(e * 1.02, .42); pose('caisse-bleue', q[0], q[1], rot + (r(3) - .5) * .25); C.push({ k: 'obstacle', x: q[0], z: q[1], r: .24 }) } }
      }
    }
    // ce qui traîne : bouteilles vides, seaux sous les fuites, téléphone, papiers
    const libre = (x, z, m = 2) => { const a = Math.round((x - X) / PAS), b = Math.round((z - Z) / PAS); for (let i = -m; i <= m; i++) for (let j = -m; j <= m; j++) { const p = a + i, q = b + j; if (p < 0 || q < 0 || p >= CASES || q >= CASES || sol[q * CASES + p]) return false } return !(f && f.t !== 'passage' && this.dedans(f, x - X, z - Z)) };
    for (let k = 0; k < 3; k++) { const x = X + .6 + this.h(cx, cz, 110 + k) * 6.8, z = Z + .6 + this.h(cx, cz, 120 + k) * 6.8, r = this.h(cx, cz, 130 + k), t = this.h(cx, cz, 140 + k); if (!libre(x, z)) continue; if (k === 0 && r < .30) C.push({ k: 'bouteille', id: cle + ':b', x, z, y: 0, rot: t * 4, couchee: t < .45 }); else if (k === 1 && r < .30 && this.eau(x, z) > .5) { pose('seau-de-zinc', x, z, t * 4); C.push({ k: 'seau', id: cle + ':s', x, z, y: .3, r: .2 }) } else if (k === 2 && r < .07) C.push({ k: 'bordereau', id: cle + ':q', x, z, y: .004, rot: t * 4 }) }
    if (this.h(cx, cz, 150) < .085 && (cx || cz)) tel: for (let k = 0; k < 24; k++) { const a = Math.floor(this.h(cx, cz, 160 + k) * 4), b = Math.floor(this.h(cx, cz, 190 + k) * 4), v = k & 1; if (!this.arete(v, i0 + a, j0 + b) || (f && (v === f.v || f.t !== 'passage'))) continue; const s = this.h(cx, cz, 220 + k) < .5 ? 1 : -1, x = X + a * 2 + (v ? .1 * s : 1), z = Z + b * 2 + (v ? 1 : .1 * s), dx = v ? s : 0, dz = v ? 0 : s; if (!libre(x + dx * .5, z + dz * .5, 1)) continue; const r = v ? (s > 0 ? 1 : 3) : (s > 0 ? 0 : 2); pose('telephone-debranche', x, z, r, 1.28); C.push({ k: 'telephone', id: cle + ':t', x: x + dx * .1, z: z + dz * .1, y: 1.42, rot: r, devant: [x + dx * .7, z + dz * .7] }); break tel }
    if (!cx && !cz) { C.push({ k: 'bouteille', id: cle + ':b0', x: 5.3, z: 5.25, y: 0, rot: 2.2, couchee: true }) }
    const o = { cx, cz, sol, P, C, neons, f }; this.plans.set(cle, o); return o;
  }
  dedans(f, x, z) { const u = f.v ? z : x, w = f.v ? x : z, lo = Math.min(f.j, f.j - f.s) * 2; return u > -.1 && u < 6.1 && w > lo - .1 && w < lo + 2.1 }      // l'intérieur d'une boîte fermée

  // --- lumière
  case_(i, j) { const cx = Math.floor(i / CASES), cz = Math.floor(j / CASES), k = this.cc; if (k && k.cx === cx && k.cz === cz) return k.sol[(j - cz * CASES) * CASES + i - cx * CASES]; const p = this.cc = this.plan(cx, cz); return p.sol[(j - cz * CASES) * CASES + i - cx * CASES] }
  fenetre(cx, cz) {      // les cases de cinq morceaux sur cinq, à plat : les rayons y vont plus vite
    const n = CASES * 5, k = cx + ',' + cz; if (this.fk === k) return this.fen; const F = new Uint8Array(n * n); for (let b = 0; b < 5; b++) for (let a = 0; a < 5; a++) { const s = this.plan(cx + a - 2, cz + b - 2).sol; for (let j = 0; j < CASES; j++) F.set(s.subarray(j * CASES, j * CASES + CASES), (b * CASES + j) * n + a * CASES) }
    this.fk = k; return this.fen = F;
  }
  direct(cx, cz) {      // par case : quatre faces verticales, le sol, et les parts qui clignotent
    const cle = cx + ',' + cz, deja = this.directs.get(cle); if (deja) return deja; const p = this.plan(cx, cz), D = new Float32Array(CASES * CASES * 7), N = [], R = 10.5, F = this.fenetre(cx, cz), W = CASES * 5, O = CASES * 2, X = cx * COTE, Z = cz * COTE;
    for (let b = -2; b < 3; b++) for (let a = -2; a < 3; a++) for (const n of this.plan(cx + a, cz + b).neons) if (n.x > X - R && n.x < X + COTE + R && n.z > Z - R && n.z < Z + COTE + R) N.push(n);
    for (let j = 0; j < CASES; j++) for (let i = 0; i < CASES; i++) { if (p.sol[j * CASES + i] === 1) continue; const k = (j * CASES + i) * 7, x = X + i * PAS, z = Z + j * PAS, gi = O + i, gj = O + j;
      for (const n of N) { const ex = n.x - x, ez = n.z - z, e2 = ex * ex + ez * ez; if (e2 > R * R) continue; const loin = e2 > 20;
        for (let u = loin ? 0 : -1; u < 2; u += 2) {      // au loin, un seul point du pavé suffit
          const s = u * .36; const dx = ex + s, dz = ez, h2 = dx * dx + dz * dz, qx = (n.x + s - X) / PAS + O - gi, qz = (n.z - Z) / PAS + O - gj, pas = Math.ceil(Math.max(Math.abs(qx), Math.abs(qz))), sx = qx / pas, sz = qz / pas; let v = 1, px = gi + .5, pz = gj + .5;
          for (let t = 1; t < pas; t++) { px += sx; pz += sz; const c = F[(pz | 0) * W + (px | 0)]; if (c) { if (c !== 2) { v = 0; break } v = .5 } } if (!v) continue; if (loin) v *= 2;
          const att = 1 - h2 / (R * R * 1.15), q = h2 + 1.9, e = v * Math.max(0, att) * 2.05, hm = h2 + 6.25, sol = e * 6.25 / (hm * hm) * 3.0, m = e * 1.55 / (q * Math.sqrt(q)) * 1.9;
          const a = m * Math.max(0, dx), b = m * Math.max(0, -dx), c = m * Math.max(0, dz), d = m * Math.max(0, -dz); D[k] += a; D[k + 1] += b; D[k + 2] += c; D[k + 3] += d; D[k + 4] += sol; if (n.cli) D[k + 4 + n.cli] += (a + b + c + d) * .5 + sol } } }
    this.directs.set(cle, D); return D;
  }
  lire(i, j, o) { const cx = Math.floor(i / CASES), cz = Math.floor(j / CASES), c = this.cd; let D; if (c && c[0] === cx && c[1] === cz) D = c[2]; else { D = this.direct(cx, cz); this.cd = [cx, cz, D] } const k = ((j - cz * CASES) * CASES + i - cx * CASES) * 7; for (let a = 0; a < 7; a++) o[a] = D[k + a] }
  lumiere(cx, cz) {      // direct + un rebond sur les murs et la moquette ; rendu en octets, prêt pour la carte graphique
    const p = this.plan(cx, cz), D = this.direct(cx, cz), n2 = CASES * CASES, G = new Float32Array(n2 * 6), A = new Uint8Array(n2 * 4), B = new Uint8Array(n2 * 4), E = new Uint8Array(n2 * 4), gi = cx * CASES, gj = cz * CASES, q = new Float32Array(7), NR = 16, L = 34, F = this.fenetre(cx, cz), W = CASES * 5, O = CASES * 2;
    for (let j = 1; j < CASES; j += 2) for (let i = 1; i < CASES; i += 2) { const k0 = j * CASES + i; if (p.sol[k0] === 1) continue; const k = k0 * 6;
      for (let r = 0; r < NR; r++) { const a = (r + .5) / NR * Math.PI * 2, c = Math.cos(a), s = Math.sin(a); let rad = 0, poids = 0;
        for (let t = 1; t <= L; t++) { const x = Math.round(gi + i + c * t), z = Math.round(gj + j + s * t), m = F[(z - gj + O) * W + x - gi + O];
          if (m === 1 || m === 3) { const x1 = Math.round(gi + i + c * (t - 1.5)), z1 = Math.round(gj + j + s * (t - 1.5)); this.lire(x1, z1, q); rad += ((c > 0 ? q[1] : q[0]) * Math.abs(c) + (s > 0 ? q[3] : q[2]) * Math.abs(s)) * .62 * (1 - t / L * .5); break }
          if (t % 3 === 1) { this.lire(x, z, q); const w = 1 / (1 + t * .16); rad += q[4] * .085 * w } }
        G[k] += rad * Math.max(0, c); G[k + 1] += rad * Math.max(0, -c); G[k + 2] += rad * Math.max(0, s); G[k + 3] += rad * Math.max(0, -s); G[k + 4] += rad * .5; G[k + 5] += rad } }
    const tmp = new Float32Array(6), prendre = (i, j) => { if (i < 0 || j < 0 || i >= CASES || j >= CASES) return 0; const m = p.sol[j * CASES + i]; if (m === 1) return 0; const k = (j * CASES + i) * 6; if (!G[k + 5] && !G[k + 4]) return 0; for (let a = 0; a < 6; a++) tmp[a] += G[k + a]; return 1 };
    const M = new Float32Array(n2 * 9); for (let j = 0; j < CASES; j++) for (let i = 0; i < CASES; i++) { const c = j * CASES + i; if (p.sol[c] === 1) continue; tmp.fill(0); let n = 0; if (i & 1 && j & 1) n = prendre(i, j); else if (j & 1) n = prendre(i - 1, j) + prendre(i + 1, j); else if (i & 1) n = prendre(i, j - 1) + prendre(i, j + 1); else n = prendre(i - 1, j - 1) + prendre(i + 1, j - 1) + prendre(i - 1, j + 1) + prendre(i + 1, j + 1); const e = n ? 2.1 / (NR * n) : 0, k = c * 7, m = c * 9; for (let a = 0; a < 4; a++) M[m + a] = D[k + a] + tmp[a] * e * 2.2; M[m + 4] = D[k + 4] + tmp[4] * e; M[m + 5] = tmp[5] * e * .95; const tot = D[k] + D[k + 1] + D[k + 2] + D[k + 3]; const d = tot * .5 + D[k + 4] + 1e-4, ind = tmp[5] * e; M[m + 6] = D[k + 5] / (d + ind * .8); M[m + 7] = D[k + 6] / (d + ind * .8); M[m + 8] = 1 }
    // les cases pleines prennent la lumière d'à côté, un peu assombrie : pas de liseré au pied des murs
    for (let j = 0; j < CASES; j++) for (let i = 0; i < CASES; i++) { const c = j * CASES + i; if (p.sol[c] !== 1) continue; let n = 0; const m = c * 9; for (let b = -1; b < 2; b++) for (let a = -1; a < 2; a++) { const x = i + a, z = j + b; if (x < 0 || z < 0 || x >= CASES || z >= CASES || p.sol[z * CASES + x] === 1) continue; n++; for (let e = 0; e < 8; e++) M[m + e] += M[(z * CASES + x) * 9 + e] } if (n) for (let e = 0; e < 8; e++) M[m + e] *= (e < 6 ? .8 : 1) / n }
    const oct = v => Math.min(255, Math.round(Math.sqrt(Math.max(0, v) / LMAX) * 255));
    for (let c = 0; c < n2; c++) { const m = c * 9, k = c * 4; for (let a = 0; a < 4; a++) A[k + a] = oct(M[m + a]); B[k] = oct(M[m + 4]); B[k + 1] = oct(M[m + 5]); B[k + 2] = Math.min(255, M[m + 6] * 255); B[k + 3] = Math.min(255, M[m + 7] * 255) }
    // ce que la moquette mouillée peut refléter (les pavés allumés), et l'ombre de contact
    for (let j = 0; j < CASES; j++) for (let i = 0; i < CASES; i++) { const k = (j * CASES + i) * 4, x = cx * COTE + i * PAS, z = cz * COTE + j * PAS; let v = 0, cl = 0; for (const n of p.neons) { const dx = Math.abs(x - n.x), dz = Math.abs(z - n.z), a = Math.max(0, Math.min(1, (.667 + .1 - dx) / .2)) * Math.max(0, Math.min(1, (.333 + .1 - dz) / .2)); if (a > v) { v = a; cl = n.cli } } E[k] = cl ? 0 : v * 255; E[k + 1] = cl === 1 ? v * 255 : 0; E[k + 2] = cl === 2 ? v * 255 : 0; let o = 0, s = 0; for (let b = -2; b < 3; b++) for (let a = -2; a < 3; a++) { const w = 1 / (1 + a * a + b * b); s += w; const c = F[(j + b + O) * W + i + a + O]; if (c === 1 || c === 3) o += w } E[k + 3] = Math.max(0, 1 - o / s * 1.25) * 255 }
    return { A, B, E };
  }
  oublier(cx, cz, r) { for (const M of [this.plans, this.directs]) for (const k of M.keys()) { const [a, b] = k.split(',').map(Number); if (Math.abs(a - cx) > r || Math.abs(b - cz) > r) M.delete(k) } this.cc = this.cd = null }
  morceau(cx, cz) { const p = this.plan(cx, cz); return { ...p, ...this.lumiere(cx, cz) } }
}
export { mod };
