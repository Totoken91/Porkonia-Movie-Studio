// L'image du Guichet Zéro : les pièces de la bibliothèque posées par milliers, éclairées par les cartes de lumière de monde.js.
import * as THREE from 'three';
import { GLTFLoader } from './lib/GLTFLoader.js';
import { PAS, CASES, COTE, HAUT, LMAX, mod } from './monde.js';
export const RAYON = 4, CARTE = RAYON * 2 + 1, MONDE = CARTE * COTE, TUILES = CARTE * 2;
const LOIN = 31.5;

const COMMUN = `precision highp float; precision highp sampler2D;
uniform sampler2D tA, tB, tE; uniform vec3 oeil, lampeD; uniform vec4 vague; uniform vec2 cli; uniform float lampe, expo, temps;
const float MONDE = ${MONDE.toFixed(1)}, HAUT = ${HAUT.toFixed(1)}, LMAX = ${LMAX.toFixed(2)};
const float PLAFOND = .55; const vec3 NEON = vec3(1.0, .875, .66), REBOND = vec3(1.0, .90, .66);
vec2 carte(vec2 p) { return (p + .1) / MONDE; }
float vagueA(vec2 p) { return mix(vague.w, 1.0, smoothstep(vague.z - 1.5, vague.z + 1.5, distance(p, vague.xy))); }
// la lumière reçue par une surface tournée vers N, prise un peu devant elle (D)
vec3 recue(vec3 p, vec3 D, vec3 N) {
  vec2 u = carte((p + D).xz); vec4 a = texture(tA, u), b = texture(tB, u); a *= a * LMAX; b.rg *= b.rg * LMAX; vec3 w = N * N;
  float lat = (N.x > 0.0 ? a.r : a.g) * w.x + (N.z > 0.0 ? a.b : a.a) * w.z; lat *= mix(1.0, .74, smoothstep(1.35, 2.5, p.y)) * mix(.66, 1.0, smoothstep(0.0, .55, p.y));
  float c = (1.0 - b.b * (1.0 - cli.x) - b.a * (1.0 - cli.y)) * vagueA(p.xz); return (NEON * (lat + (N.y > 0.0 ? b.r * w.y : 0.0)) + REBOND * (N.y > 0.0 ? 0.0 : b.g * w.y * PLAFOND)) * c; }
float pave(vec2 p) { vec4 e = texture(tE, carte(p)); return e.r + e.g * cli.x + e.b * cli.y; }
vec3 torche(vec3 p, vec3 N) { vec3 o = oeil + vec3(0.0, -.22, 0.0), L = o - p; float d = length(L); L /= d; float c = dot(-L, lampeD), k = smoothstep(.80, .965, c) * .55 + smoothstep(.93, .992, c) * .75; return vec3(1.0, .93, .78) * lampe * k * max(0.0, dot(N, L)) * 7.5 / (1.2 + d * d); }
float ha(vec2 p) { p = fract(p * vec2(.1031, .1030)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x); }
float br(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(ha(i), ha(i + vec2(1, 0)), f.x), mix(ha(i + vec2(0, 1)), ha(i + vec2(1, 1)), f.x), f.y); }
vec3 sortie(vec3 c, vec3 p) {      // l'air un peu sale au loin, puis la courbe du capteur
  float d = distance(p, oeil), f = 1.0 - exp(-pow(d / 21.0, 2.4)); vec3 air = vec3(.150, .128, .040) * mix(.12, 1.0, vague.w); c = mix(c, air, f); c *= expo;
  c = c * (2.51 * c + .03) / (c * (2.43 * c + .59) + .14); c = mix(vec3(dot(c, vec3(.3, .59, .11))), c, 1.04); c = clamp(c, 0.0, 1.0); c = mix(c * 12.92, 1.055 * pow(max(c, vec3(1e-5)), vec3(1.0 / 2.4)) - .055, step(.0031308, c)); return c + (ha(gl_FragCoord.xy) - .5) / 255.0; }`;
const SOMMET = `precision highp float; in vec3 position, normal; in vec2 uv; in vec4 sorte; in vec4 pose; in vec2 etat; uniform mat4 vueP; out vec3 vP, vN; out vec2 vU; flat out float vE; out vec4 vS;
void main() { float c = cos(pose.w), s = sin(pose.w), a = cos(etat.y), b = sin(etat.y); vec3 p = position, n = normal; p = vec3(p.x, p.y * a - p.z * b, p.y * b + p.z * a); n = vec3(n.x, n.y * a - n.z * b, n.y * b + n.z * a); p = vec3(p.x * c + p.z * s, p.y, -p.x * s + p.z * c) + pose.xyz; vN = vec3(n.x * c + n.z * s, n.y, -n.x * s + n.z * c); vP = p; vU = uv; vE = etat.x; vS = sorte; gl_Position = vueP * vec4(p, 1.0); }`;
const MATIERE = COMMUN + `
uniform sampler2D tC, tN, tR, tD, tU, tF, tZ; in vec3 vP, vN; in vec2 vU; flat in float vE; in vec4 vS; out vec4 o;
// la grande échelle, lue dans l'usure de la moquette ; tout se raccorde sur 72 m, le pas du recalage
float ample(vec2 p) { return textureLod(tU, p / 24.0, 3.0).g / .090; }
float humide(vec2 p) { return smoothstep(1.03, .90, textureLod(tU, p / 36.0 + .37, 4.5).g / .090); }
mat3 repere(vec3 p, vec3 n, vec2 u) { vec3 a = dFdx(p), b = dFdy(p); vec2 s = dFdx(u), t = dFdy(u); vec3 q = cross(b, n), r = cross(n, a), T = q * s.x + r * t.x, B = q * s.y + r * t.y; float d = max(dot(T, T), dot(B, B)); float k = d == 0.0 ? 0.0 : inversesqrt(d); return mat3(T * k, B * k, n); }
void main() {
  vec3 G = normalize(vN), V = oeil - vP; float d = length(V); V /= d;
  if (vS.a > .5 && vS.a < 1.5) { float k = (vE < .5 ? 1.0 : vE < 1.5 ? cli.x : cli.y) * vagueA(vP.xz); vec2 q = fract(vU); o = vec4(sortie(mix(vec3(.26, .25, .16), vec3(9.0, 9.0, 6.4), k), mix(vP, oeil, .55)), 1.0); return; }
  float eau = 0.0; bool nu = vS.a > 1.5; vec3 C = nu ? vS.rgb : texture(tC, vU).rgb * vS.rgb, N = G; vec3 R = nu ? vec3(1.0, .16, 0.0) : texture(tR, vU).rgb;
  if (!nu) { vec3 m = texture(tN, vU).xyz * 2.0 - 1.0; m.xy *= vec2(RELIEF, -RELIEF); N = normalize(repere(-V * d, G, vU) * m); }
  float ro = clamp(R.g, .08, 1.0), me = R.b;
#ifdef DETAIL
  if (d < 7.0) { vec2 u = (abs(G.y) > .7 ? vP.xz : abs(G.x) > .7 ? vP.zy : vP.xy) / DETAIL; vec3 t = texture(tD, u).rgb; float k = smoothstep(7.0, 1.5, d); C *= 1.0 + (t.b - .5) * 2.0 * DC * k; vec2 g = (t.rg - .5) * DN * k; N = normalize(N + (abs(G.y) > .7 ? vec3(g.x, 0.0, g.y) : abs(G.x) > .7 ? vec3(0.0, g.y, g.x) : vec3(g, 0.0))); }
#endif
#ifdef SOL
  { vec2 p = vP.xz; C = texture(tU, p / 8.0).rgb; C = mix(vec3(.150, .088, .030), C, .74) * .80; float a = ample(p); C *= mix(1.0, a, .40); C = mix(C, dot(C, vec3(.3, .6, .1)) * vec3(1.47, .945, .36), .5);
    vec3 f = texture(tF, p).rgb, f2 = texture(tF, vec2(p.y, -p.x) * 3.0).rgb; float k = smoothstep(4.0, .9, d); C *= 1.0 + (f.b - .5) * 1.4 + (f2.b - .5) * .9 * k; vec2 g = (f.rg - .5) * .9 + (f2.rg - .5) * .7 * k; N = normalize(vec3(g.x, 1.0, -g.y));
    eau = humide(p) * smoothstep(1.02, .84, texture(tU, p / 8.0, 2.0).g / .090); C *= 1.0 - .38 * eau; }
#endif
#ifdef PLAFOND_
  { vec2 p = vP.xz; vec3 z1 = texture(tZ, p / 8.0).rgb, z2 = texture(tZ, vec2(p.y, -p.x) * 7.0 / 72.0 + .31).rgb; float k = mix(.25, 1.0, humide(p)); vec3 z = mix(vec3(1.0), z1, k) * mix(vec3(1.0), z2, humide(p)); C = mix(C, dot(C, vec3(.3, .6, .1)) * vec3(1.06, 1.0, .80), .45); C *= pow(z, vec3(2.05, 2.35, 2.2)) * mix(1.0, ample(p), .30); }
#endif
  vec3 D = G * DECALE; float oc = R.r;
#ifdef MUR
  C *= mix(.80, 1.08, br(vP.xz * .55 + vec2(vP.y * .35, 0.0))); C *= mix(vec3(.93, .87, .66), vec3(1.0), smoothstep(.0, .9, vP.y + .45 * br(vP.xz * 3.0 + vP.y)));
#endif
  vec3 E = recue(vP, D, N); 
#ifdef MUR
  E *= clamp(1.0 + (N.y - G.y) * .8, .4, 1.7);
#endif
  vec3 T = torche(vP, N);
#ifdef PLAT
  { vec2 u = carte(vP.xz); float a = texture(tE, u).a; E *= mix(.42, 1.0, a * a); }
  if (G.y < 0.0) { float g = 0.0; for (int i = 0; i < 4; i++) { float a = float(i) * 1.5708 + .6; g += pave(vP.xz + vec2(cos(a), sin(a)) * .24); } E += NEON * g * .055 * vagueA(vP.xz); }
#endif
  vec3 c = C * (1.0 - me) * (E + .012 * NEON * vague.w + T) * mix(1.0, oc, .8);
  // les reflets : les pavés du plafond vus dans ce qui brille, et la torche
  float f0 = .04, br_ = 1.0 - ro;
#ifdef SOL
  br_ = eau * .14;
#endif
  if (br_ > .05) { vec3 S = reflect(-V, normalize(mix(G, N, me > .5 ? 1.0 : .30))), F = mix(vec3(f0), C, me); F += (1.0 - F) * pow(1.0 - max(0.0, dot(N, V)), 5.0) * br_; vec3 amb = recue(vP, D, S) * .55; float n = 0.0;
    if (S.y > .05) { float t = (HAUT - vP.y) / S.y; if (t < 26.0) { vec2 h = vP.xz + S.xz * t, e = vec2(.06 + ro * .28) * t * .28, sa = normalize(S.xz + 1e-4); n = (pave(h) * 2.0 + pave(h + sa * e * 1.6) + pave(h - sa * e * 1.6) + pave(h + vec2(-sa.y, sa.x) * e) + pave(h - vec2(-sa.y, sa.x) * e)) / 6.0 * vagueA(h); } }
    vec3 H = normalize(V + normalize(oeil + vec3(.05, -.2, .0) - vP)); float s = pow(max(0.0, dot(N, H)), mix(260.0, 14.0, ro)); float pres = clamp(dot(E, vec3(.33)) * 2.2, 0.0, 1.0); c += F * (amb * (me > .5 ? 1.0 : .35) + NEON * n * (me > .5 ? 2.6 : 1.3) * br_ * pres) + F * s * br_ * length(T) * 5.0; }
  o = vec4(sortie(c, vP), 1.0); }`;

export class Rendu {
  constructor(toile, petit) {
    const R = this.R = new THREE.WebGLRenderer({ canvas: toile, antialias: true, powerPreference: 'high-performance', alpha: false }); R.setClearColor(0x0b0903, 1); R.autoClear = true; R.outputColorSpace = THREE.LinearSRGBColorSpace; R.info.autoReset = true; this.petit = petit;
    this.S = new THREE.Scene(); this.C = new THREE.PerspectiveCamera(66, 1, .05, 60); this.S.matrixWorldAutoUpdate = false;
    const n = CARTE * CASES, carte = () => { const t = new THREE.DataTexture(new Uint8Array(n * n * 4), n, n, THREE.RGBAFormat); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; return t };
    this.cartes = [carte(), carte(), carte()]; this.bout = new THREE.DataTexture(new Uint8Array(CASES * CASES * 4), CASES, CASES, THREE.RGBAFormat);
    this.U = { tA: { value: this.cartes[0] }, tB: { value: this.cartes[1] }, tE: { value: this.cartes[2] }, oeil: { value: new THREE.Vector3() }, lampeD: { value: new THREE.Vector3(0, 0, -1) }, lampe: { value: 0 }, vague: { value: new THREE.Vector4(0, 0, -9, 1) }, cli: { value: new THREE.Vector2(1, 1) }, expo: { value: .60 }, temps: { value: 0 }, vueP: { value: new THREE.Matrix4() } };
    this.fond = new THREE.Color(); this.pieces = new Map(); this.lots = new Map(); this.tampon = new Int32Array(TUILES * TUILES); this.tour = 0; this.base = [0, 0]; this.tri = 0;
  }
  async charger(avance) {
    const L = new GLTFLoader(), lire = async (u, i, poids) => { const r = await fetch(u); if (!r.ok) throw new Error(u + ' : ' + r.status); const q = r.body.getReader(), m = []; let n = 0; for (;;) { const { done, value } = await q.read(); if (done) break; m.push(value); n += value.length; avance(i, n / poids) } return L.parseAsync(await new Blob(m).arrayBuffer(), '') };
    const taille = window.POIDS || [8.3e6, 5e6], [a, b] = await Promise.all([lire('murs.glb', 0, taille[0]), lire('objets.glb', 1, taille[1])]), T = new THREE.TextureLoader(), det = {}; for (const k of ['papier', 'pierre']) { const t = det[k] = await T.loadAsync('detail-' + k + '.webp'); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4 }
    for (const [k, f] of [['tU', 'moquette-usure'], ['tF', 'moquette-fibre'], ['tZ', 'aureoles']]) { const t = await T.loadAsync(f + '.webp'); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = this.petit ? 4 : 8; if (k === 'tU') t.colorSpace = THREE.SRGBColorSpace; this.U[k] = { value: t } }
    const an = Math.min(this.petit ? 4 : 8, this.R.capabilities.getMaxAnisotropy()), blanc = new THREE.DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1); blanc.needsUpdate = true; this.blanc = blanc;
    for (const g of [a, b]) { g.scene.updateMatrixWorld(true); for (const r of g.scene.children) { const nom = (r.userData.name || r.name).replace(/^kit:?/, ''), mm = []; r.traverse(x => { if (x.isMesh) mm.push(x) }); this.piece(nom, mm, det, an) } }
    this.ombre(); this.quais = await T.loadAsync('quais.webp'); this.quais.colorSpace = THREE.SRGBColorSpace; this.fenetre();
  }
  piece(nom, mm, det, an) {
    const P = [], N = [], U = [], K = [], I = [], v = new THREE.Vector3(), nm = new THREE.Matrix3(); let map, nor, rug, rayon = 0, haut = 0;
    for (const x of mm) { const m = x.material, g = x.geometry, n = P.length / 3, p = g.attributes.position, q = g.attributes.normal, u = g.attributes.uv; if (/liquide/.test(m.name)) continue;
      const lum = /neon_jaune/.test(m.name), nu = !m.map && !lum; if (m.map) { map = m.map; nor = m.normalMap; rug = m.roughnessMap } nm.getNormalMatrix(x.matrixWorld); const c = /verre/.test(m.name) ? [.030, .011, .003] : [m.color.r, m.color.g, m.color.b];
      for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).applyMatrix4(x.matrixWorld); P.push(v.x, v.y, v.z); rayon = Math.max(rayon, Math.hypot(v.x, v.z)); haut = Math.max(haut, v.y); v.fromBufferAttribute(q, i).applyMatrix3(nm).normalize(); N.push(v.x, v.y, v.z); u ? U.push(u.getX(i), u.getY(i)) : U.push(0, 0); K.push(...c, lum ? 1 : nu ? 2 : 0) } for (let i = 0; i < g.index.count; i++) I.push(g.index.getX(i) + n) }
    const sorte = /^(cloison|pilier|guichet)/.test(nom) ? 'mur' : /^moquette/.test(nom) ? 'sol' : /^faux/.test(nom) ? 'plafond' : 'objet';
    for (const t of [map, nor, rug]) if (t) { if (this.petit && t.image.width > 1024) { const c = document.createElement('canvas'); c.width = c.height = 1024; const x = c.getContext('2d'); x.imageSmoothingQuality = 'high'; x.drawImage(t.image, 0, 0, 1024, 1024); t.image.close?.(); t.image = c; t.flipY = false } t.anisotropy = an; t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; t.needsUpdate = true }
    const d = { mur: { MUR: 1, RELIEF: '1.4', DECALE: '.13', DETAIL: '.085', DC: '.16', DN: '.20' }, sol: { PLAT: 1, SOL: 1, RELIEF: '1.0', DECALE: '0.0' }, plafond: { PLAT: 1, PLAFOND_: 1, RELIEF: '.8', DECALE: '0.0', DETAIL: '.16', DC: '.13', DN: '.25' }, objet: { RELIEF: '1.0', DECALE: '.06' } }[sorte];
    const M = new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: SOMMET, fragmentShader: MATIERE, defines: d, uniforms: { ...this.U, tC: { value: map || this.blanc }, tN: { value: nor || this.blanc }, tR: { value: rug || this.blanc }, tD: { value: det[{ mur: 'papier', plafond: 'pierre' }[sorte]] || this.blanc } } });
    const G = new THREE.InstancedBufferGeometry(); const at = (n, t, k) => G.setAttribute(n, new THREE.BufferAttribute(new Float32Array(t), k)); at('position', P, 3); at('normal', N, 3); at('uv', U, 2); at('sorte', K, 4); G.setIndex(I); this.ajouter(nom, G, M, { rayon, haut, sorte, ordre: { mur: 1, objet: 2, sol: 3, plafond: 4 }[sorte], tri: I.length / 3 });
  }
  ajouter(nom, G, M, o) { const max = o.sorte === 'objet' ? 256 : 1024; G.setAttribute('pose', new THREE.InstancedBufferAttribute(new Float32Array(max * 4), 4).setUsage(THREE.DynamicDrawUsage)); G.setAttribute('etat', new THREE.InstancedBufferAttribute(new Float32Array(max * 2), 2).setUsage(THREE.DynamicDrawUsage)); const m = new THREE.Mesh(G, M); m.frustumCulled = false; m.renderOrder = o.ordre; G.instanceCount = 0; this.S.add(m); this.pieces.set(nom, { ...o, G, M, m, a: G.attributes.pose, b: G.attributes.etat, n: 0, max }) }
  ombre() {      // une ombre douce sous ce qui est posé par terre
    const G = new THREE.InstancedBufferGeometry(); G.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, 0, -1, 1, 0, -1, 1, 0, 1, -1, 0, 1]), 3)); G.setIndex([0, 2, 1, 0, 3, 2]);
    const M = new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, transparent: true, depthWrite: false, uniforms: this.U, vertexShader: 'precision highp float; in vec3 position; in vec4 pose; in vec2 etat; uniform mat4 vueP; out vec2 q; void main() { q = position.xz; gl_Position = vueP * vec4(position * etat.x + pose.xyz, 1.0); }', fragmentShader: 'precision highp float; in vec2 q; out vec4 o; void main() { float r = length(q); o = vec4(.02, .012, .004, .62 * pow(max(0.0, 1.0 - r), 1.6)); }' }); this.ajouter('ombre', G, M, { rayon: .5, haut: 0, sorte: 'objet', ordre: 5, tri: 2 });
  }
  fenetre() {      // derrière la porte crème : les Quais superposés, vus de très loin
    const M = new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, side: THREE.DoubleSide, uniforms: { ...this.U, tQ: { value: this.quais }, axe: { value: new THREE.Vector2(0, 1) }, M: { value: new THREE.Matrix4() } }, vertexShader: 'precision highp float; in vec3 position; uniform mat4 vueP, M; out vec3 p; void main() { p = (M * vec4(position, 1.0)).xyz; gl_Position = vueP * vec4(p, 1.0); }', fragmentShader: COMMUN + 'uniform sampler2D tQ; uniform vec2 axe; in vec3 p; out vec4 o; void main() { vec3 d = normalize(p - oeil); float f = max(.12, -dot(d.xz, axe)), x = dot(d.xz, vec2(axe.y, -axe.x)) / f, y = d.y / f; vec2 u = vec2(.5 + x * .34, .52 + y * .45); u = clamp(u, .01, .99); vec3 c = texture(tQ, u).rgb; o = vec4(sortie(c * 1.15, oeil), 1.0); }' });
    const g = new THREE.PlaneGeometry(1.085, 2.045); g.translate(0, 1.0225, -.10); this.fen = new THREE.Mesh(g, M); this.fen.frustumCulled = false; this.fen.visible = false; this.fen.renderOrder = 2; this.S.add(this.fen);
  }
  compiler() { for (const p of this.pieces.values()) p.G.instanceCount = 1; this.C.updateMatrixWorld(); this.R.compile(this.S, this.C); this.R.render(this.S, this.C); for (const p of this.pieces.values()) p.G.instanceCount = 0 }
  // --- un morceau calculé arrive : ses pièces et ses trois petites cartes de lumière
  poser(m) {
    const cle = m.cx + ',' + m.cz, px = mod(m.cx, CARTE) * CASES, pz = mod(m.cz, CARTE) * CASES, L = []; [m.A, m.B, m.E].forEach((d, k) => { this.bout.image.data.set(d); this.bout.needsUpdate = true; this.R.state.activeTexture(33984 /* sinon three peut écrire dans la texture d'une autre unité */); this.R.copyTextureToTexture(this.bout, this.cartes[k], null, new THREE.Vector2(px, pz)) });
    for (const [n, x, y, z, r, v] of m.P) { const p = this.pieces.get(n); if (!p) continue; const q = Math.min(p.rayon, 2), t = new Set(); for (const a of [-q, q]) for (const b of [-q, q]) t.add(this.tuile(x + a * .98, z + b * .98)); t.add(this.tuile(x, z)); L.push({ p, x, y, z, r: r * Math.PI / 2, v, t: [...t] }); if (p.sorte === 'objet' && y < .1 && !/sangle|huisserie/.test(n)) L.push({ p: this.pieces.get('ombre'), x, y: .004, z, r: 0, v: p.rayon * 1.55, t: [...t] }) }
    this.lots.set(cle, { cx: m.cx, cz: m.cz, L });
  }
  tuile(x, z) { return mod(Math.floor((z + .1) / 4), TUILES) * TUILES + mod(Math.floor((x + .1) / 4), TUILES) }
  retirer(cle) { this.lots.delete(cle) }
  // --- ce qu'on voit vraiment : des rayons partent de l'œil et s'arrêtent aux cloisons
  regarder(x, z, lacet, demi, plein) {
    const t = ++this.tour, T = this.tampon, n = Math.max(90, Math.ceil(demi * 2 / .0062)), s = .19; T[this.tuile(x, z)] = t; for (const [a, b] of [[.5, .5], [.5, -.5], [-.5, .5], [-.5, -.5]]) T[this.tuile(x + a, z + b)] = t;
    for (let i = 0; i <= n; i++) { const a = lacet - demi + i / n * demi * 2, dx = -Math.sin(a) * s, dz = -Math.cos(a) * s; let px = x, pz = z; for (let k = 0; k < 172; k++) { px += dx; pz += dz; T[this.tuile(px, pz)] = t; const c = plein(px, pz); if (c === 1 || c === 3) { T[this.tuile(px + dx * 1.5, pz + dz * 1.5)] = t; break } } }
  }
  image(o) {      // o : x, y, z, lacet, tangage, roulis, mobiles, plein
    const C = this.C, B = this.base = [Math.round(o.x / MONDE) * MONDE, Math.round(o.z / MONDE) * MONDE], U = this.U; C.position.set(o.x - B[0], o.y, o.z - B[1]); C.rotation.set(o.tangage, o.lacet, o.roulis || 0, 'YXZ'); C.updateMatrixWorld(true); U.vueP.value.multiplyMatrices(C.projectionMatrix, C.matrixWorldInverse); U.oeil.value.copy(C.position); C.getWorldDirection(U.lampeD.value);
    const demi = Math.min(Math.PI, Math.atan(Math.tan(C.fov * Math.PI / 360) * Math.hypot(1, C.aspect)) * (1 + Math.abs(o.tangage) * .5) + .06); this.regarder(o.x, o.z, o.lacet, Math.abs(o.tangage) > .75 ? Math.PI : demi, o.plein);
    for (const p of this.pieces.values()) p.n = 0; const t = this.tour, T = this.tampon, mettre = (p, x, y, z, r, v, i) => { if (p.n >= p.max) return; const a = p.a.array, b = p.b.array, k = p.n++; a[k * 4] = x - B[0]; a[k * 4 + 1] = y; a[k * 4 + 2] = z - B[1]; a[k * 4 + 3] = r; b[k * 2] = v; b[k * 2 + 1] = i };
    for (const l of this.lots.values()) { if (Math.abs((l.cx + .5) * COTE - o.x) > LOIN + 5 || Math.abs((l.cz + .5) * COTE - o.z) > LOIN + 5) continue; for (const e of l.L) { let vu = false; for (const q of e.t) if (T[q] === t) { vu = true; break } if (!vu) continue; const d = Math.hypot(e.x - o.x, e.z - o.z); if (d > (e.p.sorte === 'objet' ? 22 : LOIN + 3)) continue; mettre(e.p, e.x, e.y, e.z, e.r, e.v || 0, 0) } }
    for (const e of o.mobiles) { const p = this.pieces.get(e.n); if (!p || T[this.tuile(e.x, e.z)] !== t && Math.hypot(e.x - o.x, e.z - o.z) > 3) continue; mettre(p, e.x, e.y, e.z, e.r, e.v || 0, e.i || 0); if (e.ombre) mettre(this.pieces.get('ombre'), e.x, .004, e.z, 0, e.ombre, 0) }
    this.tri = 0; for (const p of this.pieces.values()) { p.G.instanceCount = p.n; p.m.visible = p.n > 0; this.tri += p.n * p.tri; if (p.n) { p.a.clearUpdateRanges(); p.b.clearUpdateRanges(); p.a.addUpdateRange(0, p.n * 4); p.b.addUpdateRange(0, p.n * 2); p.a.needsUpdate = p.b.needsUpdate = true } }
    const f = o.fenetre; this.fen.visible = !!f; if (f) { const u = this.fen.material.uniforms; u.M.value.makeRotationY(f.rot * Math.PI / 2).setPosition(f.x - B[0], 0, f.z - B[1]); u.axe.value.set(Math.sin(f.rot * Math.PI / 2), Math.cos(f.rot * Math.PI / 2)) }
    { const w = (.12 + .88 * U.vague.value.w) * U.expo.value, t = x => { x *= w; return x = Math.min(1, x * (2.51 * x + .03) / (x * (2.43 * x + .59) + .14)), x < .0031 ? x * 12.92 : 1.055 * x ** (1 / 2.4) - .055 }; this.fond.setRGB(t(.150), t(.128), t(.040), THREE.LinearSRGBColorSpace); this.R.setClearColor(this.fond, 1) }      // le vide au bout des couloirs a la couleur de l'air
    const V = U.vague.value, vx = V.x, vy = V.y; V.x -= B[0]; V.y -= B[1]; this.R.render(this.S, C); V.x = vx; V.y = vy;
  }
  tailler(l, h, ratio) { this.R.setPixelRatio(ratio); this.R.setSize(l, h, false); this.C.aspect = l / h; this.C.fov = l > h ? 64 : 82; this.C.updateProjectionMatrix() }
}
