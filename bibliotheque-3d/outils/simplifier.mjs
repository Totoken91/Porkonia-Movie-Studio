// les bâtiments : enlève les points qui ne changent pas la forme. node simplifier.mjs entrée.glb sortie.glb part erreur
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions'; import { weld, simplify, prune } from '@gltf-transform/functions';
import { createRequire } from 'module'; const { MeshoptSimplifier } = await import('meshoptimizer');
const [, , a, b, r, e] = process.argv, io = new NodeIO().registerExtensions(ALL_EXTENSIONS), d = await io.read(a), n = () => d.getRoot().listMeshes().flatMap(m => m.listPrimitives()).map(p => [p.getAttribute('POSITION').getCount(), p.getIndices().getCount() / 3]);
console.log(n()); await d.transform(weld()); console.log('soudé', n()); await d.transform(simplify({ simplifier: MeshoptSimplifier, ratio: +r, error: +e }), prune({ keepAttributes: true })); console.log('simplifié', n()); await io.write(b, d);
