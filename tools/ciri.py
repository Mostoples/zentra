# Ciri tiap tempat untuk tools/suasana.py: orang berbaju adat, benda budaya, dan bentang alam. Dijalankan di ruang nama suasana.py.
def c_(h, r=.75, c2=None, sk=6): return mat('c' + h + str(r), h, r, c2, sk, None, .1)
def motif(k):
    n = 'motif-' + k
    if n in M: return M[n]
    m = bpy.data.materials.new(n); m.use_nodes = True; m.node_tree.nodes.clear(); b = nod(m, 'ShaderNodeBsdfPrincipled', {'Roughness': .8}); t = nod(m, 'ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.abspath(f'assets-src/suasana/motif/{k}.png'), check_existing=True); uv = nod(m, 'ShaderNodeUVMap'); m.node_tree.links.new(uv.outputs[0], t.inputs[0]); m.node_tree.links.new(t.outputs[0], b.inputs['Base Color']); kabut(m, b); M[n] = m; return m
def muv(v, f, uv, m, halus=True, tebal=0):
    o = mesh(v, f, m, halus, tebal); l = o.data.uv_layers.new(name='UVMap'); idx = [i for p in f for i in p]; l.data.foreach_set('uv', [c for i in idx for c in uv[i]]); return o
def lathe(prof, m, x=0, y=0, ex=1, ey=1, n=28, ul=(3, 2), halus=True):
    v, uv = [], []; w = ul[0]
    for r, z in prof:
        for i in range(n + 1): a = i * 2 * pi / n; v.append((x + r * ex * math.sin(a), y + r * ey * math.cos(a), z)); uv.append((i / n * w, z * ul[1]))
    k = n + 1; return muv(v, [(j * k + i, (j + 1) * k + i, (j + 1) * k + i + 1, j * k + i + 1) for j in range(len(prof) - 1) for i in range(n)], uv, m, halus)
def bola(p, r, m, sk=(1, 1, 1), n=18): o = lathe([(r * math.sin(pi * i / 10) + 1e-4, -r * math.cos(pi * i / 10) * sk[2]) for i in range(11)], m, 0, 0, sk[0], sk[1], n); o.location = p; return o
def kain(a, b, c, d, m, ul=(2, 1), n=10, gel=.06):   # kain di antara empat titik (kiri atas, kanan atas, kanan bawah, kiri bawah), sedikit bergelombang
    a, b, c, d = map(Vector, (a, b, c, d)); v, uv = [], []; nr = (b - a).cross(d - a).normalized()
    for j in range(n + 1):
        for i in range(n + 1): s, t = i / n, j / n; v.append(a.lerp(b, s).lerp(d.lerp(c, s), t) + nr * gel * math.sin(s * 9 + t * 2) * t); uv.append((s * ul[0], (1 - t) * ul[1]))
    k = n + 1; return muv(v, [(j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i) for j in range(n) for i in range(n)], uv, m, True, .012)
def bulu(a, b, w, m): a, b = Vector(a), Vector(b); s = Vector((0, 1, 0)).cross(b - a).normalized() * w; return mesh([a, a.lerp(b, .55) + s, b, a.lerp(b, .55) - s], [(0, 1, 2, 3)], m, False, .01)
def kipas(p, n, l, w, ms, bk=1.1, y=.02): [bulu((p[0], p[1], p[2]), (p[0] + l * math.sin(t), p[1] + y, p[2] + l * math.cos(t)), w, ms[i % len(ms)]) for i, t in enumerate(np.linspace(-bk, bk, n))]
KUL = '#ad7650'; RBT = '#17110f'
def orang(x, y, rot, z, bd, s=1.12, pr=0, baju='#5a3a22', bawah=None, kp='', tg=None, pjg=1, slp=None, kul=KUL, ext=None, duduk=0):
    """pr=1 perempuan; tg = titik tangan kiri & kanan; ext(H) menambah benda; duduk menurunkan badan"""
    bw = bawah if bawah is not None else motif(bd); bj = c_(baju) if isinstance(baju, str) else baju; kl = c_(kul, .55); rb = c_(RBT, .6); d = -.52 if duduk else 0
    if duduk: lathe([(.02, .06), (.3, .08), (.31, .2), (.2, .38), (.165, .45)], bw, 0, -.06, 1, 1.15, ul=(4, 2.4))
    elif pr: lathe([(.15, .05), (.175, .3), (.205, .62), (.2, .8), (.165, .98)], bw, ey=.82, ul=(3, 2.4)); [bola((a, -.1, .04), .06, kl, (.8, 1.7, .6)) for a in (-.07, .07)]
    else: [batang((a, 0, .03), (a, 0, .7), .062, bj, .085, 12) for a in (-.095, .095)]; [bola((a, -.05, .04), .065, kl, (.8, 1.7, .6)) for a in (-.1, .1)]; lathe([(.205, .5), (.215, .7), (.2, .85), (.17, .98)], bw, ey=.85, ul=(3, 2.4))
    lathe([(.168, .93 + d), (.15, 1.06 + d), (.185, 1.26 + d), (.185, 1.36 + d), (.12, 1.44 + d), (.05, 1.47 + d)], bj, ey=.72); lathe([(.172, .93 + d), (.17, 1.0 + d)], c_('#c9962f', .4) if slp is None else slp, ey=.78)
    batang((0, 0, 1.42 + d), (0, 0, 1.54 + d), .05, kl); bola((0, 0, 1.63 + d), .128, kl, (.9, .98, 1.14)); bola((0, .028, 1.665 + d), .134, rb, (.95, .95, 1.04)); [bola((a, -.118, 1.63 + d), .0135, rb) for a in (-.044, .044)]; bola((0, -.128, 1.603 + d), .014, kl); batang((-.025, -.121, 1.565 + d), (.025, -.121, 1.565 + d), .005, c_('#7a2f28'), n=6)
    tg = tg or ((-.27, -.06, .86), (.27, -.06, .86))
    for sg, h in zip((-1, 1), tg):
        a = Vector((sg * .185, 0, 1.36 + d)); h = Vector(h) + Vector((0, 0, d)); e = (a + h) / 2; k = max(.02, .27 ** 2 - ((h - a).length / 2) ** 2) ** .5; e += (Vector((sg * .7, .25, -.55)).normalized()) * k; bola(a, .066, bj); batang(a, e, .062, bj, .05, 12); bola(e, .05, bj if pjg else kl); batang(e, h, .05 if pjg else .042, bj if pjg else kl, .04 if pjg else .034, 12); bola(h, .046, kl)
    H = 1.66 + d; mas = c_('#d9a53a', .35)
    if kp == 'blangkon': lathe([(.137, H - .02), (.147, H + .04), (.13, H + .11), (.07, H + .15), (.01, H + .155)], motif(bd), 0, .015, ul=(3, 5)); bola((0, .15, H), .045, motif(bd))
    if kp == 'sanggul': bola((0, .13, H + .01), .085, rb, (1.3, .8, 1)); [bola((a, .06, H + .09), .02, c_('#fff4d8')) for a in (-.09, -.05, .05, .09)]; bulu((.05, .1, H + .08), (.1, .1, H + .24), .02, mas)
    if kp == 'udeng': lathe([(.138, H + .01), (.15, H + .07), (.125, H + .1)], c_('#f3efe6'), 0, .01); kain((-.02, -.13, H + .22), (.07, -.11, H + .2), (.04, -.14, H + .05), (-.04, -.14, H + .05), c_('#f3efe6'), gel=0)
    if kp == 'gebogan':
        lathe([(.17, H + .13), (.2, H + .15), (.19, H + .18)], mas); warna = ['#d8402c', '#f0b429', '#7fae3a', '#e8762c', '#f4e6c8']
        for j in range(6): rr = .165 - j * .02; [bola((rr * math.sin(a + j * .4), rr * math.cos(a + j * .4), H + .22 + j * .09), .05 - j * .003, c_(warna[(j + i) % 5], .4)) for i, a in enumerate(np.linspace(0, 2 * pi, 10 - j)[:-1])]
        kipas((0, 0, H + .72), 7, .2, .025, [c_('#f3e2a4'), c_('#c9d98a')], 1.2)
    if kp == 'sortali': lathe([(.137, H + .01), (.14, H + .065)], c_('#a81e1e'), 0, .015); lathe([(.139, H + .025), (.142, H + .045)], mas, 0, .015); [bola((a, -.12, H + .04), .014, mas) for a in (-.06, 0, .06)]
    if kp == 'meukeutop': [lathe([(r0, H + a), (r0 + .012, H + (a + b) / 2), (r1, H + b)], c_(w), 0, .01, n=12) for r0, r1, a, b, w in ((.14, .14, 0, .06, '#c22a22'), (.14, .13, .06, .11, '#e3b53a'), (.13, .115, .11, .16, '#2c7a4a'), (.115, .08, .16, .21, '#c22a22'), (.08, .01, .21, .24, '#e3b53a'))]; bulu((0, -.02, H + .22), (0, 0, H + .36), .03, mas)
    if kp in ('kerudung', 'kerudung2'): w = c_(slpw(slp)); lathe([(.2, H - .27), (.15, H - .14), (.147, H), (.13, H + .09), (.07, H + .145), (.01, H + .155)], w, 0, .045); (lathe([(.14, H + .08), (.146, H + .12)], mas, 0, .03), kipas((0, -.06, H + .1), 7, .13, .018, [mas], .9)) if kp == 'kerudung2' else None
    if kp == 'cendrawasih': lathe([(.137, H + .01), (.143, H + .07)], c_('#7a4b2a'), 0, .015); kipas((0, .02, H + .04), 15, .34, .03, [c_('#f0c23a'), c_('#d8402c'), c_('#f7ead0')], 1.35); kipas((0, .05, H + .04), 9, .46, .02, [c_('#f3a92c')], .8)
    if kp == 'enggang': lathe([(.137, H + .01), (.143, H + .06)], motif(bd), 0, .015, ul=(4, 9)); kipas((0, .06, H + .04), 7, .52, .035, [c_('#f6f1e4'), c_('#1b1b1d')], .62); bulu((0, .04, H + .04), (0, .1, H + .66), .03, c_('#f6f1e4'))
    if kp == 'kabasaran': lathe([(.139, H), (.15, H + .06), (.1, H + .13), (.02, H + .15)], c_('#b01f1c'), 0, .01); kipas((0, .02, H + .1), 11, .3, .028, [c_('#1b1b1d'), c_('#c22a22'), c_('#e6b23a')], 1.0); bola((0, -.15, H + .06), .035, c_('#e8dcc0'), (.6, 1.7, .7))
    if kp == 'recca': lathe([(.137, H + .02), (.136, H + .17), (.02, H + .18)], c_('#1a1718'), 0, .01); lathe([(.139, H + .02), (.14, H + .1)], mas, 0, .01)
    if kp == 'simpolong': bola((0, .16, H + .05), .075, rb); lathe([(.13, H + .09), (.136, H + .115)], mas, 0, .03); kipas((0, .06, H + .1), 5, .15, .022, [mas], .8)
    if kp == 'tanduk': lathe([(.137, H + .01), (.143, H + .06)], c_('#a81e1e'), 0, .015); [batang((sg * a * .19, -.02 + .01 * a, H + .06 + a * a * .2), (sg * (a + .34) * .19, -.02, H + .06 + (a + .34) ** 2 * .2), .024 * (1.2 - a * .8), mas, .024 * (.9 - a * .8) + .002, 8) for sg in (-1, 1) for a in (.2, .5, .8, 1.1)]
    if kp == 'tanjak': lathe([(.137, H - .01), (.148, H + .06), (.1, H + .12), (.02, H + .14)], motif(bd), 0, .01, ul=(3, 5)); mesh([(-.14, 0, H + .03), (.12, -.04, H + .06), (.19, .02, H + .33), (.02, .03, H + .14)], [(0, 1, 2, 3)], motif(bd), False, .03)
    if kp == 'dani': lathe([(.137, H + .02), (.142, H + .06)], c_('#c9a26a'), 0, .015); kipas((0, .02, H + .05), 9, .22, .03, [c_('#f3ead6'), c_('#2a221e')], 1.0)
    if kp == 'caping': lathe([(.36, H + .03), (.2, H + .13), (.02, H + .24)], 'bambu', 0, 0)
    if ext: ext(H)
    taruh(x, y, rot, s, z)
SLW = '#1f6a52'
def slpw(s): return SLW
def selempang(w, sg=1): o = kain((-.21 * sg, -.15, 1.42), (-.09 * sg, -.155, 1.45), (.2 * sg, -.16, .98), (.09 * sg, -.16, .94), w, (1, 3), gel=0); kain((-.2 * sg, .13, 1.42), (-.09 * sg, .13, 1.44), (-.12 * sg, .2, .7), (-.24 * sg, .2, .7), w, (1, 3), gel=.03); return o
# ---------- benda ----------
def tongkat(x, y, z0, z1, r=.03, m='bambu'): batang((x, y, z0), (x, y, z1), r, m, n=8)
def payung(x, y, z, h, r, m, rm='#d9a53a', tk=2): tongkat(x, y, z, z + h, .025, c_('#5a3a22')); [(lathe([(r * k, z + h - .26 * k + j * .3), (r * k * .6, z + h - .06 + j * .3), (.02, z + h + .06 + j * .3)], m, x, y, ul=(5, 2)), lathe([(r * k, z + h - .26 * k - .1 + j * .3), (r * k * 1.01, z + h - .25 * k + j * .3)], c_(rm), x, y)) for j, k in list(enumerate((1, .7, .45)))[:tk]]
def penjor(x, y, z, h, sg=1, n=16):
    p = [Vector((x + sg * (1.9 * (i / n) ** 4), y, z + h * math.sin(i / n * 1.85) * 1.0)) for i in range(n + 1)]
    for i in range(n): batang(p[i], p[i + 1], .05 * (1.1 - i / n), 'kuning', n=8); i > 3 and kipas(p[i], 5, .3, .035, [c_('#e9d58c'), c_('#b8c96a')], 1.5, .05)
    q = p[-1]; batang(q, q - Vector((0, 0, .9)), .012, 'kuning', n=5); [kipas(q - Vector((0, 0, .3 + k * .3)), 7, .24, .04, [c_('#f0dc96'), c_('#d8402c')], 2.4) for k in range(3)]; bola(q - Vector((0, 0, 1.1)), .11, c_('#f0dc96'))
def umbul(x, y, z, h, m, w=.55): tongkat(x, y, z, z + h, .035); kain((x + .03, y, z + h), (x + w, y, z + h - .25), (x + w * .8, y, z + h * .32), (x + .03, y, z + h * .25), m, (1, 4), gel=.09)
def perahu(L, B, T, m, naik=.6, x0=0, z0=0):
    v = []; N, K = 22, 8
    for i in range(N + 1):
        t = i / N * 2 - 1; w = B / 2 * (1 - abs(t) ** 2.6) + .02; k = naik * abs(t) ** 3
        for j in range(K + 1): a = pi * j / K; v.append((x0 + t * L / 2, -w * math.cos(a), z0 + T * .55 + k - T * math.sin(a) * (1 - .35 * abs(t) ** 3)))
    q = K + 1; mesh(v, [(i * q + j, i * q + j + 1, (i + 1) * q + j + 1, (i + 1) * q + j) for i in range(N) for j in range(K)], m, True, .06)
def pinisi():
    perahu(17, 4.4, 3, c_('#f1ece0'), 2.0); perahu(17.1, 4.55, .5, c_('#7a3f22'), 2.0, 0, 1.5); kotak(-3.6, 0, 1.6, 4.4, 2.6, 1.5, 'kayu'); kotak(-3.6, -1.35, 2.1, 3.6, .1, .5, 'kaca'); batang((7.6, 0, 3), (13, 0, 5.4), .13, 'kayu', .07); lay = c_('#f7f2e6', .85, '#e6dcc6')
    for x, h in ((3.2, 14.5), (-2.8, 12.5)): batang((x, 0, .5), (x, 0, h), .17, 'kayu', .08); batang((x - .1, 0, 2.6), (x - 5, 0, 3.1), .08, 'kayu'); batang((x - .1, 0, h * .66), (x - 4, 0, h * .84), .07, 'kayu'); kain((x - .15, 0, h * .65), (x - 4, 0, h * .83), (x - 4.9, 0, 3.2), (x - .15, 0, 2.7), lay, gel=.3); mesh([(x - .15, 0, h * .7), (x - .15, 0, h * .97), (x - 3.7, 0, h * .85)], [(0, 1, 2)], lay, False, .02)
    for a, b in ((12.8, 13.6), (10.6, 11.4), (8.6, 9.2)): mesh([(3.4, .05, b), (a, 0, 5.3 - (12.8 - a) * .42), (4.2 + (a - 8.6) * .7, .5, 4.2)], [(0, 1, 2)], lay, True, .02)
def masjid():
    pth = c_('#f1ede4', .7); htm = c_('#1b1d22', .35); kotak(0, 0, 0, 22, 9, 5.6, pth); kotak(0, -1.6, 0, 8, 9, 7.4, pth); [kotak(x, -4.56, .2, 1.5, .1, 3.6, 'kaca') for x in (-9, -6.6, 6.6, 9)]; [kotak(x, -6.16, .2, 1.6, .1, 4.4, 'kaca') for x in (-2.4, 0, 2.4)]
    kub = lambda x, y, z, r: (putar([(r * .82, z - r * .5), (r * .82, z)], pth, x, y, 24), putar([(r * a, z + r * b) for a, b in ((.82, 0), (1.02, .3), (1.0, .62), (.78, 1.0), (.42, 1.32), (.1, 1.56), (.02, 1.9))], htm, x, y, 28), bola((x, y, z + r * 1.95), r * .07, 'emas'))
    kub(0, -1.6, 8.6, 3); kub(-7.4, 0, 6.4, 2); kub(7.4, 0, 6.4, 2)
    for x in (-13, 13): putar([(1.1, 0), (.9, 9)], pth, x, -2, 8, False); putar([(1.25, 9), (1.25, 9.4)], pth, x, -2, 8, False); putar([(.8, 9.4), (.75, 11)], pth, x, -2, 8, False); kub(x, -2, 11.4, 1.05)
def candi(h=1):
    for x, k in ((0, 1), (-7.6, .72), (7.6, .72)):
        w = 5.6 * k; kotak(x, 0, 0, w * 1.25, w * 1.25, 1.2 * k, 'batu'); kotak(x, 0, 1.2 * k, w, w, 3 * k, 'batu'); kotak(x, -w * .52, 1.2 * k, w * .3, .5, 2.4 * k, 'gelap'); z = 4.2 * k
        for i in range(6):
            q = w * (1.08 - i * .165); t = 1.75 * k * (1 - i * .06); kotak(x, 0, z, q, q, t * .55, 'batu'); kotak(x, 0, z + t * .55, q * .86, q * .86, t * .45, 'batu'); [putar([(.32 * k, z + t * .55), (.3 * k, z + t), (.05, z + t * 1.7)], 'batu', x + a * q * .43, b * q * .43, 8) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]; z += t
        putar([(.8 * k, z), (.85 * k, z + .8 * k), (.4 * k, z + 1.6 * k), (.05, z + 3 * k)], 'batu', x, 0, 12)
def monas():
    m = c_('#ece9e2', .5); kotak(0, 0, 0, 13, 13, 1, m); putar([(3.2, 1), (3.0, 3), (6.6, 6.2), (6.9, 7.4), (2.4, 7.4)], m, n=4, halus=False); putar([(2.3, 7.4), (1.1, 22), (.8, 38)], m, n=4, halus=False); putar([(1.5, 38), (1.7, 39.2)], m, n=4, halus=False); lathe([(.6, 39.2), (1.25, 40.2), (1.1, 41.4), (.5, 42.8), (.02, 44)], c_('#f0b93a', .25))
def kota(n=26):
    R = random.Random(4); v, f = [], []
    for i in range(n):
        x, y, w, h = R.uniform(-75, 80), R.uniform(95, 175), R.uniform(6, 11), R.uniform(9, 34); kotak(x, y, -.5, w, w, h, c_(R.choice(['#8fa3b0', '#a9b4b8', '#7d8f9c', '#b9b3a6']), .5))
        for a in np.arange(-w / 2 + .8, w / 2 - .8, 1.5):
            for z in np.arange(2, h - 1.5, 2): 
                if R.random() < .5: b = len(v); v += [(x + a, y - w / 2 - .05, z), (x + a + .8, y - w / 2 - .05, z), (x + a + .8, y - w / 2 - .05, z + 1), (x + a, y - w / 2 - .05, z + 1)]; f.append((b, b + 1, b + 2, b + 3))
    mesh(v, f, 'kaca')
def ondel(x, y, z, rot, muka, baju, slp):
    lathe([(.5, .05), (.56, .5), (.52, 1.05)], motif('betawi'), ey=.85, ul=(5, 1.6)); lathe([(.53, 1.0), (.55, 1.5), (.46, 1.85), (.2, 1.98)], c_(baju), ey=.85); kain((-.5, -.42, 1.8), (-.28, -.45, 1.9), (.5, -.5, 1.1), (.26, -.52, .98), c_(slp), gel=0); lathe([(.55, 1.0), (.55, 1.12)], c_('#e6b23a', .4), ey=.88)
    for sg in (-1, 1): bola((sg * .47, 0, 1.68), .15, c_(baju)); batang((sg * .5, 0, 1.68), (sg * .62, -.1, 1.12), .11, c_(baju), .09, 12); bola((sg * .63, -.12, 1.06), .085, c_(muka, .5))
    bola((0, -.02, 2.22), .3, c_(muka, .45), (.92, .85, 1.12)); [bola((a, -.25, 2.28), .062, c_('#ffffff', .4), (1.3, .6, .8)) for a in (-.11, .11)]; [bola((a, -.29, 2.28), .028, c_('#111111', .4)) for a in (-.11, .11)]; [batang((a - .08, -.27, 2.39), (a + .08, -.27, 2.4), .016, c_('#111111'), n=6) for a in (-.11, .11)]; bola((0, -.29, 2.2), .035, c_(muka, .45)); bola((0, -.255, 2.08), .06, c_('#a3141a', .4), (1.5, .6, .5))
    lathe([(.29, 2.36), (.31, 2.48), (.2, 2.58)], c_('#e6b23a', .35), ey=.95); W2 = ['#e23a2e', '#f3c53a', '#2f9e5c', '#2f6fd0', '#f07ab0', '#ffffff']
    for i in range(22): a = i * 2.4; l = .42 + (i % 3) * .1; t = .12 + (i / 22) * .85; q = Vector((l * math.sin(t) * math.cos(a), l * math.sin(t) * math.sin(a) * .6, 2.52 + l * math.cos(t) * 1.15)); batang((0, 0, 2.5), q, .009, c_('#f3c53a'), n=5); [bola(Vector((0, 0, 2.5)).lerp(q, u), .032, c_(W2[(i + j) % 6]), n=8) for j, u in enumerate((.6, .8, 1))]
    taruh(x, y, rot, 1.02, z)
def kerbau(x, y, z, rot, s=1):
    a = c_('#3a3536', .8, '#59504e'); p = c_('#e9dccb', .7); bola((0, 0, 1.0), .52, a, (1.75, .85, .88)); bola((.62, 0, 1.12), .42, a, (1, .8, .9)); [batang((q, w, 0), (q, w, .85), .085, a, .13, 10) for q in (-.6, .62) for w in (-.24, .24)]; bola((1.12, 0, 1.18), .25, p, (1.35, .85, .95)); bola((1.42, 0, 1.06), .15, c_('#caa093'), (1, 1, .85)); [bola((1.2, w, 1.27), .03, c_('#111111')) for w in (-.2, .2)]; batang((-.88, 0, 1.2), (-1.0, 0, .5), .03, a, n=6)
    for sg in (-1, 1): q = [Vector((1.02 - .1 * t, sg * (.12 + .75 * math.sin(t * 1.5)), 1.36 + .1 * t + .55 * t ** 2.4)) for t in np.linspace(0, 1.15, 9)]; [batang(q[i], q[i + 1], .07 * (1 - i / 9), c_('#cfc3ae'), .07 * (1 - (i + 1) / 9) + .004, 8) for i in range(8)]; bola((.98, sg * .27, 1.2), .1, a, (.6, 1.5, .5))
    taruh(x, y, rot, s, z)
def babi(x, y, z, rot, s=.8): a = c_('#4a3a34', .8, '#7c655a'); bola((0, 0, .36), .24, a, (1.6, .85, .9)); bola((.4, 0, .4), .16, a, (1.2, .9, .95)); bola((.58, 0, .37), .06, c_('#b98a7c')); [batang((q, w, 0), (q, w, .3), .035, a, .05, 8) for q in (-.22, .22) for w in (-.1, .1)]; [bulu((.38, sg * .08, .52), (.36, sg * .12, .64), .04, a) for sg in (-1, 1)]; taruh(x, y, rot, s, z)
def enggang(s=1, sayap=0):   # burung enggang
    h, p, k = c_('#17181b', .5), c_('#f3eee2'), c_('#f0a527', .35); bola((0, 0, 0), .2, h, (1.7, .8, .85)); batang((.28, 0, .08), (.45, 0, .3), .07, c_('#e8d9b0'), .07, 10); bola((.48, 0, .34), .1, h); batang((.54, 0, .33), (.86, 0, .22), .05, k, .008, 8); batang((.46, 0, .43), (.7, 0, .42), .04, c_('#d8402c', .35), .025, 8); [bulu((-.3, 0, 0), (-1.0, a, -.08 + a * .2), .08, p) for a in (-.08, 0, .08)]
    if sayap: [mesh([(.18, sg * .1, .06), (-.22, sg * .1, .05), (-.5, sg * 1.1, .5), (-.1, sg * 1.25, .55), (.18, sg * .7, .32)], [(0, 1, 2, 3, 4)], h, False, .02) for sg in (-1, 1)]
def tameng(x, y, z, m, h=.95, w=.17): mesh([(x - w, y, z + h * .18), (x, y - .06, z), (x + w, y, z + h * .18), (x + w, y, z + h * .82), (x, y - .06, z + h), (x - w, y, z + h * .82)], [(0, 1, 4, 5), (1, 2, 3, 4)], c_('#7a1e18'), False, .03); kain((x - w * .8, y - .045, z + h * .78), (x + w * .8, y - .045, z + h * .78), (x + w * .8, y - .045, z + h * .22), (x - w * .8, y - .045, z + h * .22), m, (1, 2), gel=0)
def angklung(x, y, z):   # rak angklung
    [tongkat(x + a, y, z, z + 1.25, .03) for a in (-1.15, 1.15)]; batang((x - 1.2, y, z + 1.2), (x + 1.2, y, z + 1.2), .03, 'bambu', n=8); batang((x - 1.2, y, z + .35), (x + 1.2, y, z + .35), .03, 'bambu', n=8); b = c_('#d9b36a', .5, '#b98a42')
    for i in range(7): q = x - .95 + i * .32; h = .72 - i * .055; [(batang((q + d, y - .03, z + .42), (q + d, y - .03, z + .42 + h * k), .036, b, n=10)) for d, k in ((-.07, 1), (.07, .72))]; [tongkat(q + d, y, z + .35, z + 1.2, .009, b) for d in (-.13, 0, .13)]
def asap(x, y, z, n=8, s=.5):
    m = M.get('asap')
    if not m: m = bpy.data.materials.new('asap'); m.use_nodes = True; m.node_tree.nodes.clear(); L = m.node_tree.links; e = nod(m, 'ShaderNodeEmission'); t = nod(m, 'ShaderNodeBsdfTransparent'); lw = nod(m, 'ShaderNodeLayerWeight', {'Blend': .35}); mr = nod(m, 'ShaderNodeMapRange', {'From Min': 0, 'From Max': .8, 'To Min': .3, 'To Max': 0}); mx = nod(m, 'ShaderNodeMixShader'); o = nod(m, 'ShaderNodeOutputMaterial'); L.new(lw.outputs['Facing'], mr.inputs[0]); L.new(mr.outputs[0], mx.inputs[0]); L.new(t.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0]); KB.append(e); M['asap'] = m
    for i in range(n): bola((x + .12 * i * i * .35, y, z + i * s * 1.05), s * (.5 + i * .2), m)
    G.clear()
def dermaga(x0, x1, y, z=.38):   # titian kayu di atas air
    for a in np.arange(x0, x1, .34): kotak(a, y, z - .08, .3, 2.6, .08, 'kayu')
    [batang((a, b, -1), (a, b, z + (.5 if b < y else 0)), .07, 'gelap', n=8) for a in np.arange(x0, x1 + .1, 1.7) for b in (y - 1.2, y + 1.2)]; G.clear()
# ---------- permukaan tanah ----------
def salin(me, x, y, z, s): o = bpy.data.objects.new('r', me); S.collection.objects.link(o); o.location = (x, y, z); o.rotation_euler[2] = random.random() * 6.28; o.scale = (s,) * 3
def jadi(o): me = o.data; bpy.data.objects.remove(o); G.clear(); return me
def rumpun(m, n=13, p=(.32, .62), lb=.022):
    v, q = [], []
    for i in range(n):
        a = random.random() * 6.28; l = random.uniform(*p); c, e = math.cos(a), math.sin(a); o = Vector((c * .07, e * .07, 0)); b = len(v); w = Vector((-e, c, 0)) * lb
        for u in (0, .5, 1): t = o + Vector((c * l * .5 * u * u, e * l * .5 * u * u, l * (u - .22 * u * u))); v += [t - w * (1.05 - u), t + w * (1.05 - u)]
        q += [(b, b + 1, b + 3, b + 2), (b + 2, b + 3, b + 5, b + 4)]
    return jadi(mesh(v, q, m))
JALAN = (-15.6, -11.6)   # jalur tempat orang berdiri
def tanah(jn, hx, hy):
    def f(X, Y):
        Z = .38 + derau(X * .3, Y * .3, 5, 3) * .05 + 0 * Y; jauh = sm((Y - 9) / 34)
        if jn == 'teh': Z = Z + jauh * (7 + 4.5 * derau(X * .05, Y * .05, 6, 3))
        if jn == 'emas': T = np.maximum(0, (Y - 10) * .2 + derau(X * .06, Y * .05, 4, 3) * 1.1 * jauh); g = T - np.floor(T); Z = Z + (np.floor(T) + sm((g - .86) / .14)) * .95
        if jn == 'bunga': Z = Z + jauh * (3.2 + 2 * derau(X * .04, Y * .05, 8, 3))
        if jn == 'dani': Z = Z + jauh * (2.4 + 2.4 * derau(X * .06, Y * .06, 3, 4))
        if jn == 'padi': g = np.abs(((Y + .12 * X) / 5.2) % 1 - .5); Z = Z + .16 * np.exp(-((g - .5) / .03) ** 2)
        return Z
    warna = {'padi': 'lumpur', 'teh': c_('#5d5a2c', .9, '#74532f'), 'emas': 'lumpur', 'bunga': c_('#5a4630', .95, '#6d5a3a'), 'dani': c_('#5d6b34', .95, '#7d7443', 3), 'taman': c_('#5f8238', .95, '#7d9a48', 3), 'bata': 'bata'}[jn]
    bidang(-75, 75, -24, 92, 420, 420, f, warna); bidang(-20, 20, *JALAN, 60, 12, lambda X, Y: f(X, Y) + .03 - .06 * (np.abs(Y + 13.6) > 1.9), {'bata': 'bata', 'taman': c_('#b9a583', .9, '#a08c6c'), 'padi': c_('#8a6a48', .95, '#6f5438')}.get(jn, c_('#8d7350', .95, '#745c3e')))
    rapat = {'padi': (.3, .46, .95), 'emas': (.32, .5, .95), 'bunga': (.36, .5, 1.0), 'dani': (.5, .8, 1.5), 'taman': (.3, .55, 1.2), 'teh': (9, 9, 9), 'bata': (9, 9, 9)}[jn]; ME = {'padi': lambda: [rumpun('padi', 13, (.4, .7))], 'emas': lambda: [rumpun(c_('#c99a35', .7, '#a9a03a'), 13, (.4, .7))], 'dani': lambda: [rumpun(c_('#7f8a40', .8, '#a69a52'), 11, (.2, .45), .03)], 'taman': lambda: [rumpun('rumput', 11, (.1, .2), .03)], 'bunga': lambda: [bungaan(w) for w in ('#d8323a', '#f2b62c', '#f07f2e', '#8d56c4', '#f7ecec', '#e86aa0')]}.get(jn, lambda: [])()
    for y0, y1, d, s in ((-20, -5, rapat[0], 1), (-5, 14, rapat[1], 1.35), (14, 60, rapat[2], 2.5)):
        if d > 5: continue
        for y in np.arange(y0, y1, d):
            l = (y + 25) * .42 + 2; X = np.arange(-l, l, d); X = X + np.random.uniform(-.3, .3, len(X)) * d; Y = np.full_like(X, y) + np.random.uniform(-.2, .2, len(X)) * d; Z = f(X, Y)
            for a, b, z in zip(X, Y, Z):
                if JALAN[0] < b < JALAN[1] or math.hypot((a - hx) / 8.2, (b - hy) / 6.4) < 1: continue
                if jn == 'padi' and abs(((b + .12 * a) / 5.2) % 1 - .5) > .455: continue
                if jn == 'emas' and b > 10:
                    if (Z.max() - z) > 99: continue
                k = int((b + 30 + .1 * a) / 2.3) % len(ME) if jn == 'bunga' else 0
                if jn == 'dani' and random.random() < .35: continue
                salin(ME[k], a, b, z - .02, s * random.uniform(.85, 1.2) * (.8 if jn == 'bunga' and b > 14 else 1))
    if jn == 'teh':
        b = lathe([(.02, 0), (.52, .05), (.6, .32), (.5, .55), (.25, .66), (.01, .68)], c_('#3f7a2c', .75, '#79ac3e', 9)); v, q = [], []
        for i in range(170):
            a = i * 2.4; e = random.random() ** .6 * 1.35; c = Vector((.58 * math.sin(e) * math.cos(a), .58 * math.sin(e) * math.sin(a), .12 + .56 * math.cos(e))); d = (c - Vector((0, 0, .05))).normalized(); d = (d + Vector((0, 0, .5)) + Vector((random.uniform(-.4, .4), random.uniform(-.4, .4), 0))).normalized(); w = d.cross(Vector((math.cos(a * 3), math.sin(a * 3), .2))).normalized() * .035; k = len(v); l = random.uniform(.12, .19); v += [c, c + d * l * .5 + w, c + d * l, c + d * l * .5 - w]; q.append((k, k + 1, k + 2, k + 3))
        o2 = mesh(v, q, c_('#5d9a34', .55, '#a3cc52', 3)); bpy.ops.object.select_all(action='DESELECT'); b.select_set(True); o2.select_set(True); bpy.context.view_layer.objects.active = b; bpy.ops.object.join(); me = jadi(b)
        for y in np.arange(-20, 70, 1.32 * 1):
            l = (y + 25) * .43 + 3
            for x in np.arange(-l, l, .62):
                yy = y + 1.1 * math.sin(x * .16 + y * .05) + .5 * math.sin(x * .05)
                if JALAN[0] - .3 < yy < JALAN[1] + .3 or math.hypot((x - hx) / 7.4, (yy - hy) / 5.8) < 1: continue
                salin(me, x, yy, float(f(np.array([[x]]), np.array([[yy]]))[0, 0]) - .05, random.uniform(.9, 1.15))
    return f
def bungaan(w):
    v = [rumpun('rumput', 6, (.2, .34), .03)]; o = bpy.data.objects.new('b', v[0]); S.collection.objects.link(o); L = [o]; G.clear()
    for i in range(6): a = i * 1.05; p = (.13 * math.cos(a) * (1 + i % 2 * .4), .13 * math.sin(a) * (1 + i % 2 * .4), .34 + .05 * (i % 3)); L.append(lathe([(.012, p[2] - .05), (.055, p[2]), (.06, p[2] + .05), (.03, p[2] + .08)], c_(w, .6), p[0], p[1], n=8))
    bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in L]; bpy.context.view_layer.objects.active = o; bpy.ops.object.join(); return jadi(o)
def puncak(L, thr, m):   # gunung bergerigi, puncaknya bersalju
    def f(X, Y):
        Z = np.full_like(X, -9.)
        for x, y, h, w in L: r = np.hypot(X - x, (Y - y) * .8) / w; Z = np.maximum(Z, h * np.maximum(0, 1 - r) ** 1.05 * (1 + .3 * derau(X * .045, Y * .045, int(h), 6)) - 2)
        return Z
    bidang(-260, 260, 180, 520, 420, 260, f, m); bidang(-260, 260, 180, 520, 420, 260, lambda X, Y: np.where(f(X, Y) > thr + 9 * derau(X * .06, Y * .06, 2), f(X, Y) + 1.2, -30), c_('#f4f6f8', .6))
def karst(L): # menara gamping tegak
    for x, y, h, w in L: lathe([(w * (1 + .1 * math.sin(i * 2.1 + x)) * (1 - (i / 9) ** 3.2) ** .5 + .05, h * i / 9 - 1) for i in range(10)], c_('#5d6f4e', .95, '#9a9a8a', .35), x, y, 1, .8, 22)
    G.clear()
# ---------- susunan tiap tempat ----------
YO = -13.6
def ciri(bd, f):
    z = lambda x, y=YO: float(f(np.array([[x]]), np.array([[y]]))[0, 0]) + .02; O = lambda x, y, r, **k: orang(x, y, r, k.pop('z', None) or z(x, y), bd, **k); mt = motif(bd)
    if bd == 'jawa':
        candi(); taruh(-12.5, 66, 8, 2.05, .3)
        O(-3.15, YO, 12, baju='#2a1c16', kp='blangkon', tg=((-.12, -.2, 1.0), (.12, -.2, 1.0)))
        O(-2.25, YO - .2, -6, pr=1, baju='#7a1f2b', kp='sanggul', tg=((-.5, -.12, 1.2), (.42, -.2, .98)), ext=lambda H: (kain((-.52, -.13, 1.2), (-.42, -.13, 1.2), (-.36, -.14, .55), (-.56, -.14, .55), c_('#d9a53a')), selempang(c_('#d9a53a'))))
        O(-1.35, YO + .1, -14, pr=1, baju='#2d5a46', kp='sanggul', tg=((-.42, -.2, .98), (.5, -.12, 1.25)), ext=lambda H: kain((.44, -.13, 1.25), (.54, -.13, 1.25), (.6, -.14, .6), (.4, -.14, .6), c_('#d9a53a')))
        x0, x1 = .15, 3.6; [tongkat(a, YO + 1.2, z(a), z(a) + 1.35, .035) for a in (x0, x1)]; batang((x0 - .1, YO + 1.2, z(1) + 1.33), (x1 + .1, YO + 1.2, z(1) + 1.33), .03, 'bambu', n=8); [kain((a, YO + 1.17, z(1) + 1.35), (a + 1.0, YO + 1.17, z(1) + 1.35), (a + 1.0, YO + 1.14, z(1) + .2), (a, YO + 1.14, z(1) + .2), mt, (2, 2.3)) for a in (.25, 1.35, 2.45)]
    if bd == 'sunda':
        O(-3.2, YO, 8, pr=1, baju='#d8748c', kp='sanggul', tg=((-.15, -.24, 1.1), (.15, -.24, 1.1)), ext=lambda H: [batang((a, -.28, 1.05), (a, -.28, 1.05 + h), .022, c_('#d9b36a'), n=8) for a, h in ((-.06, .34), (.02, .24))])
        O(-2.3, YO - .15, -4, baju='#1f2a33', kp='blangkon', tg=((-.15, -.24, 1.1), (.15, -.24, 1.1)), ext=lambda H: [batang((a, -.28, 1.05), (a, -.28, 1.05 + h), .024, c_('#d9b36a'), n=8) for a, h in ((-.06, .4), (.03, .28))])
        O(-1.1, YO + 1.9, 30, pr=1, baju='#3c6f9a', kp='caping', ext=lambda H: lathe([(.16, .82), (.22, 1.1)], 'bambu', 0, .3)); O(1.2, YO + 4.4, -20, pr=1, baju='#c9682e', kp='caping'); O(-7.0, 12, 0, pr=1, baju='#b33a3a', kp='caping'); angklung(1.4, YO, z(1.4)); G.clear()
        umbul(3.55, YO + .8, z(3.5), 2.3, mt); G.clear()
    if bd == 'bali':
        zz = .5; [O(a, YO - .2 + b, r, z=zz, pr=1, baju=w, kp='gebogan', tg=((-.2, -.02, 1.82), (.24, -.05, .9)), slp=c_('#f0c23a')) for a, b, r, w in ((-3.2, 0, 24, '#f4efe4'), (-2.3, .25, 18, '#f0c23a'))]; O(-1.45, YO - .1, 10, z=zz, baju='#f4efe4', kp='udeng', tg=((-.09, -.2, 1.12), (.09, -.2, 1.12)))
        payung(-3.75, YO + .8, zz, 2.35, .55, mt, tk=2); payung(-.75, YO + .9, zz, 2.1, .5, c_('#f0c23a'), '#c22a22', 1); G.clear(); penjor(-4.3, YO + 3.6, .2, 4.4, 1); G.clear()
        perahu(3.2, .55, .5, c_('#f4efe4'), .35); perahu(3.22, .58, .16, c_('#2f6fb0'), .35, 0, .24); [batang((-1.1, sg * .95, .16), (1.2, sg * .95, .16), .04, 'bambu', n=8) for sg in (-1, 1)]; [batang((a, -.95, .3), (a, .95, .3), .025, 'bambu', n=6) for a in (-.7, .7)]; taruh(2.1, -9.6, 14, 1, .02)
    if bd == 'batak':
        zz = .5
        for a, b, r, p, w in ((-3.3, 0, 14, 0, '#1c1719'), (-2.4, .2, 4, 1, '#8c1c1f'), (-1.5, 0, -8, 1, '#1c1719')): O(a, YO + b, r, z=zz, pr=p, baju=w, kp='sortali', tg=((-.2, -.3, 1.22), (.2, -.3, 1.22)), slp=c_('#a81e1e'), ext=lambda H: selempang(mt))
        perahu(4.4, .7, .5, c_('#7a1e18', .7, '#2a1512'), .6); [bola((sg * 2.2, 0, .95), .1, 'putih') for sg in (-1, 1)]; taruh(2.0, -9.2, -10, 1, .02); orang(1.7, -9.15, -60, .1, bd, 1, baju='#8c1c1f', kp='sortali', tg=((-.1, -.35, .95), (.12, -.3, 1.15)), duduk=1, ext=lambda H: batang((-.5, -.5, .1), (.25, -.2, 1.0), .02, 'kayu'))
    if bd == 'aceh':
        masjid(); taruh(-13, 72, 0, 2.05, .3); global SLW
        W3 = ['#d8a52a', '#b3262a', '#d8a52a', '#b3262a', '#d8a52a', '#b3262a', '#d8a52a']
        for i in range(7): SLW = '#18181b' if i % 2 else '#8c1c1f'; q = i % 2; O(-3.45 + i * .98, YO - .1, 0, pr=1, baju=W3[i], kp='kerudung2', duduk=1, tg=((-.42, -.25, 1.62), (.42, -.25, 1.62)) if q else ((-.18, -.26, 1.2), (.18, -.26, 1.2)))
        M.pop('x', 0); [umbul(a, YO + 3.4, z(a, YO + 3.4), 3.0, mt) for a in (-4.6, 4.4)]; G.clear()
    if bd == 'papua':
        dermaga(-5.4, -.4, YO); rum = c_('#c9a45c', .95, '#9a7436', 9); kl = '#4a2c1e'
        tf = lambda H: (lathe([(.1, .82), (.055, 1.0), (.1, 1.18)], c_('#3a2116'), .02, -.3), lathe([(.103, 1.12), (.105, 1.17)], c_('#e8dcc0'), .02, -.3))
        for a, b, r, p in ((-3.4, 0, 12, 0), (-2.4, .2, 0, 1), (-1.4, 0, -12, 0)): orang(a, YO + b, r, .4, bd, pr=p, baju=mt if 0 else ('#a8432a' if p else '#6b3a20'), bawah=rum, kp='cendrawasih', kul=kl, pjg=0, slp=mt, tg=((-.12, -.3, 1.0), (.14, -.3, 1.22)) if not p else ((-.45, -.1, 1.3), (.45, -.1, 1.3)), ext=(lambda H: tf(H)) if not p else (lambda H: selempang(mt)))
        perahu(4.6, .6, .42, c_('#5a3a22'), .5); perahu(4.62, .62, .12, mt, .5, 0, .2); taruh(2.2, -9.4, 8, 1, .02); orang(1.9, -9.4, 60, .1, bd, 1, baju='#a8432a', bawah=rum, kp='cendrawasih', kul=kl, pjg=0, duduk=1, tg=((-.1, -.35, .95), (.12, -.3, 1.15)))
    if bd == 'betawi':
        kota(); G.clear(); monas(); taruh(-12.5, 96, 45, 1.12, 0); ondel(-2.95, YO - .1, z(-2.9), 10, '#c8312b', '#2456a8', '#f0c23a'); ondel(-1.5, YO + .1, z(-1.5), -6, '#f6efe4', '#c22a52', '#2f9e5c')
        O(.35, YO, -10, baju='#f4efe4', kp='recca', bawah=c_('#2a2a2e'), slp=mt, tg=((-.15, -.25, 1.05), (.15, -.25, 1.05)), ext=lambda H: (selempang(mt), lathe([(.17, .95), (.17, 1.12)], c_('#c22a22'), 0, -.32))); W2 = ['#e23a2e', '#f3c53a', '#2f9e5c', '#2f6fd0', '#f07ab0']
        for x in (2.0, 3.3): tongkat(x, YO + .6, z(x), z(x) + 1.35, .03, c_('#c22a22')); [(lambda a, l: [bola((x + l * u * math.sin(a), YO + .6, z(x) + 1.35 + .55 * u - .75 * u * u * abs(math.sin(a))), .035, c_(W2[(i + j) % 5]), n=8) for j, u in enumerate(np.linspace(.2, 1, 6))])(a, .7) for i, a in enumerate(np.linspace(-1.5, 1.5, 11))]
        T = [(-14 + i * .7, 2.6 - 6, 7.2 - 1.2 * math.sin(pi * (i % 14) / 14)) for i in range(40)]; [mesh([(a, b, c), (a + .5, b, c), (a + .25, b, c - .55)], [(0, 1, 2)], c_(W2[i % 5]), False, .01) for i, (a, b, c) in enumerate(T)]; G.clear()
    if bd == 'dayak':
        dermaga(-5.4, -.4, YO); tm = lambda H: tameng(-.34, -.22, .72, mt); mn = lambda H: (tm(H), batang((.3, -.2, 1.05), (.52, -.4, 1.62), .018, c_('#c9cdd0', .3), .008, 6))
        orang(-3.4, YO, 12, .4, bd, baju='#1c1a1c', kp='enggang', pjg=0, slp=c_('#c22a22'), tg=((-.34, -.16, 1.1), (.3, -.2, 1.08)), ext=mn); W4 = [c_('#f6f1e4'), c_('#1b1b1d')]
        for a, r in ((-2.35, 0), (-1.35, -10)): orang(a, YO + .15, r, .4, bd, pr=1, baju='#1c1a1c' if r else '#a81e1e', kp='enggang', pjg=0, slp=c_('#f0c23a'), tg=((-.42, -.2, 1.18), (.42, -.2, 1.18)), ext=lambda H: [kipas((sg * .44, -.22, 1.2), 7, .34, .03, W4, 1.2) for sg in (-1, 1)])
        for x, y, h in ((.9, -6.5, 3.6),): batang((x, y, -1), (x, y, h), .16, 'gorga', .12); lathe([(.3, h), (.34, h + .1), (.1, h + .16)], c_('#c22a22'), x, y); enggang(); taruh(x, y, 200, 1.3, h + .4)
        for x, y, h, r in ((-7.5, 14, 11.6, 10), (-4.4, 17, 13.2, 14), (4.5, 20, 13.6, 4)): enggang(1, 1); taruh(x, y, r, 1.5, h)
    if bd == 'minahasa':
        tb = lambda H: (tameng(-.36, -.24, .8, mt, .7, .13), batang((.3, -.2, 1.05), (.46, -.45, 1.7), .02, c_('#c9cdd0', .3), .008, 6))
        for a, b, r in ((-3.3, 0, 16), (-2.2, .3, 4), (-1.1, 0, -10)): O(a, YO + b, r, baju='#b01f1c', bawah=mt, kp='kabasaran', slp=c_('#e6b23a'), tg=((-.34, -.18, 1.12), (.3, -.2, 1.08)), ext=tb)
        [(kotak(x, y, z(x, y), .75, .75, .8, 'batu'), limas(1, 1, z(x, y) + .8, .55, .3, .1, 'batu', 0, x, y)) for x, y in ((1.3, YO + .3), (2.7, YO + .5))]; G.clear(); asap(-9.6, 252 * .55, 40 * .9, 1, .1)
    if bd == 'bugis':
        pinisi(); taruh(-7.5, 52, 10, 1.75, -.2); SL = '#e6b23a'
        [O(a, YO + b, r, pr=1, baju=w, kp='simpolong', pjg=0, tg=t, ext=lambda H: (lathe([(.27, 1.0), (.26, 1.3), (.2, 1.42), (.06, 1.475)], bj_, ey=.62), [lathe([(.045, .9), (.05, .98)], c_('#e6b23a', .35), sg * .27, -.06) for sg in (-1, 1)])) for a, b, r, w, t in ((-3.2, 0, 14, '#d63a78', None),) for bj_ in (c_('#d63a78'),)]
        [O(-1.45, YO, -12, pr=1, baju='#2f9e6c', kp='simpolong', pjg=0, tg=((-.45, -.2, 1.15), (.27, -.06, .86)), ext=lambda H: (lathe([(.27, 1.0), (.26, 1.3), (.2, 1.42), (.06, 1.475)], c_('#2f9e6c'), ey=.62), kipas((-.47, -.24, 1.2), 9, .26, .04, [c_('#e6b23a'), c_('#d63a78')], 1.0)))]
        O(-2.3, YO + .2, 0, baju='#1c2f5a', kp='recca', slp=c_('#e6b23a')); perahu(3.4, .7, .5, c_('#2f7fae'), .5); perahu(3.42, .72, .14, c_('#f3efe4'), .5, 0, .24); taruh(1.9, YO + .9, -14, 1, z(1.9) + .12)
    if bd == 'toraja':
        for a, b, c in ((-13.5, 20, .66), (-7.8, 27, .6), (2.4, 24, .56), (7.2, 30, .56)): tongkonan(); taruh(a, b, -52, c, z(a, b))
        [bola((x, y, z(x, y) + h * .42), .42, 'batu', (.75, .6, h * 1.25)) for x, y, h in ((-9.2, 9, 3.4), (3.8, 4, 3), (5.2, 6, 3.8))]; G.clear()
        kd = lambda H: (lathe([(.3, 1.08), (.24, 1.3), (.1, 1.45)], mt, ey=.72, ul=(6, 6)), lathe([(.3, 1.05), (.305, 1.09)], c_('#e6b23a'), ey=.72))
        O(-3.3, YO, 12, pr=1, baju='#e0a52c', kp='sortali', tg=((-.42, -.2, 1.02), (.42, -.2, 1.02)), ext=kd); O(-2.35, YO + .15, 2, baju='#1c1719', kp='tanduk', ext=lambda H: selempang(c_('#a81e1e'))); kerbau(-.3, YO + .5, z(0), -18, .95); kerbau(2.6, YO + 2.4, z(2.6), 160, .95)
    if bd == 'melayu':
        k = c_('#f0bd36', .7); kj = c_('#2c7a4a'); kotak(0, 0, 0, 20, 6, 5, k); [kotak(a, -3.05, .6, 1.2, .1, 2.8, 'kaca') for a in (-8, -5.6, -3.2, 0, 3.2, 5.6, 8)]; limas(21, 7, 5, 1.8, 17, 2, 'genteng', 0)
        for a in (-10, -3.6, 3.6, 10): putar([(1.3, 0), (1.1, 7.6)], k, a, -2.4, 8, False); putar([(1.4, 7.4), (1.4, 7.9)], 'putih', a, -2.4, 8, False); lathe([(1.15, 7.9), (1.2, 8.6), (.8, 9.5), (.1, 10.3), (.02, 11.4)], kj, a, -2.4)
        taruh(-11, 66, 6, 2.0, .3); O(-3.2, YO, 14, baju='#e6a81e', kp='tanjak', bawah=mt, tg=((-.12, -.2, 1.0), (.12, -.2, 1.0))); SLW = '#e8c04a'; O(-2.25, YO + .1, 0, pr=1, baju='#1f7a4c', kp='kerudung', tg=((-.16, -.28, 1.04), (.16, -.28, 1.04)), ext=lambda H: (kotak(0, -.32, 1.02, .34, .22, .13, c_('#e6b23a', .35)), kipas((0, -.3, 1.13), 5, .15, .035, [c_('#3f8a3c')], .9))); O(-1.3, YO, -12, baju='#1f7a4c', kp='tanjak', bawah=mt, tg=((-.42, -.2, 1.2), (.2, -.2, .98)))
        payung(-2.25, YO + .9, z(-2), 2.5, .72, c_('#f0bd36'), '#c22a22', 2); [umbul(a, YO + 1.6, z(a), 1.9 + (a < 0) * 1.4, w) for a, w in ((-4.3, mt), (.8, c_('#f0bd36')), (1.9, mt), (3.0, c_('#2c7a4a')))]; G.clear()
    if bd == 'dani':
        rum = c_('#b98d4e', .95, '#8a6230', 9); nk = mt; kl = '#4a2c1e'; nok = lambda H: (lathe([(.24, 1.0), (.23, 1.3), (.15, 1.43)], nk, ey=.8, ul=(4, 4)), bola((0, .25, 1.05), .24, nk, (1, .8, 1.2)), batang((0, -.12, H + .07), (0, .25, 1.3), .012, c_('#c9a26a'), n=6))
        for a, b, r, p in ((-3.2, 0, 14, 1), (-2.2, .2, 0, 0), (-1.25, 0, -14, 1)): orang(a, YO + b, r, z(a), bd, pr=1, baju='#6b3a20', bawah=rum, kp='dani', kul=kl, pjg=0, slp=mt, ext=nok if p else (lambda H: (lathe([(.24, 1.0), (.23, 1.3), (.15, 1.43)], nk, ey=.8, ul=(4, 4)), batang((.32, -.12, .02), (.32, -.12, 2.1), .016, 'kayu', n=6))), tg=None if p else ((-.27, -.06, .86), (.32, -.1, 1.15)))
        babi(.6, YO - .1, z(.6), 160, 1.1); babi(1.7, YO + .4, z(1.7), 20, 1.2); babi(2.5, YO - .2, z(2.5), 200, .8)
        [bola((x, YO + 1.9 + .1 * math.sin(x * 9), z(x) + .16 + .2 * k), random.uniform(.2, .3), 'batu', (1.2, 1, .8), 9) for k in range(3) for x in np.arange(-6 + k * .15, 6, .4)]; G.clear(); asap(-4.3, 2.6, 4.9, 9, .42); asap(-9.4, 6.6, 4.2, 8, .36)
    G.clear()
# tanah per budaya; yang tidak ada di sini memakai air (danau, dan laut untuk pinisi Bugis)
TNH = {'jawa': 'padi', 'sunda': 'teh', 'toraja': 'emas', 'aceh': 'taman', 'betawi': 'bata', 'minahasa': 'bunga', 'dani': 'dani', 'melayu': 'taman'}
TEPI = {'bali': (-3.4, -13.9, 3.6, 1.7), 'batak': (-3.2, -13.9, 3.6, 1.7), 'bugis': (0, -13, 40, 14)}
# warna langit khas (atas, cakrawala, kabut), kadar warna, kepadatan kabut, awan
KHAS = {'jawa': ('#6fb0d8', '#ffe9c4', '#ead9b8', .25, 1, 0), 'bali': ('#7fc0cf', '#ffd9cf', '#e6d2d2', .3, 1.25, 1), 'sunda': ('#9fc4bf', '#eef5e6', '#dcebdc', .5, 1.9, 2), 'batak': ('#3f7fb8', '#d9ecf4', '#b9d3df', .35, .8, 3), 'aceh': ('#4fa6c9', '#fff1d6', '#e6e2cf', .35, .9, 4), 'papua': ('#2f9bc4', '#d9f5ee', '#bfe4dc', .45, .7, 5), 'betawi': ('#86b4cc', '#ffdfb0', '#e9c79d', .45, 1.35, 6), 'dayak': ('#6d9f86', '#dcefd0', '#bcd8b8', .45, 1.5, 7), 'minahasa': ('#8a8fd8', '#ffd7e6', '#e4cde0', .4, .9, 8), 'bugis': ('#1f9fd0', '#cdf4f7', '#bfe9ec', .5, .55, 9), 'toraja': ('#a8b4c4', '#f6e6c6', '#ddd6c2', .5, 1.5, 10), 'melayu': ('#7fbccb', '#fff0b8', '#f0dca0', .32, 1, 11), 'dani': ('#7c98b8', '#e4ebf2', '#c4d0dc', .6, 1.25, 12)}
