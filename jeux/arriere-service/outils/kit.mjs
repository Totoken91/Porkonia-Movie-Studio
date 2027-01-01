// Le kit du jeu : les pièces de bibliotheque-3d/, allégées et réunies dans deux .glb.
// node kit.mjs <dossier bibliotheque-3d> <dossier des originaux neufs ou -> <dossier page>     (dépendances : @gltf-transform/*, meshoptimizer, sharp ; NODE_PATH ou node_modules à côté)
import { createRequire } from 'module'; import { pathToFileURL } from 'url'; import fs from 'fs';
const rq = createRequire(process.env.MODULES ? process.env.MODULES + '/x.js' : import.meta.url), imp = n => import(pathToFileURL(rq.resolve(n)).href);
const { NodeIO, Document } = await imp('@gltf-transform/core'), { ALL_EXTENSIONS, EXTTextureWebP, KHRMeshQuantization } = await imp('@gltf-transform/extensions'), F = await imp('@gltf-transform/functions'), { MeshoptSimplifier } = await imp('meshoptimizer'), sharp = (await imp('sharp')).default;
const [, , B, , O] = process.argv, io = new NodeIO().registerExtensions(ALL_EXTENSIONS);
// nom, catégorie, triangles visés, erreur permise (part de la taille), côté couleur, relief, rugosité
const L = `cloison-groins arriere-service 200 .0012 2048 2048 512
cloison-groins-humide arriere-service 200 .0012 2048 2048 512
cloison-groins-courte arriere-service 160 .0012 1024 2048 256
cloison-groins-bout arriere-service 260 .0012 1024 2048 256
cloison-groins-angle arriere-service 320 .0012 2048 2048 512
cloison-groins-passage arriere-service 500 .0010 2048 2048 512
pilier-groins arriere-service 260 .0012 2048 2048 256
guichet-zero arriere-service 1400 .0008 2048 2048 512
faux-plafond arriere-service 2600 .0006 2048 2048 256
faux-plafond-taches arriere-service 3000 .0006 2048 2048 256
faux-plafond-vide-neon arriere-service 2600 .0006 2048 2048 256
moquette arriere-service 2 .01 1024 1024 256
moquette-humide arriere-service 2 .01 1024 1024 256
moquette-trempee arriere-service 2 .01 1024 1024 256
neon-allume arriere-service 300 .002 512 512 256
neon-eteint arriere-service 300 .002 1024 1024 256
machine-a-jetons-vide arriere-service 9000 .0015 1024 2048 512
jeton-de-consigne arriere-service 1600 .004 1024 1024 256
pile-de-jetons arriere-service 3600 .004 1024 1024 256
porte-de-bureau arriere-service 3200 .002 1024 1024 256
huisserie-de-bureau arriere-service 1800 .002 1024 1024 256
telephone-debranche arriere-service 9000 .003 1024 1024 256
potelet-de-file arriere-service 1800 .003 1024 1024 256
sangle-de-file arriere-service 500 .002 512 512 256
bordereau arriere-service 500 .002 1024 512 128
bouteille-ambree taverne 1800 .004 1024 512 256
seau-de-zinc taverne 3600 .003 1024 1024 256
caisse-bleue futs 6000 .003 1024 1024 256`.split('\n').map(l => l.split(' '));
const un = async ([nom, cat, tri, err, tc, tn, tr]) => {
  const d = await io.read(`${B}/${cat}/${nom}.glb`), R = d.getRoot(); await d.transform(F.dequantize(), F.flatten(), F.weld());
  for (const n of R.listNodes()) if (n.getMesh()) F.clearNodeTransform(n);
  for (const m of R.listMeshes()) for (const p of m.listPrimitives()) { for (const s of p.listSemantics()) if (!/^(POSITION|NORMAL|TEXCOORD_0)$/.test(s)) p.setAttribute(s, null) }
  let avant = 0; for (const m of R.listMeshes()) for (const p of m.listPrimitives()) avant += p.getIndices().getCount() / 3;
  if (nom.startsWith('moquette')) plat(d); else { if (nom.startsWith('faux')) dessous(d); await d.transform(F.weld(), F.simplify({ simplifier: MeshoptSimplifier, ratio: Math.min(1, tri / avant), error: +err, lockBorder: false }), F.prune({ keepAttributes: true })) }
  const col = new Set(R.listMaterials().flatMap(m => [m.getBaseColorTexture(), m.getEmissiveTexture()])), nor = new Set(R.listMaterials().map(m => m.getNormalTexture()));
  for (const t of R.listTextures()) { const n = +(col.has(t) ? tc : nor.has(t) ? tn : tr), s = sharp(Buffer.from(t.getImage())), i = await s.metadata(); t.setImage(await s.resize({ width: Math.min(n, i.width), kernel: 'lanczos3' }).webp({ quality: col.has(t) ? 82 : nor.has(t) ? 84 : 80, smartSubsample: true }).toBuffer()).setMimeType('image/webp') }
  let ap = 0, im = 0; for (const m of R.listMeshes()) for (const p of m.listPrimitives()) ap += p.getIndices().getCount() / 3; for (const t of R.listTextures()) im += t.getImage().length;
  const S = R.listScenes()[0], g = d.createNode('kit:' + nom); for (const n of S.listChildren()) { S.removeChild(n); g.addChild(n) } S.addChild(g);
  console.log(nom.padEnd(26), avant, '->', ap, Math.round(im / 1024) + ' Ko', R.listMaterials().map(m => m.getName()).join(',')); return d };
// d'une dalle de plafond on ne voit que le dessous : le dos, à 2 mm, passerait à travers une fois simplifié
function dessous(d) { for (const m of d.getRoot().listMeshes()) for (const p of m.listPrimitives()) { if (!/pierre_2/.test(p.getMaterial().getName())) continue; const P = p.getAttribute('POSITION'), I = p.getIndices().getArray(), o = [], a = [], b = [], c = []; for (let i = 0; i < I.length; i += 3) { P.getElement(I[i], a); P.getElement(I[i + 1], b); P.getElement(I[i + 2], c); const u = b.map((x, k) => x - a[k]), v = c.map((x, k) => x - a[k]), n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]; if (Math.abs(n[1]) < .5 * Math.hypot(...n)) o.push(I[i], I[i + 1], I[i + 2]) } p.getIndices().setArray(new Uint32Array(o)) } }
// la moquette n'est qu'un carré : le relief est dans la texture
function plat(d) { const T = d.getRoot().listMeshes().flatMap(m => m.listPrimitives().map(p => [m, p])).sort((a, b) => b[1].getIndices().getCount() - a[1].getIndices().getCount()); for (const [m, p] of T.slice(1)) m.removePrimitive(p); for (const [, p] of T.slice(0, 1)) { const P = p.getAttribute('POSITION'), N = p.getAttribute('NORMAL'), U = p.getAttribute('TEXCOORD_0'), c = []; for (const [x, z] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { let b = -1, db = 9; for (let i = 0; i < P.getCount(); i++) { const q = P.getElement(i, []), n = N.getElement(i, []); if (n[1] < .5) continue; const e = Math.hypot(q[0] - x, q[2] - z); if (e < db) { db = e; b = i } } c.push(b) }
  const b = d.getRoot().listBuffers()[0], A = (t, a) => d.createAccessor().setType(t).setArray(a).setBuffer(b); p.setAttribute('POSITION', A('VEC3', new Float32Array([-1, 0, -1, 1, 0, -1, 1, 0, 1, -1, 0, 1]))).setAttribute('NORMAL', A('VEC3', new Float32Array([0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0]))).setAttribute('TEXCOORD_0', A('VEC2', new Float32Array(c.flatMap(i => U.getElement(i, []))))).setIndices(A('SCALAR', new Uint16Array([0, 2, 1, 0, 3, 2]))) } }
const murs = l => /^(cloison|pilier|guichet|faux|moquette|neon)/.test(l[0]);
await MeshoptSimplifier.ready; const seul = process.env.SEUL?.split(',');
for (const [nom, f] of [['murs', murs], ['objets', l => !murs(l)]]) {
  const D = new Document(); for (const l of L.filter(f)) { if (!fs.existsSync(`${B}/${l[1]}/${l[0]}.glb`)) { console.log('ABSENTE', l[0]); continue } F.mergeDocuments(D, await un(l)) }
  const R = D.getRoot(), S = D.createScene('kit'); for (const s of R.listScenes()) if (s !== S) { for (const n of s.listChildren()) S.addChild(n); s.dispose() } R.setDefaultScene(S);
  await D.transform(F.unpartition(), F.quantize({ quantizePosition: 16, quantizeNormal: 10, quantizeTexcoord: 14 }), F.prune({ keepAttributes: true })); D.createExtension(EXTTextureWebP).setRequired(true); await io.write(`${O}/${nom}.glb`, D); console.log(nom, Math.round(fs.statSync(`${O}/${nom}.glb`).size / 1024), 'Ko') }
