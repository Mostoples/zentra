// Efek game, seluruhnya prosedural: pascaproses HDR (AO, bloom, sinar, gelombang kejut, ACES), material PBR dari derau 3D, partikel, dan pecahan berfisika.
import * as THREE from 'three';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), rnd = (a, b) => a + Math.random() * (b - a);
export const waktu = { value: 0 }, detak = { value: 0 };
const DERAU = `
float h3(vec3 p){p=fract(p*.3183099+vec3(.1,.17,.13));p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
float f2(vec3 p){return n3(p)*.66+n3(p*2.03+vec3(1.7,9.2,4.1))*.34;}
float fb(vec3 p){float a=.5,s=0.;for(int i=0;i<OKT;i++){s+=a*n3(p);p=p*2.03+vec3(1.7,9.2,4.1);a*=.5;}return s/(1.-pow(.5,float(OKT)));}`;

// ---------- Material PBR prosedural ----------
// tinggi = float tg(vec3 p) dalam satuan dunia; dari situ dibuat normal, celah gelap, dan kekasaran per piksel
export function pbr(mat, nama, { tinggi, warna = '', kasar = '', pancar = '', goyang = false, okt = 4 }) {
  mat.onBeforeCompile = s => {
    s.uniforms.uT = waktu; s.uniforms.uB = detak;
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nvarying vec3 vO;uniform float uT;${goyang ? 'attribute float aW;varying float vW;' : ''}`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>\nvO=position;${goyang ? 'vW=aW;transformed+=sin(position.yzx*3.1+uT*vec3(5.,6.3,7.1))*(.025+aW*.17);transformed.x+=sin(position.y*2.4+uT*26.)*aW*.12;' : ''}`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\n#define OKT ${okt}\nvarying vec3 vO;uniform float uT,uB;${goyang ? 'varying float vW;' : 'const float vW=0.;'}${DERAU}\n${tinggi}`)
      .replace('#include <color_fragment>', `#include <color_fragment>\nfloat H0=tg(vO);float jauh=1.-smoothstep(16.,60.,length(vViewPosition));${warna}`)
      .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>\n${kasar}`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
{vec3 a=dFdx(vO),b=dFdy(vO);vec2 dH=vec2(tg(vO+a)-H0,tg(vO+b)-H0)*jauh;vec3 sx=dFdx(-vViewPosition),sy=dFdy(-vViewPosition),r1=cross(sy,normal),r2=cross(normal,sx);float dt=dot(sx,r1)*faceDirection;vec3 g=sign(dt)*(dH.x*r1+dH.y*r2);normal=normalize(abs(dt)*normal-g+normal*1e-9);}`)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>\nfloat fres=pow(1.-clamp(dot(normal,normalize(vViewPosition)),0.,1.),3.);${pancar}`);
  };
  mat.customProgramCacheKey = () => 'pbr-' + nama + okt; return mat;
}
export const BATU_LANTAI = {
  tinggi: `float genang(vec3 p){return smoothstep(.55,.63,f2(vec3(p.x,0.,p.z)*.2+7.3));}
float tg(vec3 p){float r=length(p.xz),k=floor(r/3.1),c=k*6.+6.,u=fract(atan(p.z,p.x)/6.2831853*c+k*.37),d=min(min(u,1.-u)*6.2831853*r/c,min(fract(r/3.1),1.-fract(r/3.1))*3.1);
float h=smoothstep(0.,.085,d)*.05+fb(p*1.4)*.05+n3(p*13.)*.012;float q=f2(p*.8+3.);h-=smoothstep(.03,.0,abs(q-.5))*.03;return mix(h,.052,genang(p));}`,
  warna: `float gn=genang(vO),ub=h3(vec3(floor(length(vO.xz)/3.1),floor(fract(atan(vO.z,vO.x)/6.2831853*(floor(length(vO.xz)/3.1)*6.+6.)+floor(length(vO.xz)/3.1)*.37)+atan(vO.z,vO.x)/6.2831853*(floor(length(vO.xz)/3.1)*6.+6.)),2.));
diffuseColor.rgb*=mix(.62,1.12,fb(vO*2.6))*mix(.86,1.08,ub)*smoothstep(.0,.055,H0+.004);diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(.62,.82,.5),smoothstep(.55,.75,fb(vO*.9+11.))*.7);diffuseColor.rgb*=mix(1.,.38,gn);`,
  kasar: `roughnessFactor=mix(mix(.62,.92,fb(vO*3.4)),.05,gn);`,
};
export const BATU_PILAR = {
  tinggi: `float tg(vec3 p){vec3 q=p*vec3(1.,1.,1.);float d=min(fract(q.y/1.05),1.-fract(q.y/1.05))*1.05;float h=smoothstep(0.,.06,d)*.05+fb(p*2.2)*.07+n3(p*15.)*.014;h-=smoothstep(.028,0.,abs(f2(p*1.1+5.)-.5))*.045;return h;}`,
  warna: `diffuseColor.rgb*=mix(.58,1.1,fb(vO*2.1))*smoothstep(.0,.07,H0+.01);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.16,.22,.09),smoothstep(.5,.72,fb(vO*1.7)+.22-vO.y*.09)*.75);`,
  kasar: `roughnessFactor=mix(.7,1.,fb(vO*4.));`,
};
export const BAHAN = {
  gula: { tinggi: `float tg(vec3 p){return n3(p*13.)*.05+n3(p*27.)*.022;}`, kasar: `roughnessFactor=mix(.18,.6,n3(vO*13.));`, pancar: `totalEmissiveRadiance+=vec3(1.,.72,.78)*(smoothstep(.86,1.,n3(vO*26.+normalize(vViewPosition)*5.))*4.*jauh+fres*.35)+vec3(3.,1.2,.5)*vW;` },
  garam: { tinggi: `float tg(vec3 p){return n3(p*vec3(3.,14.,3.))*.03;}`, kasar: `roughnessFactor=.06+n3(vO*9.)*.16;`, pancar: `totalEmissiveRadiance+=vec3(.22,.62,1.)*(fres*1.5+.10)+vec3(.8,.95,1.)*smoothstep(.9,1.,n3(vO*11.+normalize(vViewPosition)*6.))*5.*jauh+vec3(1.,2.,3.)*vW;` },
  lemak: { tinggi: `float tg(vec3 p){return fb(p*2.6+vec3(0.,uT*.25,0.))*.16+smoothstep(.6,.8,n3(p*6.))*.05;}`, warna: `diffuseColor.rgb*=mix(vec3(.75,.5,.28),vec3(1.1,1.05,.9),fb(vO*2.6));`, kasar: `roughnessFactor=mix(.08,.34,n3(vO*5.));`, pancar: `totalEmissiveRadiance+=vec3(1.,.42,.08)*(fres*.55+.05)+vec3(3.,1.1,.2)*vW;` },
  asap: { tinggi: `float tg(vec3 p){return fb(p*3.2-vec3(0.,uT*.7,0.))*.3;}`, warna: `diffuseColor.rgb*=.35;`, pancar: `totalEmissiveRadiance+=vec3(3.4,.75,.12)*smoothstep(.56,.8,fb(vO*3.2-vec3(0.,uT*.7,0.)))*1.6+vec3(2.,.8,.3)*vW;` },
  boss: { tinggi: `float tg(vec3 p){return fb(p*1.3)*.4+fb(p*5.)*.08;}`, warna: `diffuseColor.rgb*=mix(.35,1.2,fb(vO*2.4));`, kasar: `roughnessFactor=mix(.45,.95,fb(vO*3.));`, pancar: `float rt=1.-abs(fb(vO*.95+vec3(0.,uT*.05,0.))*2.-1.);totalEmissiveRadiance+=vec3(5.5,1.25,.16)*pow(smoothstep(.72,1.,rt),2.)*(1.+uB*2.2+vW*4.)+vec3(1.,.3,.1)*fres*.4;` },
};

// ---------- Partikel: satu panggilan gambar, alfa pralipat (bisa menambah cahaya sekaligus menutup) ----------
export const PERCIK = 0, API = 1, ASAP = 2, TETES = 3, KILAU = 4, CINCIN = 5, HANGUS = 6, CINCIN_TEGAK = 7;
export function buatPartikel(scene, N) {
  const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
  const A = ['iA', 'iB', 'iC', 'iD'].map(n => { const a = new THREE.InstancedBufferAttribute(new Float32Array(N * 4), 4); a.setUsage(THREE.DynamicDrawUsage); g.setAttribute(n, a); return a; });
  const m = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, side: 2, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: { uT: waktu },
    vertexShader: `attribute vec4 iA,iB,iC,iD;varying vec2 u;varying vec4 c;varying vec2 k;void main(){u=position.xy;c=iC;k=vec2(iD.x,iB.w);float s=iA.w;
if(iD.x>4.5&&iD.x<6.5){float q=iB.w*6.28;vec2 p=mat2(cos(q),sin(q),-sin(q),cos(q))*u;gl_Position=projectionMatrix*viewMatrix*vec4(iA.xyz+vec3(p.x,0.,p.y)*s,1.);return;}
vec4 v=viewMatrix*vec4(iA.xyz,1.);vec2 o;if(iD.y>0.){vec3 d=(viewMatrix*vec4(iB.xyz,0.)).xyz;float l=length(d.xy);vec2 t=l>.001?d.xy/l:vec2(0,1);o=(t*u.y*(1.+min(l*iD.y,9.))+vec2(t.y,-t.x)*u.x)*s;}else{float q=iD.z;o=mat2(cos(q),sin(q),-sin(q),cos(q))*u*s;}v.xy+=o;gl_Position=projectionMatrix*v;}`,
    fragmentShader: `#define OKT 3
varying vec2 u;varying vec4 c;varying vec2 k;uniform float uT;${DERAU}
void main(){float r=length(u),d=1.-r,l=c.a;vec4 o=vec4(0.);
if(k.x<.5){if(d<0.)discard;o.rgb=c.rgb*pow(d,2.2)*5.*min(1.,l*2.);}
else if(k.x<1.5){float n=fb(vec3(u*1.5+vec2(0.,-uT*1.6),k.y*40.+uT*.5));float a=smoothstep(0.,.5,d+(n-.5)*1.25-(1.-l)*.62);if(a<.01)discard;float h=a*(.35+.65*l)*smoothstep(.2,.75,n+d*.4);vec3 f=mix(vec3(.55,.03,.0),vec3(1.,.27,.03),smoothstep(.05,.45,h));f=mix(f,vec3(1.,.74,.32),smoothstep(.4,.95,h));o=vec4(f*c.rgb*a*(.5+h*4.6),a*.4*l);}
else if(k.x<2.5){float n=fb(vec3(u*1.35,k.y*40.+uT*.22));float a=smoothstep(.02,.75,d+(n-.5)*1.1)*smoothstep(0.,.45,l)*smoothstep(1.,.62,l)*.55;if(a<.004)discard;o=vec4(c.rgb*(.55+.6*n+u.y*.28)*a,a);}
else if(k.x<3.5){if(d<0.)discard;vec3 n=vec3(u,sqrt(max(0.,1.-r*r)));float s=pow(max(0.,dot(n,normalize(vec3(-.45,.6,.65)))),26.),f=pow(1.-n.z,2.);float a=(.25+.55*f)*min(1.,l*3.);o=vec4(c.rgb*a+vec3(1.,.86,.7)*s*2.6+vec3(1.,.6,.36)*f*.22,a);}
else if(k.x<4.5){vec2 a=abs(u);float q=.014/(a.x*a.y*9.+.012)*max(0.,1.-r)+pow(max(0.,d),7.)*3.;o.rgb=c.rgb*q*sin(l*3.14159)*1.7;}
else if(k.x<5.5||k.x>6.5){if(d<0.)discard;float w=smoothstep(.72,.93,r)*smoothstep(1.,.95,r);o=vec4(c.rgb*w*l*l,w*l*.12);}
else{float a=smoothstep(.05,.8,d+(fb(vec3(u*2.4,k.y*30.))-.5)*1.2)*min(1.,l*3.)*.85;float b=smoothstep(.62,.9,fb(vec3(u*5.,k.y*50.)))*smoothstep(.86,1.,l);o=vec4(vec3(.018,.014,.012)*a+vec3(6.,1.2,.1)*b*a,a);}
gl_FragColor=o;}` });
  const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; mesh.renderOrder = 20; scene.add(mesh); const L = [], C = new THREE.Color();
  return {
    mesh, L, bersih() { L.length = 0; },
    // jenis, posisi, kecepatan, ukuran, tumbuh/dtk, umur, warna, kuat, {g gravitasi, d hambatan, s regang, p pantul}
    add(j, x, y, z, vx, vy, vz, uk, tb, um, col, kuat = 1, o) { if (L.length >= N) L.splice(0, 1); C.set(col); L.push({ j, x, y, z, vx, vy, vz, uk, tb, um, l: um, r: C.r * kuat, gg: C.g * kuat, b: C.b * kuat, g: o?.g || 0, d: o?.d || 0, s: o?.s || 0, p: o?.p || 0, sd: Math.random(), q: rnd(0, 6.28), w: rnd(-.8, .8), jt: o?.jt }); },
    maju(dt) {
      for (let i = L.length - 1; i >= 0; i--) {
        const p = L[i]; p.l -= dt; if (p.l <= 0) { L[i] = L[L.length - 1]; L.pop(); continue; }
        p.vy -= p.g * dt; if (p.d) { const e = Math.exp(-p.d * dt); p.vx *= e; p.vy *= e; p.vz *= e; } p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt; p.uk += p.tb * dt; p.q += p.w * dt;
        if (p.p && p.vy < 0) { const dl = p.x * p.x + p.z * p.z < 1050; if (dl && p.y < .06 && p.y > -1) { p.y = .06; p.vy *= -p.p; p.vx *= .7; p.vz *= .7; } else if (p.y < -2.95) p.l = 0; }
      }
      const [a, b, c, d] = A.map(x => x.array); L.forEach((p, n) => { const i = n * 4; a[i] = p.x; a[i + 1] = p.y; a[i + 2] = p.z; a[i + 3] = p.uk; b[i] = p.vx; b[i + 1] = p.vy; b[i + 2] = p.vz; b[i + 3] = p.sd; c[i] = p.r; c[i + 1] = p.gg; c[i + 2] = p.b; c[i + 3] = p.l / p.um; d[i] = p.j; d[i + 1] = p.s; d[i + 2] = p.q; });
      A.forEach(x => { x.clearUpdateRanges(); x.addUpdateRange(0, L.length * 4); x.needsUpdate = true; }); g.instanceCount = L.length;
    },
  };
}

// ---------- Pecahan berfisika: gravitasi, pantulan, gesekan, putaran, tertahan pilar, tercebur ke air ----------
export function buatPecahan(scene, N, { cols, R, cebur }) {
  const geo = new THREE.IcosahedronGeometry(.5, 0), p = geo.attributes.position; for (let i = 0; i < p.count; i++) { const k = .7 + .5 * Math.abs(Math.sin(p.getX(i) * 91 + p.getY(i) * 47 + p.getZ(i) * 13)); p.setXYZ(i, p.getX(i) * k, p.getY(i) * k * .8, p.getZ(i) * k); } geo.computeVertexNormals();
  const m = new THREE.InstancedMesh(geo, new THREE.MeshStandardMaterial({ roughness: .38, flatShading: true }), N); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; m.count = 0; m.setColorAt(0, new THREE.Color(1, 1, 1)); scene.add(m);
  const L = [], O = new THREE.Object3D(), C = new THREE.Color(), q = new THREE.Quaternion(), ax = V();
  return {
    L, bersih() { L.length = 0; m.count = 0; },
    add(x, y, z, vx, vy, vz, s, col, um = rnd(4, 7)) { if (L.length >= N) L.shift(); L.push({ p: V(x, y, z), v: V(vx, vy, vz), w: V(rnd(-12, 12), rnd(-12, 12), rnd(-12, 12)), q: new THREE.Quaternion().random(), s, c: new THREE.Color(col), l: um }); },
    dorong(c, r, k) { for (const o of L) { ax.copy(o.p).sub(c); const d = ax.length(); if (d < r) { const f = (1 - d / r) * k; o.v.addScaledVector(ax.normalize(), f); o.v.y += f * .7; o.w.set(rnd(-1, 1), rnd(-1, 1), rnd(-1, 1)).multiplyScalar(f * 2); } } },
    maju(dt, pos, vel) {
      for (let i = L.length - 1; i >= 0; i--) {
        const o = L[i], h = o.s * .4; o.l -= dt; if (o.l <= 0) { L.splice(i, 1); continue; }
        o.v.y -= 22 * dt; o.p.addScaledVector(o.v, dt); const rr = Math.hypot(o.p.x, o.p.z);
        if (rr < R + 1.5 && o.p.y < h && o.p.y > -1.2) { o.p.y = h; if (o.v.y < -1.6) { o.v.y *= -.42; o.w.multiplyScalar(.7); } else o.v.y = 0; const f = Math.exp(-dt * 5); o.v.x *= f; o.v.z *= f; o.w.multiplyScalar(f); }
        for (const c of cols) if (o.p.y < c.h) { const dx = o.p.x - c.x, dz = o.p.z - c.z, d = Math.hypot(dx, dz) || .01; if (d < 1.1 + h) { const nx = dx / d, nz = dz / d, vn = o.v.x * nx + o.v.z * nz; o.p.x = c.x + nx * (1.1 + h); o.p.z = c.z + nz * (1.1 + h); if (vn < 0) { o.v.x -= 1.5 * vn * nx; o.v.z -= 1.5 * vn * nz; } } }
        const dx = o.p.x - pos.x, dz = o.p.z - pos.z, d = Math.hypot(dx, dz) || .01; if (d < .6 && o.p.y < 1) { o.v.x += dx / d * 2 + vel.x * .35; o.v.z += dz / d * 2 + vel.z * .35; o.v.y += 1.2; o.w.set(vel.z, 0, -vel.x); }
        if (o.p.y < -2.9) { cebur(o.p.x, o.p.z, o.s); L.splice(i, 1); continue; }
        const w = o.w.length(); if (w > .05) o.q.premultiply(q.setFromAxisAngle(ax.copy(o.w).divideScalar(w), w * dt));
      }
      L.forEach((o, i) => { O.position.copy(o.p); O.quaternion.copy(o.q); O.scale.setScalar(o.s * Math.min(1, o.l * 1.5)); O.updateMatrix(); m.setMatrixAt(i, O.matrix); m.setColorAt(i, o.c); }); m.count = L.length; m.instanceMatrix.needsUpdate = true; m.instanceColor.needsUpdate = true;
    },
  };
}

// ---------- Pascaproses HDR ----------
export function buatPasca(ren, scene, cam, { ao = true, sinar = true, msaa = 4, tingkat = 6, matahari }) {
  const HF = THREE.HalfFloatType, rt = (o = {}) => new THREE.WebGLRenderTarget(4, 4, { type: HF, depthBuffer: false, ...o });
  const utama = rt({ depthBuffer: true, samples: msaa }); utama.depthTexture = new THREE.DepthTexture(4, 4, THREE.UnsignedIntType);
  const aoA = rt(), aoB = rt(), mip = Array.from({ length: tingkat }, () => rt()), oc = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), fs = new THREE.Scene(), tri = new THREE.Mesh(new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3))); tri.frustumCulled = false; fs.add(tri);
  const S = (f, u, o = {}) => new THREE.ShaderMaterial({ uniforms: u, depthTest: false, depthWrite: false, toneMapped: false, vertexShader: 'varying vec2 u;void main(){u=position.xy*.5+.5;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: 'varying vec2 u;\n' + f, ...o }), v2 = () => ({ value: new THREE.Vector2() });
  const mAO = S(`uniform sampler2D tD;uniform mat4 P,iP;uniform vec2 px;const float R=1.15;
vec3 vp(vec2 q){vec4 c=iP*vec4(q*2.-1.,texture2D(tD,q).x*2.-1.,1.);return c.xyz/c.w;}
void main(){float z=texture2D(tD,u).x;if(z>=.99999){gl_FragColor=vec4(1.,999.,0.,1.);return;}vec3 p=vp(u);
vec3 r=vp(u+vec2(px.x,0.))-p,l=p-vp(u-vec2(px.x,0.)),t=vp(u+vec2(0.,px.y))-p,b=p-vp(u-vec2(0.,px.y));vec3 n=normalize(cross(abs(r.z)<abs(l.z)?r:l,abs(t.z)<abs(b.z)?t:b));
float s=clamp(R*P[1][1]/-p.z*.5/px.y,4.,70.),f=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))*6.2831853,o=0.;
for(int i=0;i<12;i++){float a=(float(i)+.5)/12.,g=f+float(i)*2.39996;vec3 v=vp(u+vec2(cos(g),sin(g))*a*s*px)-p;float d=dot(v,v),w=max(R*R-d,0.);o+=w*w*w*max((dot(v,n)+p.z*.0016-.012)/(d+.012),0.);}
gl_FragColor=vec4(mix(max(0.,1.-o*5.2/(pow(R,6.)*12.)),1.,smoothstep(45.,90.,-p.z)),-p.z,0.,1.);}`, { tD: { value: utama.depthTexture }, P: { value: cam.projectionMatrix }, iP: { value: cam.projectionMatrixInverse }, px: v2() });
  const mBl = S(`uniform sampler2D t;uniform vec2 d;void main(){vec2 c=texture2D(t,u).xy;float s=c.x,w=1.;for(int i=1;i<4;i++)for(int j=-1;j<2;j+=2){vec2 q=texture2D(t,u+d*float(i*j)).xy;float k=exp(-float(i*i)*.16)*max(0.,1.-abs(q.y-c.y)*2.2/(1.+c.y*.06));s+=q.x*k;w+=k;}gl_FragColor=vec4(s/w,c.y,0.,1.);}`, { t: { value: null }, d: v2() });
  const mDn = S(`uniform sampler2D t;uniform vec2 px;uniform float amb;vec3 g(float x,float y){return min(texture2D(t,u+vec2(x,y)*px).rgb,vec3(40.));}
void main(){vec3 c=g(0.,0.)*.125+(g(-1.,-1.)+g(1.,-1.)+g(-1.,1.)+g(1.,1.))*.125+(g(-2.,0.)+g(2.,0.)+g(0.,-2.)+g(0.,2.))*.0625+(g(-2.,-2.)+g(2.,-2.)+g(-2.,2.)+g(2.,2.))*.03125;if(amb>0.){float l=max(c.r,max(c.g,c.b));c*=smoothstep(amb*.7,amb*2.,l)/(1.+l*.05);}gl_FragColor=vec4(max(c,vec3(0.)),1.);}`, { t: { value: null }, px: v2(), amb: { value: 0 } });
  const mUp = S(`uniform sampler2D t;uniform vec2 px;vec3 g(float x,float y){return texture2D(t,u+vec2(x,y)*px).rgb;}void main(){gl_FragColor=vec4((g(0.,0.)*4.+(g(1.,0.)+g(-1.,0.)+g(0.,1.)+g(0.,-1.))*2.+g(1.,1.)+g(-1.,1.)+g(1.,-1.)+g(-1.,-1.))/16.*.9,1.);}`, { t: { value: null }, px: v2() }, { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, transparent: true });
  const U = { t: { value: utama.texture }, tA: { value: aoA.texture }, tB: { value: mip[0].texture }, tR: { value: mip[Math.min(1, tingkat - 1)].texture }, uAO: { value: 0 }, uSun: { value: new THREE.Vector3() }, G: { value: Array.from({ length: 4 }, () => new THREE.Vector4()) }, as: { value: 1 }, gc: { value: 0 }, uT: waktu, luka: { value: 0 }, tenang: { value: 0 }, terang: { value: 1.05 } };
  const mCo = S(`uniform sampler2D t,tA,tB,tR;uniform float uAO,as,gc,uT,luka,tenang,terang;uniform vec3 uSun;uniform vec4 G[4];
vec3 aces(vec3 v){v=mat3(.59719,.076,.0284,.35458,.90834,.13383,.04823,.01566,.83777)*v;v=(v*(v+.0245786)-.000090537)/(v*(.983729*v+.432951)+.238081);return clamp(mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602)*v,0.,1.);}
void main(){vec2 q=u;for(int i=0;i<4;i++){vec2 d=(u-G[i].xy)*vec2(as,1.);float l=length(d),w=G[i].z*.22+.012;q-=d/max(l,.001)*vec2(1./as,1.)*G[i].w*exp(-pow((l-G[i].z)/w,2.));}
vec2 e=(q-.5);float ca=dot(e,e)*(.004+gc*.02);vec3 c=vec3(texture2D(t,q+e*ca).r,texture2D(t,q).g,texture2D(t,q-e*ca).b);c=min(c,vec3(60.));
if(uAO>0.){float a=texture2D(tA,q).x,l=dot(c,vec3(.3,.6,.1));c*=mix(vec3(1.),mix(vec3(.16,.13,.2),vec3(1.),a),uAO*(1.-smoothstep(1.,3.,l)));}
c+=texture2D(tB,q).rgb*.17;
#ifdef SINAR
if(uSun.z>0.){vec2 s=(uSun.xy-q)/14.,p=q+s*fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453);vec3 r=vec3(0.);float w=1.;for(int i=0;i<14;i++){r+=texture2D(tR,p).rgb*w;w*=.93;p+=s;}c+=r/14.*uSun.z*.22;}
#endif
float l=dot(c,vec3(.3,.59,.11));c=mix(c,vec3(l)*vec3(1.05,.72,.66),luka*.55);c=mix(c,l*vec3(.62,1.06,1.18)+c*.25,tenang*.5);
float lm=dot(c,vec3(.3,.59,.11));c=max(vec3(0.),mix(vec3(lm),c,1.22));c*=mix(vec3(.86,.94,1.16),vec3(1.1,1.,.88),smoothstep(.02,.7,lm));c=aces(c*terang*1.18);c=pow(c,vec3(1./2.2));c=mix(c,c*c*(3.-2.*c),.38);c*=1.-smoothstep(.32,1.05,length(e*vec2(1.05,1.15)))*.42;c+=(fract(sin(dot(gl_FragCoord.xy+fract(uT)*61.,vec2(12.9898,78.233)))*43758.5453)-.5)*.022;gl_FragColor=vec4(c,1.);}`, U, { defines: sinar ? { SINAR: 1 } : {} });
  const g = (m, k) => { tri.material = m; ren.setRenderTarget(k); ren.render(fs, oc); }, sz = new THREE.Vector2(), pv = V(), gel = [];
  return {
    U, get ao() { return ao; }, set ao(v) { ao = v; },
    ukur() { ren.getDrawingBufferSize(sz); utama.setSize(sz.x, sz.y); let w = Math.max(2, sz.x >> 1), h = Math.max(2, sz.y >> 1); aoA.setSize(w, h); aoB.setSize(w, h); mAO.uniforms.px.value.set(1 / w, 1 / h); for (const m of mip) { m.setSize(w, h); w = Math.max(2, w >> 1); h = Math.max(2, h >> 1); } U.as.value = sz.x / sz.y; },
    kejut(p, kuat = 1, r = 9) { if (gel.length > 3) gel.shift(); gel.push({ p: p.clone(), a: 0, k: kuat, r }); },
    gambar(dt) {
      for (let i = gel.length - 1; i >= 0; i--) if ((gel[i].a += dt * 2) >= 1) gel.splice(i, 1);
      U.G.value.forEach((v, i) => { const e = gel[i]; if (!e) return v.set(0, 0, 0, 0); pv.copy(e.p).applyMatrix4(cam.matrixWorldInverse); const z = -pv.z; pv.copy(e.p).project(cam); if (z < .5) return v.set(0, 0, 0, 0); v.set(pv.x * .5 + .5, pv.y * .5 + .5, (1 - (1 - e.a) ** 2) * e.r * cam.projectionMatrix.elements[5] / z * .5, (1 - e.a) * .015 * e.k); });
      ren.setRenderTarget(utama); ren.render(scene, cam);
      if (ao) { g(mAO, aoA); mBl.uniforms.t.value = aoA.texture; mBl.uniforms.d.value.set(mAO.uniforms.px.value.x, 0); g(mBl, aoB); mBl.uniforms.t.value = aoB.texture; mBl.uniforms.d.value.set(0, mAO.uniforms.px.value.y); g(mBl, aoA); } U.uAO.value = ao ? 1 : 0;
      let s = utama; mip.forEach((m, i) => { mDn.uniforms.t.value = s.texture; mDn.uniforms.px.value.set(1 / s.width, 1 / s.height); mDn.uniforms.amb.value = i ? 0 : 1.1; g(mDn, m); s = m; });
      const ac = ren.autoClear; ren.autoClear = false; for (let i = mip.length - 1; i > 0; i--) { mUp.uniforms.t.value = mip[i].texture; mUp.uniforms.px.value.set(1 / mip[i].width, 1 / mip[i].height); g(mUp, mip[i - 1]); } ren.autoClear = ac;
      if (matahari) { pv.copy(matahari).multiplyScalar(500).add(cam.position); const f = pv.clone().sub(cam.position).normalize().dot(cam.getWorldDirection(V())); pv.project(cam); U.uSun.value.set(pv.x * .5 + .5, pv.y * .5 + .5, Math.max(0, Math.min(1, (f - .35) * 2.2))); }
      g(mCo, null);
    },
  };
}

// ---------- Kamera: trauma (guncangan mengikuti derau halus, bukan acak per bingkai) ----------
export function buatGuncang(halus) {
  const n = (t, s) => Math.sin(t * 1 + s) * .5 + Math.sin(t * 2.17 + s * 1.7) * .3 + Math.sin(t * 3.71 + s * 2.3) * .2, q = new THREE.Quaternion(), e = new THREE.Euler();
  const o = { trauma: 0, halus, hentak: 0, tambah(v) { o.trauma = Math.min(1, Math.max(o.trauma, v * .75) + v * .25); }, pakai(cam, t, dt, gerak) { o.trauma = Math.max(0, o.trauma - dt * 1.5); o.hentak *= Math.exp(-dt * 11); const k = o.trauma ** 2 * (o.halus ? .15 : 1), w = o.halus ? .3 : 1, f = t * 27; cam.position.x += n(f, 1) * k * .34; cam.position.y += n(f, 5) * k * .3; cam.position.z += n(f, 9) * k * .2; e.set(n(f, 13) * k * .035 + n(t * .9, 2) * .0022 * w + o.hentak * .02 * w + Math.sin(t * 10) * gerak * .0016 * w, n(f, 17) * k * .035 + n(t * .7, 7) * .0024 * w, n(f, 21) * k * .075 + n(t * .6, 11) * .004 * w + Math.sin(t * 5) * gerak * .0035 * w); cam.quaternion.multiply(q.setFromEuler(e)); } }; return o;
}
