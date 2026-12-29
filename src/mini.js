// Tara Mini: pengenal maksud ucapan yang berjalan penuh di perangkat. Hitungan sama dengan mini/fitur.py, mini/ekspor.py, dan mini.h di jam.
import B from './mini-bobot.js';
const N = 512, HOP = 320, MEL = 32, T = 150, SR = 16000;
const buf = s => Uint8Array.from(atob(s), c => c.charCodeAt(0)).buffer, i8 = s => new Int8Array(buf(s)), i32 = s => new Int32Array(buf(s));
const L = B.L.map(l => ({ ...l, w: i8(l.w), o: i32(l.o), m: i32(l.m) })), F = { w: i8(B.f.w), o: i32(B.f.o), skala: B.f.skala };
export const KELAS = B.kelas, BAKU = B.baku;
const hann = Float32Array.from({ length: N }, (_, i) => .5 - .5 * Math.cos(2 * Math.PI * i / N));
const mel = (() => { const m = f => 2595 * Math.log10(1 + f / 700), a = m(100), b = m(7000), p = Array.from({ length: MEL + 2 }, (_, i) => 700 * (10 ** ((a + (b - a) * i / (MEL + 1)) / 2595) - 1) * N / SR);
  return Array.from({ length: MEL }, (_, i) => { const r = []; for (let k = 0; k <= N / 2; k++) { const v = Math.min((k - p[i]) / (p[i + 1] - p[i]), (p[i + 2] - k) / (p[i + 2] - p[i + 1])); if (v > 0) r.push([k, v]); } return r; }); })();
const kos = Float64Array.from({ length: N / 2 }, (_, i) => Math.cos(2 * Math.PI * i / N)), sn = Float64Array.from({ length: N / 2 }, (_, i) => -Math.sin(2 * Math.PI * i / N));
function fft(re, im) {
  for (let i = 1, j = 0; i < N; i++) { let b = N >> 1; for (; j & b; b >>= 1) j ^= b; j ^= b; if (i < j) { const t = re[i]; re[i] = re[j]; re[j] = t; } }
  for (let s = 2; s <= N; s <<= 1) { const h = s >> 1, d = N / s; for (let i = 0; i < N; i += s) for (let k = 0; k < h; k++) { const c = kos[k * d], e = sn[k * d], a = i + k, b = a + h, x = re[b] * c - im[b] * e, y = re[b] * e + im[b] * c; re[b] = re[a] - x; im[b] = im[a] - y; re[a] += x; im[a] += y; } }
}
export function fitur(x) {                       // Float32Array 16 kHz -> Int8Array T*MEL
  if (x.length < N) { const y = new Float32Array(N); y.set(x); x = y; }
  const n = Math.max(1, Math.min(T, 1 + Math.floor((x.length - N) / HOP))), g = new Float64Array(n * MEL), r = new Float64Array(MEL), o = new Int8Array(T * MEL), re = new Float64Array(N), im = new Float64Array(N);
  for (let t = 0; t < n; t++) { for (let i = 0; i < N; i++) { re[i] = x[t * HOP + i] * hann[i]; im[i] = 0; } fft(re, im); for (let m = 0; m < MEL; m++) { let e = 1e-3; for (const [k, v] of mel[m]) e += v * (re[k] * re[k] + im[k] * im[k]); r[m] += g[t * MEL + m] = Math.log2(e); } }
  for (let t = 0; t < n; t++) for (let m = 0; m < MEL; m++) o[t * MEL + m] = Math.max(-127, Math.min(127, Math.floor((g[t * MEL + m] - r[m] / n) * 8 + .5)));
  return o;
}
export function hitung(x) {                      // Int8Array T*MEL -> peluang tiap kelas
  let t = T;
  for (const l of L) {
    const u = Math.ceil(t / l.s), y = new Int8Array(u * l.b), h = l.k >> 1;
    for (let i = 0; i < u; i++) for (let c = 0; c < l.b; c++) {
      let a = l.o[c];
      for (let k = 0; k < l.k; k++) { const p = i * l.s + k - h; if (p < 0 || p >= t) continue; if (l.j === 'dw') a += l.w[c * l.k + k] * x[p * l.a + c]; else for (let q = 0, w = (c * l.a) * l.k + k; q < l.a; q++, w += l.k) a += l.w[w] * x[p * l.a + q]; }
      y[i * l.b + c] = Math.max(0, Math.min(127, Math.floor((a * l.m[c] + 8388608) / 16777216)));
    }
    x = y; t = u;
  }
  const d = L.at(-1).b, s = new Int32Array(d), g = []; for (let i = 0; i < t; i++) for (let c = 0; c < d; c++) s[c] += x[i * d + c];
  for (let k = 0; k < KELAS.length; k++) { let a = F.o[k]; for (let c = 0; c < d; c++) a += F.w[k * d + c] * s[c]; g.push(a * F.skala); }
  const M = Math.max(...g), e = g.map(v => Math.exp(v - M)), z = e.reduce((a, b) => a + b); return { logit: g, p: e.map(v => v / z) };
}
