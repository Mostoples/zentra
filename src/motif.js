// Motif 13 budaya, digambar prosedural sebagai ubin yang menyambung. Dipakai di tali, bingkai, layar jam, dan UI.
// p: [dasar, utama, kedua, aksen]; ui: warna aksen teks di atas latar terang; k: jenis wastra/ragam hias
const TAU = Math.PI * 2;
const poly = (c, a, f) => { c.beginPath(); a.forEach(([x, y], i) => c[i ? 'lineTo' : 'moveTo'](x, y)); c.closePath(); if (f) { c.fillStyle = f; c.fill(); } };
const dot = (c, x, y, r, f) => { c.beginPath(); c.arc(x, y, r, 0, TAU); c.fillStyle = f; c.fill(); };
const line = (c, a, s, w) => { c.beginPath(); a.forEach(([x, y], i) => c[i ? 'lineTo' : 'moveTo'](x, y)); c.strokeStyle = s; c.lineWidth = w; c.stroke(); };
const dia = (c, x, y, w, h, f) => poly(c, [[x, y - h], [x + w, y], [x, y + h], [x - w, y]], f);
// gambar di sembilan posisi agar menyambung di tepi
const wrap = (c, f) => { for (const x of [-100, 0, 100]) for (const y of [-100, 0, 100]) { c.save(); c.translate(x, y); f(c); c.restore(); } };
const spiral = (c, x, y, r, turns, a0, dir, s, w) => { c.beginPath(); const N = 60; for (let i = 0; i <= N; i++) { const k = i / N, a = a0 + dir * turns * TAU * k, q = r * (1 - k * .9); c[i ? 'lineTo' : 'moveTo'](x + Math.cos(a) * q, y + Math.sin(a) * q); } c.strokeStyle = s; c.lineWidth = w; c.stroke(); };
const oval = (c, x, y, a, l, w, f) => { c.save(); c.translate(x, y); c.rotate(a); c.beginPath(); c.ellipse(0, 0, l, w, 0, 0, TAU); c.fillStyle = f; c.fill(); c.restore(); };

export const ETNO = [
  { id: 'jawa', n: 'Jawa', m: 'Kawung', k: 'Batik', p: ['#3a2417', '#efdcb4', '#a8672f', '#d99a4e'], ui: '#8a5220', t(c, p) {
    for (const [x, y] of [[0, 0], [100, 0], [0, 100], [100, 100], [50, 50]]) { for (let i = 0; i < 4; i++) { const a = Math.PI / 4 + i * Math.PI / 2, u = x + Math.cos(a) * 17.7, v = y + Math.sin(a) * 17.7; oval(c, u, v, a, 16.2, 10.6, p[1]); oval(c, u, v, a, 11.5, 6.4, p[2]); dot(c, u - Math.cos(a) * 4, v - Math.sin(a) * 4, 1.7, p[1]); dot(c, u + Math.cos(a) * 4, v + Math.sin(a) * 4, 1.7, p[1]); } dot(c, x, y, 2.4, p[3]); }
    for (const [x, y] of [[50, 0], [0, 50], [100, 50], [50, 100]]) { dia(c, x, y, 6, 6, p[3]); dia(c, x, y, 2.6, 2.6, p[0]); } } },
  { id: 'bali', n: 'Bali', m: 'Poleng', k: 'Kain', p: ['#f5f3ee', '#17181a', '#8d8f90', '#c8372d'], ui: '#a62c24', t(c, p) {
    for (const [x, y] of [[0, 0], [50, 50]]) { c.fillStyle = p[1]; c.fillRect(x, y, 50, 50); } c.fillStyle = p[2]; c.fillRect(50, 0, 50, 50); c.fillStyle = p[0]; c.fillRect(50, 0, 50, 50); c.globalAlpha = .5; c.fillStyle = p[2]; c.fillRect(0, 50, 50, 50); c.globalAlpha = .1; c.strokeStyle = '#fff'; c.lineWidth = 1; for (let i = 0; i < 100; i += 4) { c.strokeRect(i, -1, 2, 102); } c.globalAlpha = 1;
    line(c, [[0, 0], [100, 0]], p[3], 2.4); line(c, [[0, 100], [100, 100]], p[3], 2.4); line(c, [[0, 50], [100, 50]], p[3], 1.2); } },
  { id: 'sunda', n: 'Sunda', m: 'Merak Ngibing', k: 'Batik Garut', p: ['#f3e6c9', '#1f5a63', '#c98a2f', '#7c2f2a'], ui: '#1f6470', t(c, p) {
    wrap(c, c => { for (const [x, y, d] of [[25, 56, 1], [75, 106, -1]]) { c.save(); c.translate(x, y); c.scale(d, 1);
      for (let i = 0; i < 7; i++) { const a = -Math.PI * (.98 - i * .115), r = 34; line(c, [[0, 0], [Math.cos(a) * r, Math.sin(a) * r]], p[1], 1.3); const u = Math.cos(a) * r, v = Math.sin(a) * r; oval(c, u, v, a, 8, 5.6, p[1]); oval(c, u, v, a, 5.4, 3.6, p[2]); dot(c, u, v, 1.9, p[3]); }
      c.beginPath(); c.moveTo(-6, 5); c.bezierCurveTo(6, 14, 22, 8, 17, -6); c.bezierCurveTo(15, -13, 19, -19, 24, -17); c.bezierCurveTo(20, -25, 9, -20, 9, -10); c.bezierCurveTo(9, -2, 0, -4, -6, 5); c.fillStyle = p[3]; c.fill(); line(c, [[20, -21], [22, -27]], p[3], 1.2); line(c, [[18, -21], [17, -27]], p[3], 1.2); dot(c, 19, -17.5, 1, p[0]); c.restore(); }
      dot(c, 50, 20, 1.6, p[2]); dot(c, 0, 70, 1.6, p[2]); dot(c, 50, 76, 1.6, p[2]); }); } },
  { id: 'batak', n: 'Batak', m: 'Ulos', k: 'Tenun', p: ['#5a1118', '#f2ece1', '#16110f', '#c9973f'], ui: '#8f1f29', t(c, p) {
    c.fillStyle = p[2]; c.fillRect(0, 0, 26, 100); c.fillRect(74, 0, 26, 100); for (const x of [26, 74]) { line(c, [[x, 0], [x, 100]], p[1], 1.6); } for (const x of [30, 70]) line(c, [[x, 0], [x, 100]], p[3], 1);
    for (let y = 0; y < 100; y += 25) { dia(c, 50, y + 12.5, 14, 12, p[1]); dia(c, 50, y + 12.5, 9.5, 8, p[0]); dia(c, 50, y + 12.5, 4.5, 4, p[3]); for (const s of [-1, 1]) poly(c, [[50 + s * 18, y + 6], [50 + s * 14, y + 0], [50 + s * 18, y - 6]].map(([a, b]) => [a, b]), p[1]); }
    for (let y = 0; y < 100; y += 10) for (const x of [13, 87]) { line(c, [[x - 8, y + 2], [x, y + 7], [x + 8, y + 2]], y % 20 ? p[1] : p[3], 1.7); } line(c, [[0, 0], [0, 100]], p[0], 5); line(c, [[100, 0], [100, 100]], p[0], 5); } },
  { id: 'aceh', n: 'Aceh', m: 'Pinto Aceh', k: 'Kasab', p: ['#12382c', '#e3b84f', '#8d1f2b', '#f6e7bb'], ui: '#1b5c46', t(c, p) {
    wrap(c, c => { for (const [x, y] of [[50, 50], [0, 0]]) { c.save(); c.translate(x, y); c.lineJoin = 'round';
      line(c, [[-15, 21], [-15, -4], [0, -23], [15, -4], [15, 21], [-15, 21]], p[1], 2.4); poly(c, [[-9.5, 16], [-9.5, -2], [0, -14], [9.5, -2], [9.5, 16]], p[2]); dia(c, 0, 4, 5, 8, p[1]); dia(c, 0, 4, 2, 4, p[3]);
      for (const s of [-1, 1]) { spiral(c, s * 20, -13, 6, 1.1, s > 0 ? Math.PI : 0, s, p[1], 1.8); spiral(c, s * 21, 15, 5, 1.1, s > 0 ? Math.PI : 0, -s, p[1], 1.8); dot(c, s * 20, 2, 1.7, p[3]); } dot(c, 0, -28, 2, p[3]); line(c, [[-18, 25], [18, 25]], p[1], 1.6); c.restore(); } }); } },
  { id: 'papua', n: 'Papua', m: 'Fouw', k: 'Lukis Sentani', p: ['#efe3cd', '#1d1815', '#9c3a1f', '#c98b45'], ui: '#93391f', t(c, p) {
    wrap(c, c => { c.lineCap = 'round'; for (const [x, y, d] of [[25, 25, 1], [75, 75, 1], [75, 25, -1], [25, 75, -1]]) { spiral(c, x, y, 21, 2.3, d > 0 ? 0 : Math.PI, d, p[1], 4); spiral(c, x, y, 17.2, 1.9, d > 0 ? 0 : Math.PI, d, p[2], 2); }
      for (const [x, y] of [[0, 0], [50, 50], [50, 0], [0, 50]]) { dia(c, x, y, 5, 5, p[2]); dot(c, x, y, 1.5, p[0]); } }); } },
  { id: 'betawi', n: 'Betawi', m: 'Gigi Balang', k: 'Ukir lisplang', p: ['#f6d64d', '#1f7a4d', '#d8432f', '#fff6d8'], ui: '#17694a', t(c, p) {
    for (const [o, f, g] of [[0, p[1], p[2]], [50, p[2], p[1]]]) { c.fillStyle = f; c.fillRect(0, o, 100, 8); c.fillStyle = p[3]; c.fillRect(0, o + 8, 100, 2.4);
      for (let i = 0; i < 4; i++) { const x = i * 25 + 12.5; poly(c, [[x - 12, o + 10.4], [x + 12, o + 10.4], [x + 3.4, o + 33], [x, o + 40], [x - 3.4, o + 33]], f); dot(c, x, o + 19, 4.2, p[3]); dot(c, x, o + 19, 2, g); dot(c, x, o + 28, 1.7, p[3]); dia(c, x + 12.5, o + 40, 2.6, 5, g); dot(c, x, o + 4, 1.8, p[0]); } } } },
  { id: 'dayak', n: 'Dayak', m: 'Sulur Paku', k: 'Ukir dan manik', p: ['#141210', '#f3eee2', '#e0a92c', '#c5342b'], ui: '#a3341f', t(c, p) {
    wrap(c, c => { c.lineCap = 'round'; for (const [x, y, r] of [[50, 50, 0], [0, 0, Math.PI / 2]]) { c.save(); c.translate(x, y); c.rotate(r); c.scale(1.22, 1.22);
      for (let i = 0; i < 4; i++) { c.save(); c.rotate(i * Math.PI / 2); c.beginPath(); c.moveTo(0, 0); c.bezierCurveTo(6, -10, 14, -14, 24, -12); c.strokeStyle = p[1]; c.lineWidth = 3.4; c.stroke(); spiral(c, 24, -4.5, 7.6, 1.25, -Math.PI / 2, 1, i % 2 ? p[2] : p[1], 3); c.beginPath(); c.moveTo(9, -10); c.quadraticCurveTo(10, -20, 3, -24); c.strokeStyle = p[3]; c.lineWidth = 2.4; c.stroke(); dot(c, 3, -24, 2.4, p[3]); c.restore(); } dia(c, 0, 0, 5.4, 5.4, p[2]); dot(c, 0, 0, 2, p[3]); c.restore(); } }); } },
  { id: 'minahasa', n: 'Minahasa', m: 'Pinatikan', k: 'Tenun Bentenan', p: ['#23305e', '#f0dfb8', '#b23a35', '#d9a441'], ui: '#2f4287', t(c, p) {
    const H = (x, y, r, s, w, f) => { const a = Array.from({ length: 6 }, (_, i) => [x + Math.sin(i * TAU / 6) * r, y + Math.cos(i * TAU / 6) * r * .962]); poly(c, a, f); if (s) { c.strokeStyle = s; c.lineWidth = w; c.stroke(); } };
    for (const [x, y] of [[0, 0], [50, 0], [100, 0], [25, 50], [75, 50], [-25, 50], [125, 50], [0, 100], [50, 100], [100, 100]]) { H(x, y, 32, p[1], 2.2); H(x, y, 25, p[2], 2); H(x, y, 17, p[1], 1.4); H(x, y, 9, 0, 0, p[3]); dia(c, x, y, 3, 4.4, p[0]); } } },
  { id: 'bugis', n: 'Bugis', m: 'Bombang', k: 'Lipa’ sabbe', p: ['#6d1b4d', '#f2b43c', '#2f8f7f', '#fbe9c6'], ui: '#8a2461', t(c, p) {
    c.globalAlpha = .5; c.fillStyle = p[2]; c.fillRect(0, 0, 14, 100); c.fillRect(50, 0, 6, 100); c.globalAlpha = .28; c.fillStyle = p[1]; c.fillRect(20, 0, 4, 100); c.fillRect(74, 0, 4, 100); c.globalAlpha = 1;
    for (let k = 0; k < 4; k++) { const y = k * 25, z = d => Array.from({ length: 11 }, (_, i) => [i * 12.5 - 12.5, y + d + (i % 2 ? 0 : 12)]); line(c, z(3), k % 2 ? p[3] : p[1], 3); line(c, z(8.4), k % 2 ? p[1] : p[2], 1.5); for (let i = 0; i < 4; i++) dia(c, i * 25, y + 6.2, 2, 2.6, p[3]), dia(c, 100, y + 6.2, 2, 2.6, p[3]); } } },
  { id: 'toraja', n: 'Toraja', m: 'Pa’barre allo', k: 'Ukir passura’', p: ['#17120f', '#f1e8d6', '#b8321f', '#e2a52e'], ui: '#a02c1b', t(c, p) {
    wrap(c, c => { for (const [x, y] of [[50, 50], [0, 0]]) { dot(c, x, y, 33, p[1]); dot(c, x, y, 31, p[0]); for (let i = 0; i < 16; i++) { const a = i * TAU / 16, w = TAU / 34; poly(c, [[x + Math.cos(a) * 30, y + Math.sin(a) * 30], [x + Math.cos(a + w) * 18, y + Math.sin(a + w) * 18], [x + Math.cos(a - w) * 18, y + Math.sin(a - w) * 18]], i % 2 ? p[3] : p[2]); } dot(c, x, y, 17, p[1]); dot(c, x, y, 15, p[2]); for (let i = 0; i < 8; i++) { const a = i * TAU / 8; oval(c, x + Math.cos(a) * 8.6, y + Math.sin(a) * 8.6, a, 5, 2.4, p[1]); } dot(c, x, y, 3.6, p[3]); }
      for (const [x, y] of [[50, 0], [0, 50]]) { dia(c, x, y, 12, 12, p[2]); dia(c, x, y, 7.6, 7.6, p[1]); dia(c, x, y, 3.6, 3.6, p[0]); } }); } },
  { id: 'melayu', n: 'Melayu', m: 'Pucuk Rebung', k: 'Songket', p: ['#7a5a08', '#ffe08a', '#0f5a46', '#fff4cf'], ui: '#0f5a46', t(c, p) {
    c.fillStyle = p[2]; c.fillRect(0, 0, 100, 100); for (const [o, s] of [[0, 0], [50, 25]]) for (let i = -1; i < 3; i++) { const x = i * 50 + 25 + s, b = o + 47; poly(c, [[x - 24, b], [x, b - 44], [x + 24, b]], p[1]); poly(c, [[x - 19.5, b - 2.5], [x, b - 37], [x + 19.5, b - 2.5]], p[2]); poly(c, [[x - 14.5, b - 5], [x, b - 30], [x + 14.5, b - 5]], p[1]); poly(c, [[x - 10, b - 7], [x, b - 24], [x + 10, b - 7]], p[0]); dia(c, x, b - 12, 2.6, 4, p[3]); const q = x + 25; for (let j = 0; j < 4; j++) { const a = j * TAU / 4; oval(c, q + Math.cos(a) * 4, b - 34 + Math.sin(a) * 4, a, 3.2, 1.7, p[1]); } } c.fillStyle = p[1]; c.fillRect(0, 47.6, 100, 1.8); c.fillRect(0, 97.6, 100, 1.8); } },
  { id: 'dani', n: 'Dani Papua', m: 'Noken', k: 'Anyaman serat', p: ['#6b4527', '#ecd2a0', '#d2622a', '#4a2350'], ui: '#8a4a1e', t(c, p) {
    c.fillStyle = p[3]; c.fillRect(0, 50, 100, 12.5); c.fillStyle = p[2]; c.fillRect(0, 62.5, 100, 25);  c.lineCap = 'round';
    for (let j = -2; j < 7; j++) for (let i = -1; i < 7; i++) { const x = i * 20 + (j % 2 ? 10 : 0), y = j * 16.667; c.beginPath(); c.moveTo(x, y); c.bezierCurveTo(x - 11, y + 12, x - 5, y + 23, x + 2.4, y + 19); c.bezierCurveTo(x + 8, y + 15, x + 2, y + 5, x + 10, y); c.strokeStyle = 'rgba(20,10,5,.45)'; c.lineWidth = 5.6; c.stroke(); c.strokeStyle = p[1]; c.lineWidth = 3.4; c.stroke(); } } },
];
export const byId = id => ETNO.find(e => e.id === id) || ETNO[0];
export function tile(id, S = 256) { const e = byId(id), c = document.createElement('canvas'); c.width = c.height = S; const x = c.getContext('2d'); x.scale(S / 100, S / 100); x.fillStyle = e.p[0]; x.fillRect(0, 0, 100, 100); e.t(x, e.p); return c; }
const uc = {}; export const tileURL = (id, S = 200) => uc[id + S] ||= `url(${tile(id, S).toDataURL()})`;
const KEY = 'zentra.etno'; export const getEtno = () => { try { const q = new URLSearchParams(location.search).get('etno'); return byId(q || localStorage[KEY]).id; } catch { return 'jawa'; } };
export function setEtno(id) { try { localStorage[KEY] = id; } catch { } applyEtno(id); }
export function applyEtno(id) { const e = byId(id), s = document.documentElement.style; s.setProperty('--et', e.ui); s.setProperty('--et0', e.p[0]); s.setProperty('--et1', e.p[1]); s.setProperty('--etp', tileURL(e.id)); document.documentElement.dataset.etno = e.id; return e; }
