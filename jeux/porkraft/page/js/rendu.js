// Affichage : tout le monde 3D passe par une seule matière (pile de petites textures 128 x 128).
import * as THREE from './three.module.min.js';
import { TEX as X } from './textures.js';
import * as F from './modeles.js';
import { PROF, AXE, ETAGE, DX, DZ, PIECES, RANGS, RESSOURCES } from './donnees.js';
import { cle } from './monde.js'; import { machine, tapis, portillon, depot, objet } from './machines.js'; import { VueFerme } from './vueferme.js';
const { Maille, mat } = F, CH = 16, V = (x, y, z) => new THREE.Vector3(x, y, z);
const SOLEIL = V(.46, .74, .5).normalize(), NL = 7;

const COMMUN = `
uniform sampler2DArray tex; uniform vec3 uAmb, uSol, uDir, uFog; uniform vec2 uFogD; uniform float uNuit, uTemps; uniform vec4 uL[${NL}]; uniform vec3 uLC[${NL}];
vec3 lampes(vec3 p, vec3 n){ vec3 s=vec3(0.); for(int i=0;i<${NL};i++){ vec3 d=uL[i].xyz-p; float r=uL[i].w; if(r<=0.) continue; float l=length(d); float a=clamp(1.-l/r,0.,1.); s+=uLC[i]*a*a*(.35+.65*max(dot(n,d/max(l,.01)),0.)); } return s; }
vec3 brume(vec3 c, float d){ return mix(c,uFog,clamp((d-uFogD.x)/(uFogD.y-uFogD.x),0.,1.)); }`;

export class Rendu {
  constructor(canvas) {
    this.r = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance' }); this.r.outputColorSpace = THREE.LinearSRGBColorSpace; this.r.autoClear = false;
    this.s = new THREE.Scene(); this.sm = new THREE.Scene(); this.cam = new THREE.PerspectiveCamera(68, 4 / 3, .07, 260); this.cam.rotation.order = 'YXZ'; this.camM = new THREE.PerspectiveCamera(50, 4 / 3, .02, 5);
    this.u = { tex: { value: null }, uAmb: { value: V(.6, .6, .7) }, uSol: { value: V(.6, .55, .45) }, uDir: { value: SOLEIL }, uFog: { value: V(.6, .7, .95) }, uFogD: { value: new THREE.Vector2(62, 128) }, uNuit: { value: 0 }, uTemps: { value: 0 }, uL: { value: Array.from({ length: NL }, () => new THREE.Vector4()) }, uLC: { value: Array.from({ length: NL }, () => V(0, 0, 0)) } };
    this.chunks = new Map(); this.sales = new Map(); this.lampes = []; this.parts = []; this.portes = new Map(); this.dyn = new THREE.Group(); this.s.add(this.dyn); this.jets = []; this.fumees = [];
  }
  async charge(base = 'img/') {
    const img = f => new Promise((ok, non) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => non(new Error('image absente : ' + f)); i.src = base + f; });
    const [t, c, n] = await Promise.all([img('textures.png'), img('collines.png'), img('nuages.png')]);
    const q = document.createElement('canvas'); q.width = t.width; q.height = t.height; const g = q.getContext('2d', { willReadFrequently: true }); g.drawImage(t, 0, 0); const d = g.getImageData(0, 0, t.width, t.height).data;
    const a = new THREE.DataArrayTexture(new Uint8Array(d.buffer), 128, 128, t.height / 128); a.wrapS = a.wrapT = THREE.RepeatWrapping; a.magFilter = THREE.NearestFilter; a.minFilter = THREE.NearestMipmapLinearFilter; a.generateMipmaps = true; a.needsUpdate = true; this.u.tex.value = a;
    this.mObj = this.matiere(); this.mFant = this.matiere({ transparent: true, depthWrite: false }, 'uniform vec4 uTeinte;', 'o=vec4(mix(o.rgb,uTeinte.rgb*(.6+.6*dot(o.rgb,vec3(.33))),.8),uTeinte.a);', { uTeinte: { value: new THREE.Vector4(.3, 1, .35, .55) } });
    this.mChad = this.matiere({ transparent: true }, '', 'o.a=.6;'); this.mSol = this.matiereSol(); this.ciel(c, n); this.particules(); this.visees(); this.instances(); this.ferme = new VueFerme(this);
  }
  matiere(opt = {}, decl = '', fin = '', plus = {}) {
    return new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, side: THREE.FrontSide, ...opt, uniforms: { ...this.u, ...plus },
      vertexShader: `in vec2 couche; in vec3 teinte; out vec2 vUv; out vec3 vN,vP,vC; flat out vec2 vL; out float vD; void main(){ vec4 p=vec4(position,1.); vec3 n=normal;
        #ifdef USE_INSTANCING
        p=instanceMatrix*p; n=mat3(instanceMatrix)*n;
        #endif
        p=modelMatrix*p; vP=p.xyz; vN=normalize(mat3(modelMatrix)*n); vUv=uv; vL=couche; vC=teinte;
        #ifdef USE_INSTANCING_COLOR
        vC*=instanceColor;
        #endif
        vec4 e=viewMatrix*p; vD=length(e.xyz); gl_Position=projectionMatrix*e; }`,
      fragmentShader: `precision highp float; precision highp sampler2DArray; in vec2 vUv; in vec3 vN,vP,vC; flat in vec2 vL; in float vD; out vec4 o; ${COMMUN} ${decl}
        void main(){ float c=vL.x, e=vL.y; vec2 uv=vUv; if(c==${X.eau}.) uv+=vec2(floor(uTemps*6.)/64.,0.); if(c==${X.biere}.||c==${X.mousse}.||c==${X.braise}.) uv.y-=floor(uTemps*${'14.'})/32.;
        if((e==2.&&uNuit>.5)||e==3.) c=${X.fenetre_nuit}.; if(e==4.) uv.y-=uTemps; vec4 t=texture(tex,vec3(uv,c)); if(t.a<.5) discard; vec3 n=normalize(vN); vec3 l=uAmb*(.86+.14*n.y)+uSol*max(dot(n,uDir),0.)+lampes(vP,n); vec3 k=t.rgb*vC*l; if(e==1.||c==${X.fenetre_nuit}.) k=t.rgb*vC*1.12; o=vec4(brume(k,vD),1.); ${fin} }` });
  }
  matiereSol() {
    return new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, uniforms: this.u,
      vertexShader: `in vec3 poids; in float ombre; out vec3 vN,vP,vW; out float vO,vD; void main(){ vP=position; vN=normal; vW=poids; vO=ombre; vec4 e=viewMatrix*vec4(position,1.); vD=length(e.xyz); gl_Position=projectionMatrix*e; }`,
      fragmentShader: `precision highp float; precision highp sampler2DArray; in vec3 vN,vP,vW; in float vO,vD; out vec4 o; ${COMMUN}
        float h(vec2 p){ p=mod(p,512.); return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); }
        void main(){ vec3 n=normalize(vN); vec2 uv=n.y>.5?vP.xz*.5:vec2(vP.x+vP.z,-vP.y)*.5; float b=(h(floor(uv*64.))*.5+h(floor(uv*16.)+7.)*.5-.5)*.62;
        vec3 c=texture(tex,vec3(uv,${X.herbe}.)).rgb; float g=.93+.16*sin(vP.x*.21)*sin(vP.z*.17+1.); c*=vec3(g*1.12,g*1.12,g); vec3 t=texture(tex,vec3(uv,${X.terre}.)).rgb; if(vW.x+b>.5) c=t; if(vW.y+b*.7>.5) c=texture(tex,vec3(uv,${X.pave}.)).rgb; c*=1.-vW.z;
        vec3 l=uAmb+uSol*max(dot(n,uDir),0.)*vO+lampes(vP,n); o=vec4(brume(c*l,vD),1.); }` });
  }
  ciel(img, nu) {
    const g = new THREE.SphereGeometry(200, 16, 10), m = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, side: THREE.BackSide, depthWrite: false, depthTest: false, uniforms: { haut: { value: V(0, 0, 0) }, bas: { value: V(0, 0, 0) }, uNuit: this.u.uNuit }, vertexShader: 'out vec3 d; void main(){ d=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: `precision highp float; in vec3 d; out vec4 o; uniform vec3 haut,bas; uniform float uNuit; void main(){ vec3 n=normalize(d); float h=clamp(n.y*1.7,0.,1.); h=floor(h*24.)/24.; o=vec4(mix(bas,haut,pow(h,.6)),1.); if(uNuit>.35&&n.y>.05){ vec2 q=floor(vec2(atan(n.x,n.z)*150.,n.y*170.)); float s=fract(sin(dot(q,vec2(127.1,311.7)))*43758.5); if(s>.9965) o.rgb+=vec3(.7,.7,.6)*(uNuit-.3); } }` });
    this.dome = new THREE.Mesh(g, m); this.dome.renderOrder = -10; this.dome.frustumCulled = false; this.s.add(this.dome);
    const T = i => { const t = new THREE.Texture(i); t.magFilter = THREE.NearestFilter; t.minFilter = THREE.LinearFilter; t.generateMipmaps = false; t.wrapS = THREE.RepeatWrapping; t.needsUpdate = true; return t; };
    const plat = (t, o = {}) => new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { t: { value: t }, k: { value: V(1, 1, 1) }, fog: this.u.uFog, f: { value: o.f || 0 } }, vertexShader: 'out vec2 u; void main(){ u=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: 'precision highp float; in vec2 u; out vec4 o; uniform sampler2D t; uniform vec3 k,fog; uniform float f; void main(){ vec4 c=texture(t,u); if(c.a<.3) discard; o=vec4(mix(c.rgb*k,fog,f*(1.-u.y)*.9),c.a); }' });
    this.mPan = plat(T(img), { f: .55 }); this.pan = new THREE.Mesh(new THREE.CylinderGeometry(190, 190, 44, 40, 1, true), this.mPan); this.pan.renderOrder = -8; this.pan.frustumCulled = false; this.s.add(this.pan);
    this.mNu = plat(T(nu)); this.nuages = new THREE.Group(); for (let k = 0; k < 13; k++) { const a = k / 13 * 6.283 + Math.sin(k * 9) * .2, grand = k % 2, w = grand ? 46 : 36, ge = new THREE.PlaneGeometry(w, grand ? 14 : 14); const U = ge.attributes.uv; const [u0, v0, uw, vh] = grand ? [100 / 256, 0, 120 / 256, 36 / 128] : [0, 0, 88 / 256, 34 / 128]; for (let q = 0; q < 4; q++) U.setXY(q, u0 + U.getX(q) * uw, 1 - v0 - vh + U.getY(q) * vh); const me = new THREE.Mesh(ge, this.mNu); const y = 40 + (k * 37 % 50); me.position.set(Math.cos(a) * 165, y, Math.sin(a) * 165); me.lookAt(0, y * .6, 0); me.renderOrder = -9; this.nuages.add(me); } this.s.add(this.nuages);
  }
  /** heure : 0 minuit, .5 midi */
  heure(h) {
    const a = Math.sin((h - .25) * 6.28319), j = Math.min(1, Math.max(0, a * 2.4 + .5)), c = Math.max(0, 1 - Math.abs(a) * 3.2), mix = (x, y, t) => x.map((v, k) => v + (y[k] - v) * t); this.jour = j;
    const amb = mix(mix([.27, .3, .5], [.66, .66, .74], j), [.66, .5, .52], c * .6), sol = mix(mix([.1, .13, .24], [.66, .6, .48], j), [.62, .34, .16], c * .7), haut = mix(mix([.03, .035, .14], [.24, .29, .93], j), [.28, .2, .5], c * .7), bas = mix(mix([.1, .12, .27], [.5, .6, .98], j), [.95, .5, .32], c * .75);
    this.u.uAmb.value.set(...amb); this.u.uSol.value.set(...sol); this.u.uFog.value.set(...mix(bas, [.6, .68, .8], j * .6)); this.u.uNuit.value = 1 - j; const D = this.dome.material.uniforms; D.haut.value.set(...haut); D.bas.value.set(...bas); this.mPan.uniforms.k.value.set(amb[0] + sol[0] * .6, amb[1] + sol[1] * .6, amb[2] + sol[2] * .6); this.mNu.uniforms.k.value.set(...mix([.2, .22, .36], [1, 1, 1], j).map((v, k) => v + c * [.1, -.15, -.2][k]));
  }
  // ---------------------------------------------------------------- monde
  monte(m) {
    this.demonte(); this.m = m; m.ecoute = (x, z, q) => this.salit(x, z, q); for (let cz = 0; cz < m.n / CH; cz++) for (let cx = 0; cx < m.n / CH; cx++) this.chunks.set(cle(cx, cz), { cx, cz });
    for (const k of this.chunks.keys()) this.sales.set(k, 7); this.reconstruit(1e9); this.pan.position.set(m.n / 2, 19, m.n / 2); this.centre = V(m.n / 2, 0, m.n / 2); this.fixes();
  }
  demonte() { for (const c of this.chunks.values()) for (const q of ['sol', 'obj', 'tuy']) if (c[q]) { this.s.remove(c[q]); c[q].geometry.dispose(); } this.chunks.clear(); this.sales.clear(); for (const o of [...this.dyn.children]) { this.dyn.remove(o); } this.portes.clear(); this.ble && (this.ble.visible = false); this.parts.length = 0; }
  salit(x, z, q) { const b = q === 'sol' ? 5 : q === 'tuyau' ? 4 : 3, R = q === 'toit' ? 12 : q === 'bati' ? 4 : 1; for (let cz = Math.floor((z - R) / CH); cz <= Math.floor((z + R) / CH); cz++) for (let cx = Math.floor((x - R) / CH); cx <= Math.floor((x + R) / CH); cx++) { const k = cle(cx, cz); if (this.chunks.has(k)) this.sales.set(k, (this.sales.get(k) || 0) | (q === 'bati' || q === 'toit' ? b : b)); } this.vuesSales = true; }
  toutSale(b = 2) { for (const k of this.chunks.keys()) this.sales.set(k, (this.sales.get(k) || 0) | b); }
  reconstruit(max = 3) {
    let n = 0; for (const [k, b] of this.sales) { if (n++ >= max) break; this.sales.delete(k); const c = this.chunks.get(k); if (b & 1) this.remplace(c, 'sol', this.geoSol(c), this.mSol); if (b & 2) this.remplace(c, 'obj', this.geoObj(c), this.mObj); if (b & 4) this.remplace(c, 'tuy', this.geoTuy(c), this.mObj); }
  }
  remplace(c, q, g, m) { if (c[q]) { c[q].geometry.dispose(); c[q].geometry = g; } else { c[q] = new THREE.Mesh(g, m); c[q].matrixAutoUpdate = false; this.s.add(c[q]); } g.computeBoundingSphere(); }
  toits2m(i, j) { const m = this.m, r = m.toits.get(cle(i, j)); if (!r) return -99; return m.niveaux.get(cle(i, j)) + r.k * ETAGE + .7; }
  ombre(x, y, z) { let o = 1; const kx = SOLEIL.x / SOLEIL.y, kz = SOLEIL.z / SOLEIL.y; for (let h = .5; h < 9; h += .8) { const t = this.toits2m(Math.floor((x + kx * h) / 2), Math.floor((z + kz * h) / 2)); if (t > y + h) return .28; } for (const a of this.arbres(x, z)) { const d = Math.hypot(a.x - .9 - x, a.z - 1 - z); if (d < 2 * a.e) o = Math.min(o, .45 + .5 * d / (2 * a.e)); } return o; }
  arbres(x, z) { if (!this.grA || this.grM !== this.m) { this.grM = this.m; this.grA = new Map(); for (const a of this.m.decors) if (a.t === 'arbre' || a.t === 'sapin') for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) { const k = cle(Math.floor(a.x / 4) + i, Math.floor(a.z / 4) + j); if (!this.grA.has(k)) this.grA.set(k, []); this.grA.get(k).push(a); } } return this.grA.get(cle(Math.floor(x / 4), Math.floor(z / 4))) || []; }
  geoSol(c) {
    const m = this.m, n = m.n, p = [], no = [], w = [], o = [], id = []; const G = CH + 1, x0 = c.cx * CH, z0 = c.cz * CH, sh = new Float32Array(G * G);
    for (let b = 0; b < G; b++) for (let a = 0; a < G; a++) sh[b * G + a] = this.ombre(x0 + a, m.hv(x0 + a, z0 + b), z0 + b);
    const norm = (x, z) => { const a = m.hv(x - 1, z) - m.hv(x + 1, z), b = m.hv(x, z - 1) - m.hv(x, z + 1), l = Math.hypot(a, 2, b); return [a / l, 2 / l, b / l]; };
    const pt = (x, y, z, nn, t, pv, som, om) => { p.push(x, y, z); no.push(...nn); w.push(t, pv, som); o.push(om); return p.length / 3 - 1; };
    for (let b = 0; b < CH; b++) for (let a = 0; a < CH; a++) {
      const x = x0 + a, z = z0 + b, q = z * n + x, N = [[x, z], [x + 1, z], [x + 1, z + 1], [x, z + 1]];
      if (!m.trou[q]) { const re = m.remue[q], I = N.map(([X, Z]) => { const g = Z * (n + 1) + X; let t = m.terre[g], bord = 0; if (!re) for (const [e, f] of [[-1, -1], [0, -1], [-1, 0], [0, 0]]) { const r = (Z + f) * n + X + e; if (m.trou[r]) bord = 1; } return pt(X, m.h[g], Z, norm(X, Z), re ? Math.max(t, .78) : Math.max(t, bord * .62), re ? 0 : bord ? 0 : m.pave[g], re ? .1 : 0, sh[(Z - z0) * G + X - x0]); }); ((x + z) & 1) ? id.push(I[0], I[2], I[1], I[0], I[3], I[2]) : id.push(I[0], I[3], I[1], I[1], I[3], I[2]); continue; }
      const nb = [m.trou[q - n], m.trou[q + 1], m.trou[q + n], m.trou[q - 1]], f = (k, X, Z) => { let sx = 0, sz = 0; for (const [u, v] of [[-1, -1], [0, -1], [-1, 0], [0, 0]]) if (!m.trou[(Z + v) * n + X + u]) { sx += u ? 1 : -1; sz += v ? 1 : -1; } return [X + Math.sign(sx) * .13, m.hv(X, Z) - PROF, Z + Math.sign(sz) * .13]; };
      const fo = N.map(([X, Z], k) => f(k, X, Z)), I = fo.map(([X, Y, Z]) => pt(X, Y, Z, [0, 1, 0], 1, 0, .42, .3)); id.push(I[0], I[3], I[1], I[1], I[3], I[2]);
      [[1, 0, 0, [0, 0, 1]], [2, 1, 1, [-1, 0, 0]], [3, 2, 2, [0, 0, -1]], [0, 3, 3, [1, 0, 0]]].forEach(([k0, k1, d, nn]) => { if (nb[d]) return; const A = N[k0], Bb = N[k1], i0 = pt(A[0], m.hv(...A), A[1], nn, 1, 0, .1, .7), i1 = pt(Bb[0], m.hv(...Bb), Bb[1], nn, 1, 0, .1, .7), i2 = pt(...fo[k1], nn, 1, 0, .5, .3), i3 = pt(...fo[k0], nn, 1, 0, .5, .3); id.push(i0, i1, i2, i0, i2, i3); });
    }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(no, 3)); g.setAttribute('poids', new THREE.Float32BufferAttribute(w, 3)); g.setAttribute('ombre', new THREE.Float32BufferAttribute(o, 1)); g.setIndex(id); return g;
  }
  geoObj(c) {
    const m = this.m, M = new Maille(), i0 = c.cx * 8, j0 = c.cz * 8; if (!this.parCh || this.parM !== m) { this.parM = m; this.parCh = new Map(); for (const o of m.decors) { const k = cle(Math.floor(o.x / CH), Math.floor(o.z / CH)); if (!this.parCh.has(k)) this.parCh.set(k, []); this.parCh.get(k).push(o); } }
    for (const o of this.parCh.get(cle(c.cx, c.cz)) || []) { if ((o.t === 'herbes' || o.t === 'buisson') && (m.niveaux.has(cle(o.x >> 1, o.z >> 1)) || m.trou[Math.floor(o.z) * m.n + Math.floor(o.x)] || m.remue[Math.floor(o.z) * m.n + Math.floor(o.x)])) continue; o.t === 'depot' ? depot(M, m, o) : F.decor(M, m, o); }
    for (const k of this.portesDe(c)) { const d = this.portes.get(k); if (d) { this.dyn.remove(d.g); this.portes.delete(k); } }
    for (let i = i0; i < i0 + 8; i++) for (let j = j0; j < j0 + 8; j++) {
      for (let k = 0; k < 4; k++) { const b = i + ',' + j + ','; for (let d = 0; d < 2; d++) { const q = b + d + ',' + k, w = m.murs.get(q); if (!w) continue; F.mur(M, m, q, w); if (w.t === 'porte' || w.t === 'portillon') this.porte(q, w, i, j, d, k); } const f = m.sols.get(b + k); if (f) F.sol(M, m, b + k, f); const e = m.escaliers.get(b + k); if (e) F.escalier(M, i, j, k, m.niveaux.get(cle(i, j)), e.r); F.poteau(M, m, i, j, k);
        for (let a = 0; a < 2; a++) for (let z = 0; z < 2; z++) { const q = (2 * i + a) + ',' + (2 * j + z) + ',' + k, me = m.meubles.get(q); if (me) F.meuble(M, me.t, 2 * i + a, (m.niveaux.get(cle(i, j)) ?? m.terrain(2 * i + a + .5, 2 * j + z + .5)) + k * ETAGE, 2 * j + z, me.r, me.allume); } }
      if (m.toits.has(cle(i, j))) F.toit(M, m, i, j); const q = m.machines.get(cle(i, j)); if (q) machine(M, q.t, 2 * i + 1, m.yMachine(i, j), 2 * j + 1, q.r);
    }
    if (m.tapis.size) for (let x = c.cx * CH; x < c.cx * CH + CH; x++) for (let z = c.cz * CH; z < c.cz * CH + CH; z++) { const T = m.tapis.get(cle(x, z)); if (T) tapis(M, m, T); }
    for (const a of m.maisons()) { if (!a.complet || a.atelier) continue; const q = a.cases[Math.min(1, a.cases.length - 1)], t = m.travee(...q); if (Math.floor(q[0] / 8) !== c.cx || Math.floor(q[1] / 8) !== c.cz || !t) continue; const u = t.pos * 2 + 1, h = F.hauteurToit(t, u); F.cheminee(M, 2 * q[0] + 1, t.y + h - .3, 2 * q[1] + 1, .3, 1.5); a.fumee = [2 * q[0] + 1, t.y + h + 1.4, 2 * q[1] + 1]; }
    const la = (l, f) => { if (l && Math.floor(l.x / CH) === c.cx && Math.floor(l.z / CH) === c.cz) f(M, m, l); }; la(m.lieux.brasserie, F.brasserie); la(m.ateliers.fumoir, F.fumoir);
    for (const a of Object.values(m.ateliers)) if (Math.floor(a.cx / CH) === c.cx && Math.floor(a.cz / CH) === c.cz) { const y = m.terrain(a.cx, a.cz); F.caisse(M, a.cx - 1.05, y - .03, a.cz + .1, .6, .2); F.caisse(M, a.cx - .95, y + .57, a.cz + .1, .48, .6); }
    return M.geo();
  }
  portesDe(c) { const l = []; for (const k of this.portes.keys()) { const [i, j] = k.split(',').map(Number); if (i >> 3 === c.cx && j >> 3 === c.cz) l.push(k); } return l; }
  porte(k, w, i, j, d, e) { if (!this.gPorte) { const M = new Maille(); M.boite(0, .02, -.035, .98, 2.1, .035, X.porte, { plein: 1 }); this.gPorte = M.geo(); } const pt = w.t === 'portillon'; if (pt && !this.gPortillon) this.gPortillon = portillon(); const g = new THREE.Group(), me = new THREE.Mesh(pt ? this.gPortillon : this.gPorte, this.mObj); g.position.set(2 * i + (d ? 0 : pt ? .15 : .51), w.L + e * ETAGE, 2 * j + (d ? (pt ? 1.85 : 1.49) : 0)); g.rotation.y = d ? Math.PI / 2 : 0; g.add(me); this.dyn.add(g); this.portes.set(k, { g, me, x: 2 * i + (d ? 0 : 1), z: 2 * j + (d ? 1 : 0), y: w.L + e * ETAGE, a: 0, b: 0 }); }
  geoTuy(c) { const m = this.m, M = new Maille(); for (const p of m.tuyaux.values()) { if (p.x >> 4 !== c.cx || p.z >> 4 !== c.cz) continue; const cache = !m.trou[p.z * m.n + p.x]; if (cache && !['source', 'robinet', 'vanne', 'pompe'].includes(p.t)) continue; F.tuyau(M, m, p); } return M.geo(); }
  fixes() {   // objets animés propres à la carte
    const m = this.m; this.piles = {}; for (const [k, a] of Object.entries(m.ateliers)) { const M = new Maille(); F.PILES[k === 'fumoir' ? 'jambons' : k](M); const me = new THREE.Mesh(M.geo(), this.mObj); me.position.set(a.cx, m.terrain(a.cx, a.cz), a.cz); this.dyn.add(me); this.piles[k] = me; }
    if (!this.ble) { const M = new Maille(); M.croix(0, 0, 0, 1.15, 1.25, X.ble, { n: 2, r: .5 }); this.ble = new THREE.InstancedMesh(M.geo(), this.mObj, 2400); this.ble.frustumCulled = false; this.s.add(this.ble); } this.plantes();
    if (m.ateliers.fumoir) { const a = m.ateliers.fumoir, y = m.niveaux.get(cle(a.x >> 1, a.z >> 1)); this.jamb = []; for (let k = 0; k < 6; k++) { const M = new Maille(); F.jambon(M, 0, 0, 0, 1); const me = new THREE.Mesh(M.geo(), this.mObj); me.position.set(a.x - .1 + k * .46, y + 2.05, a.z + 1.95); this.dyn.add(me); this.jamb.push(me); } }
    if (m.lieux.lavoir) { const M = new Maille(); for (let k = 0; k < 9; k++) { const a = k * 2.4; M.tube([V(Math.cos(a) * .9 * (k % 3) / 2 * 1.4, 0, Math.sin(a) * .5), V(Math.cos(a) * .9 * (k % 3) / 2 * 1.4, .45, Math.sin(a) * .5), V(Math.cos(a) * .9 * (k % 3) / 2 * 1.4, .75, Math.sin(a) * .5)], [.75, .62, .2], 7, X.mousse, { bouts: 1, tour: 2 }); } this.mousse = new THREE.Mesh(M.geo(), this.mObj); this.mousse.position.set(m.lieux.lavoir.x, m.terrain(m.lieux.lavoir.x, m.lieux.lavoir.z) + .3, m.lieux.lavoir.z); this.mousse.scale.y = .001; this.mousse.visible = false; this.dyn.add(this.mousse); }
    // plan d'eau du ruisseau
    if (m.ruisseau) { const M = new Maille(); for (let z = 0; z < m.n; z += 4) for (let x = 92; x < 116; x += 4) { let bas = false; for (const [a, b] of [[0, 0], [4, 0], [0, 4], [4, 4], [2, 2]]) bas = bas || m.hv(x + a, z + b) < -.5; if (bas) M.quad(V(x, -.55, z + 4), V(x + 4, -.55, z + 4), V(x + 4, -.55, z), V(x, -.55, z), X.eau, [x / 3, z / 3 + 4 / 3, x / 3 + 4 / 3, z / 3]); } const me = new THREE.Mesh(M.geo(), this.mObj); this.dyn.add(me); }
  }
  plantes() { this.ble.visible = true; this.bleIdx = [...this.m.ble.keys()].slice(0, 2400).map(k => k.split(',').map(Number)); this.majBle(); }
  majBle() { const o = new THREE.Matrix4(); this.bleIdx.forEach(([x, z], i) => { const v = this.m.ble.get(cle(x, z)), e = v === undefined ? 0 : v > 0 ? .07 : 1; this.ble.setMatrixAt(i, mat(x + .5, this.m.terrain(x + .5, z + .5) - .05, z + .5, (x * 7 + z * 3) % 3, [e ? 1 : 0, e, e ? 1 : 0])); }); this.ble.count = this.bleIdx.length; this.ble.instanceMatrix.needsUpdate = true; void o; if (this.ferme.m === this.m && this.ferme.hIdx) this.ferme.majHoublon(); }
  // ---------------------------------------------------------------- plan du réseau, aperçu
  visees() { this.apG = new THREE.Mesh(new THREE.BufferGeometry(), this.mFant); this.apG.visible = false; this.apG.frustumCulled = false; this.apL = new THREE.LineSegments(new THREE.BufferGeometry(), new THREE.LineBasicMaterial({ color: 0x8dff8d })); this.apL.visible = false; this.apL.frustumCulled = false; this.s.add(this.apG, this.apL); }
  apercu(v) {
    const k = v ? JSON.stringify(v) + this.m.version : null; if (k === this.apK) return; this.apK = k; this.apG.visible = this.apL.visible = !!v; if (!v) return;
    if (v.tourne || (v.i === undefined && v.x === undefined)) { this.apG.visible = this.apL.visible = false; return; } const g = F.apercu(this.m, v).geo(); this.apG.geometry.dispose(); this.apG.geometry = g; this.apL.geometry.dispose(); this.apL.geometry = new THREE.EdgesGeometry(g, 50); const c = v.trou ? [1, .72, .25] : v.ok ? [.35, 1, .4] : [1, .28, .2]; this.mFant.uniforms.uTeinte.value.set(...c, .5); this.apL.material.color.setRGB(...(v.trou ? [1, .8, .4] : v.ok ? [.55, 1, .55] : [1, .45, .4]));
  }
  instances() {
    const b = new THREE.BoxGeometry(1, 1, 1); this.plan = new THREE.InstancedMesh(b, new THREE.MeshBasicMaterial({ depthTest: false, transparent: true, opacity: .62 }), 4000); this.plan.setColorAt(0, new THREE.Color(1, 1, 1)); this.plan.frustumCulled = false; this.plan.renderOrder = 5; this.plan.visible = false; this.s.add(this.plan);
    const J = new Maille(); J.boite(-.5, 0, -.5, .5, 1, .5, X.biere, { e: 1 }); this.gJet = J.geo(); this.jet = new THREE.InstancedMesh(this.gJet, this.mObj, 120); this.jet.frustumCulled = false; this.jet.count = 0; this.s.add(this.jet);
    const R = new Maille(); R.boite(-.07, 0, -.13, .07, .05, .13, X.neutre, { e: 1 }); this.reg = new THREE.InstancedMesh(R.geo(), this.mObj, 3000); this.reg.setColorAt(0, new THREE.Color(1, 1, 1)); this.reg.frustumCulled = false; this.reg.count = 0; this.s.add(this.reg);
  }
  /** jauges de verre sur les tuyaux à l'air, et plan du réseau quand on tient une pièce */
  reseau(montre, cible) {
    const m = this.m, c = new THREE.Color(); let n = 0, r = 0; this.plan.visible = montre;
    for (const p of m.tuyaux.values()) {
      const nu = m.trou[p.z * m.n + p.x], y = m.terrain(p.x + .5, p.z + .5) - AXE, k = m.masque(p), f = p.plein;
      if (nu && r < 2990 && p.t !== 'source') { const d = k & 5 ? 0 : Math.PI / 2; this.reg.setMatrixAt(r, mat(p.x + .5, y + (p.t === 'te' || p.t === 'croix' ? .24 : p.t === 'vanne' ? .24 : p.t === 'coude' ? .13 : .165), p.z + .5, d)); this.reg.setColorAt(r++, c.setRGB(.16 + f * 1.1, .17 + f * .6, .18 + f * .02)); }
      if (montre && n < 3990) { const fuit = (p.ouverts && p.ouverts.length && p.plein >= 1) || p.fissure; if (fuit) c.setRGB(1, .25, .2); else c.setRGB(.35 + f * .65, .42 + f * .3, .5 - f * .38); for (let d = 0; d < 4; d++) if (k >> d & 1) { this.plan.setMatrixAt(n, mat(p.x + .5 + DX[d] * .25, y, p.z + .5 + DZ[d] * .25, 0, [DX[d] ? .5 : .1, .1, DZ[d] ? .5 : .1])); this.plan.setColorAt(n++, c); } }
    }
    this.reg.count = r; this.reg.instanceMatrix.needsUpdate = true; this.reg.instanceColor.needsUpdate = true; if (montre) { this.plan.count = n; this.plan.instanceMatrix.needsUpdate = true; this.plan.instanceColor.needsUpdate = true; } void cible;
  }
  robinets(l) { let n = 0; for (const p of l) { if (n >= 118) break; const y = this.m.terrain(p.x + .5, p.z + .5), d = [0, 1, 2, 3].find(q => this.m.masque(p) >> q & 1), ox = -DX[d] * .3, oz = -DZ[d] * .3; this.jet.setMatrixAt(n++, mat(p.x + .5 + ox, y + .36, p.z + .5 + oz, 0, [.055, .52, .055])); } this.jet.count = n; this.jet.instanceMatrix.needsUpdate = true; }
  // ---------------------------------------------------------------- particules carrées
  particules() { const N = this.NP = 900; const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(N * 3), 3)); g.setAttribute('couleur', new THREE.BufferAttribute(new Float32Array(N * 4), 4)); this.pts = new THREE.Points(g, new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, transparent: true, depthWrite: false, uniforms: { ...this.u, ech: { value: 400 } }, vertexShader: 'in vec4 couleur; out vec3 c; out float a; uniform float ech; uniform vec3 uAmb,uSol; void main(){ c=couleur.rgb*min(vec3(1.1),uAmb+uSol*.6+.12); a=min(1.,couleur.a*8.); vec4 e=modelViewMatrix*vec4(position,1.); gl_Position=projectionMatrix*e; gl_PointSize=max(1.,couleur.a*ech/-e.z); }', fragmentShader: 'precision highp float; in vec3 c; in float a; out vec4 o; void main(){ if(a<.02) discard; o=vec4(c,.9); }' })); this.pts.frustumCulled = false; this.pts.renderOrder = 4; this.s.add(this.pts); }
  jette(x, y, z, n, o = {}) { for (let k = 0; k < n && this.parts.length < this.NP; k++) { const v = o.v ?? 2, a = Math.random() * 6.283, h = Math.random() * (o.ecart ?? .5); this.parts.push({ x: x + (Math.random() - .5) * (o.zone ?? .3), y, z: z + (Math.random() - .5) * (o.zone ?? .3), vx: Math.cos(a) * h * v + (o.dx || 0), vy: (o.haut ?? 1) * v * (.6 + Math.random() * .6), vz: Math.sin(a) * h * v + (o.dz || 0), g: o.g ?? 9, t: 0, d: (o.duree ?? .8) * (.6 + Math.random() * .7), e: (o.e ?? .07) * (.6 + Math.random() * .8), ge: o.grandit || 0, c: o.c || [1, .96, .84] }); } }
  bougeParts(dt) { const P = this.pts.geometry.attributes.position.array, C = this.pts.geometry.attributes.couleur.array; let n = 0; this.parts = this.parts.filter(p => (p.t += dt) < p.d); for (const p of this.parts) { p.vy -= p.g * dt; p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt; if (p.g > 4) { const h = this.m.solBrut(p.x, p.z); if (p.y < h + .02) { p.y = h + .02; p.vx *= .6; p.vz *= .6; p.vy = 0; } } P.set([p.x, p.y, p.z], n * 3); C.set([...p.c, Math.max(.001, (p.e + p.ge * p.t) * (1 - (p.t / p.d) ** 3))], n * 4); n++; } this.pts.geometry.setDrawRange(0, n); this.pts.geometry.attributes.position.needsUpdate = true; this.pts.geometry.attributes.couleur.needsUpdate = true; }
  // ---------------------------------------------------------------- êtres
  etre(k, tenue) { const P = k === 'cochon' ? F.COCHON : k === 'chad' ? F.CHAD : F.CITOYEN; this.gE = this.gE || {}; const t = tenue === undefined ? '' : tenue, g = new THREE.Group(), mt = k === 'chad' || k === 'moi' ? this.mChad : this.mObj, G = n => this.gE[k + n + t] || (this.gE[k + n + t] = P[n](F.TENUES[t])), add = (n, x, y, z) => { const me = new THREE.Mesh(G(n), mt); me.position.set(x, y, z); g.add(me); return me; }; g.add(add('corps', 0, 0, 0)); g.P = {}; if (k === 'cochon') { g.P.tete = add('tete', 0, .6, -.46); g.P.p = [[-.17, .33, -.28], [.17, .33, -.28], [-.17, .33, .3], [.17, .33, .3]].map(q => add('patte', ...q)); } else { const C = k === 'chad'; g.P.tete = add('tete', 0, C ? 1.5 : 1.34, 0); g.P.b = [add('bras', C ? -.42 : -.29, 1.3, 0), add('bras', C ? .42 : .29, 1.3, 0)]; g.P.j = [add('jambe', -.12, .76, 0), add('jambe', .12, .76, 0)]; } this.dyn.add(g); return g; }
  // ---------------------------------------------------------------- outil en main
  main(n) { if (this.mainN === n) return; this.mainN = n; this.gO = this.gO || {}; if (this.mm) this.sm.remove(this.mm); if (!n) { this.mm = null; return; } this.mm = new THREE.Mesh(this.gO[n] || (this.gO[n] = F.OUTILS[n]()), this.mMain || (this.mMain = this.matiere({}, '', '', { uFogD: { value: new THREE.Vector2(900, 1000) }, uDir: { value: V(-.35, .8, .45).normalize() } }))); this.mm.frustumCulled = false; this.sm.add(this.mm); }
  lumieres(l, px, py, pz) { const q = l.map(a => [(a.x - px) ** 2 + (a.y - py) ** 2 + (a.z - pz) ** 2, a]).sort((a, b) => a[0] - b[0]); for (let k = 0; k < NL; k++) { const a = q[k] && q[k][1]; this.u.uL.value[k].set(a ? a.x : 0, a ? a.y : 0, a ? a.z : 0, a ? a.r : 0); if (a) this.u.uLC.value[k].set(...a.c); } }
  taille(w, h) { this.r.setSize(w, h, false); this.w = w; this.h = h; this.cam.aspect = this.camM.aspect = w / h; this.cam.fov = w / h < 1 ? 78 : 66; this.cam.updateProjectionMatrix(); this.camM.updateProjectionMatrix(); this.pts && (this.pts.material.uniforms.ech.value = h / (2 * Math.tan(this.cam.fov * Math.PI / 360))); }
  image(dt) { this.u.uTemps.value += dt; this.dome.position.copy(this.cam.position); this.pan.position.x = this.cam.position.x * .75 + this.centre.x * .25; this.pan.position.z = this.cam.position.z * .75 + this.centre.z * .25; this.nuages.position.set(this.cam.position.x, 0, this.cam.position.z); this.nuages.rotation.y += dt * .0025; this.r.clear(); this.r.render(this.s, this.cam); if (this.mm && !this.sansMain) { this.r.clearDepth(); const L = this.u.uL.value.map(v => v.clone()); void L; this.r.render(this.sm, this.camM); } }
  /** petites images des pièces pour la barre d'outils */
  icones() {
    const R = this.r, N = 64, rt = new THREE.WebGLRenderTarget(N, N), s = new THREE.Scene(), c = new THREE.OrthographicCamera(-1, 1, 1, -1, .1, 50), out = {}, faux = { tuyau: () => null, masque: p => this.m.constructor.prototype.masque.call(this.m, p), terrain: () => 0, murs: new Map(), toits: new Map(), sols: new Map(), niveaux: new Map(), habite: () => false, ySol: () => 0 }; this.heure(.5); const amb = this.u.uAmb.value.clone(); this.u.uAmb.value.set(1.15, 1.15, 1.2); const fd = this.u.uFogD.value.clone(); this.u.uFogD.value.set(900, 1000); const cv = document.createElement('canvas'); cv.width = cv.height = N; const g = cv.getContext('2d'), buf = new Uint8Array(N * N * 4);
    for (const t of [...new Set(RANGS.flat()), ...Object.keys(RESSOURCES).filter(r => !['cuivre', 'bois', 'pierre', 'tuiles', 'groins'].includes(r)).map(r => 'r_' + r)]) { const P = PIECES[t] || {}; let M, dir = [-.7, .62, 1]; if (t.startsWith('r_')) { M = new Maille(); objet(M, t.slice(2)); } else if (P.outil) { M = F.OUTILS[t === 'marteau' ? 'marteau' : t](); } else M = F.apercu(faux, { t, x: 0, z: 0, i: 0, j: 0, d: 0, k: 0, L: 0, r: t === 'te' ? 1 : t === 'coude' ? 1 : 0, y: 0 }); if (P.outil) dir = [-.9, .5, .25]; if (t === 'coude' || t === 'te' || t === 'croix' || t === 'droit') dir = t === 'droit' ? [1.2, .9, .9] : [-.35, 1.3, .9];
      const me = new THREE.Mesh(P.outil ? M : M.geo(), this.mObj); s.add(me); me.geometry.computeBoundingSphere(); const b = me.geometry.boundingSphere, rr = P.outil ? .3 : b.radius * .86, ce = P.outil ? V(0, .08, -.14) : b.center; c.left = c.bottom = -rr; c.right = c.top = rr; c.near = .01; c.position.copy(ce).addScaledVector(V(...dir).normalize(), 10); c.lookAt(ce); c.updateProjectionMatrix(); R.setRenderTarget(rt); R.setClearColor(0, 0); R.clear(); R.render(s, c); R.readRenderTargetPixels(rt, 0, 0, N, N, buf); const d = g.createImageData(N, N); for (let y = 0; y < N; y++) d.data.set(buf.subarray((N - 1 - y) * N * 4, (N - y) * N * 4), y * N * 4); const a = d.data, plein = i => a[i * 4 + 3] > 0; const src = Uint8Array.from({ length: N * N }, (_, i) => plein(i) ? 1 : 0); for (let y = 1; y < N - 1; y++) for (let x = 1; x < N - 1; x++) { const i = y * N + x; if (!src[i] && (src[i - 1] || src[i + 1] || src[i - N] || src[i + N])) { a[i * 4] = a[i * 4 + 1] = a[i * 4 + 2] = 18; a[i * 4 + 3] = 255; } } if (!P.outil) for (let i = 0; i < a.length; i += 4) if (src[i / 4]) for (let q = 0; q < 3; q++) a[i + q] = Math.min(255, a[i + q] * 1.45 + 12); g.putImageData(d, 0, 0); out[t] = cv.toDataURL(); s.remove(me); }
    R.setRenderTarget(null); this.u.uAmb.value.copy(amb); this.u.uFogD.value.copy(fd); rt.dispose(); return out;
  }
}
