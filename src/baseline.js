// Baseline pribadi ZENTRA. Statistik robust yang transparan, dipakai aplikasi dan simulasi paper.
// Setiap sinyal dibandingkan dengan median 28 hari milik orang itu sendiri, bukan rata-rata populasi.
export const SIG = {
  rhr: { dir: 1, floor: 2, w: .4, name: 'Denyut istirahat' },
  sleep: { dir: -1, floor: .5, w: .3, name: 'Tidur' },
  act: { dir: -1, floor: 10, w: .15, name: 'Gerak' },
  calm: { dir: -1, floor: .6, w: .15, name: 'Tenang' },
};
export const median = a => { const s = [...a].sort((x, y) => x - y), n = s.length; return n % 2 ? s[n >> 1] : (s[n / 2 - 1] + s[n / 2]) / 2; };
export function baseline(hist, k) { const v = hist.slice(-28).map(h => h[k]).filter(Number.isFinite); if (v.length < 7) return null; const m = median(v), mad = 1.4826 * median(v.map(x => Math.abs(x - m))); return { m, s: Math.max(mad, SIG[k].floor) }; }
// skor harian: jumlah berbobot simpangan ke arah yang merugikan (dalam satuan simpangan baku pribadi)
export function dayScore(hist, day) {
  let sum = 0, W = 0; const drivers = [];
  for (const k in SIG) { const b = baseline(hist, k); if (!b || !Number.isFinite(day[k])) continue; const z = Math.min(5, Math.max(0, SIG[k].dir * (day[k] - b.m) / b.s)); sum += SIG[k].w * z; W += SIG[k].w; if (z >= 1.5) drivers.push({ k, z, base: b.m }); }
  return W ? { score: sum / W, drivers: drivers.sort((a, b) => b.z - a.z) } : null;
}
// rata-rata 3 hari menekan alarm dari satu malam yang buruk
export function assess(days, i = days.length - 1) {
  const r = []; for (let j = Math.max(0, i - 2); j <= i; j++) { const x = dayScore(days.slice(0, Math.max(0, i - 2)), days[j]); if (x) r.push(x); }
  if (!r.length) return { level: -1, score: 0, drivers: [] }; const score = r.reduce((a, x) => a + x.score, 0) / r.length;
  return { level: score >= 1.25 ? 2 : score >= .75 ? 1 : 0, score, drivers: r[r.length - 1].drivers };
}
