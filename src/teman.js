// Mesin percakapan Teman ZENTRA. Dua jalur dengan antarmuka yang sama:
//  server   : mikrofon -> WebSocket -> Whisper, Claude/aturan, Piper -> speaker. Protokolnya sama dengan jam ESP32-C6.
//  peramban : Tara Mini (telinga 'mini', berjalan di perangkat ini, model yang sama dengan di jam) atau pengenal suara bawaan peramban (telinga 'peramban'), lalu otak lokal. Tanpa server.
import { jawab, baru } from './otak.js'; import { fitur, hitung, KELAS, BAKU } from './mini.js';
// yang ditampilkan adalah topik yang terdengar, bukan kalimat yang seolah-olah diucapkan pengguna
const TOPIK = { salam: 'sapaan', kabar: 'tanya kondisi', nadi: 'cek nadi', tidur: 'soal tidur', stres: 'cemas atau tertekan', sedih: 'sedih', napas: 'latihan napas', kepala: 'pusing', perut: 'sakit perut', pegal: 'badan pegal', gerak: 'olahraga', makan: 'makan', siapa: 'siapa Tara', makasih: 'terima kasih', pamit: 'pamit', ya: 'ya', tidak: 'tidak', jiwa: 'butuh dukungan jiwa', medis: 'keadaan darurat', aman: 'merasa tidak aman' };
const YAKIN = .55, GAWAT = .15, DARURAT = ['jiwa', 'medis', 'aman'].map(k => KELAS.indexOf(k));   // sama dengan AMBANG_* di jam
const PEKERJA = `registerProcessor('mik',class extends AudioWorkletProcessor{constructor(){super();this.b=new Int16Array(640);this.n=0;this.e=0}process(i){const x=i[0][0];if(x)for(let k=0;k<x.length;k++){const v=Math.max(-1,Math.min(1,x[k]));this.e+=v*v;this.b[this.n++]=v*32767;if(this.n===640){this.port.postMessage({b:this.b.slice().buffer,e:Math.sqrt(this.e/640)});this.n=0;this.e=0}}return true}})`;
export const SR_ADA = !!(window.SpeechRecognition || window.webkitSpeechRecognition);

export function teman(on) {   // on: status(s), kamu(teks, sementara), zentra(teks), aksi(a), kartu(k), waktu(w), info(h), galat(teks)
  const T = { s: 'tidur', mode: 'peramban', telinga: 'mini', lev: 0, r: () => ({}), mik: true }; const set = s => { if (T.s !== s) { T.s = s; on.status(s); } };
  /* ---- jalur server ---- */
  let ws, ac, aliran, sumber = [], ujung = 0, out, an;
  const siapAudio = async () => { ac ||= new AudioContext({ sampleRate: 16000, latencyHint: 'interactive' }); await ac.resume(); if (!out) { out = ac.createGain(); an = ac.createAnalyser(); an.fftSize = 512; out.connect(an); an.connect(ac.destination); } };
  const mainkan = b => { const x = new Int16Array(b), f = ac.createBuffer(1, x.length, 16000), d = f.getChannelData(0); for (let i = 0; i < x.length; i++) d[i] = x[i] / 32768; const s = ac.createBufferSource(); s.buffer = f; s.connect(out); ujung = Math.max(ujung, ac.currentTime + .06); s.start(ujung); ujung += f.duration; sumber.push(s); s.onended = () => sumber.splice(sumber.indexOf(s), 1); };
  const hening = () => { sumber.forEach(s => { try { s.stop(); } catch { } }); sumber = []; ujung = 0; };
  async function mikrofon() {
    if (aliran) return true; try { aliran = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true, channelCount: 1 } }); } catch { on.galat('Mikrofon belum diizinkan. Kamu tetap bisa mengetik.'); return false; }
    await ac.audioWorklet.addModule(URL.createObjectURL(new Blob([PEKERJA], { type: 'text/javascript' }))); const n = new AudioWorkletNode(ac, 'mik', { numberOfOutputs: 0 }); ac.createMediaStreamSource(aliran).connect(n); n.port.onmessage = e => { if (T.s === 'dengar' || T.s === 'simak') T.lev += (Math.min(1, e.data.e * 9) - T.lev) * .5; if (T.mode !== 'server') olah(new Int16Array(e.data.b)); else if (T.s !== 'tidur' && ws?.readyState === 1) ws.send(e.data.b); }; return true;
  }
  const lepas = () => { aliran?.getTracks().forEach(t => t.stop()); aliran = null; };
  const sambung = () => new Promise((ok, no) => {
    if (ws?.readyState === 1) return ok(); set('sambung'); ws = new WebSocket(location.origin.replace('http', 'ws') + '/ws'); ws.binaryType = 'arraybuffer';
    ws.onopen = () => kirim({ t: 'halo', aec: true, r: T.r() }); ws.onerror = () => no(); ws.onclose = () => { hening(); lepas(); set('tidur'); };
    ws.onmessage = e => { if (typeof e.data !== 'string') return mainkan(e.data); const m = JSON.parse(e.data); if (m.t === 'halo') { on.info(m); ok(); } if (m.t === 'status') { if (m.s === 'tidur') lepas(); set(m.s); } if (m.t === 'kamu') on.kamu(m.teks); if (m.t === 'zentra') on.zentra(m.teks); if (m.t === 'aksi') on.aksi(m); if (m.t === 'kartu') on.kartu(m); if (m.t === 'waktu') on.waktu(m); if (m.t === 'galat') on.galat(m.teks); if (m.t === 'putus') hening(); };
  });
  const kirim = o => ws?.readyState === 1 && ws.send(JSON.stringify(o));
  /* ---- jalur peramban ---- */
  let sr, o = baru(), suara, ganti = 0, jeda, sepi, mau = false; const SS = window.speechSynthesis;
  const pilihSuara = () => { const v = (SS?.getVoices() || []).filter(x => /^(id|in)([-_]|$)/i.test(x.lang)); suara = v.find(x => /natural|online|google/i.test(x.name)) || v[0]; }; pilihSuara(); SS?.addEventListener?.('voiceschanged', pilihSuara);
  T.suaraAda = () => { pilihSuara(); return !!suara; };
  function dengar() {
    mau = true; clearTimeout(sepi); sepi = setTimeout(() => T.akhiri(), 45000); nyalakan();
  }
  // terpisah dari dengar(): Chrome mematikan pengenal saat sunyi, dan menyalakannya lagi tidak boleh mengulang hitungan 45 detik
  function nyalakan() {
    if (T.telinga === 'mini') return telingaMini();
    if (!SR_ADA || !T.mik) return set('ketik'); set('dengar'); if (sr) return;
    const x = sr = new (window.SpeechRecognition || window.webkitSpeechRecognition)(); x.lang = 'id-ID'; x.continuous = true; x.interimResults = true; let final = '';
    x.onresult = e => { if (sr !== x) return; let sem = ''; final = ''; for (const r of e.results) r.isFinal ? final += r[0].transcript + ' ' : sem += r[0].transcript; T.lev = .5 + Math.random() * .5; set('simak'); on.kamu((final + sem).trim(), true); clearTimeout(sepi); clearTimeout(jeda); jeda = setTimeout(() => { const s = (final + sem).trim(); if (s) { henti(); balas(s); } }, sem ? 1400 : 550); };
    x.onerror = e => { if (sr !== x) return; if (e.error === 'not-allowed' || e.error === 'service-not-allowed') { T.mik = false; set('ketik'); on.galat('Mikrofon belum diizinkan. Kamu tetap bisa mengetik.'); } else if (e.error === 'audio-capture') { T.mik = false; set('ketik'); on.galat('Mikrofon tidak ditemukan. Kamu tetap bisa mengetik.'); } else if (e.error === 'network') { T.mik = false; set('ketik'); on.galat('Pengenal suara peramban butuh internet. Kamu tetap bisa mengetik.'); } };
    x.onend = () => { if (sr !== x) return; sr = null; if (mau && T.mik && (T.s === 'dengar' || T.s === 'simak')) setTimeout(() => { if (mau && !sr && (T.s === 'dengar' || T.s === 'simak')) nyalakan(); }, 200); };
    try { x.start(); } catch { sr = null; }
  }
  /* ---- Tara Mini: suara diolah di sini juga dan tidak pernah dikirim ---- */
  let awal = [], rekam = null, kerasN = 0, sunyi = 0, lantai = .004;
  async function telingaMini() {
    if (!T.mik) return set('ketik'); set('dengar'); awal = []; rekam = null; kerasN = 0; if (aliran) return;
    await siapAudio(); if (!await mikrofon()) { T.mik = false; if (mau) set('ketik'); } else if (!mau) lepas();
  }
  function olah(b) {      // blok 40 ms; aturan mulai dan selesai ucapan sama dengan dengarLuring() di jam
    if (T.telinga !== 'mini' || !mau || (T.s !== 'dengar' && T.s !== 'simak')) return; let m = 0, e = 0; for (const v of b) m += v; m /= b.length; for (const v of b) e += (v - m) ** 2; e = Math.sqrt(e / b.length) / 32768; const k = e > Math.max(.006, lantai * 3);
    if (!rekam) { lantai += (e - lantai) * (k ? .008 : .1); awal.push(b); if (awal.length > 5) awal.shift(); kerasN = k ? kerasN + 1 : 0; if (kerasN >= 2) { rekam = awal; awal = []; sunyi = 0; set('simak'); clearTimeout(sepi); } return; }
    rekam.push(b); kerasN += k; sunyi = k ? 0 : sunyi + 1; if (sunyi < 13 && rekam.length < 75) return;
    const r = rekam, n = kerasN; rekam = null; kerasN = 0; if (n < 5) return dengar(); const x = new Float32Array(r.length * 640); r.forEach((c, i) => { for (let j = 0; j < 640; j++) x[i * 640 + j] = c[j] / 32768; });
    const { p } = hitung(fitur(x)), i = p.indexOf(Math.max(...p)), g = DARURAT.reduce((a, c) => p[c] > p[a] ? c : a), kelas = DARURAT.reduce((a, c) => a + p[c], 0) > GAWAT ? KELAS[g] : p[i] < YAKIN ? 'lain' : KELAS[i]; T.tebakan = { kelas, p: p[i] }; mau = false; clearTimeout(sepi);
    if (kelas === 'lain') balas(null, { s: ['Maaf, aku belum paham. Coba kalimat pendek, misalnya: aku pusing, atau aku cemas. Kamu juga bisa mengetik.', 'Kalau ini mendesak atau kamu merasa tidak aman, hubungi 119.'] }); else balas(BAKU[kelas], null, 'Terdengar: ' + TOPIK[kelas]);
  }
  function henti() { clearTimeout(jeda); clearTimeout(sepi); const x = sr; sr = null; mau = false; try { x?.abort(); } catch { } }
  function ucap(s, g) {   // satu kalimat; tanpa suara Indonesia, teks tetap tampil selama waktu baca
    return new Promise(ok => { if (g !== ganti) return ok(); on.zentra(s); let ok1 = false, iv; const usai = () => { if (ok1) return; ok1 = true; clearInterval(iv); clearTimeout(bt); T.lev = 0; ok(); }, lama = 900 + s.length * 62; iv = setInterval(() => { T.lev = .25 + Math.random() * .6; if (g !== ganti) usai(); }, 110); const bt = setTimeout(usai, suara ? lama * 2 + 3000 : lama); if (suara && SS) { const u = new SpeechSynthesisUtterance(s.replace(/ZENTRA/g, 'Zentra')); u.voice = suara; u.lang = 'id-ID'; u.rate = 1.03; u.onend = u.onerror = usai; T.u = u; SS.speak(u); } });
  }
  async function balas(teks, siap, dengarnya) {
    const g = ++ganti, t0 = performance.now(); if (teks) on.kamu(dengarnya || teks); else if (!siap) o.tanya = 'cerita'; set('pikir'); const r = T.r(), j = siap || (teks ? jawab(teks, r, o) : { s: [`Halo${r.nama ? ' ' + r.nama : ''}.`, 'Bagaimana perasaanmu hari ini?'] }); if (j.tel) on.kartu({ teks: j.kartu, tel: j.tel });   // kartu darurat dulu, supaya tidak hilang bila pesan berikutnya menyusul
    if (teks) await new Promise(k => setTimeout(k, 220)); if (g !== ganti) return;
    on.waktu({ pikir: (performance.now() - t0) / 1000 }); set('bicara'); for (const s of j.s) await ucap(s, g); if (g !== ganti) return; if (j.aksi?.n === 'tidur') return T.akhiri(); dengar(); if (j.aksi?.d) { clearTimeout(sepi); sepi = setTimeout(() => T.akhiri(), (j.aksi.d + 45) * 1000); } if (j.aksi) on.aksi(j.aksi);
  }
  /* ---- antarmuka bersama ---- */
  T.cek = async () => { if (['localhost', '127.0.0.1'].includes(location.hostname)) try { const h = await (await fetch('/sehat')).json(); if (h.zentra) T.mode = 'server'; } catch { } on.info({ mode: T.mode }); };
  T.pilihTelinga = v => { if (T.s !== 'tidur') T.akhiri(); T.telinga = v; on.info({ mode: T.mode }); };
  T.mulai = async () => {
    if (T.mode === 'server') { await siapAudio(); try { await sambung(); } catch { on.galat('Server Teman tidak menjawab.'); return set('tidur'); } await mikrofon(); kirim({ t: 'mulai', sapa: true }); }
    else { SS?.cancel(); o = baru(); T.mik = true; balas(null); }
  };
  T.potong = () => { if (T.mode === 'server') { hening(); kirim({ t: 'potong' }); } else { ganti++; SS?.cancel(); dengar(); } };
  T.akhiri = () => { if (T.mode === 'server') { hening(); kirim({ t: 'akhiri' }); lepas(); set('tidur'); } else { ganti++; henti(); lepas(); SS?.cancel(); set('tidur'); } };
  T.teks = async s => { if (T.mode === 'server') { await siapAudio(); try { await sambung(); } catch { return on.galat('Server Teman tidak menjawab.'); } hening(); kirim({ t: 'teks', teks: s }); } else { henti(); SS?.cancel(); balas(s); } };
  T.nadi = hr => kirim({ t: 'nadi', hr }); T.perbarui = () => kirim({ t: 'halo', aec: true, r: T.r() });
  T.ukur = () => { if (T.mode === 'server' && T.s === 'bicara' && an) { const d = new Uint8Array(an.fftSize); an.getByteTimeDomainData(d); let e = 0; for (const v of d) e += (v - 128) ** 2; T.lev += (Math.min(1, Math.sqrt(e / d.length) / 128 * 7) - T.lev) * .4; } else if (T.s !== 'bicara') T.lev *= .97; return T.lev; };
  return T;
}
