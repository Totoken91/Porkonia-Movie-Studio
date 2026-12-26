// une copie légère pour la page : node alleger.mjs entrée.glb sortie.glb tailleCouleur tailleRelief
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions'; import { quantize, dedup, prune } from '@gltf-transform/functions'; import sharp from 'sharp';
const [, , a, b, tc, tr] = process.argv, io = new NodeIO().registerExtensions(ALL_EXTENSIONS), d = await io.read(a);
await d.transform(dedup(), quantize({ quantizePosition: 16, quantizeNormal: 10, quantizeTexcoord: 14, pattern: /^(POSITION|NORMAL|TEXCOORD_0|JOINTS_0|WEIGHTS_0)$/, patternTargets: /^$/ }));
const col = new Set(d.getRoot().listMaterials().flatMap(m => [m.getBaseColorTexture(), m.getEmissiveTexture()])), nor = new Set(d.getRoot().listMaterials().map(m => m.getNormalTexture()));
for (const t of d.getRoot().listTextures()) { const n = +(col.has(t) ? tc : nor.has(t) ? tr : tr / 2), s = sharp(Buffer.from(t.getImage())), i = await s.metadata(); t.setImage(await s.resize({ width: Math.min(n, i.width), withoutEnlargement: true, kernel: 'lanczos3' }).webp({ quality: col.has(t) ? 84 : 86, smartSubsample: true }).toBuffer()).setMimeType('image/webp') }
const { EXTTextureWebP } = await import('@gltf-transform/extensions'); d.createExtension(EXTTextureWebP).setRequired(true); await io.write(b, d);
