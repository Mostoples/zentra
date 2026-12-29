import { readFileSync } from 'fs'; import { build } from 'esbuild';
await build({ entryPoints: ['src/xai.js', 'src/risiko.js'], outdir: 'qa/tmp', format: 'esm', outExtension: { '.js': '.mjs' } });
const X = await import('../qa/tmp/xai.mjs'), R = await import('../qa/tmp/risiko.mjs'); let ok = 0, no = 0; const T = (n, c, i = '') => { c ? ok++ : (no++, console.log('GAGAL', n, i)); };
const J = JSON.parse(readFileSync('public/data/jamu.json', 'utf8')), M = X.siapkan(J), K = n => J.kode.indexOf(n);
let t0 = performance.now(); for (let k = 0; k < J.kode.length; k++) for (const prof of [[], ['hamil'], ['encer', 'lambung'], Object.keys(X.KOND)]) {
  const { L, T: H } = X.peringkat(M, { k, prof }); for (const x of L) { const s = Object.values(x.a).reduce((a, b) => a + b, 0); if (s !== x.skor) T('jumlah alasan = skor', false, x.r.i); if (x.r.f & 1) T('racun tidak dianjurkan', false, x.r.i); if (prof.includes('hamil') && x.r.s !== 'froti') T('hamil tanpa data', false, x.r.i); if (!x.r.k.includes(k)) T('kategori', false); }
  T('urut', L.every((x, i) => !i || L[i - 1].skor >= x.skor)); T('alasan ditahan', H.every(x => x.tahan.t.length > 20));
  if (L[3]) for (const f in L[3].a) { const n = X.tanpa(L, L[3], f), L2 = [...L].sort((a, b) => (b.skor - (b.a[f] || 0)) - (a.skor - (a.a[f] || 0)) || a.r.i - b.r.i); T('tanpa ' + f, L2.indexOf(L[3]) + 1 === n, [n, L2.indexOf(L[3]) + 1]); }
}
console.log('waktu', Math.round(performance.now() - t0), 'ms'); const h = X.peringkat(M, { k: K('demam'), prof: ['hamil'] }); T('sambiloto ditahan saat hamil', h.T.some(x => x.r.s === 'froti' && /sambiloto/i.test(x.r.b[0][1])));
for (const r of J.r) { if (!r[2] || !r[1].length || !r[3].length) T('catatan lengkap', false, r); if (!['froti', 'produk'].includes(r[0]) && r[5].length < 12) T('kutipan ada', false, r[5]); }
const b = { usia: 55, jk: 'l', bb: 30 * 1.7 ** 2, tb: 170, sis: 140 }, j = R.jantung(b); T('Framingham 16,7%', Math.abs(j.r - .167) < .001, j.r); T('atribusi jantung', Math.abs(j.f.reduce((a, x) => a + x.pp, 0) - (j.r - j.r0)) < 1e-9);
const maks = R.findrisc({ usia: 70, jk: 'p', bb: 100, tb: 160, pinggang: 110, gerak: false, sayur: false, obat: true, gulaT: true, kel: 2 }); T('FINDRISC maksimum 26', maks.s === 26, maks.s); const min = R.findrisc({ usia: 20, jk: 'p', bb: 50, tb: 160, pinggang: 65, gerak: true, sayur: true, kel: 0 }); T('FINDRISC minimum 0', min.s === 0);
T('di bawah 18 tidak dihitung', !R.findrisc({ ...b, usia: 15, pinggang: 80 }) && !R.gizi({ usia: 15, bb: 50, tb: 160 }) && !R.tensi({ usia: 15, sis: 120, dia: 80 })); T('di bawah 30 tanpa jantung', !R.jantung({ ...b, usia: 25 }));
console.log(ok, 'lulus', no, 'gagal'); for (const k of ['batuk', 'gula']) console.log(k, X.peringkat(M, { k: K(k), prof: [] }).L.slice(0, 9).map(x => `${x.skor} ${x.r.s} ${x.r.b.map(b => X.nama(M, b[0]) || b[1]).slice(0, 3)}: ${x.r.u} ${JSON.stringify(x.a)}`)); process.exit(no ? 1 : 0);
