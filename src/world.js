// Dunia ZENTRA: langit, air, gerbang candi bentar, gunung, dan jam tangan.
import * as THREE from 'three';
import { Water } from 'three/addons/objects/Water.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { drawFace, FACE_W, FACE_H, petal } from './face.js';
import { byId } from './motif.js';

export const SUN = new THREE.Vector3(-.78, .2, -.62).normalize();
const V = (x, y, z) => new THREE.Vector3(x, y, z);
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const smooth = (x, a = 0, b = 1) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
export const lerp = (a, b, k) => a + (b - a) * k;

export function makeRenderer(canvas, { shadows = true, dpr = 1.75, preserve = false, aa = true } = {}) {
  const r = new THREE.WebGLRenderer({ canvas, antialias: aa, powerPreference: 'high-performance', preserveDrawingBuffer: preserve });
  r.setPixelRatio(Math.min(devicePixelRatio, dpr)); r.toneMapping = THREE.NeutralToneMapping; r.toneMappingExposure = 1.02;
  r.shadowMap.enabled = shadows; r.shadowMap.type = THREE.PCFSoftShadowMap; return r;
}

export function makeSky() {
  const u = { sun: { value: SUN }, mood: { value: 0 }, time: { value: 0 } };
  const m = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false, uniforms: u,
    vertexShader: 'varying vec3 d;void main(){d=(modelMatrix*vec4(position,0.)).xyz;vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(d,1.);gl_Position=p.xyww;}',
    fragmentShader: `varying vec3 d;uniform vec3 sun;uniform float mood,time;
float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
float fb(vec2 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*n(p);p=p*2.03+vec2(1.7,9.2);a*=.5;}return s;}
void main(){vec3 v=normalize(d);float y=max(v.y,0.);float s=max(dot(v,sun),0.);
vec3 hz=mix(vec3(.86,.905,.92),vec3(.42,.47,.58),mood),tp=mix(vec3(.40,.58,.69),vec3(.07,.12,.22),mood);
vec3 c=mix(hz,tp,pow(smoothstep(0.,.85,y),.62));
vec3 warm=mix(vec3(1.,.86,.66),vec3(.95,.52,.34),mood);
c=mix(c,warm,pow(s,3.)*.62*(1.-smoothstep(.0,.7,y)));
vec2 q=v.xz/(y+.16);float cl=fb(q*vec2(.9,1.7)+vec2(time*.006,0.));cl=smoothstep(.46,.82,cl+.13*fb(q*5.))*smoothstep(.02,.22,y);
vec3 cc=mix(mix(vec3(.97,.98,.985),vec3(.34,.37,.46),mood),warm*1.04,pow(s,2.)*.7);c=mix(c,cc,cl*.8);
c+=warm*(pow(s,900.)*2.2+pow(s,60.)*.38+pow(s,9.)*.12);
if(mood>.05){float st=step(.9975,h(floor(v.xz/(y+.3)*170.)));c+=st*mood*smoothstep(.12,.5,y)*.7*(1.-cl);}
gl_FragColor=vec4(c,1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}` });
  const mesh = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 32), m); mesh.scale.setScalar(900); mesh.frustumCulled = false; mesh.renderOrder = -10;
  return { mesh, u };
}

function waterNormals(S = 256) {
  const h = new Float32Array(S * S), R = (s => () => (s = (s * 16807) % 2147483647) / 2147483647)(77);
  const w = Array.from({ length: 46 }, () => { const k = 1 + Math.floor(R() * R() * 22), a = R() * 6.283; return [Math.round(Math.cos(a) * k), Math.round(Math.sin(a) * k), R() * 6.283, 1 / Math.pow(k + 1, 1.05)]; });
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { let s = 0; for (const [a, b, p, m] of w) s += m * Math.sin((a * x + b * y) / S * 6.283 + p); h[y * S + x] = s; }
  const d = new Uint8Array(S * S * 4), g = (x, y) => h[((y + S) % S) * S + (x + S) % S];
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const v = V((g(x - 1, y) - g(x + 1, y)) * 2.4, (g(x, y - 1) - g(x, y + 1)) * 2.4, 1).normalize(), i = (y * S + x) * 4;
    d[i] = v.x * 127 + 128; d[i + 1] = v.y * 127 + 128; d[i + 2] = v.z * 127 + 128; d[i + 3] = 255;
  }
  const t = new THREE.DataTexture(d, S, S); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return t;
}
export function makeWater(res = 768) {
  const w = new Water(new THREE.PlaneGeometry(1800, 1800), { textureWidth: res, textureHeight: res, waterNormals: waterNormals(), sunDirection: SUN, sunColor: 0xffe2b8, waterColor: 0x5d7f88, distortionScale: 1.15, fog: true });
  w.rotation.x = -Math.PI / 2; w.material.uniforms.size.value = 3.6; return w;
}

let stoneT;
export function stoneTex() {
  if (stoneT) return stoneT;
  const S = 512, c = document.createElement('canvas'); c.width = c.height = S; const x = c.getContext('2d'); x.fillStyle = '#f3f3f1'; x.fillRect(0, 0, S, S);
  for (let i = 0; i < 2600; i++) { const g = 200 + Math.random() * 55 | 0; x.fillStyle = `rgba(${g},${g},${g - 3},.16)`; x.fillRect(Math.random() * S, Math.random() * S, 1 + Math.random() * 26, 1 + Math.random() * 5); }
  for (let i = 0; i < 40; i++) { x.fillStyle = 'rgba(150,158,160,.05)'; x.fillRect(Math.random() * S, 0, 2 + Math.random() * 10, S); }
  x.strokeStyle = 'rgba(120,130,133,.42)'; x.lineWidth = 2; for (let r = 0; r < 4; r++) { x.strokeRect(-4, r * 128, S + 8, 128); for (const k of [0, 256]) { const o = r % 2 ? 128 : 0; x.beginPath(); x.moveTo(k + o, r * 128); x.lineTo(k + o, r * 128 + 128); x.stroke(); } }
  stoneT = new THREE.CanvasTexture(c); stoneT.wrapS = stoneT.wrapT = THREE.RepeatWrapping; stoneT.colorSpace = THREE.SRGBColorSpace; stoneT.anisotropy = 8; return stoneT;
}
// kotak dengan UV berskala dunia dan oklusi vertikal di warna vertex
export function box(list, x, y, z, w, h, d, lo = .72, hi = 1, ry = 0) {
  const g = new THREE.BoxGeometry(w, h, d), p = g.attributes.position, nn = g.attributes.normal, u = g.attributes.uv, c = new Float32Array(p.count * 3);
  for (let i = 0; i < p.count; i++) {
    const nx = Math.abs(nn.getX(i)), ny = nn.getY(i);
    u.setXY(i, (nx > .5 ? p.getZ(i) + z : p.getX(i) + x) / 9, (Math.abs(ny) > .5 ? p.getZ(i) + z : p.getY(i) + y) / 9);
    const k = ny < -.5 ? lo * .8 : p.getY(i) > 0 ? hi : lo; c[i * 3] = k; c[i * 3 + 1] = Math.pow(k, .96); c[i * 3 + 2] = Math.pow(k, .92);
  }
  g.setAttribute('color', new THREE.BufferAttribute(c, 3)); if (ry) g.rotateY(ry); g.translate(x, y, z); list.push(g);
}
export const stoneMat = (o = {}) => new THREE.MeshStandardMaterial({ map: stoneTex(), vertexColors: true, roughness: .62, metalness: 0, ...o });
const warm = new THREE.MeshBasicMaterial({ color: 0xffc987, toneMapped: false });

export function candiHalf() {
  const L = [], E = []; let y = -2;
  [[17, 10.5, 2.6], [16, 9.8, 1.2], [15.1, 9.2, 1], [14.3, 8.6, .8]].forEach(([w, d, h]) => { box(L, w / 2, y + h / 2, 0, w, h, d); y += h; });
  const by = y, bh = 17; box(L, 6, by + bh / 2, 0, 12, bh, 7, .8);
  for (let i = 0; i < 12; i++) box(L, .7 + i * .95, by + bh / 2, 3.6, .34, bh - 2.4, .5, .86);
  for (let i = 0; i < 6; i++) box(L, 12.1, by + bh / 2, -2.8 + i * 1.1, .5, bh - 2.4, .36, .86);
  y += bh;
  [[12.7, 7.6, .7], [13.5, 8.3, .55], [14.3, 9, .8], [13.2, 8.1, .5]].forEach(([w, d, h]) => { box(L, w / 2, y + h / 2, 0, w, h, d, .62); y += h; });
  const T = 11;
  for (let i = 0; i < T; i++) {
    const k = i / (T - 1), w = lerp(12, 1.7, Math.pow(k, .86)), d = lerp(7, 1.7, k), h = lerp(3.3, 1.7, k);
    box(L, w / 2, y + h / 2, 0, w, h, d, .7); box(L, w / 2 - .7, y + h / 2, 0, w * .55, h * .5, d + .36, .8);
    if (i < T - 2) box(E, w * .42, y + h * .5, d / 2 + .2, .16, h * .42, .06);
    y += h; box(L, (w + .8) / 2, y + .16, 0, w + .8, .34, d + .8, .58); y += .34;
    box(L, w + .3, y + .5, d / 2 - .1, .5, 1, .5, .8); box(L, w + .3, y + .5, -d / 2 + .1, .5, 1, .5, .8); box(L, w + .42, y + .3, 0, .3, .6, d * .4, .8);
  }
  box(L, .7, y + 1.6, 0, 1.4, 3.2, 1.4, .8); box(L, .35, y + 4.2, 0, .7, 2.6, .7, .85);
  box(E, .02, 26, 3.52, .09, 48, .05); box(E, .02, 26, -1, .06, 50, .3);
  const g = new THREE.Group(), a = new THREE.Mesh(mergeGeometries(L), stoneMat()), b = new THREE.Mesh(mergeGeometries(E), warm);
  a.castShadow = a.receiveShadow = true; g.add(a, b); return g;
}
export function petalSlab(len = 6, wid = 2, th = .5) {
  const s = new THREE.Shape(); s.moveTo(0, 0); s.bezierCurveTo(len * .2, -wid, len * .8, -wid, len, 0); s.bezierCurveTo(len * .8, wid, len * .2, wid, 0, 0);
  const g = new THREE.ExtrudeGeometry(s, { depth: th, bevelEnabled: true, bevelSize: .12, bevelThickness: .12, bevelSegments: 2, curveSegments: 20 }); g.rotateX(-Math.PI / 2); return g;
}
export function glow(color = '#ffd9a4', size = 20, op = .8) {
  const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'), g = x.createRadialGradient(64, 64, 0, 64, 64, 64);
  g.addColorStop(0, '#fff'); g.addColorStop(.18, color); g.addColorStop(.5, color + '44'); g.addColorStop(1, color + '00'); x.fillStyle = g; x.fillRect(0, 0, 128, 128);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, blending: THREE.AdditiveBlending, depthWrite: false, opacity: op, fog: false })); s.scale.setScalar(size); return s;
}
export function mountain(x, z, h, r, op) {
  const N = 90, p = [], idx = []; let seed = Math.abs(x) + 3; const R = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i <= N; i++) { const u = i / N * 2 - 1, a = Math.abs(u), y = h * Math.pow(1 - a, 1.9) * (a < .045 ? .93 + (R() - .5) * .02 : 1) + (R() - .5) * h * .012 * (1 - a); p.push(x + u * r, -3, z, x + u * r, Math.max(-2, y), z); if (i < N) { const k = i * 2; idx.push(k, k + 2, k + 1, k + 1, k + 2, k + 3); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setIndex(idx);
  return new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, side: 2, depthWrite: false, uniforms: { h: { value: h }, o: { value: op }, mood: { value: 0 } }, vertexShader: 'varying float y;void main(){y=position.y;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying float y;uniform float h,o,mood;void main(){gl_FragColor=vec4(mix(vec3(.56,.68,.74),vec3(.16,.2,.3),mood),o*smoothstep(-.02,.75,y/h));}' }));
}

export async function loadWatch(base = '/assets/') {
  const gltf = await new GLTFLoader().loadAsync(base + 'watch.glb');
  const w = new THREE.Group(); w.add(gltf.scene); const cv = document.createElement('canvas'); cv.width = 555; cv.height = 677;
  const ctx = cv.getContext('2d'), tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.flipY = false; tex.anisotropy = 8;
  let etno = 'jawa';   // budaya hanya mengubah layar; badan jam tetap polos
  const parts = {}, led = [];
  gltf.scene.traverse(o => {
    if (o.name.startsWith('g_')) parts[o.name.slice(2)] = o;
    if (!o.isMesh) return; o.castShadow = true; const n = o.material.name;
    if (n === 'display') { o.material = new THREE.MeshBasicMaterial({ map: tex, toneMapped: false }); o.castShadow = false; }
    if (n === 'led') led.push(o.material);
    if (n === 'strap') o.material.side = 2;
  });
  const D = { glass: 4.6, case: 2, board: -.6, battery: -2.8, sensor: -5.2, straps: -9 };
  const setEtno = id => { etno = byId(id).id; };
  return {
    group: w, parts, led, ctx, tex, setEtno, get etno() { return etno; },
    face(o) { drawFace(ctx, { et: etno, ...o }); tex.needsUpdate = true; },
    explode(k) { for (const n in D) parts[n].position.z = D[n] * k; parts.straps.visible = k < .97; parts.straps.scale.setScalar(1 - k * .25); },
  };
}

export async function createWorld(canvas, opt = {}) {
  const low = opt.low ?? (matchMedia('(max-width:820px)').matches || (navigator.hardwareConcurrency || 8) < 5);
  const renderer = makeRenderer(canvas, { dpr: low ? 1.4 : opt.dpr || 1.75, preserve: opt.preserve });
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(38, 1, .1, 1500);
  scene.fog = new THREE.FogExp2(0xd9e4e8, .0062);
  const sky = makeSky(); scene.add(sky.mesh);
  const pm = new THREE.PMREMGenerator(renderer); const es = new THREE.Scene(), sk2 = makeSky(); sk2.mesh.scale.setScalar(50); es.add(sk2.mesh);
  const fl = new THREE.Mesh(new THREE.CircleGeometry(48, 32), new THREE.MeshBasicMaterial({ color: 0xcfd6d6 })); fl.rotation.x = -Math.PI / 2; fl.position.y = -4; es.add(fl); scene.environment = pm.fromScene(es, .02).texture; scene.environmentIntensity = .92;
  const sun = new THREE.DirectionalLight(0xffecd4, 3.6); sun.position.set(-92, 66, 62); sun.target.position.set(0, 10, 0); scene.add(sun, sun.target);
  sun.castShadow = true; sun.shadow.mapSize.setScalar(low ? 1024 : 2048); Object.assign(sun.shadow.camera, { left: -70, right: 70, top: 70, bottom: -50, near: 10, far: 320 }); sun.shadow.bias = -.0006; sun.shadow.normalBias = .12;
  const water = makeWater(low ? 384 : 768); scene.add(water);
  const mts = [mountain(-70, -420, 120, 260, .5), mountain(190, -470, 84, 230, .36), mountain(-330, -480, 70, 210, .3)]; mts.forEach(m => scene.add(m));

  const gate = new THREE.Group(); gate.position.set(0, 0, -34); const R = candiHalf(), Lh = R.clone(); Lh.scale.x = -1; gate.add(R, Lh); scene.add(gate);
  // dermaga, tiang, pelataran
  const P = []; for (let z = 70, i = 0; z > 7; z -= 4.5, i++) { box(P, 0, .55, z, 9, .5, 4.38, .7); box(P, -4.9, .85, z, .5, 1.1, 4.38, .7); box(P, 4.9, .85, z, .5, 1.1, 4.38, .7); }
  for (let z = 62; z > 10; z -= 9) for (const s of [-1, 1]) { box(P, s * 4.2, -1.2, z, 1, 3.2, 1.2, .5); box(P, s * 8.6, .1, z, 2.2, 1.5, 2.2, .6); box(P, s * 8.6, 1.1, z, 1.6, .6, 1.6, .7); box(P, s * 8.6, 6, z, .72, 9.4, .72, .82); box(P, s * 8.6, 10.9, z, 1.2, .4, 1.2, .6); box(P, s * 8.6, 11.35, z, 1.7, .4, 1.7, .6); }
  for (let z = -18; z > -30; z -= 3) box(P, 0, .55, z, 9, .5, 2.9, .7);
  const pier = new THREE.Mesh(mergeGeometries(P), stoneMat({ roughness: .3 })); pier.castShadow = pier.receiveShadow = true; scene.add(pier);
  const lamp = []; for (let z = 62; z > 10; z -= 9) for (const s of [-1, 1]) box(lamp, s * 8.6, 11.72, z, .7, .3, .7); scene.add(new THREE.Mesh(mergeGeometries(lamp), warm));
  // bunga kawung di pelataran
  const flower = new THREE.Group(), pmtl = new THREE.MeshStandardMaterial({ color: 0xf1f3f2, roughness: .28 }), pg = petalSlab(11, 4.4, .5), petals = [];
  for (let i = 0; i < 4; i++) { const m = new THREE.Mesh(pg, pmtl); m.rotation.y = Math.PI / 4 + i * Math.PI / 2; m.receiveShadow = m.castShadow = true; petals.push(m); flower.add(m); }
  const hub = new THREE.Mesh(new THREE.CylinderGeometry(3.1, 3.3, 1.1, 64), pmtl); hub.position.y = .35; hub.receiveShadow = true; flower.add(hub); const rim = new THREE.Mesh(new THREE.TorusGeometry(2.75, .035, 8, 90), warm); rim.rotation.x = Math.PI / 2; rim.position.y = .93; flower.add(rim);
  flower.position.set(0, .35, -4); scene.add(flower);
  // kelopak melayang
  const fg = petalSlab(7, 2.7, .7), floats = []; [[-30, 17, -20, .5], [31, 24, -34, 2.2], [-44, 32, -66, 1], [46, 14, -58, 4], [24, 40, -78, 5]].forEach(([x, y, z, r], i) => { const g = new THREE.Group(); for (let k = 0; k < 4; k++) { const m = new THREE.Mesh(fg, pmtl); m.rotation.y = Math.PI / 4 + k * Math.PI / 2; m.castShadow = true; g.add(m); } g.position.set(x, y, z); g.rotation.set(.12, r, .08); g.userData.y = y; floats.push(g); scene.add(g); });
  const heart = glow('#ffd09a', 26, .85); heart.position.set(0, 21, -38); scene.add(heart);
  const rings = Array.from({ length: 5 }, () => { const m = new THREE.Mesh(new THREE.RingGeometry(.975, 1, 120), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0, depthWrite: false, side: 2 })); m.rotation.x = -Math.PI / 2; m.position.set(0, .12, -4); m.userData.a = 9; scene.add(m); return m; });
  const dn = low ? 90 : 220, dp = new Float32Array(dn * 3); for (let i = 0; i < dn; i++) { dp[i * 3] = (Math.random() - .5) * 60; dp[i * 3 + 1] = Math.random() * 26; dp[i * 3 + 2] = (Math.random() - .5) * 110; }
  const dust = new THREE.Points(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(dp, 3)), new THREE.PointsMaterial({ color: 0xfff1d8, size: .09, transparent: true, opacity: .75, depthWrite: false })); scene.add(dust);

  const watch = await loadWatch(opt.base); watch.group.position.set(0, 6.2, -4); scene.add(watch.group);
  const key = new THREE.PointLight(0xfff2df, 16, 40, 1.8); key.position.set(-5, 11, 8); scene.add(key);

  const st = { gate: 0, mood: 0, spin: 0, breathe: 0, watchVis: 1 };
  let ri = 0; const w = {
    THREE, scene, camera, renderer, watch, gate, st, sky, petals, flower, floats, sun, low,
    ripple(s = 1) { const r = rings[ri++ % rings.length]; r.userData.a = 0; r.userData.s = s; },
    resize(W = innerWidth, H = innerHeight) { renderer.setSize(W, H, false); camera.aspect = W / H; camera.fov = W / H < .8 ? 58 : 38; camera.updateProjectionMatrix(); },
    update(t, dt) {
      const g = smooth(st.gate); R.position.x = .06 + g * 6.4; Lh.position.x = -R.position.x;
      heart.material.opacity = (.3 + g * .3) * (1 - st.mood * .4); heart.scale.setScalar(14 + g * 20 + Math.sin(t * 1.1) * 1.2);
      sky.u.mood.value = st.mood; sky.u.time.value = t; mts.forEach(m => m.material.uniforms.mood.value = st.mood);
      scene.fog.color.setRGB(lerp(.70, .10, st.mood), lerp(.775, .14, st.mood), lerp(.80, .22, st.mood));
      sun.intensity = lerp(2.9, .5, st.mood); sun.color.setRGB(1, lerp(.84, .42, st.mood), lerp(.66, .22, st.mood)); scene.environmentIntensity = lerp(1.02, .26, st.mood);
      water.material.uniforms.time.value = t * .32; water.material.uniforms.waterColor.value.setRGB(lerp(.11, .015, st.mood), lerp(.21, .04, st.mood), lerp(.245, .08, st.mood));
      flower.rotation.y = st.spin; petals.forEach((p, i) => { p.position.y = Math.sin(t * .8 + i * 1.57) * .1; p.scale.setScalar(1 + st.breathe * .28); });
      floats.forEach((f, i) => { f.position.y = f.userData.y + Math.sin(t * .35 + i * 2) * .9; f.rotation.y += dt * .03 * (i % 2 ? 1 : -1); });
      rings.forEach(r => { r.userData.a += dt * .42; const a = r.userData.a; r.scale.setScalar(4 + a * 40 * (r.userData.s || 1)); r.material.opacity = a < 1 ? (1 - a) * .75 : 0; });
      dust.rotation.y = t * .006; dust.position.y = Math.sin(t * .1) * 1.5;
      if (st.mood > .01 || st.gate !== w._g) renderer.shadowMap.needsUpdate = true; w._g = st.gate;
      watch.group.visible = st.watchVis > 0;
    },
    render() { renderer.render(scene, camera); },
  };
  w.resize(); return w;
}
