import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS, KHRDracoMeshCompression } from '@gltf-transform/extensions'; import { MeshoptDecoder } from 'meshoptimizer'; import draco3d from 'draco3dgltf';
await MeshoptDecoder.ready; const [, , a, b, p=14,n=10,t=12,g=12] = process.argv; const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'draco3d.encoder': await draco3d.createEncoderModule(), 'draco3d.decoder': await draco3d.createDecoderModule() });
const d = await io.read(a); d.getRoot().listExtensionsUsed().filter(e=>e.extensionName==='EXT_meshopt_compression').forEach(e=>e.dispose());
d.createExtension(KHRDracoMeshCompression).setRequired(true).setEncoderOptions({ method: 'edgebreaker', encodeSpeed: 0, decodeSpeed: 3, quantizationBits: { POSITION: +p, NORMAL: +n, TEX_COORD: +t, GENERIC: +g, COLOR: 8 } });
await io.write(b, d);
