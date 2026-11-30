import { build } from 'esbuild';
import { readFile, writeFile } from 'node:fs/promises';

await build({
  entryPoints: ['src/scene.js'],
  outfile: 'assets/scene.bundle.js',
  bundle: true,
  minify: true,
  format: 'esm',
  platform: 'browser',
  target: ['es2020'],
  legalComments: 'none',
  sourcemap: false
});

const bundlePath = 'assets/scene.bundle.js';
let bundle = await readFile(bundlePath, 'utf8');
const decoderUrls = [
  ['new URL("../libs/basis/basis_transcoder.wasm",import.meta.url).toString()', 'new URL("/assets/basis/basis_transcoder.wasm",window.location.href).toString()'],
  ['new URL("../libs/basis/basis_transcoder.js",import.meta.url).toString()', 'new URL("/assets/basis/basis_transcoder.js",window.location.href).toString()']
];
for (const [source, replacement] of decoderUrls) {
  if (!bundle.includes(source)) throw new Error(`Expected KTX2 decoder URL was not found: ${source}`);
  bundle = bundle.replace(source, replacement);
}
await writeFile(bundlePath, bundle, 'utf8');

console.log('Built local Three.js scene bundle with page-relative KTX2 decoder URLs.');
