// Pemutar aset animasi hasil render Blender: atlas WebP digambar ke kanvas, bisa diputar maupun digeser per frame.
const N = { napas: 24, nadi: 24, ayun: 48, putar: 48, rendah: 48, langkah: 48, pangan: 48, bunyi: 48, rehat: 48 }, im = {}, B = '/assets/anim/';
export const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
export const load = n => im[n] ||= Object.assign(new Image(), { src: `${B}${n}.webp` });
const ok = i => i.complete && i.naturalWidth;
// f 0..1; frame bersebelahan dicampur supaya gerak tetap halus
export function draw(cv, name, f, small, loop = true) {
  let a = load(name + (small ? '-s' : '')), n = small ? 24 : N[name]; if (!ok(a) && !small && im[name + '-s']) { a = im[name + '-s']; n = 24; } if (!ok(a)) return false;
  const col = n === 24 ? 6 : 8, s = a.naturalWidth / col, c = cv.getContext('2d'), p = loop ? (f % 1) * n : Math.min(.9999, Math.max(0, f)) * (n - 1), k = Math.floor(p), put = (i, o) => { c.globalAlpha = o; c.drawImage(a, i % col * s, Math.floor(i / col) * s, s, s, 0, 0, cv.width, cv.height); };
  c.clearRect(0, 0, cv.width, cv.height); put(k, 1); if (p - k > .02) put((k + 1) % n, p - k); return true;
}
// putar terus selama kanvas terlihat; once = satu putaran lalu berhenti
export function play(cv, name, { dur = 3, small, once } = {}) {
  let live = true, t0 = 0, nm = name; const rest = () => nm === 'napas' ? .72 : 0; load(nm + (small ? '-s' : ''));
  const f = n => { if (!live) return; if (!cv.isConnected) return; requestAnimationFrame(f); if (!cv.offsetParent || document.hidden) return; const has = ok(load(nm + (small ? '-s' : ''))); if (!t0) { if (!has) { draw(cv, nm, rest(), small); return; } t0 = n; } const u = (n - t0) / 1000 / dur; if (once && u >= 1 || calm) { if (draw(cv, nm, rest(), small)) live = false; return; } nm === 'napas' ? draw(cv, nm, .72 - .5 * (1 - Math.cos(u * 6.2832)) / 2, small, false) : draw(cv, nm, u, small); };
  requestAnimationFrame(f); return { stop: () => live = false, set: (x, d) => { if (x !== nm) { nm = x; t0 = 0; load(nm); } if (d) dur = d; if (calm) { live = true; requestAnimationFrame(f); } } };
}
// kotak satuan w×h -> empat sudut (px), dipakai menempel UI langsung ke layar jam yang berputar
export function quad(w, h, [x0, y0, x1, y1, x2, y2, x3, y3]) {
  const dx1 = x1 - x2, dx2 = x3 - x2, sx = x0 - x1 + x2 - x3, dy1 = y1 - y2, dy2 = y3 - y2, sy = y0 - y1 + y2 - y3, D = dx1 * dy2 - dx2 * dy1, g = (sx * dy2 - dx2 * sy) / D, k = (dx1 * sy - sx * dy1) / D;
  return `matrix3d(${(x1 - x0 + g * x1) / w},${(y1 - y0 + g * y1) / w},0,${g / w},${(x3 - x0 + k * x3) / h},${(y3 - y0 + k * y3) / h},0,${k / h},0,0,1,0,${x0},${y0},0,1)`;
}
// jam: atlas putaran + gambar diam resolusi tinggi saat menghadap depan
export function jam(box, face) {
  const cv = box.querySelector('.jb'), c = cv.getContext('2d'), F = 49, M = 24, mid = load('jam'); let C = null, pos = calm ? M : 0, tgt = M, v = 0, last = -1, drag = null;
  fetch(B + 'turn.json').then(r => r.json()).then(j => { C = j; last = -1; }).catch(() => { });
  const spin = () => { if (!calm) { pos = 0; tgt = M; } };
  box.addEventListener('pointerdown', e => { drag = [e.clientX, tgt]; load('turn'); box.setPointerCapture(e.pointerId); }); box.addEventListener('pointermove', e => { if (drag) tgt = Math.min(F - 1, Math.max(0, drag[1] + (e.clientX - drag[0]) * .16)); }); ['pointerup', 'pointercancel'].forEach(n => box.addEventListener(n, () => { drag = null; tgt = M; }));
  return { spin, tick() {
    const T = load('turn'), hasT = ok(T); if (!hasT || !C) { if (!C) return; if (last !== M && ok(mid)) paint(M); return; }
    pos += (tgt - pos) * (drag ? .25 : .075); if (Math.abs(tgt - pos) < .3) pos = tgt; const k = Math.round(pos); if (k !== last) paint(k);
  } };
  function paint(k) { last = k; c.clearRect(0, 0, cv.width, cv.height); if (k === M && ok(mid)) c.drawImage(mid, 0, 0, cv.width, cv.height); else { const T = load('turn'), s = T.naturalWidth / 7; c.drawImage(T, k % 7 * s, Math.floor(k / 7) * s, s, s, 0, 0, cv.width, cv.height); } const W = box.clientWidth; face.style.transform = quad(face.offsetWidth, face.offsetHeight, C[k].map(x => x * W)); box.classList.add('on'); }
}
