"""Suasana lokasi 13 budaya x 4 waktu (Blender Cycles).
blender -b --factory-startup -P tools/suasana.py -- <keluar> <lebar> <sampel> <budaya,.. | semua> <waktu,.. | semua>"""
import bpy, sys, math, random, os
import numpy as np
from mathutils import Vector, Matrix
A = sys.argv[sys.argv.index('--') + 1:]; OUT, LEB, SPP = A[0], int(A[1]), int(A[2]); SEMUA = ['jawa', 'bali', 'sunda', 'batak', 'aceh', 'papua', 'betawi', 'dayak', 'minahasa', 'bugis', 'toraja', 'melayu', 'dani']
BUD = SEMUA if A[3] == 'semua' else A[3].split(','); WKT = ['pagi', 'siang', 'sore', 'malam'] if A[4] == 'semua' else A[4].split(','); os.makedirs(OUT, exist_ok=True); pi = math.pi
def rgb(h): h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]; return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1,)
# atas, cakrawala, kabut, warna cahaya, kuat, arah (azimut dari kamera, tinggi), langit, lampu rumah, bintang
W = {'pagi': ('#8fb4cf', '#fbe0c6', '#ecdccf', '#ffd9ad', 3.6, (62, 17), 1.0, .7, 0), 'siang': ('#5b9fd0', '#dcedf2', '#cfe2e9', '#fff3df', 4.2, (-42, 48), 1.0, 0, 0), 'sore': ('#4d5a94', '#ffb27a', '#e8a184', '#ff9d5c', 4.0, (-74, 11), .95, 3, 0), 'malam': ('#050b20', '#27416e', '#1b3158', '#9dbcf5', .85, (48, 38), .8, 16, 1)}
S = bpy.context.scene
def bersih():
    bpy.ops.wm.read_factory_settings(use_empty=True); global S; S = bpy.context.scene; S.render.engine = 'CYCLES'
    pr = bpy.context.preferences.addons['cycles'].preferences
    for t in ('OPTIX', 'CUDA'):
        try: pr.compute_device_type = t; pr.get_devices(); [setattr(d, 'use', d.type == t) for d in pr.devices]; S.cycles.device = 'GPU'; break
        except Exception: pass
    S.cycles.samples = SPP; S.cycles.use_denoising = True; S.cycles.max_bounces = 5; S.cycles.sample_clamp_indirect = 4; S.render.resolution_x = LEB; S.render.resolution_y = LEB * 3 // 2; S.view_settings.view_transform = 'Standard'; S.render.image_settings.file_format = 'PNG'; M.clear(); KB.clear(); LP.clear(); random.seed(7); np.random.seed(7)
M = {}; KB = []; LP = []; KPD = [1]
def nod(m, t, x=None, **k):
    n = m.node_tree.nodes.new(t)
    for a, b in k.items(): setattr(n, a, b)
    for a, b in (x or {}).items(): n.inputs[a].default_value = b
    return n
def kabut(m, sh):   # jarak + lapisan rendah di atas air, tanpa derau volume
    L = m.node_tree.links; cam = nod(m, 'ShaderNodeCameraData'); geo = nod(m, 'ShaderNodeNewGeometry'); sp = nod(m, 'ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'], sp.inputs[0])
    mt = lambda op, a, b=None: (lambda n: (L.new(a, n.inputs[0]) if not isinstance(a, float) else setattr(n.inputs[0], 'default_value', a), None if b is None else L.new(b, n.inputs[1]) if not isinstance(b, float) else setattr(n.inputs[1], 'default_value', b), n.outputs[0])[-1])(nod(m, 'ShaderNodeMath', operation=op))
    d = cam.outputs['View Distance']; jarak = mt('SUBTRACT', 1.0, mt('EXPONENT', mt('MULTIPLY', d, -.0036 * KPD[0]))); rendah = mt('MULTIPLY', mt('EXPONENT', mt('MULTIPLY', sp.outputs['Z'], -.13)), mt('MULTIPLY', mt('SUBTRACT', 1.0, mt('EXPONENT', mt('MULTIPLY', d, -.011 * KPD[0]))), .72)); f = mt('MINIMUM', mt('MAXIMUM', jarak, rendah), .97)
    em = nod(m, 'ShaderNodeEmission'); mx = nod(m, 'ShaderNodeMixShader'); L.new(f, mx.inputs[0]); L.new(sh.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); o = nod(m, 'ShaderNodeOutputMaterial'); L.new(mx.outputs[0], o.inputs[0]); KB.append(em)
def mat(n, c, r=.8, c2=None, skala=4, garis=None, bump=.25, em=0):
    if n in M: return M[n]
    m = bpy.data.materials.new(n); m.use_nodes = True; m.node_tree.nodes.clear(); b = nod(m, 'ShaderNodeBsdfPrincipled', {'Roughness': r}); L = m.node_tree.links; tc = nod(m, 'ShaderNodeTexCoord'); mp = nod(m, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = garis or (1, 1, 1); L.new(tc.outputs['Object'], mp.inputs[0]); ns = nod(m, 'ShaderNodeTexNoise', {'Scale': skala, 'Detail': 5}); L.new(mp.outputs[0], ns.inputs['Vector']); mx = nod(m, 'ShaderNodeMix', data_type='RGBA'); rp = nod(m, 'ShaderNodeMapRange', {'From Min': .35, 'From Max': .66}); L.new(ns.outputs[0], rp.inputs[0]); L.new(rp.outputs[0], mx.inputs[0]); mx.inputs[6].default_value = rgb(c); mx.inputs[7].default_value = rgb(c2 or c); L.new(mx.outputs[2], b.inputs['Base Color']); bp = nod(m, 'ShaderNodeBump', {'Strength': bump, 'Distance': .1}); L.new(ns.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
    if n == 'gorga':   # ukiran: pita merah, hitam, putih yang bergelombang
        wv = nod(m, 'ShaderNodeTexWave', {'Scale': .62, 'Distortion': 5.5, 'Detail': 1.2, 'Detail Scale': 1.6}, bands_direction='Z'); L.new(tc.outputs['Object'], wv.inputs['Vector']); cr = nod(m, 'ShaderNodeValToRGB'); cr.color_ramp.interpolation = 'CONSTANT'; e = cr.color_ramp.elements; e[0].position = 0; e[0].color = rgb('#1c1412'); e[1].position = .2; e[1].color = rgb('#8f2719')
        for p_, c_ in ((.52, '#efe4cf'), (.6, '#8f2719'), (.86, '#1c1412')): q_ = e.new(p_); q_.color = rgb(c_)
        L.new(wv.outputs[0], cr.inputs[0]); L.new(cr.outputs[0], b.inputs['Base Color'])
    if em: b.inputs['Emission Color'].default_value = rgb('#ffb257'); LP.append(b)
    kabut(m, b); M[n] = m; return m
def P(k):
    return {'kayu': lambda: mat('kayu', '#4d3020', .7, '#7a5236', 3, (1, 1, 9)), 'gelap': lambda: mat('gelap', '#241812', .7, '#3d2a1e', 4), 'jerami': lambda: mat('jerami', '#7d6440', .95, '#b49a68', 5, (7, 7, .8), .7), 'ijuk': lambda: mat('ijuk', '#17171a', .9, '#38352f', 5, (8, 8, .8), .7), 'genteng': lambda: mat('genteng', '#8a4126', .8, '#b8623a', 6, (2, 2, 6), .5), 'bambu': lambda: mat('bambu', '#5d4a34', .85, '#8f7750', 6, (1, 9, 5), .8), 'merah': lambda: mat('merah', '#8c2418', .7, '#a8341f', 5), 'putih': lambda: mat('putih', '#e9e2d3', .7, '#d8cdb8', 3), 'emas': lambda: mat('emas', '#c98f2e', .4, '#e8b750', 6), 'batu': lambda: mat('batu', '#6b665e', .9, '#94897b', 3, None, .6), 'bata': lambda: mat('bata', '#a3563a', .9, '#c4714c', 6, (1, 1, 5), .5), 'hijau': lambda: mat('hijau', '#2c6a4a', .6, '#3d8059', 4), 'kuning': lambda: mat('kuning', '#dba63a', .6, '#e8bd5c', 4), 'biru': lambda: mat('biru', '#4c7f98', .6, '#6599ae', 4), 'daun': lambda: mat('daun', '#24401f', .8, '#4f7434', 1.6, None, .9), 'pinus': lambda: mat('pinus', '#1b3527', .85, '#33553a', 3, None, .9), 'nyiur': lambda: mat('nyiur', '#34531f', .6, '#68883c', 3), 'tanah': lambda: mat('tanah', '#56663a', .95, '#7f8a50', .5, None, .6), 'gunung': lambda: mat('gunung', '#31513c', .95, '#5d7a4e', .05, None, .9), 'kaca': lambda: mat('kaca', '#3a2a1c', .3, em=1), 'gorga': lambda: mat('gorga', '#8c2418', .7, '#efe6d4', 3.2, (1.4, 1.4, 2.6), .3), 'padi': lambda: mat('padi', '#5f8a2a', .7, '#a3b845', .35), 'rumput': lambda: mat('rumput', '#4c6f2c', .8, '#8a9a4a', .4), 'lumpur': lambda: mat('lumpur', '#4a5a2c', .8, '#6f7f3c', .6, None, .4), 'bunga': lambda: mat('bunga', '#c8552f', .7, '#e9b03d', 9)}[k]()
G = []
def mesh(v, f, m, halus=False, tebal=0, n='o'):
    d = bpy.data.meshes.new(n); d.from_pydata([tuple(x) for x in v], [], f); d.update(); o = bpy.data.objects.new(n, d); S.collection.objects.link(o); d.materials.append(P(m) if isinstance(m, str) else m); d.polygons.foreach_set('use_smooth', [halus] * len(d.polygons))
    if tebal: s = o.modifiers.new('t', 'SOLIDIFY'); s.thickness = tebal; s.offset = -1
    G.append(o); return o
def kotak(x, y, z, w, d, h, m, r=0):
    c, s = math.cos(r), math.sin(r); v = [(x + (a * w * c - b * d * s) / 2, y + (a * w * s + b * d * c) / 2, z + k * h) for k in (0, 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; return mesh(v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m)
def batang(a, b, r, m, r2=None, n=10):
    a, b = Vector(a), Vector(b); q = (b - a).to_track_quat('Z', 'Y'); v = []
    for p, k in ((a, r), (b, r if r2 is None else r2)): v += [p + q @ Vector((math.cos(i * 2 * pi / n) * k, math.sin(i * 2 * pi / n) * k, 0)) for i in range(n)]
    return mesh(v, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n))[::-1], tuple(range(n, 2 * n))], m, n > 8)
def putar(prof, m, x=0, y=0, n=40, halus=True): # profil (r,z) diputar
    v = [(x + r * math.cos(i * 2 * pi / n + pi / n), y + r * math.sin(i * 2 * pi / n + pi / n), z) for r, z in prof for i in range(n)]; return mesh(v, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)], m, halus)
def limas(w, d, z, h, tw, td, m, cek=.12, x=0, y=0, tb=.16):   # atap limas terpancung, sedikit cekung
    v = []; N = 7
    for j in range(N): u = j / (N - 1); k = u ** (1 - cek * 2) if cek else u; a, b = w + (tw - w) * k, d + (td - d) * k; v += [(x - a / 2, y - b / 2, z + h * u), (x + a / 2, y - b / 2, z + h * u), (x + a / 2, y + b / 2, z + h * u), (x - a / 2, y + b / 2, z + h * u)]
    f = [(j * 4 + i, j * 4 + (i + 1) % 4, j * 4 + 4 + (i + 1) % 4, j * 4 + 4 + i) for j in range(N - 1) for i in range(4)] + [tuple(range(N * 4 - 4, N * 4))]; return mesh(v, f, m, False, tb)
def pelana(Lr, Le, Wd, ze, zr, m, naik=0, pk=2.4, enaik=0, cek=.1, tb=.2, lis=None):   # atap pelana sepanjang x; naik = ujung bubungan melengkung ke atas
    N, K = 28, 9; v = []
    for i in range(N + 1):
        t = i / N * 2 - 1; R = Vector((t * Lr / 2, 0, zr + naik * abs(t) ** pk)); 
        for s in range(-K, K + 1): u = abs(s) / K; e = Vector((t * Le / 2, math.copysign(Wd / 2, s), ze + enaik * abs(t) ** 2)); p = R.lerp(e, u); p.z -= cek * (zr - ze) * math.sin(pi * u); v.append(p)
    q = 2 * K + 1; mesh(v, [(i * q + s, i * q + s + 1, (i + 1) * q + s + 1, (i + 1) * q + s) for i in range(N) for s in range(q - 1)], m, True, tb)
    if lis:
        for i in (0, N): L = v[i * q:(i + 1) * q]; [batang(L[s], L[s + 1], .09, lis, n=6) for s in range(q - 1)]
def segitiga(x, W1, z0, z1, m, xt=None, W2=0, n=1): # muka gevel
    xt = x if xt is None else xt; return mesh([(x, -W1 / 2, z0), (x, W1 / 2, z0), (xt, W2 / 2, z1), (xt, -W2 / 2, z1)], [(0, 1, 2, 3)], m, False, .08)
def tiang(L, Wd, h, nx, ny, m='gelap', r=.17, z=0): [batang((-L / 2 + L * i / (nx - 1), -Wd / 2 + Wd * j / (ny - 1), z - .6), (-L / 2 + L * i / (nx - 1), -Wd / 2 + Wd * j / (ny - 1), z + h), r, m, n=8) for i in range(nx) for j in range(ny)]
def jendela(xs, y, z, w=.7, h=1.1, m='gelap'): [(kotak(x, y, z, w + .2, .12, h + .2, m), kotak(x, y - .05, z + .1, w, .1, h, 'kaca')) for x in xs]
def jendX(x, ys, z, w=.7, h=1.1, s=1): [(kotak(x, y, z, .12, w + .2, h + .2, 'gelap'), kotak(x + .05 * s, y, z + .1, .1, w, h, 'kaca')) for y in ys]
def tangga(x, y, z, arah=-1, w=1.2, n=7, m='kayu', maju=.32): [kotak(x, y + arah * i * maju, z - (i + 1) * z / n, w, maju, .1, m) for i in range(n)]
def pagar(x0, x1, y, z, h=.8, m='kayu', n=9): [batang((x0 + (x1 - x0) * i / n, y, z), (x0 + (x1 - x0) * i / n, y, z + h), .05, m, n=6) for i in range(n + 1)]; batang((x0, y, z + h), (x1, y, z + h), .07, m, n=6)
def taruh(x, y, r, s=1, z=.5):   # kelompokkan bagian rumah
    e = bpy.data.objects.new('grup', None); S.collection.objects.link(e)
    for o in G: o.parent = e
    e.location = (x, y, z); e.rotation_euler[2] = math.radians(r); e.scale = (s,) * 3; G.clear()
# ---------- rumah ----------
def joglo():
    kotak(0, 0, 0, 11, 8.4, .45, 'batu'); kotak(0, 1.3, .45, 7.4, 4.6, 2.7, 'kayu'); jendela((-2.6, 2.6), -1.06, 1.1, .9, 1.5); kotak(0, -1.05, .5, 1.5, .12, 2.3, 'gelap'); kotak(0, -1.13, .6, 1.2, .1, 2.1, 'kaca')
    [batang((x, y, .4), (x, y, 3.2), .13, 'gelap', n=8) for x in (-4.6, -2.3, 0, 2.3, 4.6) for y in (-3.4,)]; [batang((x, y, .4), (x, y, 3.2), .13, 'gelap', n=8) for x in (-4.6, 4.6) for y in (-1, 1.4, 3.4)]
    limas(12, 9.4, 2.95, 1.15, 7.4, 5, 'genteng', .02); limas(7.4, 5, 4.1, .9, 5, 2.9, 'genteng', .02); limas(5, 2.9, 5.0, 2.7, 3.3, .3, 'genteng', .08); batang((-1.75, 0, 7.75), (1.75, 0, 7.75), .15, 'genteng'); [putar([(.02, 8.5), (.13, 8.2), (.05, 8), (.2, 7.7)], 'emas', x, 0, 10) for x in (-1.7, 1.7)]
def meru(n, w, x, y):
    kotak(x, y, -1.2, w * 1.5, w * 1.5, 1.7, 'batu'); kotak(x, y, .5, w * 1.2, w * 1.2, .5, 'bata'); kotak(x, y, 1, w * .72, w * .72, 1.5, 'bata'); kotak(x, y - w * .37, 1.1, w * .26, .08, 1.15, 'emas'); kotak(x, y - w * .4, 1.18, w * .17, .08, .95, 'kaca'); z = 2.35
    for i in range(n): k = 1 - i / (n + .8) * .78; limas(w * 1.55 * k, w * 1.55 * k, z, .68 * (.55 + .45 * k), w * .52 * k, w * .52 * k, 'ijuk', .2, x, y, .13); z += .68 * (.55 + .45 * k); kotak(x, y, z - .06, w * .46 * k, w * .46 * k, .36, 'merah'); z += .27
    putar([(.16, z), (.2, z + .2), (.05, z + .4), (.09, z + .55), (.01, z + 1)], 'emas', x, y, 10)
def bali(): meru(11, 3.1, 0, 0); meru(3, 2.7, 6.4, 5)
def julang():
    tiang(8, 5, .8, 5, 4, 'batu', .22); kotak(0, 0, .8, 8.6, 5.6, .25, 'kayu'); kotak(0, .5, 1.05, 7.6, 4.2, 2.5, 'bambu'); jendela((-2.4, 1), -1.64, 1.7, 1, 1.1); kotak(2.9, -1.63, 1.05, 1, .12, 2.1, 'kaca'); pagar(-4, 1.8, -2.6, 1.05); [batang((x, -2.6, .8), (x, -2.6, 3.4), .1, 'kayu', n=8) for x in (-4, -1.4, 1.8, 4)]
    pelana(9.4, 9.4, 4.8, 3.9, 6.4, 'ijuk', cek=.02)
    for s in (-1, 1): mesh([(-4.7, s * 2.2, 4.05), (4.7, s * 2.2, 4.05), (4.7, s * 4.4, 3.3), (-4.7, s * 4.4, 3.3)], [(0, 1, 2, 3)], 'ijuk', False, .2)
    for x in (-4.7, 4.7): segitiga(x * .93, 4.4, 3.9, 6.2, 'bambu'); [batang((x, s * .1, 6.3), (x * 1.03, -s * .55, 7.3), .07, 'gelap', n=6) for s in (-1, 1)]
    tangga(2.9, -2.9, 1.0, n=3)
def bolon(s=1):
    tiang(7, 4.2, 1.9, 5, 4, 'gelap', .2); [batang((-3.6, y, .8), (3.6, y, .8), .1, 'kayu', n=6) for y in (-2.1, 2.1)]; mesh([(x * (1 if k else .93), y * (2.75 if k else 2.2), 1.9 + k * 2) for k in (0, 1) for x, y in ((-3.9, -1), (3.9, -1), (3.9, 1), (-3.9, 1))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0)], 'gorga'); kotak(0, 0, 1.75, 8, 4.7, .3, 'merah')
    pelana(12.6, 9.4, 6.4, 3.75, 7.3, 'ijuk', 3.1, 2.1, .3, .16, .26, 'merah')
    for x in (-1, 1): segitiga(x * 4.4, 5.2, 3.95, 5.6, 'gorga', x * 4.75, 3); segitiga(x * 4.75, 3, 5.6, 8.4, 'merah', x * 5.5, .3); batang((x * 4.45, -2.6, 5.62), (x * 4.45, 2.6, 5.62), .1, 'putih', n=6); kotak(x * 4.05, 0, 2.3, .15, 1, 1.5, 'gelap'); kotak(x * 4.14, 0, 2.4, .1, .75, 1.3, 'kaca'); [batang((x * 6.2, a * .1, 10.2), (x * 6.5, a * .8, 11.0), .08, 'putih', .02, 6) for a in (-1, 1)]
    jendela((-2, 0, 2), -2.55, 2.5, .6, .8); [kotak(4.3 + i * .32, 0, 1.75 - (i + 1) * .24, .32, 1.1, .1, 'kayu') for i in range(7)]
def rumoh():
    tiang(10, 5.4, 2.4, 7, 4, 'gelap', .16); kotak(0, 0, 2.3, 10.6, 5.9, .25, 'kayu'); kotak(0, 0, 2.55, 10.2, 5.5, 2.3, 'kayu'); [kotak(0, -2.8, z, 10.4, .1, .16, c) for z, c in ((2.6, 'emas'), (4.6, 'merah'), (4.75, 'emas'))]; jendela((-3.8, -1.9, 1.9, 3.8), -2.8, 3.1, .8, 1.1); kotak(0, -2.8, 2.6, 1.1, .1, 1.9, 'kaca')
    pelana(12, 12, 7, 4.7, 7.6, 'jerami', cek=.03, lis='merah'); [segitiga(x * 5.5, 5.8, 4.8, 7.3, 'gorga') for x in (-1, 1)]; tangga(0, -3.1, 2.4, n=8)
def kariwari():
    tiang(6, 6, 1.6, 5, 5, 'gelap', .14, 0); kotak(0, 0, 1.5, 7.4, 7.4, .2, 'kayu'); putar([(2.9, 1.6), (2.9, 3.4)], 'bambu', n=8, halus=False); [kotak(2.85 * math.sin(a), -2.85 * math.cos(a), 1.7, 1, .12, 1.5, 'kaca', a) for a in (0, pi / 4, -pi / 4)]
    putar([(4.3, 2.9), (3, 4.7), (2.5, 5.3)], 'jerami', n=8, halus=False); putar([(2.8, 5.1), (1.9, 6.9), (1.4, 7.7)], 'jerami', n=8, halus=False); putar([(1.7, 7.5), (.8, 10), (.04, 12.3)], 'jerami', n=8, halus=False); [batang((0, 0, 11.6), (.5 * math.cos(a), .5 * math.sin(a), 13), .05, 'gelap', .01, 6) for a in (0, 2, 4)]
    [kotak(0, -4.2 - i * 1.1, 1.5, 1.7, 1, .12, 'kayu') for i in range(6)]; [batang((x, -4.6 - i * 2, -.6), (x, -4.6 - i * 2, 1.5), .09, 'gelap', n=6) for i in range(3) for x in (-.7, .7)]
def kebaya():
    kotak(0, 0, 0, 10.6, 8, .7, 'batu'); kotak(0, 1.2, .7, 9, 4.8, 2.7, 'putih'); jendela((-3.2, 3.2), -1.24, 1.4, 1.2, 1.4, 'hijau'); kotak(0, -1.24, .7, 1.7, .12, 2.4, 'hijau'); kotak(0, -1.32, .8, 1.35, .1, 2.1, 'kaca'); [kotak(x, -3.5, .7, .22, .22, 2.5, 'hijau') for x in (-4.9, -2.9, -1, 1, 2.9, 4.9)]; [(pagar(a, b, -3.5, .7, .85, 'hijau', 8)) for a, b in ((-4.9, -1), (1, 4.9))]
    limas(12, 9.6, 3.1, 1.2, 8.4, 5.2, 'genteng', 0); pelana(9.4, 8.6, 5.4, 4.2, 6.6, 'genteng', cek=.02); [segitiga(x * 4.1, 4.4, 4.3, 6.3, 'hijau') for x in (-1, 1)]; [mesh([(x, -4.82, 3.14), (x + .4, -4.82, 3.14), (x + .2, -4.82, 2.72)], [(0, 1, 2)], 'kuning', False, .05) for x in np.arange(-6, 5.9, .4)]; [kotak(0, -4 - i * .35, 0, 2.6, .35, .5 - i * .2, 'batu') for i in range(2)]
def betang():
    tiang(17, 5, 2.7, 10, 3, 'gelap', .17); kotak(0, 0, 2.6, 17.8, 5.6, .25, 'kayu'); kotak(0, .5, 2.85, 17, 4.2, 2.5, 'kayu'); jendela(np.arange(-7.4, 7.6, 2.1), -1.65, 3.4, .8, 1.1); pagar(-8.8, 8.8, -2.7, 2.85, .8, 'kayu', 26); [batang((x, -2.7, 2.8), (x, -2.7, 5.4), .1, 'kayu', n=8) for x in np.arange(-8.6, 9, 2.86)]
    pelana(19, 19, 7.4, 5.1, 8.3, 'bambu', cek=.02, lis='merah'); [(segitiga(x * 8.7, 6, 5.2, 8, 'gorga'), [batang((x * 9.5, a * .1, 8.2), (x * 10.3, a * .5, 9.8), .1, 'putih', .02, 6) for a in (-1, 1)]) for x in (-1, 1)]; tangga(3, -2.95, 2.7, n=9); [(batang((x, -5.4, -.2), (x, -5.4, 5.2), .18, 'gorga'), putar([(.02, 6), (.3, 5.6), (.25, 5.2)], 'putih', x, -5.4, 8)) for x in (-3, 6.5)]
def walewangko():
    tiang(8.6, 6.4, 2.2, 6, 4, 'gelap', .2); kotak(0, 0, 2.1, 9.6, 7.4, .25, 'kayu'); kotak(0, 1, 2.35, 8.4, 5, 2.7, 'kayu'); jendela((-3, -1.4, 1.4, 3), -1.54, 3, .85, 1.4, 'putih'); kotak(0, -1.54, 2.4, 1.2, .1, 2.2, 'kaca'); pagar(-4.6, 4.6, -3.5, 2.35, .85, 'putih', 22); [batang((x, -3.5, 2.3), (x, -3.5, 5.1), .1, 'putih', n=8) for x in (-4.6, -2.3, 0, 2.3, 4.6)]
    limas(11, 8.8, 4.85, 1.5, 6.4, 4.2, 'genteng', .04); pelana(7, 6.6, 4.4, 6.3, 8.1, 'genteng', cek=.02); [segitiga(x * 3.1, 3.4, 6.4, 7.8, 'putih') for x in (-1, 1)]
    for s in (-1, 1): [kotak(s * (4.7 - i * .1 + i * .36), -4, 2.15 - (i + 1) * .27, .36, 1.2, .1, 'kayu') for i in range(8)]
def saoraja():
    tiang(9, 6, 2.6, 6, 4, 'gelap', .17); kotak(0, 0, 2.5, 9.8, 6.6, .25, 'kayu'); kotak(0, 0, 2.75, 9.2, 6, 2.5, 'kayu'); jendela((-3.4, -1.7, 0, 1.7, 3.4), -3.05, 3.2, .8, 1.3); jendX(4.65, (-2, 0, 2), 3.2)
    pelana(11, 11, 7.4, 5.1, 8.7, 'jerami', cek=.03, lis='gelap')
    for x in (-1, 1): segitiga(x * 4.9, 6.2, 5.2, 6.2, 'kayu', None, 4.4); segitiga(x * 5.05, 4.6, 6.2, 7.2, 'kuning', None, 2.7); segitiga(x * 5.2, 2.9, 7.2, 8.4, 'kayu', None, .5); [batang((x * 5.5, a * .05, 8.7), (x * 5.6, a * .6, 9.6), .07, 'emas', .03, 6) for a in (-1, 1)]
    [kotak(5.2 + i * .32, -1.2, 2.55 - (i + 1) * .3, .32, 1.3, .1, 'kayu') for i in range(8)]
def tongkonan(s=1):
    tiang(6.4, 3, 2.3, 5, 3, 'gelap', .2); kotak(0, 0, 2.2, 7, 3.5, .3, 'gelap'); kotak(0, 0, 2.5, 6.6, 3.2, 2.5, 'gorga'); jendela((-1.8, 0, 1.8), -1.65, 3.2, .6, .8); jendX(3.35, (0,), 3.1, .8, .9)
    pelana(15.5, 8.4, 5, 4.7, 7, 'bambu', 4.3, 2.3, 1.1, .12, .5, 'gelap')
    for x in (-1, 1): segitiga(x * 3.6, 3.7, 4.9, 6.9, 'gorga', x * 4.1, .5); batang((x * 5.9, 0, -.2), (x * 5.9, 0, 8.6), .2, 'gorga'); [(batang((x * 6.1, 0, 2.6 + i * .42), (x * 6.2, a * .5, 2.75 + i * .42), .06, 'putih', .05, 6), batang((x * 6.2, a * .5, 2.75 + i * .42), (x * 6.25, a * .72, 3.15 + i * .42), .05, 'putih', .01, 6)) for i in range(8) for a in (-1, 1)]
def selaso():
    tiang(9, 5.4, 1.9, 6, 4, 'gelap', .17); kotak(0, 0, 1.8, 9.8, 6, .25, 'kayu'); kotak(0, .4, 2.05, 9, 4.6, 2.6, 'kuning'); jendela((-3.4, -1.9, 1.9, 3.4), -1.94, 2.6, .8, 1.5, 'hijau'); kotak(0, -1.94, 2.1, 1.2, .1, 2.1, 'kaca'); pagar(-4.8, 4.8, -2.9, 2.05, .8, 'hijau', 22); [batang((x, -2.9, 2), (x, -2.9, 4.7), .1, 'hijau', n=8) for x in (-4.8, -2.4, -1, 1, 2.4, 4.8)]
    limas(11.4, 8, 4.4, .9, 9.4, 5.2, 'genteng', 0); pelana(10.4, 9.8, 5.4, 5.3, 8.4, 'genteng', .5, 2.5, 0, .08, .2, 'kuning')
    for x in (-1, 1): segitiga(x * 4.7, 4.4, 5.4, 8, 'hijau'); [batang((x * 5.15, a * .15, 8.6), (x * 5.35, -a * .8, 10), .09, 'kuning', .03, 6) for a in (-1, 1)]
    pelana_kecil = [(-1.7, -3.9, 4.3), (1.7, -3.9, 4.3), (0, -3.9, 6.2), (0, -1, 6.2), (-1.7, -1, 4.3), (1.7, -1, 4.3)]; mesh(pelana_kecil, [(0, 2, 3, 4), (2, 1, 5, 3)], 'genteng', False, .16); mesh([(-1.5, -3.75, 4.35), (1.5, -3.75, 4.35), (0, -3.75, 6)], [(0, 1, 2)], 'kuning', False, .06); [batang((x, -3.8, -.3), (x, -3.8, 4.4), .1, 'hijau', n=8) for x in (-1.4, 1.4)]; tangga(0, -3.2, 1.9, n=7)
def honai():
    for x, y, s in ((0, 0, 1), (5.9, 3.6, .8), (-5.6, 4.4, .85)):
        putar([(2.7 * s, 0), (2.7 * s, 2 * s)], 'kayu', x, y, 34, False); [batang((x + 2.75 * s * math.cos(a), y + 2.75 * s * math.sin(a), 0), (x + 2.75 * s * math.cos(a), y + 2.75 * s * math.sin(a), 2 * s), .1, 'gelap', n=6) for a in np.arange(0, 6.28, .3)]; kotak(x, y - 2.8 * s, .1, .95 * s, .25, 1.5 * s, 'kaca')
        putar([(3.75 * s, 1.55 * s), (3.7 * s, 2 * s), (3.35 * s, 2.9 * s), (2.7 * s, 3.8 * s), (1.8 * s, 4.5 * s), (.8 * s, 4.95 * s), (.02, 5.1 * s)], 'jerami', x, y)
    pagar(-9, -3.6, -3.4, -.1, 1.1, 'kayu', 20)
# ---------- alam ----------
def derau(x, y, s, o=5):
    r = 0; a = 1; rs = np.random.RandomState(s)
    for i in range(o): p = rs.rand(4) * 6.28; k = 2 ** i; r = r + a * (np.sin(x * k + p[0] + 1.7 * np.sin(y * k * .7 + p[1])) * np.cos(y * k * 1.1 + p[2] + 1.3 * np.sin(x * k * .6 + p[3]))); a *= .5
    return r / 1.9
def bidang(x0, x1, y0, y1, nx, ny, f, m):
    X, Y = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny)); Z = f(X, Y); v = np.stack([X, Y, Z], -1).reshape(-1, 3); i = np.arange((ny - 1) * nx).reshape(ny - 1, nx)[:, :-1].ravel(); o = mesh(v.tolist(), np.stack([i, i + 1, i + nx + 1, i + nx], 1).tolist(), m, True); G.clear(); return o
def ladang(jn, hx, hy, sd):   # sawah bertingkat atau padang rumput, tanpa air
    def f(X, Y):
        R = np.hypot((X - hx) / 9.5, (Y - hy) / 6.2); T = (Y - hy + 7) * .2 + derau(X * .07, Y * .06, sd, 3) * .75
        if jn == 'sawah': g = T - np.floor(T); Z = .42 + (np.floor(T) + sm((g - .9) / .1)) * .62 + .16 * np.exp(-((g - .93) / .05) ** 2)
        else: Z = .42 + T * .3 + derau(X * .3, Y * .3, sd + 2, 4) * .13
        k = sm((1.2 - R) / .3); Z = Z * (1 - k) + .42 * k; return np.minimum(Z, .42 + np.maximum(0, (Y - hy) * .05) + .5 * (R > 1.2))
    bidang(-70, 70, -24, 90, 520, 460, f, 'lumpur' if jn == 'sawah' else 'tanah')
    v, q = [], []
    for i in range(13):
        a = random.random() * 6.28; l = random.uniform(.32, .62) * (1.15 if jn == 'sawah' else .8); c, e = math.cos(a), math.sin(a); o = Vector((c * .07, e * .07, 0)); b = len(v); w = Vector((-e, c, 0)) * .022
        for u in (0, .5, 1): p = o + Vector((c * l * .5 * u * u, e * l * .5 * u * u, l * (u - .22 * u * u))); v += [p - w * (1.05 - u), p + w * (1.05 - u)]
        q += [(b, b + 1, b + 3, b + 2), (b + 2, b + 3, b + 5, b + 4)]
    o = mesh(v, q, 'padi' if jn == 'sawah' else 'rumput'); me = o.data; bpy.data.objects.remove(o); G.clear(); L = []
    for y0, y1, d, s in ((-20, -6, .3, 1), (-6, 14, .46, 1.35), (14, 48, .95, 2.5)):
        for y in np.arange(y0, y1, d):
            l = (y + 25) * .42 + 2
            for x in np.arange(-l, l, d): L.append((x + random.uniform(-.3, .3) * d, y + random.uniform(-.2, .2) * d, s))
    L = np.array(L); Z = f(L[:, 0], L[:, 1]); T = (L[:, 1] - hy + 7) * .2 + derau(L[:, 0] * .07, L[:, 1] * .06, sd, 3) * .75; g = T - np.floor(T); R = np.hypot((L[:, 0] - hx) / 9.5, (L[:, 1] - hy) / 6.2); ok = (R > 1.02) & ((g < .84) if jn == 'sawah' else (derau(L[:, 0] * .4, L[:, 1] * .4, 21, 3) > -.25))
    for (x, y, s), z in zip(L[ok], Z[ok]): o = bpy.data.objects.new('r', me); S.collection.objects.link(o); o.location = (x, y, z - .02); o.rotation_euler[2] = random.random() * 6.28; o.scale = (s * random.uniform(.85, 1.2),) * 3
    return f
sm = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
def darat(el, sd=1):
    def f(X, Y): d = np.min([np.hypot((X - a) / c, (Y - b) / e) for a, b, c, e in el], 0) + derau(X * .16, Y * .2, sd) * .09; return -1.2 + 1.72 * sm((1.12 - d) / .2) + derau(X * .5, Y * .5, sd + 1, 3) * .05 * (d < 1)
    bidang(-45, 45, -24, 70, 260, 320, f, c_('#e6d3a8', .95, '#d6bf90') if el[0][3] == 9 else 'tanah'); return f
def gunung(L):   # (jenis, x, y, tinggi, lebar)
    def f(X, Y):
        Z = np.full_like(X, -6.)
        for j, x, y, h, w in L:
            r = np.hypot(X - x, (Y - y) * .9) / w
            if j == 'api': z = h * np.exp(-1.9 * r) * (1 + .09 * derau(X * .06, Y * .06, 5)); z = np.minimum(z, h * .86 + .03 * h * derau(X * .2, Y * .2, 4)) * (1 + .13 * derau(np.arctan2(Y - y, X - x) * 6, r, 9, 3))
            elif j == 'punggung': z = h * np.exp(-((Y - y) / (w * .28)) ** 2) * (.62 + .42 * derau(X * .016, Y * .01 + 3, int(x + 50 + h), 6)) * sm((w - np.abs(X - x)) / (w * .35))
            elif j == 'tebing': z = h * sm((1.15 - r + .13 * derau(X * .02, Y * .02, 8)) / .32) * (.86 + .15 * derau(X * .03, Y * .03, 6))
            else: z = h * np.exp(-(r * 1.25) ** 4) * (1 + .22 * derau(X * .09, Y * .09, 3))
            Z = np.maximum(Z, z - 2)
        return Z
    bidang(-330, 330, 62, 560, 420, 300, f, 'gunung')
PO = {}
def bentuk(k):   # satu mesh per jenis, lalu disalin
    if k in PO and PO[k].name in bpy.data.meshes: return PO[k]
    if k == 'daun':
        v, f = [], []
        for _ in range(26):
            a = random.random() * 6.28; r = random.random() ** .5 * 1.5; c = Vector((r * math.cos(a), r * math.sin(a), 3.1 + random.uniform(-.8, 1.3) * (1.3 - r * .5))); s = random.uniform(.55, .95); b = len(v)
            for i in range(5):
                for j in range(8): t, p = pi * i / 4, 2 * pi * j / 8; v.append(c + Vector((math.sin(t) * math.cos(p), math.sin(t) * math.sin(p), math.cos(t) * .75)) * s * random.uniform(.8, 1.2))
            f += [(b + i * 8 + j, b + i * 8 + (j + 1) % 8, b + (i + 1) * 8 + (j + 1) % 8, b + (i + 1) * 8 + j) for i in range(4) for j in range(8)]
        o = mesh(v, f, 'daun', True); T = [batang((0, 0, -.5), (0, 0, 2.8), .2, 'kayu', .1, 7)]
    elif k == 'pinus':
        v, f = [], []
        for i in range(9):
            z = 1 + i * .62; r = 1.35 * (1 - i / 9.6); b = len(v); v += [((r * (1 if j % 2 else .62)) * math.cos(j * pi / 9), (r * (1 if j % 2 else .62)) * math.sin(j * pi / 9), z - (.3 if j % 2 else 0)) for j in range(18)] + [(0, 0, z + 1)]; f += [(b + j, b + (j + 1) % 18, b + 18) for j in range(18)]
        o = mesh(v, f, 'pinus'); T = [batang((0, 0, -.5), (0, 0, 2), .14, 'kayu', n=7)]
    else:
        v, f = [], []; q = Vector((.9, 0, 7))
        for i in range(17):
            a = i * 2.4; el = .75 - i * .075; b = len(v); p = q.copy(); w = Vector((-math.sin(a), math.cos(a), 0))
            for j in range(9): u = j / 8; e = el - u * 1.75; b2 = .34 * math.sin(pi * min(1, u * .9 + .1)); v += [p + w * b2 - Vector((0, 0, b2 * .7)), p, p - w * b2 - Vector((0, 0, b2 * .7))]; p = p + Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) * .37
            f += [(b + j * 3 + s, b + j * 3 + s + 1, b + j * 3 + s + 4, b + j * 3 + s + 3) for j in range(8) for s in (0, 1)]
        o = mesh(v, f, 'nyiur'); T = []; pr = Vector((0, 0, -.5))
        for j in range(1, 8): u = j / 7; n = Vector((.9 * u * u, 0, -.5 + 7.5 * u)); T.append(batang(pr, n, .17 - .07 * u, 'kayu', n=8)); pr = n
    bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in [o] + T]; bpy.context.view_layer.objects.active = o; bpy.ops.object.join(); PO[k] = o.data; bpy.data.objects.remove(o); G.clear(); return PO[k]
def pohon(k, x, y, s=1, z=.3): o = bpy.data.objects.new(k, bentuk(k)); S.collection.objects.link(o); o.location = (x, y, z); o.scale = (s * random.uniform(.9, 1.1), s * random.uniform(.9, 1.1), s); o.rotation_euler[2] = random.random() * 6.28
def hutan(k, n, f, x=(-32, 20), y=(12, 60), s=(1, 1.7), jauh=()):
    for _ in range(n * 6):
        if n <= 0: break
        a, b = random.uniform(*x), random.uniform(*y); z = float(f(np.array([[a]]), np.array([[b]]))[0, 0])
        if z > .25 and all(math.hypot(a - p, b - q) > r for p, q, r in jauh): pohon(random.choice(k), a, b, random.uniform(*s), z - .1); n -= 1
# rumah, letak(x,y,putar,skala), daratan, gunung, pohon
RM = (-4.6, 3); L0 = [(-9, 6, 15, 7.5), (-26, 30, 22, 24)]
DB = {
 'jawa': (joglo, (-4.6, 3, 24, .84), L0, [('api', 34, 300, 118, 120), ('api', -120, 420, 92, 130), ('punggung', 0, 150, 13, 330)], ['nyiur', 'daun', 'daun']),
 'bali': (bali, (-4.8, 2.5, 14, .92), [(-4.8, 2.5, 3.9, 3.4), (1.7, 9, 3.6, 3), (-40, 60, 26, 16)], [('punggung', -60, 210, 62, 260), ('api', 120, 330, 96, 130), ('punggung', 120, 160, 24, 200)], ['pinus', 'daun']),
 'sunda': (julang, (-4.6, 3, 30, .92), L0, [('bukit', -70, 130, 30, 80), ('bukit', 60, 170, 36, 95), ('api', 10, 380, 100, 150), ('bukit', 170, 140, 26, 90)], ['daun', 'nyiur', 'daun']),
 'batak': (bolon, (-4.7, 3.4, -38, .84), [(-9, 6, 14, 7), (-34, 22, 16, 13)], [('tebing', 60, 330, 58, 150), ('tebing', -190, 400, 82, 170), ('punggung', 210, 240, 46, 150), ('punggung', 0, 500, 96, 330)], ['pinus', 'pinus', 'daun']),
 'aceh': (rumoh, (-5, 3.6, 26, .84), L0, [('punggung', -90, 260, 44, 220), ('api', 130, 420, 90, 140)], ['nyiur', 'nyiur', 'daun']),
 'papua': (kariwari, (-4.6, 4, 12, .82), [(-30, 24, 17, 14), (18, 54, 12, 8)], [('bukit', -90, 130, 24, 70), ('bukit', 20, 160, 20, 60), ('bukit', 110, 140, 28, 70), ('punggung', 0, 380, 104, 330)], ['nyiur', 'daun']),
 'betawi': (kebaya, (-4.8, 3.4, 22, .86), L0, [('punggung', 0, 130, 8, 330), ('api', 90, 520, 96, 150)], ['daun', 'nyiur', 'daun']),
 'dayak': (betang, (-6.4, 6, 24, .84), [(-10, 9, 20, 8), (-26, 34, 26, 24), (24, 44, 14, 9)], [('punggung', 0, 150, 15, 330), ('bukit', 70, 260, 44, 80), ('punggung', -100, 360, 60, 240)], ['daun', 'daun', 'daun', 'nyiur']),
 'minahasa': (walewangko, (-4.8, 3.6, 26, .84), L0, [('api', 40, 250, 92, 95), ('api', -90, 360, 108, 125), ('punggung', 0, 140, 12, 330)], ['nyiur', 'daun']),
 'bugis': (saoraja, (-4.8, 3.6, -34, .84), L0, [('punggung', -40, 300, 38, 250), ('punggung', 160, 420, 70, 220)], ['nyiur', 'nyiur', 'daun']),
 'toraja': (tongkonan, (-4.6, 3.6, -36, .84), L0, [('bukit', -60, 150, 44, 42), ('bukit', 22, 190, 58, 40), ('bukit', 78, 170, 46, 36), ('bukit', 130, 230, 66, 50), ('punggung', 0, 420, 92, 330)], ['daun', 'nyiur', 'daun']),
 'melayu': (selaso, (-4.8, 3.4, 22, .86), L0, [('punggung', 0, 140, 9, 330), ('punggung', -60, 420, 30, 300)], ['nyiur', 'daun', 'nyiur']),
 'dani': (honai, (-4.4, 2.6, 8, .92), L0, [('punggung', -40, 230, 78, 300), ('punggung', 60, 430, 150, 330), ('bukit', 120, 150, 30, 70)], ['daun', 'pinus'])}
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ciri.py'), encoding='utf8').read(), 'ciri.py', 'exec'))
LAUT = []
def air():
    m = bpy.data.materials.new('air'); m.use_nodes = True; m.node_tree.nodes.clear(); L = m.node_tree.links; b = nod(m, 'ShaderNodeBsdfPrincipled', {'Base Color': rgb('#17343c'), 'Roughness': .045, 'IOR': 1.45, 'Specular IOR Level': .9}); LAUT.append(b); tc = nod(m, 'ShaderNodeNewGeometry'); mp = nod(m, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.32, 1.5, 1); L.new(tc.outputs['Position'], mp.inputs[0]); n = nod(m, 'ShaderNodeTexNoise', {'Scale': 1.1, 'Detail': 4}); L.new(mp.outputs[0], n.inputs['Vector']); bp = nod(m, 'ShaderNodeBump', {'Strength': .11, 'Distance': .16}); L.new(n.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal']); kabut(m, b); mesh([(-900, -60, 0), (900, -60, 0), (900, 900, 0), (-900, 900, 0)], [(0, 1, 2, 3)], m); G.clear()
AWN = [0]
def langit(): 
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes.clear(); L = w.node_tree.links; tc = nod(w, 'ShaderNodeTexCoord'); sp = nod(w, 'ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sp.inputs[0]); mr = nod(w, 'ShaderNodeMapRange', {'From Min': -.02, 'From Max': .5}, interpolation_type='SMOOTHERSTEP'); L.new(sp.outputs['Z'], mr.inputs[0]); mx = nod(w, 'ShaderNodeMix', data_type='RGBA'); L.new(mr.outputs[0], mx.inputs[0])
    vm = nod(w, 'ShaderNodeVectorMath', operation='DOT_PRODUCT'); L.new(tc.outputs['Generated'], vm.inputs[0]); pw = nod(w, 'ShaderNodeMath', {1: 26}, operation='POWER'); mxx = nod(w, 'ShaderNodeMath', {1: 0}, operation='MAXIMUM'); L.new(vm.outputs['Value'], mxx.inputs[0]); L.new(mxx.outputs[0], pw.inputs[0]); gl = nod(w, 'ShaderNodeMix', data_type='RGBA', blend_type='ADD'); L.new(pw.outputs[0], gl.inputs[0]); L.new(mx.outputs[2], gl.inputs[6])
    aw = nod(w, 'ShaderNodeTexNoise', {'Scale': 3.2, 'Detail': 7, 'Roughness': .56}); mp = nod(w, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 4.4); L.new(tc.outputs['Generated'], mp.inputs[0]); L.new(mp.outputs[0], aw.inputs['Vector']); ar = nod(w, 'ShaderNodeMapRange', {'From Min': .5, 'From Max': .78, 'To Max': .62}); L.new(aw.outputs[0], ar.inputs[0]); mp.inputs['Location'].default_value = (AWN[0] * 1.7, AWN[0] * .9, AWN[0] * .37); am = nod(w, 'ShaderNodeMix', data_type='RGBA'); L.new(ar.outputs[0], am.inputs[0]); L.new(gl.outputs[2], am.inputs[6])
    vo = nod(w, 'ShaderNodeTexVoronoi', {'Scale': 135}); L.new(tc.outputs['Generated'], vo.inputs['Vector']); st = nod(w, 'ShaderNodeMapRange', {'From Min': .075, 'From Max': .02, 'To Max': 0}); L.new(vo.outputs['Distance'], st.inputs[0]); sc = nod(w, 'ShaderNodeSeparateColor'); L.new(vo.outputs['Color'], sc.inputs[0]); ml = nod(w, 'ShaderNodeMath', operation='MULTIPLY'); pw2 = nod(w, 'ShaderNodeMath', {1: 3}, operation='POWER'); L.new(sc.outputs[0], pw2.inputs[0]); L.new(st.outputs[0], ml.inputs[0]); L.new(pw2.outputs[0], ml.inputs[1]); ad = nod(w, 'ShaderNodeMix', data_type='RGBA', blend_type='ADD'); ad.inputs[0].default_value = 1; L.new(am.outputs[2], ad.inputs[6]); cb = nod(w, 'ShaderNodeCombineColor'); [L.new(ml.outputs[0], cb.inputs[i]) for i in range(3)]; L.new(cb.outputs[0], ad.inputs[7]); bg = nod(w, 'ShaderNodeBackground'); L.new(ad.outputs[2], bg.inputs[0]); o = nod(w, 'ShaderNodeOutputWorld'); L.new(bg.outputs[0], o.inputs[0])
    return dict(mx=mx, vm=vm, gl=gl, am=am, st=st, bg=bg)
def arah(az, el): a, e = math.radians(az), math.radians(el); return Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))
for bd in BUD:
    bersih(); PO.clear(); fn, (x, y, r, s), el, gn, ph = DB[bd]; tn = TNH.get(bd); KH = KHAS[bd]; KPD[0] = KH[4]; AWN[0] = KH[5]; el = ([(-9, 9, 30, 9)] if bd == 'bugis' else list(el)) + ([TEPI[bd]] if bd in TEPI else []); f = tanah(tn, x, y) if tn else darat(el, 3); gunung(gn); puncak([(-55, 330, 108, 95), (30, 380, 140, 120), (120, 340, 100, 90), (-140, 380, 120, 110)], 66, 'gunung') if bd == 'dani' else None; karst([(-34, 105, 40, 12), (-15, 120, 56, 13), (-1, 135, 38, 11), (14, 110, 46, 12), (34, 125, 60, 15), (-58, 130, 52, 17)]) if bd == 'toraja' else None; None if tn else air(); G.clear(); LAUT and bd == 'bugis' and setattr(LAUT[-1].inputs['Base Color'], 'default_value', rgb('#0f7f8f')); mesh([(-900, 60, -.5), (900, 60, -.5), (900, 900, -.5), (-900, 900, -.5)], [(0, 1, 2, 3)], 'gunung') if tn else None; G.clear(); fn(); taruh(x, y, r, s, .1 if bd == 'papua' else .42)
    if bd == 'bali':
        hutan(ph, 70, f, (-64, -12), (44, 76), (1.6, 2.6)); [pohon('daun', a, b, .34, .2) for a, b in ((-7.8, 3), (-7, .6), (-2.6, 4.6), (4.2, 9.6), (-.6, 8.4))]
    elif bd in ('betawi', 'bugis', 'sunda', 'minahasa', 'dani'): hutan(ph, {'betawi': 26, 'bugis': 11, 'sunda': 24, 'minahasa': 26, 'dani': 22}[bd], f, ((-34, 26), (4, 26))[bd in ('bugis', 'betawi')], (13, 40 if bd != 'bugis' else 17), jauh=[(x, y, 11), (-3, 46, 0)])
    else: hutan(ph, 44 if tn else 85, f, *(((-40, 40), (22, 85)) if tn else ()), jauh=[(x, y, 10.5)] + ([(9, 24, 9)] if tn else [])); [pohon(ph[0], x + a, y + b, c, .3) for a, b, c in ((-7.6, 6.5, 1.25), (5.2, 8.4, 1.05)) if bd not in ('bugis', 'betawi', 'jawa', 'aceh', 'melayu')]
    if bd == 'batak':   # deretan rumah, seperti di kampungnya
        for a, b, c in ((-15.5, 17, .62), (-6.5, 22, .55)): fn(); taruh(a, b, r, c, .42)
    if bd == 'papua': fn(); taruh(6.5, 34, 30, .5, .1)
    G.clear(); ciri(bd, f); p2 = bpy.data.lights.new('q', 'POINT'); q2 = bpy.data.objects.new('q', p2); S.collection.objects.link(q2); q2.location = (-1.4, -18.2, 3.6); p2.color = rgb('#ffc890')[:3]; p2.shadow_soft_size = .8
    N = langit(); su = bpy.data.lights.new('s', 'SUN'); so = bpy.data.objects.new('s', su); S.collection.objects.link(so); pt = bpy.data.lights.new('p', 'POINT'); po = bpy.data.objects.new('p', pt); S.collection.objects.link(po); po.location = (x + 1.2, y - 5.2, 2.6); pt.color = rgb('#ffb060')[:3]; pt.shadow_soft_size = .6
    c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); S.collection.objects.link(co); S.camera = co; co.location = (0, -25, 3.1); co.rotation_euler = (pi / 2, 0, 0); c.sensor_fit = 'HORIZONTAL'; c.lens = 50; c.clip_end = 2000; c.shift_y = -.02
    for w in WKT:
        at, ck, kb, wc, ku, (az, e), ls, lm, bt = W[w]; kd = KH[3] * {'pagi': .8, 'siang': 1, 'sore': .4, 'malam': .1}[w]; at, ck, kb = ['#%02x%02x%02x' % tuple(round(int(a[i:i + 2], 16) * (1 - kd) + int(b[i:i + 2], 16) * kd) for i in (1, 3, 5)) for a, b in zip((at, ck, kb), KH)]; N['mx'].inputs[6].default_value = rgb(ck); N['mx'].inputs[7].default_value = rgb(at); d = arah(az, e); N['vm'].inputs[1].default_value = arah(az * (.32 if w in ('sore', 'pagi') else 1), e * .7); N['gl'].inputs[7].default_value = tuple(v * {'pagi': .5, 'siang': .1, 'sore': .75, 'malam': .1}[w] for v in rgb(wc)[:3]) + (1,); N['am'].inputs[7].default_value = rgb({'pagi': '#fff0e2', 'siang': '#ffffff', 'sore': '#ff9f86', 'malam': '#2c4270'}[w]); N['st'].inputs['To Max'].default_value = 2.6 * bt; N['bg'].inputs[1].default_value = ls
        for k in KB: k.inputs[0].default_value = rgb(kb); k.inputs[1].default_value = .95
        for b in LP: b.inputs['Emission Strength'].default_value = lm * .32
        pt.energy = lm * 26; p2.energy = {'pagi': 14, 'siang': 0, 'sore': 45, 'malam': 230}[w]; su.energy = ku; su.color = rgb(wc)[:3]; su.angle = .03; sd = Vector((d.x, -abs(d.y) - .25, d.z)); so.rotation_euler = sd.to_track_quat('Z', 'Y').to_euler(); S.render.filepath = os.path.abspath(f'{OUT}/{bd}-{w}.png'); bpy.ops.render.render(write_still=True); print('JADI', bd, w, flush=True)
