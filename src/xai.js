// Peringkat ramuan yang bisa dijelaskan. Modelnya aditif: skor akhir persis sama dengan jumlah alasan yang ditampilkan, tanpa bagian tersembunyi.
export const KOND = {
  hamil: ['Sedang hamil', /hamil/i], susu: ['Menyusui', /menyusui/i], anak: ['Di bawah 12 tahun', /\banak\b|bayi/i], encer: ['Minum pengencer darah', /pengencer|antikoagul|warfarin|aspirin|pembeku|antiplatelet/i],
  gula: ['Minum obat gula', /diabet|gula darah|hipoglik|insulin|kencing manis/i], tensi: ['Minum obat tekanan darah', /tekanan darah|hipertens|hipotens/i], lambung: ['Maag atau asam lambung', /lambung|maag|tukak|pencernaan/i],
  ginjal: ['Gangguan ginjal', /ginjal/i], hati: ['Gangguan hati atau empedu', /(?<!-)(?<!ulu )\bhati\b(?!-hati)|empedu/i], alergi: ['Mudah alergi', /alergi|hipersensi/i],
};
const KETAT = ['hamil', 'susu', 'anak'];   // tanpa data keamanan, golongan ini tidak diberi catatan sejarah
export const FAKTOR = { cocok: 'Cocok dengan keluhan', kata: 'Cocok dengan kata carian', sumber: 'Kekuatan sumber', lintas: 'Disebut sumber lain', khas: 'Kekhasan tumbuhan', jelas: 'Cara pakai tercatat', aman: 'Data keamanan', berat: 'Keluhan perlu dokter', hati: 'Peringatan untuk profilmu' };
const kel = s => s.startsWith('heyne') ? 'heyne' : s, log2 = Math.log2;
export function siapkan(J) {
  const R = J.r.map((r, i) => ({ i, s: r[0], sk: kel(r[0]), b: r[1], u: r[2], k: r[3], c: r[4], q: r[5], f: r[6], w: r[7], x: r[8] || null, cari: (r[2] + ' ' + r[7] + ' ' + r[1].map(b => b[1] + ' ' + (J.sp[b[0]] || []).join(' ')).join(' ')).toLowerCase() }));
  const sp = new Map(), kat = J.kode.map(() => 0);   // tumbuhan -> { n, k: kategori -> Set(sumber), nk }
  for (const r of R) { for (const k of r.k) kat[k]++; for (const id of new Set(r.b.map(b => b[0]))) { if (id < 0) continue; let e = sp.get(id); if (!e) sp.set(id, e = { n: 0, k: {}, nk: {}, x: [] }); e.n++; for (const k of r.k) { (e.k[k] ||= new Set()).add(r.sk); e.nk[k] = (e.nk[k] || 0) + 1; } if (r.x) e.x.push(r); } }
  return { J, R, sp, kat, N: R.length };
}
// keamanan: kalimat asli formularium yang menyinggung kondisi pengguna
export function aman(M, r, prof) {
  const larang = [], waspada = []; for (const id of new Set(r.b.map(b => b[0]))) for (const e of M.sp.get(id)?.x || []) for (const p of prof) { const [, re] = KOND[p], [, L, W, , I] = e.x, t = { p, id, hal: e.w }; if (re.test(L)) larang.push({ ...t, t: L, j: 'Larangan' }); else if (re.test(W)) waspada.push({ ...t, t: W, j: 'Peringatan' }); else if (re.test(I)) waspada.push({ ...t, t: I, j: 'Interaksi' }); }
  const u = a => a.filter((x, i) => a.findIndex(y => y.p === x.p && y.id === x.id) === i); return { larang: u(larang), waspada: u(waspada) };
}
export function nilai(M, r, Q) {
  const a = {}, bukti = {}, S = aman(M, r, Q.prof); let tahan = null;
  if (r.f & 1) tahan = { j: 'racun', t: 'Mengandung tumbuhan yang dikenal beracun. Catatannya disimpan sebagai sejarah, bukan untuk dicoba.' };
  else if (S.larang.length) tahan = { j: 'larang', p: S.larang.map(x => x.p), t: S.larang.map(x => `Formularium melarang ${nama(M, x.id)} untuk: ${x.t.replace(/\.$/, '')} (hlm. ${x.hal}).`).join(' ') };
  else if (r.s !== 'froti') { const k = Q.prof.filter(p => KETAT.includes(p)); if (k.length) tahan = { j: 'kosong', p: k, t: `Sumber ini tidak memuat data keamanan untuk kondisi "${KOND[k[0]][0].toLowerCase()}".` }; }
  if (Q.k != null) { const n = r.k.indexOf(Q.k); a.cocok = n < 0 ? 0 : n ? 26 : 40; }
  if (Q.kata?.length) a.kata = Math.round(12 * Q.kata.filter(w => r.cari.includes(w)).length / Q.kata.length);
  a.sumber = r.s === 'froti' ? 25 : r.s === 'produk' ? 8 : 6;
  const kk = Q.k ?? r.k[0]; let L = 0, H = 0;
  for (const [id] of r.b) { const e = M.sp.get(id); if (!e) continue; const n = e.k[kk]?.size || 0; if (n - 1 > L) { L = n - 1; bukti.lintas = { id, s: [...e.k[kk]].filter(x => x !== r.sk) }; } if (e.n >= 5) { const g = log2(((e.nk[kk] || 0) + .5) / (e.n + 1) / (M.kat[kk] / M.N)), h = Math.max(-5, Math.min(12, Math.round(4 * g))); if (!bukti.khas || h > H) { H = h; bukti.khas = { id, a: e.nk[kk] || 0, n: e.n, d: M.kat[kk] / M.N }; } } }
  a.lintas = Math.min(20, 7 * L); a.khas = H; if (r.c) a.jelas = 4; if (r.s !== 'froti') a.aman = -10; if (r.f & 2) a.berat = -15; if (S.waspada.length) { a.hati = -20; bukti.hati = S.waspada; }
  let skor = 0; for (const f in a) { if (!a[f]) delete a[f]; else skor += a[f]; } return { r, skor, a, bukti, tahan };
}
export const nama = (M, id) => { const s = M.J.sp[id]; return s ? s[1] || s[0] : ''; };
export function peringkat(M, Q) {
  const L = [], T = []; for (const r of M.R) { if (Q.k != null && !r.k.includes(Q.k)) continue; if (Q.src && r.sk !== Q.src) continue; if (Q.sp != null && !r.b.some(b => b[0] === Q.sp)) continue; if (Q.kata?.length && !Q.kata.every(w => r.cari.includes(w))) continue; const n = nilai(M, r, Q); (n.tahan ? T : L).push(n); }
  const u = (x, y) => y.skor - x.skor || x.r.i - y.r.i; return { L: L.sort(u), T: T.sort(u) };
}
// "bagaimana kalau": peringkat butir ini bila satu alasan dihapus dari semua catatan
export function tanpa(L, x, f) { const s = x.skor - (x.a[f] || 0); let n = 1; for (const y of L) if (y !== x) { const t = y.skor - (y.a[f] || 0); if (t > s || t === s && y.r.i < x.r.i) n++; } return n; }
