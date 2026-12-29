// Nadi otomatis dari jam: sensor MAX30102 -> ESP32 -> Bluetooth LE (Heart Rate Service standar 0x180D).
// Tanpa jam, tersedia simulasi yang selalu diberi label dan tidak pernah disimpan.
import { median } from './baseline.js';
export const WIN = 30;   // detik data stabil untuk satu hasil denyut istirahat
export function parseHR(v) {   // karakteristik 0x2A37
  const f = v.getUint8(0), wide = f & 1; return { hr: wide ? v.getUint16(1, true) : v.getUint8(1), contact: !(f & 4) || !!(f & 2) };
}
// kumpulkan sampel per detik; hasil keluar bila 30 detik terakhir lengkap dan stabil
export class Rest {
  constructor() { this.s = []; }
  reset() { this.s = []; }
  add(hr, t) { if (hr < 30 || hr > 220) return null; if (this.s.length && t - this.s.at(-1)[0] > 4) this.s = []; this.s.push([t, hr]); while (t - this.s[0][0] > WIN) this.s.shift(); if (t - this.s[0][0] < WIN - 1.5 || this.s.length < 15) return null; const v = this.s.map(x => x[1]), m = median(v); return median(v.map(x => Math.abs(x - m))) <= 4 && Math.abs(median(v.slice(0, v.length >> 1)) - median(v.slice(v.length >> 1))) <= 5 ? Math.round(m) : null; }
  get p() { return this.s.length ? Math.min(1, (this.s.at(-1)[0] - this.s[0][0]) / (WIN - 1.5)) : 0; }
}
export function sensor(on) {
  const rest = new Rest(), S = { state: 'off', hr: 0, contact: true, nama: '', bat: null, ok: !!navigator.bluetooth, get p() { return rest.p; } }; let dev = null, id = 0, stop = false;
  const set = s => { S.state = s; if (s !== 'on' && s !== 'sim') { S.hr = 0; rest.reset(); } on.state(S); };
  const feed = (hr, contact) => { S.contact = contact; if (!contact || !hr) { S.hr = 0; rest.reset(); on.sample(S); return; } S.hr = hr; const r = rest.add(hr, performance.now() / 1000); on.sample(S); if (r) { on.rest(r, S.state === 'sim'); rest.reset(); } };
  async function link() { const g = await dev.gatt.connect(), c = await (await g.getPrimaryService('heart_rate')).getCharacteristic('heart_rate_measurement'); c.addEventListener('characteristicvaluechanged', e => { const x = parseHR(e.target.value); feed(x.hr, x.contact); }); await c.startNotifications(); clearInterval(id); S.nama = dev.name || ''; set('on'); waktu(g); baterai(g); }
  async function baterai(g) { try { const c = await (await g.getPrimaryService(0x180F)).getCharacteristic(0x2A19); S.bat = (await c.readValue()).getUint8(0); on.state(S); } catch { } }
  // jam ZENTRA tidak butuh internet, jadi waktunya dicocokkan dari ponsel; sensor lain tanpa layanan ini dilewati
  async function waktu(g) { try { const d = new Date(), y = d.getFullYear(); await (await (await g.getPrimaryService(0x1805)).getCharacteristic(0x2A2B)).writeValue(new Uint8Array([y & 255, y >> 8, d.getMonth() + 1, d.getDate(), d.getHours(), d.getMinutes(), d.getSeconds(), d.getDay() || 7, 0, 0])); } catch { } }
  function use(d) { dev = d; dev.addEventListener('gattserverdisconnected', async () => { if (stop) return; set('wait'); for (let i = 0; i < 6 && !stop; i++) { await new Promise(r => setTimeout(r, 1500 * (i + 1))); try { await link(); return; } catch { } } set('off'); }); }
  S.connect = async () => { stop = false; let d; try { d = await navigator.bluetooth.requestDevice({ filters: [{ services: ['heart_rate'] }], optionalServices: [0x1805, 0x180F] }); } catch (e) { if (e.name !== 'NotFoundError') set('fail'); return; } clearInterval(id); set('wait'); try { if (d !== dev) use(d); await link(); } catch { set('fail'); } };
  S.auto = async () => { try { const d = (await navigator.bluetooth?.getDevices?.() || [])[0]; if (d) { use(d); set('wait'); await link(); } } catch { set('off'); } };
  S.sim = (base = 68) => { clearInterval(id); set('sim'); let t = 0; const f = () => { t++; feed(Math.round(base + 2.2 * Math.sin(t / 5) + (Math.random() - .5) * 2), true); }; f(); id = setInterval(f, 1000); };
  S.off = () => { stop = true; clearInterval(id); try { dev?.gatt.disconnect(); } catch { } set('off'); };
  return S;
}
