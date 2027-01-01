// L'Arrière-Service, niveau zéro : marcher, ramasser, échanger, rentrer.
import { Monde, PAS, CASES, COTE, mod } from './monde.js';
import { Rendu, RAYON } from './rendu.js';
import { Son } from './son.js';
const $ = i => document.getElementById(i), PI = Math.PI, doigt = matchMedia('(pointer:coarse)').matches, calme = matchMedia('(prefers-reduced-motion:reduce)').matches, CLE = 'arriere-service-v1', RAY = .27, OEIL = 1.60;
if (doigt) document.body.classList.add('doigt');
const PAPIERS = [      // des phrases des dossiers du B.R.U.M.E. et du PROXY (Porkopédia)
  ['Double carbone, coincé sous une tablette', 'Départ : 7 h 18, douze sandwichs au porc.\nReçus : treize, 6 h 04.', 'Signé Kodjo. À 6 h 04, il n’était pas au dépôt.'],
  ['Relevé de parcours', '« Après la plonge, avant les bols. »', 'Jordan Nebor. Le service cartographique lui a renvoyé son plan. Il l’a renvoyé à son tour, en entourant « après ».'],
  ['Note du Guichet Zéro', 'À un mètre du mur, on voit les groins.\nÀ deux mètres, on ne voit que du jaune.\nÀ dix mètres, la même pièce recommence.', 'Peloton PROXY'],
  ['Comptage du plafond', 'Retrouvé notre point de départ en comptant les taches.\nIl y a deux taches de trop.', 'Peloton PROXY'],
  ['État du mobilier', 'Une banquette aurait été logique.\nIl n’y a pas de banquette.\nIl y a juste de quoi faire la queue.', 'Guichet Zéro'],
  ['Inventaire des retours', 'Pris : quatre bols.\nRendus : cinq.\nLe mien : lequel ?', 'Stéphane Tolassy. Le formulaire ne prévoyait qu’une ligne.'],
  ['Registre de consigne', 'Montant remboursé : néant.\nÀ qui :', 'La colonne « à qui » a été ajoutée à la main.'],
  ['Fiche technique, téléphone', '« Poste hors réseau.\nFonctionne quand même. »', 'Clément Alexandre. RangaNet a renvoyé le dossier : les deux cases ne peuvent pas être cochées ensemble.'],
  ['Bon de sortie', 'Quai vu :\nQuai où on a foutu les pieds :', 'Carlos de Oliveira exige les deux.'],
  ['Bord d’un plan', '« Torchon ? »', 'Entouré deux fois.'],
  ['Enveloppe de mission', 'Constater avant d’ouvrir.', 'B.R.U.M.E.']];
const pl = (n, s, p = s + 's') => n + ' ' + (n > 1 ? p : s);

// --- la partie
const neuve = () => ({ v: 1, graine: 1000 + Math.floor((window.GRAINE ?? Math.random()) * 9000), x: 2.6, z: 6.6, l: .22, h: -.04, pris: [], vides: 0, jetons: 0, dist: 0, temps: 0, guichets: [], lus: [], portes: 0, rendus: 0, sorties: 0, journal: [], vus: [] });
let P, prefs = { regard: 1, son: .8 }; const garde = f => { try { return f() } catch { return null } };
const lireP = () => garde(() => { const p = JSON.parse(localStorage.getItem(CLE)); return p?.v === 1 ? p : null }), ecrire = () => garde(() => localStorage.setItem(CLE, JSON.stringify(P))); Object.assign(prefs, garde(() => JSON.parse(localStorage.getItem(CLE + '-prefs'))) || {});
const pris = new Set(), vus = new Set(), M = new Map(), demandes = new Map(), ouvertes = new Map(), gui = new Map(), R = new Rendu($('vue'), doigt), S = new Son(); let monde, ouvrier, numero = 0, mode = 'titre', pret = false;

function commencer(p) {
  P = p; pris.clear(); P.pris.forEach(x => pris.add(x)); vus.clear(); P.vus.forEach(x => vus.add(x)); for (const k of M.keys()) R.retirer(k); M.clear(); demandes.clear(); ouvertes.clear(); gui.clear(); numero++; monde = new Monde(P.graine); ouvrier?.terminate(); ouvrier = garde(() => new Worker('./ouvrier.js', { type: 'module' })); const perdu = e => { e.preventDefault?.(); ouvrier = null; demandes.clear() };      // sans ouvrier, les morceaux se calculent ici
  if (ouvrier) ouvrier.onerror = perdu, ouvrier.onmessage = ({ data: m }) => { if (m.n !== numero) return; demandes.delete(m.cx + ',' + m.cz); arrive(m) }, ouvrier.postMessage({ graine: P.graine }); E.x = P.x; E.z = P.z; E.l = P.l; E.h = P.h; E.vx = E.vz = 0; E.base = 0; afficher();
}
function arrive(m) { const k = m.cx + ',' + m.cz; if (M.has(k)) return; R.poser(m); m.A = m.B = m.E = null; M.set(k, m) }
function autour() {      // demander les morceaux proches, oublier les lointains
  const cx = Math.floor(E.x / COTE), cz = Math.floor(E.z / COTE); for (const [k, m] of M) if (Math.abs(m.cx - cx) > RAYON || Math.abs(m.cz - cz) > RAYON) { M.delete(k); R.retirer(k) }
  for (const [k, [a, b]] of demandes) if (Math.abs(a - cx) > RAYON || Math.abs(b - cz) > RAYON) demandes.delete(k);
  if (demandes.size > 2) return; const L = []; for (let b = -RAYON; b <= RAYON; b++) for (let a = -RAYON; a <= RAYON; a++) { const k = (cx + a) + ',' + (cz + b); if (M.has(k) || demandes.has(k)) continue; const f = -Math.sin(E.l) * a - Math.cos(E.l) * b; L.push([Math.hypot(a, b) * 2 - f * .7, cx + a, cz + b, k]) }
  L.sort((a, b) => a[0] - b[0]); for (const [, a, b, k] of L.slice(0, 4 - demandes.size)) if (ouvrier) { demandes.set(k, [a, b]); ouvrier.postMessage({ cx: a, cz: b, n: numero }) } else { arrive(monde.morceau(a, b)); break }
}
const proches = r => { const cx = Math.floor(E.x / COTE), cz = Math.floor(E.z / COTE); for (let b = -r; b <= r; b++) for (let a = -r; a <= r; a++) if (!M.has((cx + a) + ',' + (cz + b))) return false; return true };
const case_ = (i, j) => { const a = Math.floor(i / CASES), b = Math.floor(j / CASES), m = M.get(a + ',' + b); if (!m) return 1; const c = m.sol[(j - b * CASES) * CASES + i - a * CASES]; return c === 3 && ouvertes.has(a + ',' + b + ':d') ? 0 : c }, plein = (x, z) => case_(Math.round(x / PAS), Math.round(z / PAS));

// --- le corps
const E = { x: 0, z: 0, l: 0, h: 0, vx: 0, vz: 0, marche: 0, pied: 0, base: 0 }, K = new Set(), pad = { x: 0, y: 0 };
function pousser() {
  for (let t = 0; t < 2; t++) { const i0 = Math.round(E.x / PAS), j0 = Math.round(E.z / PAS); for (let j = -2; j < 3; j++) for (let i = -2; i < 3; i++) { if (!case_(i0 + i, j0 + j)) continue; const cx = (i0 + i) * PAS, cz = (j0 + j) * PAS, qx = Math.max(cx - .1, Math.min(E.x, cx + .1)), qz = Math.max(cz - .1, Math.min(E.z, cz + .1)), dx = E.x - qx, dz = E.z - qz, d = Math.hypot(dx, dz); if (d < RAY && d > 1e-5) { E.x = qx + dx / d * RAY; E.z = qz + dz / d * RAY } } }
  const m = M.get(Math.floor(E.x / COTE) + ',' + Math.floor(E.z / COTE)), rond = (x, z, r) => { const dx = E.x - x, dz = E.z - z, d = Math.hypot(dx, dz); if (d < r + .2 && d > 1e-5) { E.x = x + dx / d * (r + .2); E.z = z + dz / d * (r + .2) } };
  if (m) for (const c of m.C) if (c.k === 'obstacle' || c.k === 'seau') rond(c.x, c.z, c.r); else if (c.k === 'sangle') { const ax = c.b[0] - c.a[0], az = c.b[1] - c.a[1], t = Math.max(0, Math.min(1, ((E.x - c.a[0]) * ax + (E.z - c.a[1]) * az) / (ax * ax + az * az))); rond(c.a[0] + ax * t, c.a[1] + az * t, .02) }
}
function marcher(dt) {
  let a = (K.has('KeyW') || K.has('ArrowUp') ? 1 : 0) - (K.has('KeyS') || K.has('ArrowDown') ? 1 : 0) - pad.y, c = (K.has('KeyD') ? 1 : 0) - (K.has('KeyA') ? 1 : 0) + pad.x; if (K.has('ArrowLeft')) E.l += dt * 1.9; if (K.has('ArrowRight')) E.l -= dt * 1.9; const n = Math.hypot(a, c); if (n > 1) { a /= n; c /= n }
  const court = K.has('ShiftLeft') || K.has('ShiftRight') || Math.hypot(pad.x, pad.y) > .97, v = court ? 3.5 : 1.75, k = 1 - Math.exp(-dt * 9), s = Math.sin(E.l), o = Math.cos(E.l); E.vx += ((-s * a + o * c) * v - E.vx) * k; E.vz += ((-o * a - s * c) * v - E.vz) * k;
  const x0 = E.x, z0 = E.z, pas = Math.max(1, Math.ceil(Math.hypot(E.vx, E.vz) * dt / .09)); for (let i = 0; i < pas; i++) { E.x += E.vx * dt / pas; E.z += E.vz * dt / pas; pousser() }
  const d = Math.hypot(E.x - x0, E.z - z0); P.dist += d; E.marche += d; E.allure = d / Math.max(dt, .001); const foulee = court ? 1.05 : .74; if (E.marche - E.pied > foulee) { E.pied = E.marche; E.cote = !E.cote; S.pas({ x: E.x + (E.cote ? .1 : -.1), y: .1, z: E.z }, Math.max(0, (monde.eau(E.x, E.z) - .38) * 3), court ? 1.2 : .8); if (echo > 0) { echo--; const q = E.l + PI; setTimeout(() => S.pas({ x: E.x - Math.sin(q) * 4, y: .1, z: E.z - Math.cos(q) * 4 }, .6, 1.3), 330) } }
}

// --- parler au joueur
let finDit = 0; const dire = (t, s = 5) => { $('dit').textContent = t; $('dit').classList.add('la'); finDit = temps + s };
function afficher() { $('nv').textContent = pl(P.vides, 'vide'); $('nj').textContent = pl(P.jetons, 'jeton') + (P.jetons < 3 ? ' sur 3' : '') }
const noter = t => { const d = P.journal[P.journal.length - 1]; if (d && d.t === t) return; P.journal.push({ t, a: d ? d.t : null }); if (P.journal.length > 60) P.journal.shift() };

// --- ce qu'on peut toucher
let cible = null, temps = 0, echo = 0, lampe = false, sonne = null, ronron = 0, suite = 50 + Math.random() * 40, noirV = null, traverse = 0; const vue = () => [-Math.sin(E.l) * Math.cos(E.h), Math.sin(E.h), -Math.cos(E.l) * Math.cos(E.h)];
const etatG = id => { if (!gui.has(id)) gui.set(id, { e: 0, t: 0, b: false }); return gui.get(id) };
function viser() {
  const v = vue(); let m = null, s = .80; const voir = (c, x, y, z, loin, txt, fait) => { const dx = x - E.x, dy = y - OEIL, dz = z - E.z, d = Math.hypot(dx, dy, dz), p = (dx * v[0] + dy * v[1] + dz * v[2]) / d, q = p + (1.6 - Math.min(d, 1.6)) * .05; if (d < loin && q > s) { s = q; m = { c, txt, fait } } };
  for (const o of M.values()) { if (Math.abs((o.cx + .5) * COTE - E.x) > 7 || Math.abs((o.cz + .5) * COTE - E.z) > 7) continue; for (const c of o.C) {
    if (c.k === 'bouteille' && !pris.has(c.id)) voir(c, c.x, .1, c.z, 2.3, 'Ramasser la bouteille vide', () => { prendre(c.id); P.vides++; S.verre(c); if (P.vides === 1 && !P.guichets.length) dire('Une vide. Il y a bien un guichet pour ça.') });
    else if (c.k === 'bordereau' && !pris.has(c.id)) voir(c, c.x, c.y, c.z, 2.3, 'Lire le papier', () => { prendre(c.id); S.papier(c); lirePapier() });
    else if (c.k === 'seau') voir(c, c.x, .25, c.z, 1.7, 'Regarder le seau', () => dire('Un seau sous une fuite. Il est à moitié plein. La fuite, elle, n’a pas l’air d’avoir commencé.'));
    else if (c.k === 'telephone') voir(c, c.x, c.y, c.z, 1.7, sonne?.c === c ? 'Décrocher' : 'Regarder le téléphone', () => telephone(c));
    else if (c.k === 'porte' && !ouvertes.has(c.id)) voir(c, c.devant[0] + (c.x - c.devant[0]) * .8, 1.1, c.devant[1] + (c.z - c.devant[1]) * .8, 1.9, 'Ouvrir la porte', () => { ouvertes.set(c.id, { a: 0, c }); S.porte(c); noter('Porte crème'); dire(P.jetons >= 3 ? 'Des quais, à perte de vue. Vous avez vos trois jetons.' : 'Des quais, à perte de vue. Sans trois jetons, on ne sait pas trop où ça ressort.') });
    else if (c.k === 'guichet') { const g = etatG(c.id); if (g.e === 2) voir(c, c.j[0], 1.03, c.j[1], 2.1, 'Prendre le jeton', () => { g.e = 0; P.jetons++; S.bois({ x: c.j[0], y: 1, z: c.j[1] }); dire(P.jetons < 3 ? pl(P.jetons, 'jeton') + '. Personne derrière la vitre. Il n’y a pas de vitre.' : 'Trois jetons. Il ne manque plus qu’une porte crème.') }); else if (g.e === 0) voir(c, c.b[0], 1.1, c.b[1], 2.1, P.vides ? 'Poser une bouteille vide' : 'Regarder la machine', () => { if (!P.vides) { dire('La machine rend des jetons. Encore faut-il rapporter une vide.'); return } P.vides--; P.rendus++; g.e = 1; g.t = temps; g.b = true; S.verre({ x: c.b[0], y: 1, z: c.b[1] }) }) } } }
  if (m?.c !== cible?.c || m?.txt !== cible?.txt) { const b = $('agir'); b.hidden = !m; if (m) b.textContent = m.txt + (doigt ? '' : '  (E)') } cible = m;
}
const prendre = id => { pris.add(id); P.pris.push(id) }, agir = () => { if (mode === 'jeu' && cible) { const c = cible; cible = null; $('agir').hidden = true; c.fait(); afficher(); ecrire() } };
function lirePapier() { let L = PAPIERS.map((_, i) => i).filter(i => !P.lus.includes(i)); if (!L.length) { P.lus = []; L = PAPIERS.map((_, i) => i) } const i = L[Math.floor(Math.random() * L.length)]; P.lus.push(i); const [a, b, c] = PAPIERS[i]; $('pd').textContent = a; $('pt').textContent = b; $('pn').textContent = c; noter('Papier : ' + a.toLowerCase()); ouvrir('papier') }
function telephone(c) {
  if (sonne?.c !== c) { dire('La prise pend sous le combiné. Il n’est branché à rien.'); return } sonne = null; prendre(c.id); S.bois(c); setTimeout(() => S.voix(c, 6), 350); noter('Téléphone débranché');
  let m = null, dm = 1e9; const cx = Math.floor(E.x / COTE), cz = Math.floor(E.z / COTE); for (let b = -6; b <= 6; b++) for (let a = -6; a <= 6; a++) for (const q of monde.plan(cx + a, cz + b).C) if (q.k === 'bouteille' && !pris.has(q.id)) { const d = Math.hypot(q.x - E.x, q.z - E.z); if (d < dm) { dm = d; m = q } }
  const n = P.vides, comp = n ? `On vous demande combien de vides vous avez. Vous dites ${n}. « ${n > 1 ? n - 1 : 'Zéro'}. ${n > 1 ? 'Le dernier est plein' : 'Celui-là est plein'}. »` : 'On vous demande combien de vides vous avez. Aucun.'; dire(m ? comp + ` Puis : « Il y en a un ${cote(m)}, à ${Math.max(2, Math.round(dm / .74))} pas. »` : comp, 11);
}
const cote = q => { const a = mod(Math.atan2(-(q.x - E.x), -(q.z - E.z)) - E.l + PI, 2 * PI) - PI; return Math.abs(a) < .8 ? 'devant vous' : Math.abs(a) > 2.35 ? 'derrière vous' : a > 0 ? 'à votre gauche' : 'à votre droite' };

// --- ce qui arrive tout seul
function vivre(dt) {
  for (const o of M.values()) for (const c of o.C) { const d = Math.hypot(c.x - E.x, c.z - E.z); if (!(d < 30)) continue;
    if (c.k === 'guichet') { if (d < 4.5 && !P.guichets.includes(c.id)) { P.guichets.push(c.id); noter('Guichet n° ' + P.guichets.length) } const g = etatG(c.id); if (g.e === 1 && temps - g.t > 1.1 && !g.c) { g.c = true; S.clac({ x: c.m[0], y: 1.1, z: c.m[1] }) } if (g.e === 1 && temps - g.t > 1.9) { g.e = 2; g.c = false; if (Math.random() < .5) { const a = E.l + PI; ronron = temps + 1.5; suiteR = { x: E.x - Math.sin(a) * 5, y: 1.1, z: E.z - Math.cos(a) * 5 } } }
      if (g.b && g.e !== 1) { const v = vue(), dx = c.b[0] - E.x, dz = c.b[1] - E.z; if ((dx * v[0] + dz * v[2]) / Math.hypot(dx, dz) < .2) { g.b = false } } }
    else if (c.k === 'telephone' && !pris.has(c.id) && !sonne && d < 11) sonne = { c, t: 0 }; else if (c.k === 'seau') { if (d < 3) noter('Seau sous une fuite'); if (d < 12 && Math.random() < dt * .7) S.goutte(c) } }
  if (sonne) { const d = Math.hypot(sonne.c.x - E.x, sonne.c.z - E.z); if (d > 26) sonne = null; else if (temps > sonne.t) { S.sonnerie(sonne.c); sonne.t = temps + 3.6 } }
  if (ronron && temps > ronron) { ronron = 0; S.ronron(suiteR); dire('Derrière vous, un second guichet s’est mis à ronronner.') }
  suite -= dt; if (suite < 0) { suite = 55 + Math.random() * 80; const r = Math.random(), a = E.l + PI + (Math.random() - .5), q = { x: E.x - Math.sin(a) * 6, y: 1.5, z: E.z - Math.cos(a) * 6 }; if (r < .36 && !noirV) { noirV = { t: temps, x: E.x, z: E.z }; S.coupure(); if (!lampe) dire(doigt ? 'Les pavés lâchent. Il vous reste la lampe.' : 'Les pavés lâchent. Il vous reste la lampe (F).', 4) } else if (r < .62) echo = 5; else if (r < .80) { S.voix(q, 7); dire('« On fait la queue ou on part ? »', 4) } else S.bois(q, 2) }
  const V = R.U.vague.value; if (noirV) { const t = temps - noirV.t; V.set(noirV.x, noirV.z, t < 9 ? 60 : 0, 1); if (t < 9) { const k = t < .12 ? .5 : t < .3 ? .9 : .012; V.w = k } else { V.z = 34 - (t - 9) * 16; V.w = .012; if (V.z < -2) noirV = null } } else V.set(0, 0, -9, 1);
  const c = R.U.cli.value, f = (g, k) => { const a = Math.sin(temps * 1.3 + g) + Math.sin(temps * .71 * k + g * 3); return a > 1.1 ? (Math.sin(temps * 61 + g) + Math.sin(temps * 37.7) > .2 ? 1 : .12) : a < -1.55 ? .04 : 1 }; if (calme) c.set(1, 1); else c.set(f(0, 1.9), f(4.1, 2.7));
  // la porte ouverte qu'on franchit
  for (const [id, o] of ouvertes) { o.a = Math.min(1.75, o.a + dt * 1.5); const c = o.c, a = c.rot * PI / 2, dx = E.x - c.x, dz = E.z - c.z, av = dx * Math.sin(a) + dz * Math.cos(a), la = dx * Math.cos(a) - dz * Math.sin(a); if (av < .12 && av > -.6 && Math.abs(la) < .6 && !traverse) { traverse = 1; P.jetons >= 3 ? sortir() : ailleurs(c) } }
  const tx = Math.floor(E.x / 4), tz = Math.floor(E.z / 4); for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) { const k = (tx + i) + ',' + (tz + j); if (!vus.has(k)) { vus.add(k); P.vus.push(k); if (P.vus.length > 3000) vus.delete(P.vus.shift()) } }
}
let suiteR = null;
const attendre = ms => new Promise(r => setTimeout(r, ms));
function destination() {      // une autre porte, plus loin, d'où l'on peut repartir
  const cx = Math.floor(E.x / COTE), cz = Math.floor(E.z / COTE); for (let t = 0; t < 4000; t++) { const a = Math.random() * 2 * PI, r = 8 + Math.random() * 22, x = cx + Math.round(Math.cos(a) * r), z = cz + Math.round(Math.sin(a) * r), f = monde.trait(x, z); if (f?.t !== 'porte') continue; const c = monde.plan(x, z).C.find(c => c.k === 'porte'); if (c && degage(c.devant)) return c } return null }
function degage([x, z]) { const q = [[Math.round(x / PAS), Math.round(z / PAS)]], V = new Set([q[0].join()]); while (q.length && V.size < 6000) { const [a, b] = q.pop(); for (const [i, j] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const k = (a + i) + ',' + (b + j); if (V.has(k) || monde.case_(a + i, b + j)) continue; V.add(k); q.push([a + i, b + j]) } } return V.size >= 6000 }
async function ailleurs(c) { $('noir').style.opacity = 1; S.porte(c); await attendre(480); const d = destination() || c; E.x = d.devant[0]; E.z = d.devant[1]; E.l = mod(d.rot * PI / 2 + PI, 2 * PI); E.h = 0; E.vx = E.vz = 0; ouvertes.clear(); P.portes++; noter('Ressorti par une autre porte'); while (!proches(1)) { autour(); await attendre(40) } S.porte(d); $('noir').style.opacity = 0; traverse = 0; dire('La porte s’est refermée. C’est le même jaune, mais pas le même endroit.', 6); ecrire() }
async function sortir() { $('noir').style.opacity = 1; await attendre(600); P.jetons -= 3; P.sorties++; const t = Math.round(P.temps), L = [['Parcouru', P.dist < 1000 ? Math.round(P.dist) + ' m' : (P.dist / 1000).toFixed(2).replace('.', ',') + ' km'], ['Durée', Math.floor(t / 60) + ' min ' + String(t % 60).padStart(2, '0')], ['Guichets vus', P.guichets.length], ['Vides rendues', P.rendus], ['Portes de trop', P.portes], ['Quai prévu', 'celui du départ'], ['Quai où on a foutu les pieds', 'un autre']]; $('bon').replaceChildren(...L.flatMap(([a, b]) => { const x = document.createElement('dt'), y = document.createElement('dd'); x.textContent = a; y.textContent = b; return [x, y] })); $('motfin').textContent = 'Vous êtes rentré au complet, par une porte de livraison où personne ne vous attendait.'; ecrire(); ouvrir('fin') }

// --- le carnet
function carnet() {
  $('num').textContent = P.graine; $('bilan').textContent = `${Math.round(P.dist)} m parcourus, ${pl(P.guichets.length, 'guichet')}, ${pl(P.rendus, 'vide rendue', 'vides rendues')}. Aucun mur extérieur.`; $('journal').replaceChildren(...P.journal.slice(-14).reverse().map(j => { const l = document.createElement('li'); l.textContent = j.t + (j.a ? ', après « ' + j.a.toLowerCase() + ' »' : ''); return l }));
  const c = $('plan'), g = c.getContext('2d'), W = c.width, H = c.height, e = 13, X = x => W / 2 + (x - E.x) * e, Y = z => H / 2 + (z - E.z) * e; g.fillStyle = '#efe4b6'; g.fillRect(0, 0, W, H); g.strokeStyle = '#2f367222'; g.lineWidth = 1; for (let i = 0; i < W; i += 17) { g.beginPath(); g.moveTo(i + .5, 0); g.lineTo(i + .5, H); g.stroke() } for (let i = 0; i < H; i += 17) { g.beginPath(); g.moveTo(0, i + .5); g.lineTo(W, i + .5); g.stroke() }
  g.strokeStyle = g.fillStyle = '#26222a'; g.lineCap = 'round'; const vu = (x, z) => vus.has(Math.floor(x / 4) + ',' + Math.floor(z / 4)), i0 = Math.floor((E.x - W / 2 / e) / 2) - 1, i1 = i0 + W / e / 2 + 3, j0 = Math.floor((E.z - H / 2 / e) / 2) - 1, j1 = j0 + H / e / 2 + 3, tr = (i, j, k) => (monde.h(i, j, k) - .5) * 2.4; g.lineWidth = 2.6;
  for (let j = j0; j < j1; j++) for (let i = i0; i < i1; i++) { if (monde.arete(0, i, j) && vu(i * 2 + 1, j * 2)) { g.beginPath(); g.moveTo(X(i * 2) + tr(i, j, 1), Y(j * 2) + tr(i, j, 2)); g.lineTo(X(i * 2 + 2) + tr(i, j, 3), Y(j * 2) + tr(i, j, 4)); g.stroke() } if (monde.arete(1, i, j) && vu(i * 2, j * 2 + 1)) { g.beginPath(); g.moveTo(X(i * 2) + tr(i, j, 5), Y(j * 2) + tr(i, j, 6)); g.lineTo(X(i * 2) + tr(i, j, 7), Y(j * 2 + 2) + tr(i, j, 8)); g.stroke() } if (monde.forme(i, j).k === 'pilier' && vu(i * 2, j * 2)) g.fillRect(X(i * 2) - 3, Y(j * 2) - 3, 6, 6) }
  g.font = '700 15px "Courier Prime",monospace'; g.textAlign = 'center'; for (let b = Math.floor(j0 / 4); b <= j1 / 4; b++) for (let a = Math.floor(i0 / 4); a <= i1 / 4; a++) for (const q of monde.plan(a, b).C) { if (q.x === undefined || !vu(q.x, q.z)) continue; const n = { guichet: 'guichet', porte: 'porte', telephone: 'tél.', seau: 'seau' }[q.k]; if (!n) continue; const w = g.measureText(n).width + 6, [x, y] = q.devant ? [X(q.devant[0]), Y(q.devant[1])] : [X(q.x), Y(q.z)]; g.fillStyle = '#efe4b6d8'; g.fillRect(x - w / 2, y - 12, w, 17); g.fillStyle = '#2f3672'; g.fillText(n, x, y + 1) }
  g.fillStyle = '#a5261d'; g.beginPath(); g.arc(W / 2, H / 2, 6, 0, 7); g.fill(); g.strokeStyle = '#a5261d'; g.lineWidth = 3; g.beginPath(); g.moveTo(W / 2, H / 2); g.lineTo(W / 2 - Math.sin(E.l) * 17, H / 2 - Math.cos(E.l) * 17); g.stroke(); ouvrir('carnet');
}

// --- volets et commandes
const VOLETS = ['titre', 'pause', 'carnet', 'papier', 'fin']; function ouvrir(v) { mode = v; for (const x of VOLETS) $(x).hidden = x !== v; $('jeu').hidden = v !== 'jeu'; K.clear(); pad.x = pad.y = 0; $('manche').firstElementChild.style.transform = ''; if (v !== 'jeu' && document.pointerLockElement) document.exitPointerLock(); if (v === 'jeu') document.activeElement?.blur(); if (v === 'pause') $('ou').textContent = `Relevé n° ${P.graine}. La partie est gardée sur cet appareil.` }
function jouer() { S.ouvrir(); ouvrir('jeu'); traverse = 0; $('noir').style.opacity = 0; if (!doigt) garde(() => { const p = $('vue').requestPointerLock?.(); p?.catch?.(() => {}) }) }
function nouveau() { commencer(neuve()); ecrire(); pret = false; $('noir').style.opacity = 1; jouer(); $('noir').style.opacity = 1; const t = setInterval(() => { if (proches(1)) { clearInterval(t); $('noir').style.opacity = 0; accueil() } }, 60) }
const accueil = () => dire(doigt ? 'Une vide traîne près du guichet. Pouce gauche pour marcher, pouce droit pour regarder.' : 'Une vide traîne près du guichet. ZQSD pour marcher, Maj pour courir, E pour agir.', 8);
$('go').onclick = () => { const d = P.temps < 1; jouer(); if (d) accueil() }; $('neuf').onclick = $('recom').onclick = $('recom2').onclick = nouveau; $('reprendre').onclick = $('fc').onclick = $('fp').onclick = jouer; $('bp').onclick = () => ouvrir('pause'); $('bc').onclick = carnet; $('agir').onclick = agir; $('redesc').onclick = async () => { jouer(); $('noir').style.opacity = 1; await ailleurs({ x: E.x, y: 1, z: E.z, devant: [E.x, E.z], rot: 0 }) };
const allumer = () => { lampe = !lampe; $('bl').setAttribute('aria-pressed', lampe); S.bois({ x: E.x, y: 1.3, z: E.z }, .4) }; $('bl').onclick = allumer; $('rs').value = prefs.regard; $('rv').value = prefs.son; S.v = +prefs.son; const gp = () => garde(() => localStorage.setItem(CLE + '-prefs', JSON.stringify(prefs))); $('rs').oninput = e => { prefs.regard = +e.target.value; gp() }; $('rv').oninput = e => { prefs.son = +e.target.value; S.volume(prefs.son); gp() };
addEventListener('keydown', e => { if (e.repeat) return; if (e.code === 'Escape') { if (mode === 'jeu') ouvrir('pause'); else if (['pause', 'carnet', 'papier'].includes(mode)) jouer(); return } if (mode === 'carnet' && e.code === 'KeyC' || mode === 'papier' && e.code === 'KeyE') { jouer(); return } if (mode !== 'jeu') return; if (/^(Arrow|Space)/.test(e.code)) e.preventDefault(); K.add(e.code); if (e.code === 'KeyE' || e.code === 'Space') agir(); if (e.code === 'KeyF') allumer(); if (e.code === 'KeyC') carnet() }); addEventListener('keyup', e => K.delete(e.code)); addEventListener('blur', () => K.clear());
document.addEventListener('pointerlockchange', () => { if (!document.pointerLockElement && mode === 'jeu' && verrou) ouvrir('pause'); verrou = !!document.pointerLockElement }); let verrou = false;
const tourner = (dx, dy, k) => { E.l = mod(E.l - dx * k * prefs.regard, 2 * PI); E.h = Math.max(-1.35, Math.min(1.35, E.h - dy * k * prefs.regard)) };
addEventListener('mousemove', e => { if (mode === 'jeu' && document.pointerLockElement) tourner(e.movementX, e.movementY, .0021) });
const D = new Map(), V = $('vue'), ma = $('manche'); V.addEventListener('pointerdown', e => { if (mode !== 'jeu') return; if (e.pointerType === 'mouse') { if (document.pointerLockElement) { agir(); return } garde(() => V.requestPointerLock?.()?.catch?.(() => {})) } garde(() => V.setPointerCapture(e.pointerId)); const g = e.pointerType !== 'mouse' && e.clientX < innerWidth * .45 && ![...D.values()].some(d => d.g); D.set(e.pointerId, { x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, g, t: performance.now(), n: 0 }); if (g) { const r = ma.getBoundingClientRect(); ma.style.translate = `${e.clientX - (r.left + r.width / 2) + (ma.tx || 0)}px ${e.clientY - (r.top + r.height / 2) + (ma.ty || 0)}px`; ma.tx = e.clientX - (r.left + r.width / 2) + (ma.tx || 0); ma.ty = e.clientY - (r.top + r.height / 2) + (ma.ty || 0) } });
V.addEventListener('pointermove', e => { const d = D.get(e.pointerId); if (!d) return; if (d.g) { let x = (e.clientX - d.x0) / 52, y = (e.clientY - d.y0) / 52; const n = Math.hypot(x, y); if (n > 1) { x /= n; y /= n } pad.x = x; pad.y = y; ma.firstElementChild.style.transform = `translate(${x * 46}px,${y * 46}px)` } else if (!document.pointerLockElement) { tourner(e.clientX - d.x, e.clientY - d.y, .0052); d.n += Math.abs(e.clientX - d.x) + Math.abs(e.clientY - d.y) } d.x = e.clientX; d.y = e.clientY });
const lacher = e => { const d = D.get(e.pointerId); if (!d) return; D.delete(e.pointerId); if (d.g) { pad.x = pad.y = 0; ma.firstElementChild.style.transform = ''; ma.style.translate = ''; ma.tx = ma.ty = 0 } else if (d.n < 8 && performance.now() - d.t < 260) agir() }; V.addEventListener('pointerup', lacher); V.addEventListener('pointercancel', lacher); addEventListener('contextmenu', e => e.preventDefault());

// --- l'image
const rmax = Math.min(devicePixelRatio || 1, doigt ? 1.5 : 1.75); let ratio = Math.min(rmax, doigt ? 1.15 : 1.5), lent = 0, n = 0; const tailler = () => R.tailler(innerWidth, innerHeight, ratio); addEventListener('resize', tailler);
function mobiles() {
  const L = []; for (const o of M.values()) { if (Math.abs((o.cx + .5) * COTE - E.x) > 28 || Math.abs((o.cz + .5) * COTE - E.z) > 28) continue; for (const c of o.C) {
    if (c.k === 'bouteille' && !pris.has(c.id)) L.push({ n: 'bouteille-ambree', x: c.x, y: c.couchee ? .037 : 0, z: c.z, r: c.rot, i: c.couchee ? PI / 2 : 0, ombre: c.couchee ? .2 : .11 });
    else if (c.k === 'bordereau' && !pris.has(c.id)) L.push({ n: 'bordereau', x: c.x, y: c.y, z: c.z, r: c.y > .5 ? c.rot * PI / 2 : c.rot });
    else if (c.k === 'porte') { const a = ouvertes.get(c.id)?.a || 0; L.push({ n: 'porte-de-bureau', x: c.gond[0], y: 0, z: c.gond[1], r: c.rot * PI / 2 - a }) }
    else if (c.k === 'guichet') { const g = gui.get(c.id); if (g?.b) L.push({ n: 'bouteille-ambree', x: c.b[0], y: 1.0025, z: c.b[1], r: 1 }); if (g?.e === 2) L.push({ n: 'jeton-de-consigne', x: c.j[0], y: 1.0045, z: c.j[1], r: .4 }) } } } return L }
function dessiner() { const b = calme ? 0 : Math.min(1, (E.allure || 0) / 1.75), f = E.pied === undefined ? 0 : (E.marche - E.pied) / .74 * PI; let w = null; for (const o of ouvertes.values()) w = { ...o.c }; R.U.lampe.value += ((lampe ? 1 : 0) - R.U.lampe.value) * .4; R.image({ x: E.x, y: OEIL + Math.sin(f) * .022 * b, z: E.z, lacet: E.l + (mode === 'titre' && !calme ? Math.sin(temps * .13) * .10 : 0), tangage: E.h, roulis: Math.sin(f) * (E.cote ? 1 : -1) * .0022 * b, mobiles: mobiles(), plein, fenetre: w }) }
let t0 = 0, sauve = 0; function boucle(t) {
  requestAnimationFrame(boucle); const brut = t - t0, dt = Math.min(.05, brut / 1000); t0 = t; if (mode === 'pause' || mode === 'carnet' || mode === 'papier' || mode === 'fin') { S.ambiance(0); autour(); return } temps += dt; autour();
  if (mode === 'jeu') { if (M.has(Math.floor(E.x / COTE) + ',' + Math.floor(E.z / COTE)) && !traverse) { P.temps += dt; marcher(dt); vivre(dt); viser() } S.oreille(E.x, OEIL, E.z, E.l); let b = 0; for (const o of M.values()) for (const q of o.neons) { const d = Math.hypot(q.x - E.x, q.z - E.z); if (d < 9) b += (1 - d / 9) ** 2 } S.ambiance(noirV ? 0 : .12 + Math.min(1, b * .8)); if (temps > finDit) $('dit').classList.remove('la'); if ((sauve += dt) > 4) { sauve = 0; Object.assign(P, { x: E.x, z: E.z, l: E.l, h: E.h }); ecrire() } }
  dessiner(); if (brut < 250) { lent += brut; if (++n >= 45) { const m = lent / n; lent = n = 0; if (m > 23 && ratio > .6) { ratio = Math.max(.6, ratio * .86); tailler() } else if (m < 14.5 && ratio < rmax) { ratio = Math.min(rmax, ratio * 1.07); tailler() } } }
}
(async () => {
  const h = window.claude?.hot; h?.snapshot?.(() => { if (!P) return null; Object.assign(P, { x: E.x, z: E.z, l: E.l, h: E.h }); return P }); const veille = h?.ready ? await new Promise(r => { h.ready(r); setTimeout(() => r(null), 1500) }) : h?.data, sv = (veille?.v === 1 ? veille : null) || lireP(); commencer(sv || neuve()); tailler();
  $('aide').textContent = doigt ? 'Pouce gauche : marcher, à fond pour courir. Pouce droit : regarder. Mieux avec un casque.' : 'ZQSD ou flèches, souris, Maj pour courir, E pour agir, F pour la lampe, C pour le carnet. Mieux avec un casque.';
  const av = [0, 0]; autour(); const pompe = setInterval(autour, 30);
  try { await R.charger((i, k) => { av[i] = Math.min(1, k); $('barre').firstElementChild.style.width = (av[0] * .6 + av[1] * .4) * 92 + '%' }) } catch (e) { $('go').textContent = 'Le décor n’a pas pu être chargé'; $('aide').textContent = String(e.message || e); clearInterval(pompe); return }
  // les pièces arrivées avant le décor sont reposées
  const L = [...M.keys()]; for (const k of L) { M.delete(k); R.retirer(k) } while (!proches(2)) { autour(); await attendre(30) } clearInterval(pompe); R.compiler(); $('barre').classList.add('fini'); const g = $('go'); g.disabled = false; g.textContent = sv && P.temps > 1 ? 'Reprendre le relevé' : 'Entrer'; $('neuf').hidden = !(sv && P.temps > 1); pret = true; requestAnimationFrame(t => { t0 = t; boucle(t) });
})();
window.__jeu = { E, M, R, S, K, get P() { return P }, get cible() { return cible }, get mode() { return mode }, get ratio() { return ratio }, gui, ouvertes, agir, dessiner, noir: () => { suite = 1e9; noirV = { t: temps - 1, x: E.x, z: E.z } }, lampe: v => { lampe = v } };
