// Simulasi in-silico: baseline pribadi vs ambang populasi. node tools/simulate.mjs
import { dayScore } from '../src/baseline.js'; import { writeFileSync } from 'fs';
let s = 20261228; const U = () => (s = s * 16807 % 2147483647) / 2147483647, N = (m = 0, d = 1) => m + d * Math.sqrt(-2 * Math.log(U())) * Math.cos(2 * Math.PI * U());
const auc = (p, n) => { const a = [...p.map(x => [x, 1]), ...n.map(x => [x, 0])].sort((x, y) => x[0] - y[0]); let r = 0; for (let i = 0; i < a.length;) { let j = i; while (j < a.length && a[j][0] === a[i][0]) j++; for (let k = i; k < j; k++) if (a[k][1]) r += (i + j + 1) / 2; i = j; } return (r - p.length * (p.length + 1) / 2) / (p.length * n.length); };
const POP = { rhr: [72, 9.8], sleep: [7.1, 1.25], act: [42, 26], calm: [3.4, 1.05] }, DIR = { rhr: 1, sleep: -1, act: -1, calm: -1 }, W = { rhr: .4, sleep: .3, act: .15, calm: .15 };
const popS = d => Object.keys(POP).reduce((a, k) => a + W[k] * Math.min(5, Math.max(0, DIR[k] * (d[k] - POP[k][0]) / POP[k][1])), 0);
function run(effect, n = 1000) {
  const P = { p: [], n: [] }, Q = { p: [], n: [] };
  for (let u = 0; u < n; u++) { const ev = u % 2, b = { rhr: N(72, 9), sleep: N(7.1, .8), act: Math.max(5, N(42, 20)), calm: N(3.4, .7) }, days = []; for (let i = 0; i < 31; i++) { const e = ev && i >= 28 ? effect : 0; days.push({ rhr: b.rhr + N(0, 3) + 6 * e, sleep: b.sleep + N(0, .9) - 1.5 * e, act: Math.max(0, b.act + N(0, 15) - 15 * e), calm: b.calm + N(0, .7) - .8 * e }); } const h = days.slice(0, 28), t = days.slice(28), a = t.reduce((x, d) => x + dayScore(h, d).score, 0) / 3, c = t.reduce((x, d) => x + popS(d), 0) / 3; P[ev ? 'p' : 'n'].push(a); Q[ev ? 'p' : 'n'].push(c); }
  const sens = (o, f = .9) => { const th = [...o.n].sort((a, b) => a - b)[Math.floor(o.n.length * f)]; return o.p.filter(x => x > th).length / o.p.length; }; const at = (o, t) => [o.p.filter(x => x >= t).length / o.p.length, o.n.filter(x => x >= t).length / o.n.length];
  return { aP: auc(P.p, P.n), aQ: auc(Q.p, Q.n), sP: sens(P), sQ: sens(Q), app125: at(P, 1.25), app075: at(P, .75) };
}
const sd = a => { const m = a.reduce((x, y) => x + y) / a.length; return [m, Math.sqrt(a.reduce((x, y) => x + (y - m) ** 2, 0) / (a.length - 1))]; }; const out = {};
for (const e of [.5, 1, 1.5]) { const R = Array.from({ length: 20 }, () => run(e)); out[e] = {}; for (const k of ['aP', 'aQ', 'sP', 'sQ']) out[e][k] = sd(R.map(r => r[k])).map(x => +x.toFixed(3)); for (const k of ['app125', 'app075']) out[e][k] = [0, 1].map(i => +sd(R.map(r => r[k][i]))[0].toFixed(3)); }
writeFileSync('paper/sim.json', JSON.stringify(out, null, 1)); console.log(JSON.stringify(out, null, 1));
