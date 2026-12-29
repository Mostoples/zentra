// Jembatan untuk server Python: satu baris JSON masuk, satu baris JSON keluar. Otaknya sama dengan aplikasi (src/otak.js).
import { createInterface } from 'readline'; import { jawab, baru, darurat, ringkas, ringkasTeks } from '../src/otak.js';
const M = new Map();
createInterface({ input: process.stdin }).on('line', l => {
  let q; try { q = JSON.parse(l); } catch { return; } let a = null;
  try { if (q.f === 'jawab') { if (!M.has(q.sesi)) M.set(q.sesi, baru()); a = jawab(q.teks, q.r, M.get(q.sesi)); } if (q.f === 'darurat') a = darurat(q.teks); if (q.f === 'teks') a = ringkasTeks(q.r); if (q.f === 'tutup') M.delete(q.sesi); if (q.f === 'ringkas') a = ringkas(q.D, q.et, q.hr); } catch (e) { a = { galat: String(e) }; }
  process.stdout.write(JSON.stringify({ id: q.id, a }) + '\n');
});
