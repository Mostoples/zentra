import { createWorld, smooth, lerp, clamp } from './world.js';
const $ = s => document.querySelector(s), W = await createWorld($('#w'), { low: false, dpr: 1, preserve: true }); W.resize(1920, 1080); const T = W.THREE, cam = W.camera, P = new T.Vector3(), L = new T.Vector3(), a = new T.Vector3(), b = new T.Vector3();
$('#lg').innerHTML = [0, 1, 2, 3].map(i => `<path d="M9 0C16-15 37-15 46 0 37 15 16 15 9 0Z" transform="rotate(${45 + i * 90})"/>`).join('');
const eo = x => 1 - Math.pow(1 - clamp(x), 3), CUT = [0, 5.4, 7.7, 9.6, 12.2, 13.3], EV = ['batak', 'bali', 'toraja', 'melayu', 'dayak', 'papua', 'bugis'];
const SH = [ // [mulai, selesai, dari, ke, pandang dari, pandang ke]
  [0, 5.4, [3.2, 2.2, 66], [-.6, 4.8, 21], [-10, 15, -34], [-5.5, 9.2, -20]], [5.4, 7.7, [-7, 5.2, 9.5], [-1, 6.6, 8.6], [-3.4, 6, -4], [-2.7, 5.9, -4]],
  [7.7, 9.6, [9.5, 8.4, 12.5], [13.5, 8.8, 8.2], [-3, 4.9, -2], [-3.2, 5, -1]], [9.6, 12.2, [-4.6, 6.2, 12.4], [-2.6, 6.8, 10.6], [-3.7, 6.2, -4], [-3.3, 6.1, -4]], [12.2, 15, [-14, 9, 34], [-10, 10, 40], [0, 11, -14], [0, 12, -14]]];
const TX = [[.35, 3.1, 'Tubuhmu memberi tanda<br>jauh sebelum sakit.'], [5.55, 7.6, 'ZENTRA<small>Smartwatch ber-AI yang mengenal<br>kebiasaanmu sendiri</small>'], [7.85, 9.5, 'Dirancang<br>lapis demi lapis.'], [9.75, 12.1, '13 budaya,<br>satu jam tangan.<small>Ethno Wellness</small>'], [12.25, 13.35, 'Aplikasi.<br>Game.']];
let beat = 0, spin = 0, pv = 0; window.seek = t => {
  const dt = 1 / 30, i = SH.findIndex(s => t < s[1]) < 0 ? 4 : SH.findIndex(s => t < s[1]), s = SH[i], k = (t - s[0]) / (s[1] - s[0]), e = i ? lerp(k, eo(k), .6) : smooth(k) * .6 + k * .4;
  P.copy(a.fromArray(s[2])).lerp(b.fromArray(s[3]), e); L.copy(a.fromArray(s[4])).lerp(b.fromArray(s[5]), e); cam.position.copy(P); cam.lookAt(L);
  W.st.gate = smooth(t, 2.7, 5.2); W.st.mood = 0; W.st.breathe = 0; const ei = Math.min(6, Math.floor(k * 7)), ev = i === 3 ? EV[ei] : 'jawa'; if (W.watch.etno !== ev) W.watch.setEtno(ev); spin += dt * (i === 3 ? .9 : .05); W.st.spin = spin;
  beat = t * 72 / 60; if (Math.floor(beat) !== pv && t < 5.4) { pv = Math.floor(beat); W.ripple(t > 2.6 && t < 3.4 ? 1.7 : .7); } const g = W.watch.group, ex = i === 2 ? eo(k * 1.9) : 0; g.position.y = 6.3 + Math.sin(t) * .1; g.scale.setScalar(i === 0 ? lerp(.6, 1, smooth(t, 3, 5.4)) : 1); g.rotation.set(0, i === 3 ? lerp(-.42, .3, k) : i === 1 ? lerp(-1.1, .12, eo(k * 1.15)) : i === 0 ? -.1 : 0, 0); W.watch.explode(ex); W.watch.led.forEach(l => l.emissiveIntensity = 2);
  W.watch.face({ hr: 68, t: t * .9, vals: i === 1 ? [.82, .64, .74, .9].map(v => v * eo(k * 1.8 + .1)) : undefined });
  W.sun.shadow.needsUpdate = true; W.update(t + 20, dt); W.render();
  const x = TX.find(x => t >= x[0] && t < x[1]), el = $('#t'); el.innerHTML = x ? x[2] : ''; if (x) { const q = eo((t - x[0]) / .6); el.style.opacity = q * (1 - smooth(t, x[1] - .25, x[1])); el.style.transform = `translateY(${(1 - q) * 46}px)`; }
  const q = eo((t - 12.2) / .75), on = i === 4 ? 1 : 0, r = eo((t - 12.32) / .8); $('#ph').style.cssText = `opacity:${on * Math.min(1, q * 1.6)};transform:translateY(${(1 - q) * 260 - (t - 12) * 14}px)`; $('#gm').style.cssText = `opacity:${on * Math.min(1, r * 1.6)};transform:translateY(${(1 - r) * 320 - (t - 12) * 22}px)`;
  const cut = CUT.slice(1, 5).reduce((m, c) => Math.max(m, 1 - Math.abs(t - c) / .1), 0); $('#wh').style.opacity = Math.max(cut * .55, smooth(t, 13.05, 13.45), 1 - smooth(t, 0, .5)); $('#end').style.opacity = smooth(t, 13.35, 13.8); $('#end').style.transform = `scale(${lerp(.965, 1, eo((t - 13.35) / 1.6))})`; $('#lg').setAttribute('transform', `rotate(${lerp(-90, 0, eo((t - 13.3) / 1.2))})`); return true;
}; await document.fonts.ready; window.seek(0); window.ready = true;
window.shot = (w, h, o) => { W.watch.setEtno(o.et || 'jawa');
  W.renderer.setPixelRatio(1); W.resize(w, h); cam.fov = o.fov || 38; cam.updateProjectionMatrix(); cam.position.fromArray(o.p); cam.lookAt(L.fromArray(o.l)); Object.assign(W.st, { gate: o.gate ?? 1, mood: o.mood || 0, breathe: o.br || 0, spin: 0 });
  const g = W.watch.group; g.position.y = o.y || 6.3; g.scale.setScalar(o.s || 1); g.rotation.set(0, o.r || 0, 0); W.watch.explode(0); W.watch.face(o.br ? { mode: 'breath', breath: o.br, label: 'Tarik napas' } : { hr: 68, t: .35 }); W.update(o.t || 24, 1); W.update(o.t || 24, 0); W.render(); return $('#w').toDataURL('image/jpeg', .93);
};
