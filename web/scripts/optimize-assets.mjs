// Shrinks the Blender export for phones with glTF-Transform. Positions stay exact: nodes are animated and raycast in code.
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS, EXTMeshoptCompression } from '@gltf-transform/extensions';
import { dedup, prune, weld, reorder, quantize } from '@gltf-transform/functions'; import { MeshoptEncoder, MeshoptDecoder } from 'meshoptimizer'; import { statSync } from 'node:fs';
await MeshoptEncoder.ready; const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder }), p = (f) => new URL(`../assets/${f}`, import.meta.url).pathname;
const doc = await io.read(p('raw/overslept.glb')); await doc.transform(dedup(), prune({ keepLeaves: true, keepAttributes: true }), weld(), reorder({ encoder: MeshoptEncoder }), quantize({ pattern: /^(NORMAL|COLOR)/, quantizeNormal: 8, quantizeColor: 8 }));
doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.QUANTIZE }); await io.write(p('overslept.glb'), doc);
console.log((statSync(p('raw/overslept.glb')).size / 1e6).toFixed(2), 'MB ->', (statSync(p('overslept.glb')).size / 1e6).toFixed(2), 'MB');
