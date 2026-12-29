import { createWorld, clamp, smooth, lerp } from './world.js';
import { audio } from './audio.js'; import { ETNO, byId, tileURL, getEtno, setEtno, applyEtno } from './motif.js'; import { L5, MAKNA } from './laku.js';
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const chs = $$('.ch'), box = chs.map(c => c.firstElementChild), calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
const portrait = () => innerWidth / innerHeight < .8;
// [posisi kamera, titik pandang]; untuk layar tegak dipakai varian kedua
const CAM = [
  [[[1.8, 3.3, 57], [-8.5, 15.5, -34]], [[4, 3.4, 62], [0, 15, -34]]],
  [[[1.5, 4.4, 33], [-8, 12.5, -34]], [[0, 4.6, 34], [0, 11, -34]]],
  [[[-3.2, 6.8, 12.6], [-3.6, 5.5, -4]], [[0, 5.6, 14], [0, 3.6, -4]]],
  [[[12.5, 9, 9.5], [-3.6, 5.2, -1]], [[13, 8.6, 13], [0, 2.4, -3]]],
  [[[-2.4, 6.6, 7.4], [-2.4, 5.7, -4]], [[0, 5.4, 9.5], [0, 3.6, -4]]],
  [[[-5.5, 5.4, 25], [-7.5, 8.6, -14]], [[-2.6, 6, 27], [0, 4.6, -14]]],
];
let prog = 0, rot = 0, rotV = 0, holdK = 0, holding = false, done = false, sleep = 7.5, laku = -1, w;
let ET = getEtno(); applyEtno(ET); audio.budaya(ET);
const lakuT = i => { const l = L5[ET][i]; return `${l.n}. ${l.d}`; };
$('#ets').innerHTML = ETNO.map(e => `<button data-e="${e.id}"><i style="background-image:${tileURL(e.id)}"></i>${e.n}</button>`).join('');
function dress() { const e = byId(ET); $('#etT').textContent = `${e.k} ${e.m}, ${MAKNA[ET]} Muka jam dan aplikasi mengikuti pilihanmu.`; $$('[data-e]').forEach(b => b.setAttribute('aria-pressed', b.dataset.e === ET)); w && w.watch.setEtno(ET); if (laku >= 0) $('#lakuText').textContent = lakuT(laku); }
$('#ets').onclick = e => { const b = e.target.closest('[data-e]'); if (!b) return; ET = b.dataset.e; setEtno(ET); audio.budaya(ET); dress(); rotV += .11; [0, 2, 4].forEach((n, i) => audio.note(n, .16, 2, i * .16)); w && w.ripple(); };
fetch('/data/index.json').then(r => r.json()).then(x => $('#etN').textContent = x.total.toLocaleString('id-ID')).catch(() => { });

$('#go').onclick = () => { sound(true); chs[1].scrollIntoView({ behavior: calm ? 'auto' : 'smooth' }); };
function sound(on) { on ? audio.start() : audio.stop(); $('#snd').textContent = on ? 'Suara hidup' : 'Suara mati'; $('#snd').setAttribute('aria-pressed', on); if (on) audio.gong(.25); }
$('#snd').onclick = () => sound(!audio.on);
const h = $('#hold'), on = e => { if (e.type === 'keydown' && e.key !== ' ' && e.key !== 'Enter') return; e.preventDefault(); holding = true; }, off = () => holding = false;
h.addEventListener('pointerdown', on); h.addEventListener('keydown', on); ['pointerup', 'pointercancel', 'blur'].forEach(e => addEventListener(e, off)); h.addEventListener('keyup', off); h.oncontextmenu = e => e.preventDefault();
let drag = null; addEventListener('pointerdown', e => { if (!e.target.closest('button,a,input,.paper')) drag = e.clientX; }); addEventListener('pointermove', e => { if (drag !== null) { rotV += (e.clientX - drag) * .0016; drag = e.clientX; } }); addEventListener('pointerup', () => drag = null); addEventListener('pointercancel', () => drag = null);
$('#sleep').oninput = e => {
  sleep = +e.target.value; $('#sleepO').textContent = String(sleep).replace('.', ',') + ' jam'; audio.note(Math.round((sleep - 3) * 1.4), .12, 1.4);
  $('#aiText').textContent = sleep >= 7 ? 'Polamu sesuai kebiasaan. ZENTRA diam, karena tidak ada yang perlu dikhawatirkan.' : sleep >= 5.5 ? 'Denyut istirahat sedikit di atas kebiasaanmu. ZENTRA menyarankan laku napas lima menit.' : 'Dua pola bergeser sekaligus dari kebiasaanmu. ZENTRA mengajakmu rehat lebih awal malam ini.';
};
$$('[data-l]').forEach(b => { b.setAttribute('aria-pressed', false); b.onclick = () => { laku = +b.dataset.l; $$('[data-l]').forEach(x => x.setAttribute('aria-pressed', x === b)); $('#lakuText').textContent = lakuT(laku); if (laku === 3) [0, 2, 3, 5, 4, 2, 0].forEach((n, i) => audio.note(n, .2, 2.6, i * .42)); else audio.note(laku * 2, .2); w && w.ripple(); }; });

function layout() {
  const y = scrollY, vh = innerHeight; prog = 0;
  chs.forEach((c, i) => {
    const r = c.getBoundingClientRect(), span = c.offsetHeight - vh, k = clamp(-r.top / span); if (r.top <= vh * .5) prog = i - .5 + clamp((vh * .5 - r.top) / vh) * .5 + 0; if (r.top <= 0) prog = i + (i < 5 ? 0 : 0);
    const inn = i ? smooth(1 - r.top / vh, .55, .95) : 1, out = i < 5 ? 1 - smooth(1 - (r.bottom - vh) / vh, .98, 1.32) : 1, a = r.top > 0 ? inn : r.bottom < vh ? out : 1;
    box[i].style.opacity = a; c.classList.toggle('live', a > .6); c.style.visibility = a > .01 ? 'visible' : 'hidden';
  });
  // posisi kontinu antarbab: bergerak hanya saat bab berganti
  let p = 0; for (let i = 1; i < chs.length; i++) p += smooth(1 - chs[i].getBoundingClientRect().top / vh, 0, 1); prog = p;
  const paper = $('.paper').getBoundingClientRect().top; $('.nav').classList.toggle('solid', paper < 60); return paper;
}
dress(); let paperTop = layout(); addEventListener('scroll', () => paperTop = layout(), { passive: true });

const vals = [.82, .64, .74, .9]; let hr = 68, lab = $$('.lab');
async function init() {
  try { w = await createWorld($('#world')); } catch (e) { console.warn('3D tidak tersedia', e); document.body.style.background = 'linear-gradient(#7f9fae,#dfe7e8 60%,#8fa7ae)'; $('#gap').classList.add('on'); return; } dress();
  addEventListener('resize', () => { w.resize(); paperTop = layout(); });
  const { camera, st, watch } = w, T = w.THREE, cp = new T.Vector3(), ct = new T.Vector3(), a = new T.Vector3(), b = new T.Vector3(), v = new T.Vector3();
  let last = performance.now(), p = prog, t = 0, fc = 0, beatT = 0, mx = 0, my = 0, smx = 0, smy = 0, slow = 0, dpr = w.renderer.getPixelRatio(), first = true, intro = calm ? 1 : 0;
  addEventListener('pointermove', e => { mx = e.clientX / innerWidth - .5; my = e.clientY / innerHeight - .5; });
  w.renderer.shadowMap.autoUpdate = false; w.renderer.shadowMap.needsUpdate = true;
  function tick(now) {
    requestAnimationFrame(tick); const raw = (now - last) / 1000; last = now; if (document.hidden || paperTop < -40) return;
    const dt = Math.min(raw, .05); t += dt; intro = Math.min(1, intro + dt / 3.2);
    if (raw > .026 && raw < .3) { if (++slow > 50 && dpr > .8) { slow = 0; dpr *= .84; w.renderer.setPixelRatio(dpr); w.resize(); } } else slow = Math.max(0, slow - .5);
    p += (prog - p) * (1 - Math.exp(-dt * 4.2)); const i = Math.min(4, Math.floor(p)), f = smooth(p - i), m = portrait() ? 1 : 0;
    a.fromArray(CAM[i][m][0]); b.fromArray(CAM[i + 1][m][0]); cp.copy(a).lerp(b, f); a.fromArray(CAM[i][m][1]); b.fromArray(CAM[i + 1][m][1]); ct.copy(a).lerp(b, f);
    smx += (mx - smx) * .04; smy += (my - smy) * .04; const e = 1 - smooth(intro); cp.x += smx * 1.6; cp.y += -smy * .8 + e * 5; cp.z += e * 16; if (!calm) cp.y += Math.sin(t * .5) * .08;
    camera.position.copy(cp); camera.lookAt(ct);
    // gerbang
    if (holding && p > .5 && p < 1.6) holdK = Math.min(1, holdK + dt / 2.6); else if (!done) holdK = Math.max(0, holdK - dt * .5);
    if (holdK >= 1 && !done) { done = true; audio.gong(.45); w.ripple(1.6); $('#gateT').textContent = 'Banyak yang belum tahu.'; $('#gap').classList.add('on'); h.parentElement.style.display = 'none'; layout(); }
    if (p > 1.6 && !done) { done = true; holdK = 1; $('#gateT').textContent = 'Banyak yang belum tahu.'; $('#gap').classList.add('on'); h.parentElement.style.display = 'none'; }
    h.firstElementChild.style.transform = `scaleX(${holdK})`; const tg = done ? 1 : holdK * .7; st.gate += (tg - st.gate) * (1 - Math.exp(-dt * 1.7)); if (Math.abs(tg - st.gate) < .0004) st.gate = tg;
    // detak
    const k4 = clamp(1 - Math.abs(p - 4)), thr = lerp(66, 58 + (9 - sleep) * 6.2, smooth(k4)); hr += (thr - hr) * dt * 2; beatT += dt * hr / 60; if (beatT > 1) { beatT -= 1; if (p < 1.7 || holding) w.ripple(holding ? 1 : .55); if (holding) { audio.thump(.55); navigator.vibrate?.(18); } else if (p > 3.5 && p < 4.5) audio.thump(.2); }
    const g = [clamp(1.45 - hr / 115), .64, lerp(.74, clamp((sleep - 2.4) / 6), k4), lerp(.9, clamp((sleep - 1) / 7), k4)]; vals.forEach((x, n) => vals[n] += (g[n] - x) * dt * 3);
    // laku
    const L = p > 4.6 ? laku : -1, br = (1 - Math.cos(t * 2 * Math.PI / 10)) / 2; st.mood += ((L === 4 ? 1 : 0) - st.mood) * dt * .9; if (st.mood < .001) st.mood = 0; st.breathe += ((L === 0 ? br : 0) - st.breathe) * dt * 2.4; st.spin += dt * (L === 1 ? 1.1 : L === 3 ? .25 : .03);
    // jam
    rotV *= Math.exp(-dt * 3); rot += rotV; const free = clamp(1 - Math.abs(p - 2)); rot *= 1 - dt * (free > .5 && drag !== null ? 0 : .7);
    const wg = watch.group, ex = smooth(clamp(1 - Math.abs(p - 3) * 1.15)); wg.position.y = 6.3 + Math.sin(t * .9) * .14 + (1 - smooth(p, .9, 1.7)) * -1; wg.rotation.set(L === 1 ? Math.sin(t * 1.4) * .18 : 0, lerp(-.28, 0, smooth(k4)) + rot + Math.sin(t * .4) * .08 * (1 - k4) + smooth(p, 1, 2) * 6.283, L === 1 ? Math.sin(t * 1.1) * .22 : 0); wg.scale.setScalar(lerp(.62, 1, smooth(p, 1, 2)) * lerp(1, .9, ex)); watch.explode(ex);
    watch.led.forEach(l => l.emissiveIntensity = 1 + 2.4 * Math.exp(-beatT * 5));
    if (++fc % 3 === 0 || first) watch.face(L === 0 ? { mode: 'breath', breath: br, label: Math.sin(t * 2 * Math.PI / 10) > 0 ? 'Tarik napas' : 'Lepaskan' } : { hr, t: 0 + beatT * 60 / hr, vals, label: k4 > .5 ? (sleep >= 7 ? 'Seimbang' : sleep >= 5.5 ? 'Atur napas' : 'Waktunya rehat') : 'Seimbang', time: new Date().toTimeString().slice(0, 5).replace(':', '.') });
    // label lapisan
    lab.forEach(l => { const q = watch.parts[l.dataset.p]; q.getWorldPosition(v); v.y -= 2.1; v.project(camera); l.style.opacity = smooth(ex, .8, 1) * clamp(1 - (0 - paperTop + 0) / 1e9); l.style.transform = `translate(${(v.x * .5 + .5) * innerWidth}px,${(-v.y * .5 + .5) * innerHeight}px)`; });
    w.update(t, dt); w.render(); if (first) { first = false; $('#world').classList.add('on'); }
  }
  requestAnimationFrame(tick); window.ZW = w;
}
init();
