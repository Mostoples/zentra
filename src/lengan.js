// Lengan dan tangan prosedural: medan jarak yang dihaluskan, dijadikan jala dengan surface nets.
import * as THREE from 'three';
const len = Math.hypot, smin = (a, b, k) => { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * k * .25; };
const kap = (x, y, z, a, b, ra, rb) => { const bx = b[0] - a[0], by = b[1] - a[1], bz = b[2] - a[2], t = Math.max(0, Math.min(1, ((x - a[0]) * bx + (y - a[1]) * by + (z - a[2]) * bz) / (bx * bx + by * by + bz * bz))); return len(x - a[0] - bx * t, y - a[1] - by * t, z - a[2] - bz * t) - (ra + (rb - ra) * t); };
const JARI = [[2.15, 11.9, .78], [.72, 12.7, .8], [-.72, 12.4, .78], [-2.05, 11.3, .68]].map(([y, x, r]) => [[9.3, y * .92, -2.6], [x, y, -2.95], [x + .9, y * .97, -4.5], [x - .5, y * .9, -5.6], r]);
export function jarak(x, y, z) {
  const k = 1 + Math.max(0, -x - 3) * .035, ry = 2.42 * k, rz = 1.98 * k, cy = Math.max(-40, Math.min(5.5, x)), n = 2.35; let d = (Math.pow(Math.pow(Math.abs(y) / ry, n) + Math.pow(Math.abs(z + 2.8) / rz, n), 1 / n) - 1) * 1.98; if (x > 5.5) d = len(Math.max(0, d), x - cy);
  const q = len((x - 7.6) / 3.3, y / 2.95, (z + 2.95) / 1.55); d = smin(d, (q - 1) * 1.6, 1.9);
  for (const [a, b, c, e, r] of JARI) { d = smin(d, kap(x, y, z, a, b, r * 1.12, r), .5); d = smin(d, kap(x, y, z, b, c, r, r * .93), .28); d = smin(d, kap(x, y, z, c, e, r * .93, r * .82), .22); }
  d = smin(d, kap(x, y, z, [5.4, -1.7, -3.6], [8.6, -3.6, -4.2], 1.15, .92), 1.1); return smin(d, kap(x, y, z, [8.6, -3.6, -4.2], [10.9, -3.5, -5], .9, .68), .3);
}
export function lengan(h = .3) {
  const A = [-20, -4.6, -7.4], N = [Math.ceil(35 / h), Math.ceil(8.8 / h), Math.ceil(7 / h)], [nx, ny, nz] = N, F = new Float32Array(nx * ny * nz), id = (i, j, k) => i + nx * (j + ny * k), P = [], I = [], map = new Int32Array(nx * ny * nz).fill(-1);
  for (let k = 0; k < nz; k++) for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) F[id(i, j, k)] = jarak(A[0] + i * h, A[1] + j * h, A[2] + k * h);
  for (let k = 0; k < nz - 1; k++) for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) {
    let n = 0, sx = 0, sy = 0, sz = 0; const c = (a, b) => { const fa = F[id(i + (a & 1), j + (a >> 1 & 1), k + (a >> 2))], fb = F[id(i + (b & 1), j + (b >> 1 & 1), k + (b >> 2))]; if (fa < 0 === fb < 0) return; const t = fa / (fa - fb); n++; sx += (a & 1) + ((b & 1) - (a & 1)) * t; sy += (a >> 1 & 1) + ((b >> 1 & 1) - (a >> 1 & 1)) * t; sz += (a >> 2) + ((b >> 2) - (a >> 2)) * t; };
    for (let a = 0; a < 8; a++) for (const m of [1, 2, 4]) if (!(a & m)) c(a, a | m); if (!n) continue; map[id(i, j, k)] = P.length / 3; P.push(A[0] + (i + sx / n) * h, A[1] + (j + sy / n) * h, A[2] + (k + sz / n) * h);
  }
  const q = (a, b, c, d, f) => { if (a < 0 || b < 0 || c < 0 || d < 0) return; f ? I.push(a, b, c, a, c, d) : I.push(a, c, b, a, d, c); };
  for (let k = 1; k < nz - 1; k++) for (let j = 1; j < ny - 1; j++) for (let i = 1; i < nx - 1; i++) { const s = F[id(i, j, k)] < 0; if (s !== F[id(i + 1, j, k)] < 0) q(map[id(i, j - 1, k - 1)], map[id(i, j, k - 1)], map[id(i, j, k)], map[id(i, j - 1, k)], s); if (s !== F[id(i, j + 1, k)] < 0) q(map[id(i - 1, j, k - 1)], map[id(i - 1, j, k)], map[id(i, j, k)], map[id(i, j, k - 1)], s); if (s !== F[id(i, j, k + 1)] < 0) q(map[id(i - 1, j - 1, k)], map[id(i, j - 1, k)], map[id(i, j, k)], map[id(i - 1, j, k)], s); }
  const G = new THREE.BufferGeometry(), nr = new Float32Array(P.length), co = new Float32Array(P.length), e = .06, v = new THREE.Vector3();
  for (let i = 0; i < P.length; i += 3) { const [x, y, z] = [P[i], P[i + 1], P[i + 2]]; v.set(jarak(x + e, y, z) - jarak(x - e, y, z), jarak(x, y + e, z) - jarak(x, y - e, z), jarak(x, y, z + e) - jarak(x, y, z - e)).normalize(); nr[i] = v.x; nr[i + 1] = v.y; nr[i + 2] = v.z; const m = .93 + .07 * Math.sin(x * 1.3 + y * 2.1) * Math.sin(z * 1.7 + x * .6), w = Math.max(0, Math.min(1, (x - 9.5) / 4)) * .5; co[i] = m; co[i + 1] = m * (1 - w * .1); co[i + 2] = m * (1 - w * .1); }
  G.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); G.setAttribute('normal', new THREE.BufferAttribute(nr, 3)); G.setAttribute('color', new THREE.BufferAttribute(co, 3)); G.setIndex(I); return G;
}
export function kulit() {   // tekstur pori lewat derau 3D, tanpa gambar
  const m = new THREE.MeshPhysicalMaterial({ color: 0xb98360, roughness: .58, vertexColors: true, sheen: .35, sheenColor: new THREE.Color(0xff8a60), sheenRoughness: .5, side: 2 });
  m.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vO;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvO=position;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vO;float h3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}`).replace('#include <color_fragment>', '#include <color_fragment>\nfloat po=n3(vO*vec3(9.,16.,16.));diffuseColor.rgb*=.93+.1*po+.06*n3(vO*2.3);').replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nnormal=normalize(normal+(vec3(n3(vO*18.),n3(vO*18.+7.),n3(vO*18.+13.))-.5)*.13);'); }; return m;
}
