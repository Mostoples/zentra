import { build } from 'esbuild'; import { existsSync } from 'fs';
import { rmSync } from 'fs'; rmSync('public/js', { recursive: true, force: true });
const e = ['home', 'game', 'app', 'reel', 'budaya', 'bicara', 'jamu', 'skrining', 'simulasi'].filter(n => existsSync(`src/${n}.js`)).map(n => `src/${n}.js`);
await build({ entryPoints: e, bundle: true, splitting: true, format: 'esm', minify: true, outdir: 'public/js', target: 'es2022', chunkNames: 'c-[hash]', logLevel: 'info' });
