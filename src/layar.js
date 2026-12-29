// Layar 240x280 (ST7789V2) milik Waveshare ESP32-C6-Touch-LCD-1.69. Dipakai simulator dan pembuat latar firmware (tools/latar.py).
import { byId, tile } from './motif.js';
import { petal } from './face.js';
export const LW = 240, LH = 280, SUDUT = 42;
const F = '"DM Sans",system-ui,sans-serif', lum = h => { const n = parseInt(h.slice(1), 16); return .3 * (n >> 16) + .59 * (n >> 8 & 255) + .11 * (n & 255); };
const tc = {}, kain = id => tc[id] ||= tile(id, 256);
export const warna = id => [...byId(id).p].sort((a, b) => lum(b) - lum(a));
// bingkai wastra: bagian diam, disimpan sebagai gambar di jam
export function latar(c, id) {
  c.fillStyle = '#04070a'; c.fillRect(0, 0, LW, LH); const p = c.createPattern(kain(id), 'repeat'); p.setTransform(new DOMMatrix().translate(LW / 2, LH / 2).scale(36 / 256).translate(-128, -128));
  c.fillStyle = p; c.beginPath(); c.roundRect(5, 5, LW - 10, LH - 10, SUDUT - 5); c.roundRect(23, 23, LW - 46, LH - 46, SUDUT - 20); c.fill('evenodd');
}
export const KATA = { tidur: 'Ketuk untuk bicara', sambung: 'Menyambung', dengar: 'Mendengarkan', simak: 'Aku menyimak', ketik: 'Silakan ketik', pikir: 'Sebentar', bicara: 'Ketuk untuk menyela', napas: '' };
const lipat = (c, s, w) => { const r = []; let b = ''; for (const k of s.split(' ')) { if (b && c.measureText(b + ' ' + k).width > w) { r.push(b); b = k; } else b = b ? b + ' ' + k : k; } r.push(b); return r; };
// Tara: atlas 10 kolom hasil Blender. diam 12, simak 8, pikir 12, bicara 8x3 bukaan mulut, napas 12
const im = {}; export const muatTara = et => im[et] ||= Object.assign(new Image(), { src: `/assets/tara/${et}.webp` });
let mulut = 0; function tara(c, o, x, y, z) {
  const i = muatTara(o.et); if (!i.complete || !i.naturalWidth) return false; let k; const L = (n, d) => Math.floor(o.t / d * n) % n;
  if (o.s === 'napas') { const p = o.t % 10; k = 56 + Math.round(11 * (p < 4 ? (1 - Math.cos(p / 4 * Math.PI)) / 2 : (1 + Math.cos((p - 4) / 6 * Math.PI)) / 2)); }
  else if (o.s === 'bicara') { mulut += (o.lev - mulut) * .6; k = 32 + L(8, 2.6) * 3 + (mulut < .12 ? 0 : mulut < .42 ? 1 : 2); }
  else if (o.s === 'simak') k = 12 + L(8, 3); else if (o.s === 'pikir' || o.s === 'sambung') k = 20 + L(12, 2.4); else k = L(12, 4);
  c.drawImage(i, k % 10 * 300, Math.floor(k / 10) * 300, 300, 300, x, y, z, z); return true;
}
// o: { s, t (detik), lev 0..1, et, hr, teks, jam, sisa }
export function gambar(c, o, bg) {
  const W = warna(o.et), cx = LW / 2; c.setTransform(c.canvas.width / LW, 0, 0, c.canvas.height / LH, 0, 0); c.globalAlpha = 1; c.drawImage(bg, 0, 0, LW, LH); c.textAlign = 'center'; c.textBaseline = 'alphabetic';
  if (o.s === 'tidur') {
    if (!tara(c, o, 62, 116, 116)) bunga(c, cx, 180, 22, .5, 0, W, .9); c.fillStyle = '#fff'; c.font = `400 60px ${F}`; c.letterSpacing = '-3px'; c.fillText(o.jam, cx - 1, 104); c.letterSpacing = '0px';
    c.fillStyle = 'rgba(255,255,255,.85)'; c.font = `500 14px ${F}`; c.fillText(KATA.tidur, cx, 247); if (o.hr) { c.fillStyle = '#ffb765'; c.fillText(o.hr + ' bpm', cx, 48); } return;
  }
  const y = 124, nyala = o.s === 'dengar' || o.s === 'simak';
  if (nyala) { c.strokeStyle = '#7fe0b4'; c.lineWidth = 3; for (const [d, r] of [[0, 71], [1, 78]]) { c.globalAlpha = Math.max(0, (d ? -.15 : .3) + Math.min(1, o.lev * 1.6) * .75); c.beginPath(); c.arc(cx, y, r, 0, 7); c.stroke(); } c.globalAlpha = 1; }
  if (!tara(c, o, 50, 54, 140)) bunga(c, cx, y, 40, .9, o.s === 'pikir' ? o.t * 1.6 : 0, W, 1);
  c.fillStyle = nyala ? '#7fe0b4' : 'rgba(255,255,255,.8)'; c.font = `500 14px ${F}`; c.fillText(o.s === 'napas' ? (o.t % 10 < 4 ? 'Tarik napas' : 'Lepaskan') : KATA[o.s], cx, 45);
  c.fillStyle = '#fff'; if (o.s === 'napas') { c.font = `400 34px ${F}`; c.fillText(Math.ceil(o.sisa), cx, 234); return; }
  if (o.teks) { c.font = `500 15px ${F}`; const b = lipat(c, o.teks, 180).slice(0, 2); b.forEach((k, i) => c.fillText(k, cx, (b.length > 1 ? 216 : 225) + i * 19)); }
  else if (o.hr) { c.fillStyle = '#ffb765'; c.font = `500 15px ${F}`; c.fillText(o.hr + ' bpm', cx, 226); }
}
function bunga(c, x, y, r, a, sp, W, al) { for (let i = 0; i < 8; i++) { petal(c, x, y, i * Math.PI / 4 + sp, r, r * .34, r * .16); c.fillStyle = i % 2 ? W[1] : W[0]; c.globalAlpha = al * a * (i % 2 ? .8 : 1); c.fill(); } c.globalAlpha = 1; }
