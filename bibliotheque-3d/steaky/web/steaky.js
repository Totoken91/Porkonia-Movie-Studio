import * as T from 'three';
import {OrbitControls} from './OrbitControls.js';
import {GLTFLoader} from './GLTFLoader.js';
const $ = i => document.getElementById(i), RAD = Math.PI / 180, calme = matchMedia('(prefers-reduced-motion: reduce)').matches;
const clamp = (x, a, b) => Math.min(b, Math.max(a, x)), adouci = u => (u = clamp(u, 0, 1), u * u * (3 - 2 * u));
// valeur entre des clés [instant, valeur], départ et arrivée en douceur
const doux = (t, ...c) => { if (t <= c[0][0]) return c[0][1]; for (let i = 1; i < c.length; i++) if (t <= c[i][0]) return c[i - 1][1] + (c[i][1] - c[i - 1][1]) * adouci((t - c[i - 1][0]) / (c[i][0] - c[i - 1][0])); return c.at(-1)[1]; };

// --- la scène ---
const zone = $('scene'), R = new T.WebGLRenderer({antialias: true, powerPreference: 'high-performance'}); zone.prepend(R.domElement);
// le même rendu des couleurs que les images fixes (AgX), avec un peu plus de contraste et de couleur
T.ShaderChunk.tonemapping_pars_fragment = T.ShaderChunk.tonemapping_pars_fragment.replace('vec3 CustomToneMapping( vec3 color ) { return color; }', 'vec3 CustomToneMapping( vec3 color ) { vec3 c = pow(AgXToneMapping(color), vec3(1.42)); return clamp(mix(vec3(dot(c, vec3(.2126, .7152, .0722))), c, 1.22), 0., 1.); }');
R.toneMapping = T.CustomToneMapping; R.toneMappingExposure = 1.3; R.shadowMap.enabled = true; R.shadowMap.type = T.PCFSoftShadowMap;
const S = new T.Scene(), cam = new T.PerspectiveCamera(32, 1, .02, 20); cam.position.set(-.20, .33, .86);
const C = new OrbitControls(cam, R.domElement); C.target.set(.012, .135, .03); C.enableDamping = true; C.dampingFactor = .07; C.enablePan = false; C.minDistance = .26; C.maxDistance = 1.5; C.minPolarAngle = .25; C.maxPolarAngle = 1.53;
const cle = new T.SpotLight(0xfff0dd, 4.6, 4, .34, .7, 2); cle.position.set(-.45, .85, .95); cle.target.position.set(0, .1, 0); cle.castShadow = true; cle.shadow.mapSize.set(2048, 2048); cle.shadow.bias = -.0004; cle.shadow.normalBias = .006; cle.shadow.radius = 5; cle.shadow.camera.near = .4; cle.shadow.camera.far = 2.4;
const dos = new T.DirectionalLight(0xffb679, 1.1), froid = new T.DirectionalLight(0xbcd4ff, .5); dos.position.set(-1.2, 1, -.6); froid.position.set(1, .9, -.7); S.add(cle, cle.target, dos, froid);
// le flash de l'appareil photo, collé à l'œil de celui qui regarde : il allume les petits éclats mouillés
const flash = new T.PointLight(0xfff6ea, .95, 4, 2); flash.position.set(.05, .09, 0); cam.add(flash); S.add(cam);
function ambiance(pano) {
  pano.mapping = T.EquirectangularReflectionMapping; pano.colorSpace = T.SRGBColorSpace; S.background = pano; S.backgroundIntensity = 1.5; S.backgroundRotation.y = Math.PI / 2;
  const E = new T.Scene(), boule = new T.Mesh(new T.SphereGeometry(10, 48, 24), new T.MeshBasicMaterial({map: pano, side: T.BackSide})); boule.material.color.setScalar(1.5); boule.scale.x = -1; E.add(boule);
  // de grandes sources douces : ce sont elles qui coulent sur la langue
  const lampe = (x, y, z, l, h, f, c = 0xffffff) => { const m = new T.Mesh(new T.PlaneGeometry(l, h), new T.MeshBasicMaterial({color: c, side: T.DoubleSide})); m.material.color.multiplyScalar(f); m.position.set(x, y, z); m.lookAt(0, 0, 0); E.add(m); };
  lampe(.5, 6, .6, .7, 3.5, 11); lampe(-4.2, 3.6, 4, 1.1, 1.8, 13, 0xfff0dc); lampe(4.6, 2.6, 1.5, .8, 3.4, 6, 0xcfe0ff); lampe(-3, 3, -5, 3, 1.6, 6, 0xffb070); lampe(3, 3, -5, 2.4, 1.4, 5, 0xffc490);
  const P = new T.PMREMGenerator(R); S.environment = P.fromScene(E, .008, .1, 100).texture; S.environmentIntensity = .52; P.dispose();
}
const ajuster = () => { const l = zone.clientWidth, h = zone.clientHeight; R.setPixelRatio(Math.min(devicePixelRatio, 2)); R.setSize(l, h, false); cam.aspect = l / h; cam.fov = l < h ? clamp(32 / Math.min(1, cam.aspect * 1.25), 32, 52) : 32; cam.updateProjectionMatrix(); };
new ResizeObserver(ajuster).observe(zone); ajuster(); if (cam.aspect < 1) cam.position.sub(C.target).multiplyScalar(.86).add(C.target);

// --- les matières ---
const chaud = (m, f) => { m.emissive = new T.Color(.42 * f, .10 * f, .08 * f); m.emissiveMap = m.map; };      // la lumière qui traverse la chair
// la chair : la lumière y entre, le rouge s'y étale plus loin que le vert et le bleu ; un motif fin (papilles ou fibres) prend le relais de très près
const MOTIFS = {}, chair = (m, {motif, pas, pente, film, etale}) => {
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, {uMotif: {value: MOTIFS[motif]}, uPas: {value: new T.Vector2(...pas)}, uPente: {value: new T.Vector2(pente, film)}, uEtale: {value: new T.Vector3(...etale)}});
    const f = s.fragmentShader; s.fragmentShader = f
      .replace('#include <clipping_planes_pars_fragment>', '#include <clipping_planes_pars_fragment>\nuniform sampler2D uMotif; uniform vec2 uPas, uPente; vec3 motif; float maigre;')
      .replace('#include <lights_physical_pars_fragment>', 'uniform vec3 uEtale;\n' + T.ShaderChunk.lights_physical_pars_fragment.replace('reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );', `
        vec3 lisse = normalize(vNormal); float a = dot(geometryNormal, directLight.direction), b = dot(lisse, directLight.direction);
        vec3 w = uEtale, nl = mix(vec3(a), vec3(b), vec3(.75, .32, .22)); nl = saturate((nl + w) / (1. + w)); nl = pow(nl, 1. + w);
        reflectedLight.directDiffuse += nl * directLight.color * BRDF_Lambert(material.diffuseColor);
        reflectedLight.directDiffuse += vec3(.30, .045, .03) * uEtale.x * pow(saturate(dot(geometryViewDir, -directLight.direction + lisse * .35)), 3.) * directLight.color * RECIPROCAL_PI;`))
      .replace('#include <map_fragment>', `#include <map_fragment>
        motif = texture2D(uMotif, vMapUv * uPas).rgb * 2. - 1.; maigre = 1. - smoothstep(.10, .26, diffuseColor.g - diffuseColor.r * .18); ${motif === 'papilles' ? 'maigre = 1. - smoothstep(.80, .89, vMapUv.x);' : ''}
        diffuseColor.rgb *= 1. + motif.b * .55 * maigre;`)
      .replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nnormal = normalize(tbn * vec3(mapN.xy - motif.xy * uPente.x * maigre, mapN.z));')
      .replace('#include <clearcoat_normal_fragment_maps>', '#include <clearcoat_normal_fragment_maps>\nclearcoatNormal = normalize(tbn2 * vec3(clearcoatMapN.xy - motif.xy * uPente.y * maigre, clearcoatMapN.z));')
      .replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\nfloat sec = texture2D(uMotif, vMapUv * uPas * .043).b + .6 * texture2D(uMotif, vMapUv * uPas * .11 + .37).b; material.clearcoatRoughness = clamp(material.clearcoatRoughness * mix(.7, 2.4, smoothstep(.55, 1.05, sec)), .02, 1.); material.clearcoat *= mix(1., .55, smoothstep(.62, 1.05, sec));');
  }; m.customProgramCacheKey = () => motif; return m;
};
const MAT = {
  viande: m => Object.assign(physique(m), {clearcoat: .8, clearcoatRoughness: .13, clearcoatNormalMap: m.normalMap, clearcoatNormalScale: new T.Vector2(.6, .6), specularIntensity: .5, chaud: .06, chair: {motif: 'fibres', pas: [21.4, 21.4], pente: .55, film: .22, etale: [.34, .10, .08]}}),
  langue: m => Object.assign(physique(m), {clearcoat: 1, clearcoatRoughness: .055, clearcoatNormalMap: m.normalMap, clearcoatNormalScale: new T.Vector2(.32, .32), specularIntensity: .7, chaud: .09, chair: {motif: 'papilles', pas: [18, 13], pente: .45, film: .13, etale: [.55, .20, .16]}}),
  paupieres: m => Object.assign(physique(m), {clearcoat: .8, clearcoatRoughness: .15, clearcoatNormalMap: m.normalMap, clearcoatNormalScale: new T.Vector2(.5, .5), chaud: .2}),
  assiette: m => Object.assign(physique(m), {clearcoat: .45, clearcoatRoughness: .08}),
  bois: m => Object.assign(physique(m), {clearcoat: .15, clearcoatRoughness: .25}),
  cornee: () => reflet(.02, 1.0), verre: () => Object.assign(reflet(.03, .55), {side: T.DoubleSide}),
  jus: () => new T.MeshPhysicalMaterial({color: 0x4a0503, envMapIntensity: .04, roughness: .10, transparent: true, opacity: .86, clearcoat: .5, clearcoatRoughness: .05, polygonOffset: true, polygonOffsetFactor: -1}),
  biere: () => new T.MeshPhysicalMaterial({color: 0x9c4a08, envMapIntensity: .3, roughness: .05, transparent: true, opacity: .93, emissive: 0x7a3300, emissiveIntensity: .2}),
  blanc: m => Object.assign(m, {roughness: .32}), iris: m => { m = physique(m); m.specularIntensity = 0; m.color.setScalar(.8); m.envMapIntensity = .7; return m; }
};
const physique = m => { const p = new T.MeshPhysicalMaterial(); T.MeshStandardMaterial.prototype.copy.call(p, m); p.defines = {STANDARD: '', PHYSICAL: ''}; return p; };
const reflet = (r, f) => new T.MeshPhysicalMaterial({color: 0, roughness: r, metalness: 0, ior: 1.45, envMapIntensity: 1.6 * f, transparent: true, blending: T.AdditiveBlending, depthWrite: false});
const PARTIE = {viande: 'viande', langue: 'langue', paupieres: 'oeil', blanc: 'oeil', cornee: 'oeil', iris: 'oeil'};

// --- charger ---
class Images {      // décode les textures sans passer par une adresse blob:
  constructor(p) { this.parser = p; this.name = 'IMAGES_DIRECTES'; this.vu = {}; }
  loadTexture(i) { const j = this.parser.json, t = j.textures[i], n = t.extensions?.EXT_texture_webp?.source ?? t.source, im = j.images[n]; return (this.vu[n] ??= this.parser.getDependency('bufferView', im.bufferView).then(b => createImageBitmap(new Blob([b], {type: im.mimeType}), {imageOrientation: 'none', premultiplyAlpha: 'none', colorSpaceConversion: 'none'}))).then(b => { const x = new T.Texture(b); x.flipY = false; x.wrapS = x.wrapT = T.RepeatWrapping; x.minFilter = T.LinearMipmapLinearFilter; x.anisotropy = Math.min(8, R.capabilities.getMaxAnisotropy()); x.generateMipmaps = true; x.needsUpdate = true; this.parser.associations.set(x, {textures: i}); return x; }); }
}
const OS = {}, REPOS = {}, OBJ = []; let pret = false;
async function charger() {
  const {N, L} = await import('./modele-0.js'), out = new Uint8Array(L); let fait = 0, ou = [];
  const F = await Promise.all(Array.from({length: N}, (_, k) => import(`./modele-${k + 1}.js`).then(m => { $('barre').style.width = ++fait / (N + 1) * 100 + '%'; return m.default; })));
  let p = 0; for (const b of F) { const s = atob(b); for (let i = 0; i < s.length; i++) out[p++] = s.charCodeAt(i); }
  const img = new Image(); img.src = 'cuisine.jpg'; await img.decode(); const pano = new T.Texture(img); pano.needsUpdate = true; ambiance(pano);
  await Promise.all(['papilles', 'fibres'].map(async n => { const i = new Image(); i.src = `grain-${n}.png`; await i.decode(); const x = MOTIFS[n] = new T.Texture(i); x.wrapS = x.wrapT = T.RepeatWrapping; x.anisotropy = 8; x.needsUpdate = true; }));
  const g = new GLTFLoader(); g.register(q => new Images(q)); const G = await g.parseAsync(out.buffer, './'), vues = {};
  G.scene.traverse(o => {
    if (o.isBone) { OS[o.name] = o; REPOS[o.name] = o.quaternion.clone(); return; } if (!o.isMesh) return;
    const n = o.material.name.replace(/\.\d+$/, ''); if (!vues[n]) { const m = MAT[n] ? MAT[n](o.material) : o.material; m.name = n; if (m.chaud) chaud(m, m.chaud); if (m.chair) chair(m, m.chair); vues[n] = m; }
    o.material = vues[n]; const clair = ['cornee', 'verre', 'jus', 'biere'].includes(n); o.castShadow = !clair && n !== 'bois'; o.receiveShadow = !['cornee', 'verre', 'iris'].includes(n); o.frustumCulled = false; if (o.isSkinnedMesh) o.boundingSphere = new T.Sphere(new T.Vector3(0, .15, 0), .7); o.renderOrder = {jus: 1, biere: 1, cornee: 3, verre: 4}[n] || 0; if (n === 'jus' || n === 'biere') o.material.envMap = S.environment; o.userData.partie = PARTIE[n]; if (o.userData.partie && n !== 'cornee') OBJ.push(o);
  });
  S.add(G.scene); await R.compileAsync(S, cam).catch(() => {}); pret = true; $('attente').hidden = true; $('actions').hidden = false;
}

// --- il vit ---
const LEVE = [0, 13, 17, 19, 18, 16, 15, 15, 14, 12], e_ = new T.Euler(0, 0, 0, 'ZYX'), q_ = new T.Quaternion(), v_ = new T.Vector3();
const tourner = (n, x, y, z) => OS[n].quaternion.copy(REPOS[n]).multiply(q_.setFromEuler(e_.set(x * RAD, y * RAD, z * RAD)));
const A = {leche: -99, clin: -99, clinOeil: 1, saut: -99, langue: -99, clignements: [1.2], prochain: 3.5, prochaineLeche: 5, dort: 0, veutDormir: false, gx: 0, gy: 0, ex: 0, ey: 0, ecart: 0, suit: -99, doigt: new T.Vector3()};
const leche = t => { if (t - A.leche > 2.7) A.leche = t; }, clin = (t, o = 1) => { if (t - A.clin > .9) { A.clin = t; A.clinOeil = o; } };
function vivre(t, dt) {
  const eveil = 1 - A.dort; A.dort += ((A.veutDormir ? 1 : 0) - A.dort) * (1 - Math.exp(-dt * 2.6));
  if (t > A.prochain) { A.clignements = [t + .08]; if (Math.random() < .22) A.clignements.push(t + .36); A.prochain = t + 1.8 + Math.random() * 3.6; }
  if (t > A.prochaineLeche) { if (eveil > .9 && !calme) (Math.random() < .72 ? leche : clin)(t); A.prochaineLeche = t + 8 + Math.random() * 6; }
  if (t > A.ecart) { const l = Math.random() < .30; A.ex = l ? (Math.random() * 34 - 17) : (Math.random() * 3 - 1.5); A.ey = l ? (Math.random() * 14 - 9) : (Math.random() * 2 - 1); A.ecart = t + (l ? .7 + Math.random() : 1.4 + Math.random() * 2.4); }
  // le regard : le doigt, sinon celui qui regarde, avec des coups d'œil ailleurs
  const vise = t - A.suit < 1.6 ? A.doigt : cam.position, dx = vise.x, dy = vise.z, dz = vise.y - .25, yaw = Math.atan2(dx, dy) / RAD, pit = Math.atan2(dz, Math.hypot(dx, dy)) / RAD - 17, loin = adouci((Math.abs(yaw) - 60) / 50);
  const L = t - A.leche + 3, enLeche = L > 3 && L < 5.6, cx = clamp(yaw, -24, 24) * (1 - loin) + (enLeche || t - A.suit < 1.6 ? 0 : A.ex), cy = clamp(pit, -20, 12) * (1 - loin) + (enLeche ? doux(L, [3.2, 0], [3.5, -14], [4, -5], [5.2, 0]) : A.ey), vit = 1 - Math.exp(-dt * 26);
  A.gx += (clamp(cx, -27, 27) * eveil - A.gx) * vit; A.gy += (clamp(cy, -22, 14) * eveil - A.gy) * vit;
  const ferme = Math.max(0, ...A.clignements.map(i => Math.exp(-(((t - i) / .066) ** 4)))), joie = doux(L, [3.5, 0], [3.9, .5], [4.8, .5], [5.1, 0]), k = t - A.clin, cl = doux(k, [0, 0], [.12, 1], [.56, 1], [.76, 0]), surprise = Math.exp(-Math.max(0, t - A.saut) * 5) * (t > A.saut ? 1 : 0);
  const o = (1 - ferme) * (1 - joie) * (1 - A.dort) , og = o * (A.clinOeil ? 1 : 1 - cl), od = o * (A.clinOeil ? 1 - cl : 1);
  for (const [c, v] of [['g', og], ['d', od]]) { tourner('paup_haut_' + c, (60 + 8 * surprise + .35 * A.gy) * v, 0, 0); tourner('paup_bas_' + c, (-40 - 4 * surprise) * v, 0, 0); tourner('oeil_' + c, A.gy, 0, A.gx); }
  const per = 3.1 + 1.6 * A.dort, sf = Math.sin(t * 2 * Math.PI / per), penche = clamp(A.gx, -20, 20), choc = t - A.saut, gelee = choc > 0 ? Math.exp(-choc * 5) * Math.sin(choc * 27) : 0;
  tourner('tete', (.8 + .9 * A.dort) * sf + doux(L, [3.3, 0], [3.8, -3], [4.6, -3], [5.05, 2.5], [5.3, 0]) + 5 * A.dort + 3.2 * gelee, .13 * penche + 4 * cl * (A.clinOeil ? 1 : -1) + 1.1 * Math.sin(t * .83), .22 * penche + 1.2 * Math.sin(t * .61 + 1));
  const e = 1 + (.0075 + .011 * A.dort) * sf + doux(L, [5.02, 0], [5.10, -.022], [5.24, .012], [5.4, 0]) - .035 * gelee, f = 1 / Math.sqrt(e); OS.corps.scale.set(f, e, f);
  const tl = t - A.langue;
  for (let i = 0; i < 10; i++) {
    const u = i / 9, s = L - .05 * i, lv = doux(s, [3, 0], [3.75, 1], [4.35, 1.08], [4.72, 0]), b = Math.max(s - 4.72, 0), reb = L < 7 ? Math.exp(-b * 6) * Math.sin(b * 22) : 0, bas = 1 - Math.min(lv, 1);
    const lape = Math.sin((L - 3.6) * 9.5 - u * 2.2) * doux(L, [3.6, 0], [3.85, 1], [4.3, 1], [4.5, 0]), petit = doux(tl - .03 * i, [0, 0], [.16, 1], [.5, .8], [.85, 0]), fr = tl > 0 && tl < 1.6 ? Math.sin(tl * 24 - u * 3) * Math.exp(-tl * 3.2) : 0;
    const x = LEVE[i] * lv + Math.max(0, 5 * u * reb) + 5 * u * lape + (1.3 * u * (1 + Math.sin(t * 2.1 - u * 3)) + 2.4 * u * Math.max(0, Math.sin(t * .47 - u * 1.2)) ** 3) * bas * (1 - .6 * A.dort) + 1.8 * cl * u + 8.5 * u * petit + 1.4 * u * Math.max(0, gelee) * 4;
    const z = 7 * u * Math.sin((L - 3.5) * 5.2 - u) * doux(L, [3.5, 0], [3.8, 1], [4.4, 1], [4.7, 0]) + (2.6 * u * Math.sin(t * 1.35 - u * 2.5) + .10 * u * penche) * bas * (1 - .7 * A.dort) + 5 * u * fr;
    tourner('langue_' + i, x, 0, z);
  }
}
// --- le doigt ---
const ray = new T.Raycaster(), pt = new T.Vector2(); let bas = null;
const viser = e => { const b = R.domElement.getBoundingClientRect(); pt.set((e.clientX - b.left) / b.width * 2 - 1, 1 - (e.clientY - b.top) / b.height * 2); ray.setFromCamera(pt, cam); };
R.domElement.addEventListener('pointerdown', e => { bas = {x: e.clientX, y: e.clientY, t: performance.now()}; });
R.domElement.addEventListener('pointermove', e => { if (!pret) return; viser(e); ray.ray.at(cam.position.length() * .55, A.doigt); if (e.pointerType === 'mouse' && !e.buttons) A.suit = H; });
R.domElement.addEventListener('pointerup', e => {
  if (!pret || !bas || Math.hypot(e.clientX - bas.x, e.clientY - bas.y) > 9 || performance.now() - bas.t > 450) return; viser(e); const h = ray.intersectObjects(OBJ, false)[0]; if (!h) return;
  if (A.veutDormir) { dormir(false); A.saut = H; return; } const p = h.object.userData.partie; if (p === 'oeil') { A.clin = -99; clin(H, h.point.x > .012 ? 1 : 0); A.saut = H; } else if (p === 'langue') A.langue = H; else { A.saut = H; A.clignements = [H + .05]; }
});
const dormir = v => { A.veutDormir = v; $('dodo').textContent = v ? 'Réveiller' : 'Dormir'; if (!v) A.prochaineLeche = H + 4; };
$('leche').onclick = () => { dormir(false); leche(H); }; $('clin').onclick = () => { dormir(false); clin(H); }; $('dodo').onclick = () => dormir(!A.veutDormir);
// --- la boucle ---
let H = 0, avant = 0; const image = d => { H += d; vivre(H, d); C.update(); flash.intensity = 1.15 * cam.position.distanceToSquared(C.target); R.render(S, cam); };
R.setAnimationLoop(ms => { const d = Math.min(.05, (ms - avant) / 1000); avant = ms; if (pret && !window.PAUSE) image(d); });
window.STEAKY = {image, pas: d => { H += d; vivre(H, d); }, A, cam, C, S, R, OS, leche, clin, dormir, temps: () => H, pret: () => pret};
charger().catch(e => { console.error(e); $('mot').textContent = "Steaky n'a pas pu se charger. Recharge la page pour réessayer."; });
