// Skrining faktor risiko dengan penjelasan per faktor. Bukan diagnosis.
// Diabetes: FINDRISC (Lindström & Tuomilehto 2003); batas 9 untuk Indonesia dari Rokhman dkk. 2022, doi 10.1371/journal.pone.0269853
// Jantung: Framingham 2008 tanpa laboratorium (D'Agostino dkk.), koefisien dari framinghamheartstudy.org, usia 30-74
export const BATAS_ID = 9;
export function findrisc(o) {
  if (!(o.usia >= 18 && o.bb && o.tb && o.pinggang)) return null; const b = imt(o), P = o.jk === 'l', w = P ? [94, 102] : [80, 88];
  const f = [['Usia', o.usia < 45 ? 0 : o.usia < 55 ? 2 : o.usia < 65 ? 3 : 4, 4, 0], ['Berat terhadap tinggi', b < 25 ? 0 : b <= 30 ? 1 : 3, 3, 1], ['Lingkar pinggang', o.pinggang < w[0] ? 0 : o.pinggang <= w[1] ? 3 : 4, 4, 1], ['Kurang gerak', o.gerak ? 0 : 2, 2, 1], ['Sayur dan buah tidak tiap hari', o.sayur ? 0 : 1, 1, 1], ['Rutin minum obat tensi', o.obat ? 2 : 0, 2, 0], ['Pernah gula darah tinggi', o.gulaT ? 5 : 0, 5, 0], ['Keluarga dengan diabetes', [0, 3, 5][o.kel || 0], 5, 0]].map(([n, v, m, u]) => ({ n, v, m, u }));
  const s = f.reduce((a, x) => a + x.v, 0), t = s < 7 ? 0 : s < 12 ? 1 : s < 15 ? 2 : s <= 20 ? 3 : 4; return { s, f, t, n: ['Rendah', 'Sedikit meningkat', 'Sedang', 'Tinggi', 'Sangat tinggi'][t], p: ['1 dari 100', '1 dari 25', '1 dari 6', '1 dari 3', '1 dari 2'][t], cek: s >= BATAS_ID };
}
const KO = { l: { u: 3.11296, b: .79277, s: 1.85508, o: 1.92672, r: .70953, d: .5316, S: .88431, m: 23.9388 }, p: { u: 2.72107, b: .51125, s: 2.81291, o: 2.88267, r: .61868, d: .77763, S: .94833, m: 26.0145 } };
export function jantung(o) {
  if (!(o.usia >= 30 && o.usia <= 74 && o.bb && o.tb && o.sis) || o.sakitJ) return null; const k = KO[o.jk === 'l' ? 'l' : 'p'], b = imt(o), ln = Math.log, R = x => 1 - k.S ** Math.exp(x - k.m);
  const dasar = k.u * ln(o.usia) + k.b * ln(22) + k.s * ln(120), f = [['Tekanan darah', (o.obat ? k.o : k.s) * ln(o.sis) - k.s * ln(120), 1], ['Berat terhadap tinggi', k.b * ln(b / 22), 1], ['Merokok', o.rokok ? k.r : 0, 1], ['Diabetes', o.dm ? k.d : 0, 0]].map(([n, v, u]) => ({ n, v, u }));
  const x = dasar + f.reduce((a, c) => a + c.v, 0), r = R(x), r0 = R(dasar), D = x - dasar; f.forEach(c => c.pp = Math.abs(D) > 1e-9 ? (r - r0) * c.v / D : 0); return { r, r0, f, t: r < .1 ? 0 : r < .2 ? 1 : 2, n: r < .1 ? 'Rendah' : r < .2 ? 'Sedang' : 'Tinggi' };
}
export const imt = o => o.bb / (o.tb / 100) ** 2;
export function gizi(o) { if (!(o.usia >= 18 && o.bb && o.tb)) return null; const b = imt(o), t = b < 17 ? 0 : b < 18.5 ? 1 : b <= 25 ? 2 : b <= 27 ? 3 : 4; return { b, t, n: ['Kurus tingkat berat', 'Kurus tingkat ringan', 'Normal', 'Gemuk tingkat ringan', 'Gemuk tingkat berat'][t] }; }
export function tensi(o) { if (!(o.usia >= 18 && o.sis && o.dia)) return null; const t = o.sis >= 180 || o.dia >= 120 ? 3 : o.sis >= 140 || o.dia >= 90 ? 2 : o.sis >= 120 || o.dia >= 80 ? 1 : 0; return { t, n: ['Normal', 'Prahipertensi', 'Kisaran hipertensi', 'Sangat tinggi'][t] }; }
export const pinggangTinggi = o => o.pinggang && o.tb ? o.pinggang / o.tb : 0;
// perubahan yang mungkin dilakukan, dihitung ulang dengan rumus yang sama
export const UBAH = [
  { k: 'gerak', n: 'Bergerak 30 menit tiap hari', ada: o => !o.gerak, f: o => ({ ...o, gerak: true }) },
  { k: 'sayur', n: 'Sayur atau buah tiap hari', ada: o => !o.sayur, f: o => ({ ...o, sayur: true }) },
  { k: 'berat', n: 'Berat turun 5%, pinggang turun 4 cm', ada: o => o.usia >= 18 && o.bb && o.tb && imt(o) > 25, f: o => ({ ...o, bb: o.bb * .95, pinggang: o.pinggang - 4 }) },
  { k: 'rokok', n: 'Berhenti merokok', ada: o => o.rokok, f: o => ({ ...o, rokok: false }) },
  { k: 'sis', n: 'Tekanan darah atas turun 10', ada: o => o.sis >= 130, f: o => ({ ...o, sis: o.sis - 10 }) },
];
