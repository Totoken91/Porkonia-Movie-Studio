// Viser, vérifier, poser. Et les collisions du joueur.
import { PIECES, MACHINES, ETAGE, PROF, AXE, DX, DZ } from './donnees.js';
import { cle } from './monde.js';

/** boîtes solides ou visables autour d'un point */
export function boites(m, x, z, R = 3) {
  const out = [], ci = Math.floor(x / 2), cj = Math.floor(z / 2);
  for (let i = ci - R; i <= ci + R; i++) for (let j = cj - R; j <= cj + R; j++) {
    const L = m.niveaux.get(cle(i, j)), b = i + ',' + j + ',';
    for (let d = 0; d < 2; d++) for (let k = 0; k < 4; k++) { const q = b + d + ',' + k, w = m.murs.get(q); if (!w) continue; const bas = w.t === 'cloture' || w.t === 'portillon', e = bas ? .08 : .15, y = w.L + k * ETAGE, H = bas ? 1.15 : ETAGE;
      out.push(d ? { g: 'mur', k: q, t: w.t, x0: 2 * i - e, x1: 2 * i + e, z0: 2 * j, z1: 2 * j + 2, y0: y, y1: y + H } : { g: 'mur', k: q, t: w.t, x0: 2 * i, x1: 2 * i + 2, z0: 2 * j - e, z1: 2 * j + e, y0: y, y1: y + H }); }
    const M = m.machines.get(cle(i, j)); if (M) { const y = m.yMachine(i, j); out.push({ g: 'machine', k: cle(i, j), t: M.t, x0: 2 * i + .12, x1: 2 * i + 1.88, z0: 2 * j + .12, z1: 2 * j + 1.88, y0: y - .5, y1: y + MACHINES[M.t].h }); }
    if (L === undefined) continue;
    for (let k = 0; k < 4; k++) { if (m.sols.has(b + k)) out.push({ g: 'sol', k: b + k, x0: 2 * i, x1: 2 * i + 2, z0: 2 * j, z1: 2 * j + 2, y0: L + k * ETAGE - .14, y1: L + k * ETAGE }); if (m.escaliers.has(b + k)) out.push({ g: 'escalier', k: b + k, x0: 2 * i + .2, x1: 2 * i + 1.8, z0: 2 * j + .2, z1: 2 * j + 1.8, y0: L + k * ETAGE, y1: L + k * ETAGE + 1.5 }); }
    const r = m.toits.get(cle(i, j)); if (r) out.push({ g: 'toit', k: cle(i, j), x0: 2 * i, x1: 2 * i + 2, z0: 2 * j, z1: 2 * j + 2, y0: L + r.k * ETAGE + .1, y1: L + r.k * ETAGE + 1.5 });
  }
  const xi = Math.floor(x), zi = Math.floor(z), S = R * 2;
  for (let a = xi - S; a <= xi + S; a++) for (let c = zi - S; c <= zi + S; c++) { if (m.tapis.size) { const T = m.tapis.get(cle(a, c)); if (T) { const y = m.ySol(a + .5, c + .5); out.push({ g: 'tapis', k: cle(a, c), t: T.t, x0: a, x1: a + 1, z0: c, z1: c + 1, y0: y, y1: y + .36 }); } } for (let k = 0; k < 4; k++) { const q = a + ',' + c + ',' + k, f = m.meubles.get(q); if (!f) continue; const L = m.niveaux.get(cle(a >> 1, c >> 1)), y = (L ?? m.terrain(a + .5, c + .5)) + k * ETAGE, e = f.t === 'lampadaire' ? .38 : .06; out.push({ g: 'meuble', k: q, t: f.t, x0: a + e, x1: a + 1 - e, z0: c + e, z1: c + 1 - e, y0: y, y1: y + (f.t === 'lampadaire' ? 3 : f.t === 'lit' ? .6 : 1.02) }); } }
  return out;
}
function croise(o, d, b) { let t0 = 0, t1 = 99; for (const [a, v, p, q] of [[o.x, d.x, b.x0, b.x1], [o.y, d.y, b.y0, b.y1], [o.z, d.z, b.z0, b.z1]]) { if (Math.abs(v) < 1e-6) { if (a < p || a > q) return null; continue; } let u = (p - a) / v, w = (q - a) / v; if (u > w) [u, w] = [w, u]; t0 = Math.max(t0, u); t1 = Math.min(t1, w); if (t0 > t1) return null; } return t0; }

/** premier obstacle du regard : sol, pièce ou tuyau */
export function impact(m, o, d, max = 6, sansTuyaux = false) {
  let best = { dist: max, g: null };
  for (const b of boites(m, o.x + d.x * 2, o.z + d.z * 2, 4)) { const t = croise(o, d, b); if (t !== null && t > .01 && t < best.dist) best = { ...b, dist: t }; }
  let px = Math.floor(o.x), pz = Math.floor(o.z), pt = false;
  for (let t = .1; t < best.dist; t += .06) {
    const x = o.x + d.x * t, y = o.y + d.y * t, z = o.z + d.z * t, xi = Math.floor(x), zi = Math.floor(z), tr = m.troue(x, z), h = m.terrain(x, z);
    if (!sansTuyaux && (tr || y > h)) { const p = m.tuyau(xi, zi); if (p && (Math.abs(y - h + AXE) < .28 && tr || ((p.t === 'robinet' || p.t === 'pompe' || p.t === 'vanne') && y - h < (p.t === 'robinet' ? 1.15 : .7) && Math.hypot(x - xi - .5, z - zi - .5) < .3))) { best = { g: 'tuyau', x: xi, z: zi, dist: t, t: p.t }; break; } }
    if (y < h - (tr ? PROF : 0)) { const cote = pt && !tr && y < h - .05; best = { g: 'terrain', x: cote ? px : xi, z: cote ? pz : zi, dist: t, paroi: cote ? [xi, zi] : null }; break; }
    px = xi; pz = zi; pt = tr;
  }
  best.px = o.x + d.x * best.dist; best.py = o.y + d.y * best.dist; best.pz = o.z + d.z * best.dist; return best;
}

/** debout dans la tranchée ? alors on travaille droit devant soi, sur l'axe du regard, sans viser le bord */
export const auFond = (m, o) => m.troue(o.x, o.z) && o.y - m.terrain(o.x, o.z) < 1.25;
function axe(d, avant) { const a = Math.abs(d.x), b = Math.abs(d.z), k = avant ? (avant[0] ? 1.5 : 1 / 1.5) : 1; return a * k > b ? [Math.sign(d.x) || 1, 0] : [0, Math.sign(d.z) || 1]; }
/** la prochaine case à ouvrir au bout de la tranchée ; pris(x, z) : case déjà ouverte où s'arrêter quand même */
function front(m, o, [ax, az], pris) { let x = Math.floor(o.x), z = Math.floor(o.z); for (let k = 1; k < 4; k++) { x += ax; z += az; const bord = ax ? (ax > 0 ? x - o.x : o.x - x - 1) : az > 0 ? z - o.z : o.z - z - 1; if (bord > 2.1) return null; if (!m.troue(x, z) || pris?.(x, z)) return [x, z]; } return null; }

/** aperçu : où la pièce se poserait, et pourquoi pas */
export function viser(m, t, o, d, tour = 0, main = {}) {
  const P = PIECES[t], plat = [d.x, d.z], n = Math.hypot(...plat) || 1; plat[0] /= n; plat[1] /= n;
  const non = (raison, v = {}) => ({ t, ok: false, raison, ...v });
  if (P.reseau || t === 'pelle') {
    let h = impact(m, o, d, 5.2, true); const fond = auFond(m, o), A = axe(d, main.axe), pelle = t === 'pelle';
    if (fond) {   // le fond visé reste prioritaire pour poser un tuyau précis
      const ici = !pelle && h.g === 'terrain' && !h.paroi && m.troue(h.x, h.z) && !m.tuyau(h.x, h.z), f = ici ? null : front(m, o, A, pelle ? null : (x, z) => !m.tuyau(x, z));
      if (!ici && !f) return pelle || !m.troue(h.x, h.z) ? non('Avance jusqu\u2019au bout') : non('Déjà un raccord', { x: h.x, z: h.z, r: 0 }); if (f) h = { g: 'terrain', x: f[0], z: f[1] };
    } else { if (h.g !== 'terrain') return null; if (h.paroi && (pelle ? main.sens === 'creux' : m.tuyau(h.x, h.z))) h = { g: 'terrain', x: h.paroi[0], z: h.paroi[1] }; }
    // un trou en coin ne sert à rien : les tuyaux passent par les côtés
    const D = main.sens === 'creux' && main.der; if (D && !fond && !m.troue(h.x, h.z) && Math.abs(D[0] - h.x) === 1 && Math.abs(D[1] - h.z) === 1) { const c = A[0] ? [h.x, D[1]] : [D[0], h.z]; if (!m.troue(...c)) h = { g: 'terrain', x: c[0], z: c[1] }; }
    const v = { t, x: h.x, z: h.z, r: 0 }, q = m.creusable(h.x, h.z), tr = m.troue(h.x, h.z);
    if (pelle) return { ...v, ok: !q || tr, raison: q, trou: tr, fond, axe: A };
    const r = m.rotations(t, h.x, h.z, fond ? A : plat); v.r = r[tour % r.length];
    if (m.tuyau(h.x, h.z)) return non('Déjà un raccord', v); if (q && !tr) return non(q, v);
    return { ...v, ok: true, creuse: !tr, axe: A };
  }
  if (P.champ) {
    const h = impact(m, o, d, 5.5); if (h.g !== 'terrain') return null; const { x, z } = h, v = { t, x, z, r: 0, y: m.terrain(x + .5, z + .5) }, k = cle(x, z); if (m.ble.has(k) || m.houblon.has(k)) return non('Déjà semé', v); const q = m.troue(x, z) ? 'Rebouche la tranchée d\u2019abord' : m.creusable(x, z) || (m.eau(x + .5, z + .5) ? 'Trop mouillé' : m.pave[z * (m.n + 1) + x] > .5 ? 'Sur la place, non' : m.murs.size && m.meubles.has(k + ',0') ? 'Place prise' : null); return q ? non(q, v) : { ...v, ok: true };
  }
  if (P.tapis) {
    const h = impact(m, o, d, 5.5); if (!h.g || h.g === 'tapis') return null; if (h.g !== 'terrain' && h.g !== 'sol') return null; const x = Math.floor(h.px), z = Math.floor(h.pz), r = ((Math.abs(plat[0]) > Math.abs(plat[1]) ? (plat[0] > 0 ? 1 : 3) : plat[1] > 0 ? 2 : 0) + tour) & 3, v = { t, x, z, r, y: m.ySol(x + .5, z + .5) };
    if (h.g === 'sol' && +h.k.split(',')[2]) return non('Au rez-de-chaussée seulement', v); const dedans = m.niveaux.has(cle(x >> 1, z >> 1)), q = !m.dans(x, z) ? 'Hors du terrain' : m.occupe(x, z) || (m.meubles.has(cle(x, z) + ',0') ? 'Un meuble gêne' : dedans ? null : m.troue(x, z) ? 'Rebouche la tranchée d\u2019abord' : m.roc[z * m.n + x] ? 'Un arbre ou un rocher gêne' : m.eau(x + .5, z + .5) && m.pontY(x + .5, z + .5) === null ? 'Trop mouillé' : null); return q ? non(q, v) : { ...v, ok: true };
  }
  if (P.machine) {
    const h = impact(m, o, d, 7.5); if (h.g !== 'terrain' && h.g !== 'sol') return h.g ? non('Place prise') : null; const i = Math.floor(h.px / 2), j = Math.floor(h.pz / 2), r = ((Math.abs(plat[0]) > Math.abs(plat[1]) ? (plat[0] > 0 ? 3 : 1) : plat[1] > 0 ? 2 : 0) + tour) & 3, v = { t, i, j, r, k: 0, L: m.yMachine(i, j) };
    if (h.g === 'sol' && +h.k.split(',')[2]) return non('Au rez-de-chaussée seulement', v); if (m.machines.has(cle(i, j))) return non('Place prise', v);
    for (let a = 0; a < 2; a++) for (let b = 0; b < 2; b++) { const X = 2 * i + a, Z = 2 * j + b; if (m.tapis.has(cle(X, Z))) return non('Un tapis gêne', v); if (m.meubles.has(cle(X, Z) + ',0')) return non('Un meuble gêne', v); if (m.tuyau(X, Z) && m.tuyau(X, Z).t !== 'droit') return non('Un raccord gêne', v); }
    if (m.escaliers.has(cle(i, j) + ',0')) return non('Un escalier gêne', v); if (!m.niveaux.has(cle(i, j))) { const q = verifieSol(m, 'sol', i, j); if (!q.ok) return non(q.raison, v); }
    const B = m.lieux.brasserie; if (t === 'trappe' && (!B || Math.hypot(2 * i + 1 - B.x, 2 * j + 1 - B.z) > 16)) return non('Trop loin de la brasserie', v); return { ...v, ok: true };
  }
  const h = impact(m, o, d, P.bati === 'toit' ? 13 : 7.5), pas = (f, max, s = .09) => { for (let u = .3; u < max; u += s) { const r = f(o.x + d.x * u, o.y + d.y * u, o.z + d.z * u); if (r) return r; } return null; };
  if (P.bati === 'sol') {
    if (!h.g) return null; let i = Math.floor(h.px / 2), j = Math.floor(h.pz / 2); if (m.niveaux.has(cle(i, j))) { if (Math.abs(plat[0]) > Math.abs(plat[1])) i += Math.sign(plat[0]); else j += Math.sign(plat[1]); }
    return verifieSol(m, t, i, j);
  }
  if (P.bati === 'plancher') {
    const r = pas((x, y, z) => { const i = Math.floor(x / 2), j = Math.floor(z / 2), L = m.niveaux.get(cle(i, j)) ?? m.niveauPour(i, j); if (L === null || L === undefined) return null; for (let k = 1; k < 4; k++) if (Math.abs(y - L - k * ETAGE) < .3 && !m.sols.has(i + ',' + j + ',' + k) && m.niveaux.has(cle(i, j)) && appuiEtage(m, i, j, k)) return { t, ok: true, i, j, k, L }; return null; }, Math.min(h.dist + .2, 7));
    if (r) return r; if (!h.g) return null; let i = Math.floor(h.px / 2), j = Math.floor(h.pz / 2); if (m.niveaux.has(cle(i, j))) { if (Math.abs(plat[0]) > Math.abs(plat[1])) i += Math.sign(plat[0]); else j += Math.sign(plat[1]); }
    return m.niveaux.has(cle(i, j)) ? null : verifieSol(m, t, i, j);
  }
  if (P.bati === 'escalier') {
    if (h.g !== 'sol') return null; const [i, j, k] = h.k.split(',').map(Number), L = m.niveaux.get(cle(i, j)), r = ((Math.abs(plat[0]) > Math.abs(plat[1]) ? (plat[0] > 0 ? 1 : 3) : plat[1] > 0 ? 2 : 0) + tour) & 3, v = { t, i, j, k, L, r };
    if (m.escaliers.has(h.k)) return non('Déjà un escalier', v); if (m.sols.has(i + ',' + j + ',' + (k + 1))) return non('Il y a un plancher au-dessus', v); return { ...v, ok: true };
  }
  if (P.bati === 'mur') {
    const arete = (x, z, seuil) => { const i = Math.floor(x / 2), j = Math.floor(z / 2), fx = x - 2 * i, fz = z - 2 * j; const l = [[fz, i, j, 0], [2 - fz, i, j + 1, 0], [fx, i, j, 1], [2 - fx, i + 1, j, 1]].sort((a, b) => a[0] - b[0])[0]; return l[0] < seuil ? [...l.slice(1), i, j] : null; };
    if (P.libre) { if (!h.g) return null; const a = arete(h.px, h.pz, 2); const v = { t, i: a[0], j: a[1], d: a[2], k: 0 }; const L = m.niveauMur(a[0], a[1], a[2]) ?? m.terrain(2 * a[0] + (a[2] ? 0 : 1), 2 * a[1] + (a[2] ? 1 : 0)); v.L = L; if (m.murs.has([a[0], a[1], a[2], 0].join())) return non('Place prise', v); return m.dans(h.px, h.pz) ? { ...v, ok: true } : non('Hors du terrain', v); }
    const bon = (i, j, d, k) => { const a = m.habite(i, j, k), b = d ? m.habite(i - 1, j, k) : m.habite(i, j - 1, k); return a !== b; };   // les cloisons se visent au pied
    const r = pas((x, y, z) => { const a = arete(x, z, .2); if (!a) return null; const L = m.niveauMur(a[0], a[1], a[2]); if (L === undefined) return null; const k = Math.floor((y - L + .05) / ETAGE); if (k < 0 || k > 3 || !bon(a[0], a[1], a[2], k) || m.murs.has([a[0], a[1], a[2], k].join())) return null; return { t, ok: true, i: a[0], j: a[1], d: a[2], k, L }; }, Math.min(h.dist, 6.5), .06);
    if (r) return r;
    if (h.g === 'sol') { const [i, j, k] = h.k.split(',').map(Number); const l = m.aretes(i, j).filter(([a, b, d]) => !m.murs.has([a, b, d, k].join())).map(([a, b, d]) => [d ? Math.abs(h.px - 2 * a) : Math.abs(h.pz - 2 * b), a, b, d]).sort((a, b) => a[0] - b[0])[0]; if (l) return { t, ok: true, i: l[1], j: l[2], d: l[3], k, L: m.niveaux.get(cle(i, j)) }; }
    if (h.g === 'terrain') { const a = arete(h.px, h.pz, 2); return non('Il faut une dalle', { i: a[0], j: a[1], d: a[2], k: 0, L: m.terrain(h.px, h.pz) }); }
    if (h.g === 'mur') return non('Place prise'); return null;
  }
  if (P.bati === 'toit') {
    const vu = (i, j) => { const k = m.haut(i, j); if (k < 0 || m.toits.has(cle(i, j)) || m.sols.get(i + ',' + j + ',0')?.t !== 'sol') return null; const L = m.niveaux.get(cle(i, j)), q = m.aretes(i, j).some(([a, b, d]) => m.murs.has([a, b, d, k].join()) && m.murs.get([a, b, d, k].join()).t !== 'cloture') || [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([a, b]) => m.toits.has(cle(i + a, j + b))); return { t, i, j, k: k + 1, L, ok: q, raison: q ? null : 'Il faut des murs', o: tour }; };
    const r = pas((x, y, z) => { const i = Math.floor(x / 2), j = Math.floor(z / 2), L = m.niveaux.get(cle(i, j)); if (L === undefined) return null; const b = L + (m.haut(i, j) + 1) * ETAGE; return y > b - .7 && y < b + 2 ? vu(i, j) : null; }, 12, .12);
    if (r) return r; if (h.g === 'mur' || h.g === 'sol') return vu(Math.floor((h.px + d.x * .3) / 2), Math.floor((h.pz + d.z * .3) / 2)) ; if (h.g === 'toit') { const [i, j] = h.k.split(',').map(Number); return { t, tourne: h.k, ok: true, i, j, k: m.toits.get(h.k).k, L: m.niveaux.get(h.k) }; } return null;
  }
  if (P.meuble) {
    if (h.g !== 'sol' && h.g !== 'terrain') return null; const x = Math.floor(h.px), z = Math.floor(h.pz), L = m.niveaux.get(cle(x >> 1, z >> 1)), k = h.g === 'sol' ? +h.k.split(',')[2] : 0, r = ((Math.abs(plat[0]) > Math.abs(plat[1]) ? 1 : 0) + tour) & 3, v = { t, x, z, k, r, y: (L ?? m.terrain(x + .5, z + .5)) + k * ETAGE };
    if (m.meubles.has(x + ',' + z + ',' + k) || (k === 0 && m.occupe(x, z))) return non('Place prise', v); if (P.dehors && L !== undefined) return non('Dehors seulement', v); if (L === undefined && (m.troue(x, z) || m.eau(x, z) || m.roc[z * m.n + x] || !m.dans(x, z))) return non('Terrain impraticable', v);
    return { ...v, ok: true };
  }
  return null;
}
function appuiEtage(m, i, j, k) { return m.aretes(i, j).some(([a, b, d]) => m.murs.has([a, b, d, k - 1].join())) || [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([a, b]) => m.sols.has((i + a) + ',' + (j + b) + ',' + k)); }
function verifieSol(m, t, i, j) {
  const x = 2 * i, z = 2 * j; let max = -1e9, min = 1e9; for (const [a, b] of [[0, 0], [2, 0], [0, 2], [2, 2], [1, 1]]) { const h = m.terrain(x + a, z + b); max = Math.max(max, h); min = Math.min(min, h); }
  const eau = m.eau(x + 1, z + 1), V = m.niveauPour(i, j), L = V ?? Math.max(max, m.ruisseau ? m.ruisseau(x + 1, z + 1) + .35 : -99) + .1, v = { t, i, j, k: 0, L }, non = raison => ({ ...v, ok: false, raison });
  if (!m.dans(x, z) || !m.dans(x + 2, z + 2)) return non('Hors du terrain'); if (m.niveaux.has(cle(i, j))) return non('Déjà une dalle');
  if (eau && t === 'sol') return non('Trop mouillé pour la pierre'); if (V !== null && max > V + .9) return non('Terrain trop haut'); if (V === null && max - min > 1.3) return non('Terrain trop penché');
  for (let a = 0; a < 2; a++) for (let b = 0; b < 2; b++) { if (m.trou[(z + b) * m.n + x + a]) return non('Rebouche la tranchée d\u2019abord'); if (m.roc[(z + b) * m.n + x + a]) return non('Un arbre ou un rocher gêne'); if (m.meubles.has((x + a) + ',' + (z + b) + ',0')) return non('Un meuble gêne'); const q = m.occupe(x + a, z + b); if (q) return non(q); }
  for (const o of m.obstacles) if (o.x > x - .3 && o.x < x + 2.3 && o.z > z - .3 && o.z < z + 2.3) return non('Un obstacle gêne'); if (m.lieux.pont && x + 2 > m.lieux.pont.x0 && x < m.lieux.pont.x1 && z + 2 > m.lieux.pont.z0 && z < m.lieux.pont.z1) return non('C\u2019est le pont');
  return { ...v, ok: true };
}
export function poser(m, v) {
  const P = PIECES[v.t];
  if (P.reseau) m.poseTuyau(v.t, v.x, v.z, v.r);
  else if (P.bati === 'sol' || P.bati === 'plancher') m.poseSol(v.i, v.j, v.t, v.k);
  else if (P.bati === 'mur') m.poseMur(v.i, v.j, v.d, v.k, v.t, v.L);
  else if (P.bati === 'toit') m.poseToit(v.i, v.j, v.o ? 0 : undefined);
  else if (P.bati === 'escalier') { m.escaliers.set(v.i + ',' + v.j + ',' + v.k, { r: v.r }); m.marque(2 * v.i, 2 * v.j, 'bati'); }
  else if (P.champ) m.seme(P.champ, v.x, v.z, v.pousse ?? 60);
  else if (P.tapis) m.poseTapis(v.t, v.x, v.z, v.r);
  else if (P.machine) m.poseMachine(v.t, v.i, v.j, v.r);
  else if (P.meuble) { m.meubles.set(v.x + ',' + v.z + ',' + v.k, { t: v.t, r: v.r }); m.marque(v.x, v.z, 'bati'); }
}
/** R sur un toit : tourne le faîtage de tout le bloc */
export function tourneToit(m, k) { const o = m.toits.get(k).o ? 0 : 1, vu = new Set([k]), pile = [k]; while (pile.length) { const q = pile.pop(); m.toits.get(q).o = o; const [i, j] = q.split(',').map(Number); m.marque(2 * i + 1, 2 * j + 1, 'toit'); for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const c = cle(i + a, j + b); if (m.toits.has(c) && !vu.has(c)) { vu.add(c); pile.push(c); } } } }

/** déplace un corps rond en glissant le long des murs */
export function deplace(m, c, dx, dz, r = .28, marche = 1.15) {
  const n = Math.max(1, Math.ceil(Math.hypot(dx, dz) / .15)); dx /= n; dz /= n;
  for (let q = 0; q < n; q++) {
    for (const [ax, az] of [[dx, 0], [0, dz]]) { const x = c.x + ax, z = c.z + az; if (x < 1.5 || z < 1.5 || x > m.n - 1.5 || z > m.n - 1.5) continue; const h = m.terrain(x, z) - (m.troue(x, z) ? PROF : 0), a = m.appui(x, z, c.y, .65); if (a > c.y + marche && h > c.y + marche) continue; c.x = x; c.z = z; }
    for (const b of boites(m, c.x, c.z, 1)) {
      if (b.g === 'sol' || b.g === 'toit' || b.g === 'escalier' || b.g === 'tapis' || b.t === 'porte' || b.t === 'portillon') continue; if (b.y0 > c.y + 1.6 || b.y1 < c.y + .45) continue;
      let L = [b]; if (b.t === 'arche') { const [i, j, d, k] = b.k.split(',').map(Number), voisin = s => m.murs.get((d ? i : i + s) + ',' + (d ? j + s : j) + ',' + d + ',' + k)?.t === 'arche'; L = []; for (const s of [-1, 1]) if (!voisin(s)) L.push(d ? { ...b, z0: s < 0 ? b.z0 : b.z1 - .15, z1: s < 0 ? b.z0 + .15 : b.z1 } : { ...b, x0: s < 0 ? b.x0 : b.x1 - .15, x1: s < 0 ? b.x0 + .15 : b.x1 }); }
      for (const w of L) repousse(c, w, r);
    }
    for (const o of m.obstacles) { const x = c.x - o.x, z = c.z - o.z, l = Math.hypot(x, z), R = o.r + r; if (l < R && l > 1e-4) { c.x = o.x + x / l * R; c.z = o.z + z / l * R; } }
  }
}
function repousse(c, b, r) { const x = Math.max(b.x0, Math.min(b.x1, c.x)), z = Math.max(b.z0, Math.min(b.z1, c.z)), dx = c.x - x, dz = c.z - z, l = Math.hypot(dx, dz); if (l >= r) return; if (l > 1e-5) { c.x = x + dx / l * r; c.z = z + dz / l * r; return; } const p = [[c.x - b.x0, -1, 0], [b.x1 - c.x, 1, 0], [c.z - b.z0, 0, -1], [b.z1 - c.z, 0, 1]].sort((a, q) => a[0] - q[0])[0]; c.x += p[1] * (p[0] + r); c.z += p[2] * (p[0] + r); }
