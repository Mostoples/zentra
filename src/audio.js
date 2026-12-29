// Bunyi Nusantara sintetis: warna bunyi dan tangga nada mengikuti budaya pilihan (terinspirasi, bukan rekaman). Tanpa berkas audio, tanpa lisensi pihak ketiga.
let ctx, master, rev;
export const SLENDRO = [0, 240, 480, 720, 960], PELOG = [0, 120, 270, 700, 790], PENTA = [0, 200, 400, 700, 900], MINOR = [0, 300, 500, 700, 1000];
// [kelipatan nada, kuat, panjang]; a = waktu serang
const TIM = {
  logam: { p: [[1, 1, 1], [1.006, .5, 1], [2.76, .28, .45], [5.4, .1, .2]] },
  bambu: { p: [[1, 1, .34], [2, .55, .3], [3.01, .16, .16]], a: .012 },
  dawai: { p: [[1, 1, .62], [2, .45, .42], [3, .26, .3], [4, .13, .2], [5, .07, .15]], a: .003 },
  kayu: { p: [[1, 1, .32], [3.93, .36, .12], [9.2, .08, .05]], a: .002 },
  rahang: { p: [[.5, .7, .7], [1.5, .5, .6], [2.5, .62, .45], [3, .4, .42], [4, .22, .3]], a: .004 },
  tiup: { p: [[1, 1, .8], [2, .22, .7], [3, .08, .6]], a: .14 },
  kulit: { p: [[.5, 1, .16], [.79, .6, .11], [1.14, .4, .08]], a: .002 },
};
export const BUNYI = { jawa: ['logam', SLENDRO], bali: ['bambu', SLENDRO], sunda: ['rahang', PELOG], batak: ['dawai', PENTA], aceh: ['kulit', MINOR], papua: ['kulit', PENTA], betawi: ['kayu', PENTA], dayak: ['dawai', PENTA], minahasa: ['kayu', PENTA], bugis: ['dawai', MINOR], toraja: ['tiup', PENTA], melayu: ['dawai', MINOR], dani: ['rahang', PENTA] };
export const audio = {
  on: false, tim: 'logam', scale: SLENDRO,
  budaya(id) { [this.tim, this.scale] = BUNYI[id] || BUNYI.jawa; },
  start() {
    if (!ctx) {
      ctx = new (window.AudioContext || window.webkitAudioContext)();
      master = ctx.createGain(); master.gain.value = .55;
      const comp = ctx.createDynamicsCompressor(); master.connect(comp); comp.connect(ctx.destination);
      const n = ctx.sampleRate * 2.4, b = ctx.createBuffer(2, n, ctx.sampleRate);
      for (let c = 0; c < 2; c++) { const d = b.getChannelData(c); for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / n, 2.6); }
      rev = ctx.createConvolver(); rev.buffer = b; const rg = ctx.createGain(); rg.gain.value = .35; rev.connect(rg); rg.connect(master);
    }
    ctx.resume(); this.on = true;
  },
  stop() { this.on = false; ctx && ctx.suspend(); },
  note(deg, vol = .2, dur = 2.6, when = 0) {
    if (!this.on) return;
    const oct = Math.floor(deg / 5), f = 262 * Math.pow(2, oct + this.scale[((deg % 5) + 5) % 5] / 1200), t = ctx.currentTime + when;
    const T = TIM[this.tim], at = T.a || .006; T.p.forEach(([m, a, d]) => {
      const o = ctx.createOscillator(), g = ctx.createGain(); o.frequency.value = f * m;
      g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol * a, t + at); g.gain.exponentialRampToValueAtTime(.0001, t + at + dur * d);
      o.connect(g); g.connect(master); g.connect(rev); o.start(t); o.stop(t + at + dur * d + .05);
    });
  },
  gong(vol = .4) { const k = this.tim; this.tim = 'logam'; this.note(-10, vol, 6); this.note(-15, vol * .8, 7); this.tim = k; },
  thump(vol = .5, f0 = 90, dur = .22) {
    if (!this.on) return; const t = ctx.currentTime, o = ctx.createOscillator(), g = ctx.createGain();
    o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(36, t + dur);
    g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(.0001, t + dur); o.connect(g); g.connect(master); o.start(t); o.stop(t + dur);
  },
  noise(vol = .15, dur = .12, freq = 2200) {
    if (!this.on) return; const t = ctx.currentTime, n = ctx.sampleRate * dur | 0, b = ctx.createBuffer(1, n, ctx.sampleRate), d = b.getChannelData(0);
    for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / n) ** 2;
    const s = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain(); s.buffer = b; f.type = 'bandpass'; f.frequency.value = freq; g.gain.value = vol;
    s.connect(f); f.connect(g); g.connect(master); s.start(t);
  },
  // dentuman berlapis: hentakan bas, ledakan derau yang meredup, dan retakan tajam; ekornya lewat gema
  dentum({ vol = 1, dasar = 120, lama = .7, gelap = 900, retak = .5 } = {}) {
    if (!this.on) return; const t = ctx.currentTime;
    if (!this._d) { const n = ctx.sampleRate * 1.6 | 0, b = ctx.createBuffer(1, n, ctx.sampleRate), d = b.getChannelData(0); for (let i = 0; i < n; i++) d[i] = Math.random() * 2 - 1; this._d = b; const k = new Float32Array(513); for (let i = 0; i < 513; i++) k[i] = Math.tanh((i / 256 - 1) * 3.2); this._k = k; }
    const keluar = ctx.createWaveShaper(); keluar.curve = this._k; const g0 = ctx.createGain(); g0.gain.value = .62; keluar.connect(g0); g0.connect(master); const gm = ctx.createGain(); gm.gain.value = .5; g0.connect(gm); gm.connect(rev);
    const o = ctx.createOscillator(), g = ctx.createGain(); o.frequency.setValueAtTime(dasar, t); o.frequency.exponentialRampToValueAtTime(28, t + lama * .7); g.gain.setValueAtTime(vol * 1.1, t); g.gain.exponentialRampToValueAtTime(.0001, t + lama); o.connect(g); g.connect(keluar); o.start(t); o.stop(t + lama);
    const lap = (tipe, f0, f1, v, d) => { const s = ctx.createBufferSource(), f = ctx.createBiquadFilter(), a = ctx.createGain(); s.buffer = this._d; f.type = tipe; f.frequency.setValueAtTime(f0, t); f.frequency.exponentialRampToValueAtTime(f1, t + d); a.gain.setValueAtTime(v, t); a.gain.exponentialRampToValueAtTime(.0001, t + d); s.connect(f); f.connect(a); a.connect(keluar); s.start(t, Math.random() * .3); s.stop(t + d); };
    lap('lowpass', gelap * 3, gelap * .12, vol * .9, lama * 1.5); if (retak) lap('highpass', 1800, 5200, retak * vol, .07);
  },
  setrum(vol = .5) { if (!this.on) return; const t = ctx.currentTime, o = ctx.createOscillator(), g = ctx.createGain(), f = ctx.createBiquadFilter(); o.type = 'sawtooth'; f.type = 'highpass'; f.frequency.value = 700; g.gain.setValueAtTime(vol, t); for (let i = 0; i < 16; i++) { o.frequency.setValueAtTime(90 + Math.random() * 1700, t + i * .017); g.gain.setValueAtTime(vol * (1 - i / 16) * (Math.random() < .3 ? .1 : 1), t + i * .017); } g.gain.linearRampToValueAtTime(0, t + .29); o.connect(f); f.connect(g); g.connect(master); g.connect(rev); o.start(t); o.stop(t + .3); },
  zap(vol = .12, hi = 1200) {
    if (!this.on) return; const t = ctx.currentTime, o = ctx.createOscillator(), g = ctx.createGain(); o.type = 'triangle';
    o.frequency.setValueAtTime(hi, t); o.frequency.exponentialRampToValueAtTime(180, t + .13);
    g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(.0001, t + .15); o.connect(g); g.connect(master); o.start(t); o.stop(t + .16);
  },
};
