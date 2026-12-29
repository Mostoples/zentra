// Tampilan layar jam ZENTRA. Dipakai di web 3D, aplikasi, dan tekstur Blender.
import { byId, tile } from './motif.js';
export const FACE_W = 740, FACE_H = 902;
const F = '"DM Sans",system-ui,sans-serif';
export function petal(c, cx, cy, ang, len, wid, off) {
  c.save(); c.translate(cx, cy); c.rotate(ang);
  c.beginPath(); c.moveTo(off, 0);
  c.bezierCurveTo(off + len * .2, -wid, off + len * .8, -wid, off + len, 0);
  c.bezierCurveTo(off + len * .8, wid, off + len * .2, wid, off, 0); c.closePath(); c.restore();
}
// satu siklus EKG bergaya, x 0..1
export function ecg(x) {
  const g = (m, s, a) => a * Math.exp(-((x - m) ** 2) / (2 * s * s));
  return g(.2, .025, .12) - g(.36, .012, .16) + g(.4, .013, 1) - g(.445, .014, .28) + g(.64, .045, .24);
}
const lum = h => { const n = parseInt(h.slice(1), 16); return .3 * (n >> 16) + .59 * (n >> 8 & 255) + .11 * (n & 255); };
const tc = {}, tl = id => tc[id] ||= tile(id, 256), pc = {}, pal = id => pc[id] ||= [...byId(id).p].sort((a, b) => lum(b) - lum(a));
const mix = (h, k) => { const n = parseInt(h.slice(1), 16); return `rgb(${(n >> 16) * k | 0},${(n >> 8 & 255) * k | 0},${(n & 255) * k | 0})`; };
export const PIL = ['#ffb765', '#f4f7f7', '#8fd3d6', '#b9c7ff'];   // denyut, gerak, tidur, tenang
// garis tepi layar: superelips yang sama dengan kaca di model Blender. a 0..1 searah jarum jam dari atas
const RX = 370, RY = 451, EN = 2 / 4.4;
const EDGE = (() => {   // titik + normal ke dalam, dibagi rata menurut panjang busur
  const p = []; for (let i = 0; i <= 2400; i++) { const a = i / 2400 * Math.PI * 2 - Math.PI / 2, C = Math.cos(a), S = Math.sin(a); p.push([RX + RX * Math.sign(C) * Math.abs(C) ** EN, RY + RY * Math.sign(S) * Math.abs(S) ** EN]); }
  const l = [0]; for (let i = 1; i < p.length; i++) l.push(l[i - 1] + Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]));
  const N = 480, q = []; for (let k = 0, i = 0; k < N; k++) { const t = k / N * l[2400]; while (l[i + 1] < t) i++; const u = (t - l[i]) / (l[i + 1] - l[i] || 1); q.push([p[i][0] + (p[i + 1][0] - p[i][0]) * u, p[i][1] + (p[i + 1][1] - p[i][1]) * u]); }
  return q.map((v, k) => { const a = q[(k + N - 3) % N], b = q[(k + 3) % N], x = b[0] - a[0], y = b[1] - a[1], m = Math.hypot(x, y); return [v[0], v[1], -y / m, x / m]; });
})();
function edge(c, inset, a0 = 0, a1 = 1, rev) {
  const n = Math.max(4, Math.ceil(Math.abs(a1 - a0) * 480));
  for (let i = 0; i <= n; i++) { const a = (rev ? a1 + (a0 - a1) * i / n : a0 + (a1 - a0) * i / n) * 480, k = Math.floor(a), u = a - k, A = EDGE[(k + 480) % 480], B = EDGE[(k + 481) % 480], g = m => A[m] + (B[m] - A[m]) * u; c.lineTo(g(0) + g(2) * inset, g(1) + g(3) * inset); }
}
const band = (c, i0, i1, a0, a1) => { c.beginPath(); edge(c, i0, a0, a1); edge(c, i1, a0, a1, true); c.closePath(); };
export function drawFace(c, o = {}) {
  const { time = '07.42', hr = 68, t = 0, mode = 'home', label = 'Seimbang', breath = 0, et = 'jawa', day = '' } = o;
  const W = FACE_W, H = FACE_H, L = pal(et), dk = L[3], cx = RX, cy = RY; c.setTransform(c.canvas.width / W, 0, 0, c.canvas.height / H, 0, 0);
  const pat = c.createPattern(tl(et), 'repeat'), P = s => { pat.setTransform(new DOMMatrix().translate(cx, cy).scale(s / 256).translate(-128, -128)); return pat; };
  c.globalAlpha = 1; c.fillStyle = '#04070a'; c.fillRect(0, 0, W, H); const bg = c.createRadialGradient(cx, cy, 30, cx, cy, 480); bg.addColorStop(0, mix(dk, lum(dk) > 90 ? .2 : .5)); bg.addColorStop(1, '#04070a'); c.fillStyle = bg; c.fillRect(0, 0, W, H);
  c.textAlign = 'center'; c.textBaseline = 'alphabetic'; const beat = Math.exp(-((t * hr / 60) % 1) * 5), I0 = 16, I1 = 80;
  if (mode === 'breath') {
    band(c, I0, I1, 0, 1); c.fillStyle = P(96); c.globalAlpha = .3 + .7 * breath; c.fill(); c.globalAlpha = 1; const r = 95 + 105 * breath, y = cy - 40;
    for (let i = 0; i < 8; i++) { petal(c, cx, y, i * Math.PI / 4 + breath * .5, r, r * .3, 16); c.fillStyle = i % 2 ? PIL[0] : '#fff'; c.globalAlpha = .22 + .4 * breath; c.fill(); c.globalAlpha = 1; }
    c.fillStyle = '#fff'; c.font = `400 56px ${F}`; c.fillText(label, cx, 726); return;
  }
  // bingkai wastra: tiap seperempat mewakili satu sinyal, kainnya terisi sesuai capaian
  const vals = o.vals || [.82, .64, .74, .9], gap = .006;
  for (let i = 0; i < 4; i++) {
    const a0 = i / 4 + gap, a1 = (i + 1) / 4 - gap, a = a0 + (a1 - a0) * Math.min(1, Math.max(0, vals[i])); c.fillStyle = P(96);
    band(c, I0, I1, a0, a1); c.globalAlpha = .2; c.fill(); c.globalAlpha = 1; if (a - a0 > .004) { band(c, I0, I1, a0, a); c.fill(); }
    c.lineCap = 'round'; c.lineWidth = 6; c.beginPath(); edge(c, I1 + 13, a0, a1); c.strokeStyle = 'rgba(255,255,255,.14)'; c.stroke(); if (a - a0 > .004) { c.beginPath(); edge(c, I1 + 13, a0, a); c.strokeStyle = PIL[i]; c.stroke(); }
  }
  if (day) { c.fillStyle = 'rgba(255,255,255,.72)'; c.font = `500 36px ${F}`; c.fillText(day, cx, 232); }
  c.fillStyle = '#fff'; c.font = `400 186px ${F}`; c.letterSpacing = '-9px'; c.fillText(time, cx - 4, 424); c.letterSpacing = '0px';
  c.fillStyle = L[0]; c.font = `500 42px ${F}`; c.fillText(label, cx, 496);
  c.strokeStyle = '#ffb765'; c.lineWidth = 5; c.lineJoin = 'round'; c.beginPath();
  for (let i = 0; i <= 150; i++) { const x = i / 150, p = ((x * 2.4 + t * hr / 60) % 1); c[i ? 'lineTo' : 'moveTo'](168 + x * 200, 676 - ecg(p) * 62); }
  c.stroke();
  c.textAlign = 'right'; c.fillStyle = '#fff'; c.font = `400 88px ${F}`; c.fillText(Math.round(hr), 510, 690);
  c.textAlign = 'left'; c.fillStyle = `rgba(255,183,101,${.6 + .4 * beat})`; c.font = `500 34px ${F}`; c.fillText('bpm', 520, 690);
}
// potong sudut kanvas mengikuti bentuk kaca (dipakai saat muka jam ditempel di atas render)
export function cutFace(c) { c.globalCompositeOperation = 'destination-in'; c.fillStyle = '#000'; c.beginPath(); edge(c, 1); c.closePath(); c.fill(); c.globalCompositeOperation = 'source-over'; }
