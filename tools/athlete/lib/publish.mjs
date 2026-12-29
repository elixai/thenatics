// Compresses the model and movements and puts them where the site serves them: public/media/athlete/.
// A movement whose exercise isn't on the site yet stays unpublished until src/content/exercises/<name>.md exists.
import { Logger, NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { dedup, meshopt, prune, reorder, quantize } from '@gltf-transform/functions';
import { MeshoptDecoder, MeshoptEncoder } from 'meshoptimizer';
import fs from 'node:fs';
import path from 'node:path';

await Promise.all([MeshoptDecoder.ready, MeshoptEncoder.ready]);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
const root = path.resolve(import.meta.dirname, '../../..');
const out = path.join(root, 'public/media/athlete');
for (const d of ['moves', 'poses']) fs.mkdirSync(path.join(out, d), { recursive: true });
const quiet = new Logger(Logger.Verbosity.ERROR);
const kb = (f) => `${(fs.statSync(f).size / 1024).toFixed(1)} KB`;
const keep = prune({ keepLeaves: true, keepAttributes: true });

for (const name of ['athlete', 'vest']) {
  const doc = (await io.read(`${name}_raw.glb`)).setLogger(quiet);
  await doc.transform(
    reorder({ encoder: MeshoptEncoder }),
    quantize({ quantizePosition: 14, quantizeNormal: 8, quantizeTexcoord: 12, quantizeColor: 8 }),
    keep,
    meshopt({ encoder: MeshoptEncoder, level: 'medium', quantizePosition: 14, quantizeNormal: 8, quantizeTexcoord: 12, quantizeColor: 8 }),
  );
  await io.write(path.join(out, `${name}.glb`), doc);
  console.log(`${name}.glb`, kb(path.join(out, `${name}.glb`)));
}
fs.copyFileSync('skin_s.jpg', path.join(out, 'skin.jpg'));
fs.copyFileSync('normal.jpg', path.join(out, 'skin-normal.jpg'));

const written = new Set();
for (const f of fs.readdirSync('glb').sort()) {
  const name = f.replace('.glb', '');
  const pose = name === 'stand' || name.startsWith('to-');
  if (!pose && !fs.existsSync(path.join(root, `src/content/exercises/${name}.md`))) {
    console.log(`${name}: waiting for its exercise, not published`);
    continue;
  }
  const file = pose ? `poses/${name.replace(/^to-/, '')}.glb` : `moves/${name}.glb`;
  const doc = (await io.read(path.join('glb', f))).setLogger(quiet);
  await doc.transform(dedup(), keep, meshopt({ encoder: MeshoptEncoder, level: 'medium' }));
  await io.write(path.join(out, file), doc);
  written.add(file);
  console.log(file, kb(path.join(out, file)));
}
for (const d of ['moves', 'poses']) for (const f of fs.readdirSync(path.join(out, d))) if (!written.has(`${d}/${f}`)) fs.unlinkSync(path.join(out, d, f));
