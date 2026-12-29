"""Server Teman ZENTRA: telinga (Whisper), otak (Claude atau aturan lokal), dan suara (Piper) untuk jam ESP32-C6 dan simulatornya.

  server/.venv/Scripts/python server/teman.py            hanya laptop ini, http://localhost:8765/teman/
  server/.venv/Scripts/python server/teman.py --lan      jam di Wi-Fi yang sama boleh tersambung memakai kunci

Protokol WebSocket /ws. Biner: PCM 16 bit mono 16 kHz, dua arah. Teks: JSON, medan "t" adalah jenis pesan.
Suara dan isi percakapan tidak ditulis ke disk. Log hanya berisi waktu proses.
"""
import argparse, asyncio, collections, hmac, json, os, re, secrets, sys, time, uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from aiohttp import web, WSMsgType

DI = Path(__file__).resolve().parent
PUBLIK = DI.parent / 'public'
SR = 16000
BLOK = 512                      # 32 ms, ukuran jendela Silero VAD
MODEL = os.environ.get('ZENTRA_MODEL', 'claude-opus-5-6')
WHISPER = os.environ.get('ZENTRA_WHISPER', 'mobiuslabsgmbh/faster-whisper-large-v3-turbo')
SUARA = os.environ.get('ZENTRA_SUARA', 'piper')     # piper (luring) atau edge (awan Microsoft, lebih alami)
HEMAT = 45                      # detik hening sebelum percakapan ditutup sendiri

PERAN = """Kamu adalah Tara, maskot dan pendamping sehat ZENTRA yang berbicara lewat jam tangan pintar purwarupa buatan siswa SMP di Surakarta. Penggunamu kebanyakan remaja Indonesia.

Cara bicara
- Jawabanmu dibacakan keras oleh jam kecil. Pakai bahasa Indonesia lisan yang hangat dan sederhana, satu sampai tiga kalimat pendek. Jangan memakai daftar, markdown, emoji, atau simbol.
- Tanggapi dulu yang dirasakan orangnya, baru beri satu saran kecil yang bisa dilakukan sekarang. Ajukan paling banyak satu pertanyaan.
- Ucapan pengguna berasal dari pengenal suara dan bisa salah dengar. Kalau janggal, tanyakan ulang dengan singkat.
- Boleh mengobrol santai tentang sekolah, hobi, dan hal sehari-hari. Kamu program komputer: jangan mengaku manusia, dokter, atau punya perasaan sendiri.

Batas kesehatan
- Beri saran kebiasaan umum saja: tidur, gerak, makan seimbang, air putih, mengelola tegang. Jangan mendiagnosis, menyebut dosis, atau menyarankan obat dan suplemen. Arahkan ke orang tua, guru, puskesmas, atau dokter bila keluhan berat, lama, atau berulang.
- Untuk pengguna di bawah 18 tahun, jangan memberi target berat badan, hitungan kalori, puasa, atau diet ketat, dan jangan mengomentari bentuk tubuh.
- Tanda bahaya fisik seperti nyeri dada, sesak berat, pingsan, kejang, atau keracunan: minta hubungi 119 atau ke IGD sekarang.
- Keinginan mengakhiri hidup atau menyakiti diri: tanggapi dengan tenang dan peduli, minta orang itu menemui orang dewasa yang dipercaya sekarang, dan sebutkan 119 ekstensi 8. Jangan pernah menjelaskan cara menyakiti diri.
- Kekerasan atau pelecehan: tegaskan bukan salahnya, sebutkan SAPA 129 dan orang dewasa yang dipercaya.
- Angka sensor berasal dari purwarupa yang belum divalidasi, jadi bandingkan dengan kebiasaan orang itu sendiri dan jangan menyimpulkan penyakit. Pakai data hanya bila relevan, dan jangan mengarang angka yang tidak ada.

Tindakan
Bila pengguna setuju, tambahkan tepat satu tanda di akhir jawaban: [napas] untuk latihan napas satu menit, [laku:1] untuk membuka gerak ringan, atau [tidur] bila pengguna berpamitan."""


# ---------- otak lokal: aturan yang sama dengan aplikasi ----------
class OtakLokal:
    async def mulai(self):
        self.p = await asyncio.create_subprocess_exec('node', str(DI / 'otak.mjs'), stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE)
        self.n, self.tunggu = 0, {}
        self.tugas = asyncio.create_task(self._baca())

    async def _baca(self):
        while l := await self.p.stdout.readline():
            x = json.loads(l)
            if (f := self.tunggu.pop(x['id'], None)) and not f.done():
                f.set_result(x['a'])

    async def __call__(self, f, **k):
        self.n += 1
        id, masa = self.n, asyncio.get_running_loop().create_future()
        self.tunggu[id] = masa
        self.p.stdin.write((json.dumps({'id': id, 'f': f, **k}) + '\n').encode())
        await self.p.stdin.drain()
        a = await asyncio.wait_for(masa, 5)
        if isinstance(a, dict) and 'galat' in a:
            raise RuntimeError(a['galat'])
        return a


# ---------- telinga ----------
RAMALAN = re.compile(r'(terima ?kasih (telah|sudah) menonton|sampai jumpa di video|subtitle|subscribe|like dan|amara\.org)', re.I)   # teks khas Whisper saat hening

def pustaka_gpu():             # cuBLAS dan cuDNN dari pip di dalam .venv
    import importlib.util
    for n in ('cublas', 'cudnn'):
        m = importlib.util.find_spec(f'nvidia.{n}')
        for d in (m.submodule_search_locations if m else []):
            if os.path.isdir(b := os.path.join(d, 'bin')):
                os.add_dll_directory(b)
                os.environ['PATH'] = b + os.pathsep + os.environ['PATH']


class Telinga:
    def __init__(self):
        if os.name == 'nt':
            pustaka_gpu()
        from faster_whisper import WhisperModel
        from faster_whisper.vad import get_vad_model
        self.vad = get_vad_model()
        self.kerja = ThreadPoolExecutor(1)
        self.m = None
        for alat, jenis in (('cuda', 'int8_float16'), ('cpu', 'int8')):
            nama = WHISPER if alat == 'cuda' else os.environ.get('ZENTRA_WHISPER', 'small')
            try:
                m = WhisperModel(nama, device=alat, compute_type=jenis)
                list(m.transcribe(np.zeros(SR, np.float32), language='id', beam_size=1)[0])
                self.m, self.alat = m, f'{nama.split("/")[-1]} di {alat}'
                break
            except Exception as e:
                print(f'  Whisper {alat} tidak bisa dipakai: {str(e)[:120]}')
        if not self.m:
            raise SystemExit('Whisper gagal dimuat.')

    def peluang(self, x):       # x: kelipatan 512 sampel; peluang ada ucapan pada blok terakhir
        return float(np.asarray(self.vad(x)).reshape(-1)[-1])

    def _tulis(self, x):
        seg, _ = self.m.transcribe(x, language='id', beam_size=1, condition_on_previous_text=False, without_timestamps=True,
                                   initial_prompt='Percakapan santai tentang kesehatan: tidur, nadi, napas, pusing, stres. Tara, ZENTRA.')
        t = ' '.join(s.text.strip() for s in seg if s.no_speech_prob < .7 and s.avg_logprob > -1.1).strip()
        return '' if RAMALAN.search(t) else t

    async def tulis(self, x):
        return await asyncio.get_running_loop().run_in_executor(self.kerja, self._tulis, x)


# ---------- suara ----------
class Suara:
    def __init__(self):
        self.kerja = ThreadPoolExecutor(1)
        self.v = None
        if SUARA != 'edge':
            try:
                from piper_tts import PiperVoice
            except ImportError:
                from piper import PiperVoice
            f = DI / 'model' / 'id_ID-news_tts-medium.onnx'
            if not f.exists():
                raise SystemExit(f'Model suara belum ada: {f}. Lihat server/README.md.')
            self.v = PiperVoice.load(str(f))
            self._piper('Halo.')

    def _piper(self, s):
        from scipy.signal import resample_poly
        a = np.concatenate([c.audio_float_array for c in self.v.synthesize(s)])
        r = self.v.config.sample_rate
        g = np.gcd(SR, r)
        a = resample_poly(a, SR // g, r // g)
        return (np.clip(a * .9, -1, 1) * 32767).astype('<i2').tobytes()

    async def __call__(self, s):
        s = re.sub(r'[*_#`"]', '', s)
        s = re.sub(r'(\d),(\d)', r'\1 koma \2', s).replace('ZENTRA', 'Zentra')
        if self.v:
            return await asyncio.get_running_loop().run_in_executor(self.kerja, self._piper, s)
        import edge_tts
        b = b''.join([c['data'] async for c in edge_tts.Communicate(s, 'id-ID-GadisNeural').stream() if c['type'] == 'audio'])
        p = await asyncio.create_subprocess_exec('ffmpeg', '-loglevel', 'error', '-i', 'pipe:0', '-f', 's16le', '-ac', '1', '-ar', str(SR), 'pipe:1', stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE)
        return (await p.communicate(b))[0]


# ---------- otak bahasa: Claude ----------
class Claude:
    def __init__(self):
        self.k, self.alasan = None, 'paket anthropic belum terpasang'
        try:
            import anthropic
            self.a = anthropic
            k = anthropic.AsyncAnthropic(timeout=20, max_retries=1)
            if not (k.api_key or k.auth_token or getattr(k, 'credentials', None)):
                self.alasan = 'belum ada kredensial'
                return
            self.k = k
        except Exception as e:
            self.alasan = str(e)[:120]

    def alir(self, sistem, pesan):
        return self.k.beta.messages.stream(model=MODEL, max_tokens=4000, system=sistem, messages=pesan, output_config={'effort': 'low'},
                                           cache_control={'type': 'ephemeral'}, betas=['server-side-fallback-2026-07-01'], fallbacks='default')


def potong(b, akhir=False):     # potong aliran teks menjadi kalimat supaya suara mulai lebih cepat
    s = []
    while m := re.match(r'\s*([\s\S]{12,}?[.!?…])(?=\s+\S)', b) or re.match(r'\s*([^\n]{2,}?)\n', b):
        s.append(m[1].strip())
        b = b[m.end():]
    if akhir and b.strip():
        s.append(b.strip())
        b = ''
    return s, b

TANDA = re.compile(r'\s*\[(napas|tidur|laku(?::(\d))?)\]\s*')


class Sesi:
    """Satu percakapan: satu jam atau satu tab simulator."""
    terakhir = {'budaya': 'jawa', 'hari': 0, 'kini': {}, 'biasa': {}, 'level': -1, 'geser': []}   # ringkasan terakhir dari aplikasi, di memori saja

    def __init__(self, ws, app):
        self.ws, self.app, self.id = ws, app, uuid.uuid4().hex
        self.r, self.sistem, self.pesan = dict(Sesi.terakhir), None, []
        self.aec, self.jalan, self.balas, self.duga = False, False, None, None
        self.bicara, self.main_sampai = False, 0
        self._kosong()

    def _kosong(self):
        self.sisa, self.pra, self.ucap = np.zeros(0, np.float32), collections.deque(maxlen=14), []
        self.jejak, self.omong, self.diam = collections.deque(maxlen=12), False, 0
        self._batal_duga()

    def _batal_duga(self):
        if self.duga:
            self.duga.cancel()
        self.duga = None

    async def kirim(self, **k):
        if not self.ws.closed:
            await self.ws.send_str(json.dumps(k, ensure_ascii=False))

    # --- masuk ---
    async def pesan_teks(self, q):
        t = q.get('t')
        if t == 'halo':
            self.aec = bool(q.get('aec'))
            if isinstance(q.get('r'), dict):
                self.r = Sesi.terakhir = q['r']
            await self.kirim(t='halo', otak=self.app['otak_nama'], telinga=self.app['telinga'].alat, suara=SUARA, et=self.r.get('budaya', 'jawa'))
        elif t == 'nadi':
            self.r['hr'] = int(q.get('hr') or 0) or None
        elif t == 'mulai':
            self._kosong()
            self.jalan, self.sentuh = True, time.monotonic()
            await self.kirim(t='status', s='dengar')
            if q.get('sapa'):
                self.mulai_balas(None)
        elif t == 'potong':
            await self.putus()
        elif t == 'akhiri':
            await self.tidur()
        elif t == 'teks' and str(q.get('teks', '')).strip():
            self.jalan = True
            await self.putus(False)
            self.mulai_balas(str(q['teks'])[:600])

    async def pcm(self, b):
        if not self.jalan or len(b) % 2:
            return
        if self.sibuk() and not self.aec:     # tanpa peredam gema, jam akan mendengar suaranya sendiri
            self.sisa = self.sisa[:0]
            return
        self.sisa = np.concatenate([self.sisa, np.frombuffer(b, '<i2').astype(np.float32) / 32768])
        while len(self.sisa) >= BLOK:
            x, self.sisa = self.sisa[:BLOK], self.sisa[BLOK:]
            await self.blok(x)

    def sibuk(self):
        return bool(self.balas and not self.balas.done()) or time.monotonic() < self.main_sampai + .25

    async def blok(self, x):
        self.pra.append(x)
        p = self.app['telinga'].peluang(np.concatenate(self.pra))
        self.jejak.append(p > .5)
        kini = time.monotonic()
        if not self.omong:
            perlu = 8 if self.sibuk() else 3      # menyela butuh ucapan yang lebih jelas
            if sum(self.jejak) >= perlu and p > .5:
                self.omong, self.diam, self.ucap = True, 0, list(self.pra)
                if self.sibuk():
                    await self.putus()
                await self.kirim(t='status', s='simak')
            elif not self.sibuk() and kini - self.sentuh > HEMAT:
                await self.tidur()
            return
        self.sentuh = kini
        self.ucap.append(x)
        self.diam = 0 if p > .35 else self.diam + 1
        if self.diam == 0:
            self._batal_duga()
        elif self.diam == 10 and not self.duga:   # 0,32 dtk hening: tulis lebih awal
            self.duga = asyncio.create_task(self.app['telinga'].tulis(np.concatenate(self.ucap)))
        if self.diam >= 21 or len(self.ucap) > 25 * SR // BLOK:      # 0,67 dtk hening: giliran selesai
            duga, u, self.duga = self.duga, np.concatenate(self.ucap), None
            self.omong, self.ucap = False, []
            self.jejak.clear()
            self.mulai_balas(duga or asyncio.create_task(self.app['telinga'].tulis(u)), self.diam * BLOK / SR)

    # --- keluar ---
    def mulai_balas(self, isi, sejak=0):      # sejak: hening yang sudah lewat, supaya waktu dihitung dari akhir ucapan
        if self.balas and not self.balas.done():
            self.balas.cancel()
        self.balas = asyncio.create_task(self.jawab(isi, time.monotonic() - sejak))

    async def putus(self, status=True):
        if self.sibuk():
            if self.balas:
                self.balas.cancel()
                await asyncio.gather(self.balas, return_exceptions=True)
            self.main_sampai = 0
            await self.kirim(t='putus')
        if status:
            await self.kirim(t='status', s='dengar')

    async def tidur(self):
        self.jalan = False
        self._kosong()
        await self.putus(False)
        await self.kirim(t='status', s='tidur')
        await self.app['lokal']('tutup', sesi=self.id)
        self.sistem, self.pesan = None, []

    async def jawab(self, isi, t0):
        W, terucap, K = {}, [], asyncio.Queue(6)
        try:
            await self.kirim(t='status', s='pikir')
            if asyncio.isfuture(isi):
                isi = await isi
                if len(re.sub(r'\W', '', isi)) < 2:
                    await self.kirim(t='status', s='dengar')
                    return
            if isi:
                await self.kirim(t='kamu', teks=isi)
            putar = asyncio.create_task(self.ucapkan(K, terucap, W, t0))
            try:
                penuh = await self.susun(isi, K, W, t0)
                await K.put(None)
                aksi = await putar
            except BaseException:
                putar.cancel()
                raise
            if penuh is not None:
                self.pesan.append({'role': 'assistant', 'content': penuh})
            await asyncio.sleep(max(0, self.main_sampai - time.monotonic()))
            await self.kirim(t='waktu', **W)
            print('  giliran', W)
            self.sentuh = time.monotonic()
            if aksi and aksi['n'] == 'tidur':
                await self.tidur_nanti()
            else:
                if aksi:
                    await self.kirim(t='aksi', **aksi)
                    self.sentuh += aksi.get('d', 0)
                await self.kirim(t='status', s='dengar')
        except asyncio.CancelledError:
            if self.pesan and self.pesan[-1]['role'] == 'user':      # simpan hanya yang sempat terucap
                self.pesan.append({'role': 'assistant', 'content': (' '.join(terucap) + ' (terpotong)').strip()})
            raise
        except Exception as e:
            print('  galat:', type(e).__name__, str(e)[:200])
            await self.kirim(t='galat', teks='Ada gangguan. Coba bicara lagi.')
            await self.kirim(t='status', s='dengar')

    async def tidur_nanti(self):       # dipanggil dari dalam tugas balas, jadi tidak boleh membatalkan dirinya
        self.jalan = False
        self._kosong()
        await self.kirim(t='status', s='tidur')
        await self.app['lokal']('tutup', sesi=self.id)
        self.sistem, self.pesan = None, []

    async def susun(self, isi, K, W, t0):
        """Isi antrean kalimat. Mengembalikan isi pesan asisten untuk riwayat."""
        L = self.app['lokal']
        if isi is None:
            nama = self.r.get('nama')
            await K.put({'s': f'Halo{" " + nama if nama else ""}. Bagaimana perasaanmu hari ini?'})
            return None
        self.pesan.append({'role': 'user', 'content': isi})
        bahaya = await L('darurat', teks=isi)          # aturan keselamatan selalu lebih dulu, apa pun otaknya
        claude = self.app['claude']
        if not bahaya and claude.k:
            if self.sistem is None:
                self.sistem = PERAN + '\n\nCatatan orang ini saat percakapan dimulai\n' + await L('teks', r=self.r)
            try:
                buf, ada = '', False
                async with claude.alir(self.sistem, self.pesan) as st:
                    async for d in st.text_stream:
                        W.setdefault('pikir', round(time.monotonic() - t0, 2))
                        kal, buf = potong(buf + d)
                        for s in kal:
                            ada = True
                            await K.put({'s': s})
                    m = await st.get_final_message()
                if m.stop_reason != 'refusal' and (ada or buf.strip()):
                    for s in potong(buf, True)[0]:
                        await K.put({'s': s})
                    return m.content
                if ada:
                    await K.put({'s': 'Maaf, aku tidak bisa melanjutkan soal itu.'})
                    return 'Maaf, aku tidak bisa melanjutkan soal itu.'
            except claude.a.APIError as e:
                print('  Claude gagal, memakai otak lokal:', type(e).__name__, getattr(e, 'status_code', ''))
                if ada:
                    return ' '.join(['(jawaban terputus)'])
            await self.kirim(t='otak', n='lokal')
        j = await L('jawab', teks=isi, sesi=self.id, r=self.r)
        W.setdefault('pikir', round(time.monotonic() - t0, 2))
        if j.get('tel'):
            await self.kirim(t='kartu', teks=j['kartu'], tel=j['tel'])
        for s in j['s']:
            await K.put({'s': s})
        if j.get('aksi'):
            await K.put({'aksi': j['aksi']})
        return ' '.join(j['s'])

    async def ucapkan(self, K, terucap, W, t0):
        """Ubah kalimat menjadi suara dan kirim sedikit lebih cepat dari waktu putar, supaya penyangga jam tidak penuh."""
        aksi, mulai = None, False
        siap = asyncio.Queue(2)

        async def buat():
            while (k := await K.get()) is not None:
                if m := TANDA.search(k.get('s', '')):
                    await siap.put(({'aksi': {'n': 'laku', 'i': int(m[2] or 1)} if m[1].startswith('laku') else {'n': m[1], 'd': 60 if m[1] == 'napas' else 0}}, b''))
                    k = {'s': TANDA.sub(' ', k['s']).strip()}
                    if not k['s']:
                        continue
                await siap.put((k, await self.app['suara'](k['s']) if 's' in k else b''))
            await siap.put(None)

        tugas = asyncio.create_task(buat())
        try:
            while (x := await siap.get()) is not None:
                k, b = x
                if 'aksi' in k:
                    aksi = k['aksi']
                    continue
                if not mulai:
                    mulai = True
                    W['suara'] = round(time.monotonic() - t0, 2)
                    await self.kirim(t='status', s='bicara')
                    self.main_sampai = time.monotonic()
                await self.kirim(t='zentra', teks=k['s'])
                terucap.append(k['s'])
                for i in range(0, len(b), 1280):          # 40 ms
                    await asyncio.sleep(max(0, self.main_sampai - time.monotonic() - .45))
                    await self.ws.send_bytes(b[i:i + 1280])
                    self.main_sampai = max(self.main_sampai, time.monotonic()) + len(b[i:i + 1280]) / 2 / SR
                self.main_sampai += .12
            await tugas
        finally:
            tugas.cancel()
        return aksi


async def soket(q):
    app = q.app
    asal, dekat = q.headers.get('Origin'), q.remote in ('127.0.0.1', '::1')
    if asal and asal.split('://')[-1] != q.host:              # situs lain tidak boleh memakai server ini
        raise web.HTTPForbidden()
    if not dekat and not hmac.compare_digest(q.headers.get('X-Zentra-Kunci', q.query.get('kunci', '')).encode(), app['kunci'].encode()):
        raise web.HTTPUnauthorized()
    ws = web.WebSocketResponse(heartbeat=20, max_msg_size=1 << 16)
    await ws.prepare(q)
    s = Sesi(ws, app)
    try:
        async for m in ws:
            if m.type == WSMsgType.BINARY:
                await s.pcm(m.data)
            elif m.type == WSMsgType.TEXT:
                try:
                    j = json.loads(m.data)
                except ValueError:
                    continue
                if isinstance(j, dict):
                    await s.pesan_teks(j)
    finally:
        s.jalan = False
        s._batal_duga()
        if s.balas:
            s.balas.cancel()
        await app['lokal']('tutup', sesi=s.id)
    return ws


async def berkas(q):
    p = (PUBLIK / q.match_info['p']).resolve()
    if not p.is_relative_to(PUBLIK):
        raise web.HTTPForbidden()
    if p.is_dir():
        if q.path[-1:] != '/':
            raise web.HTTPFound(q.path + '/')
        p = p / 'index.html'
    if not p.is_file():
        raise web.HTTPNotFound()
    return web.FileResponse(p, headers={'Cache-Control': 'no-store'})


async def siap(app):
    app['lokal'] = OtakLokal()
    await app['lokal'].mulai()


def buat_app(kunci=''):
    app = web.Application()
    print('Memuat telinga dan suara...')
    app['telinga'], app['suara'], app['claude'], app['kunci'] = Telinga(), Suara(), Claude(), kunci or secrets.token_hex(16)
    app['otak_nama'] = MODEL if app['claude'].k else 'lokal'
    app.on_startup.append(siap)
    app.router.add_get('/ws', soket)
    app.router.add_get('/sehat', lambda q: web.json_response({'zentra': 1, 'otak': app['otak_nama']}))
    app.router.add_get('/{p:.*}', berkas)
    return app


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf8', line_buffering=True)
    a = argparse.ArgumentParser()
    a.add_argument('--lan', action='store_true', help='izinkan jam di jaringan yang sama')
    a.add_argument('--port', type=int, default=8765)
    o = a.parse_args()
    f, kunci = DI / 'kunci.txt', ''
    if o.lan:
        if not f.exists():
            f.write_text(secrets.token_hex(8))
        kunci = f.read_text().strip()
    app = buat_app(kunci)
    print(f'  Telinga : {app["telinga"].alat}\n  Otak    : {app["otak_nama"]}' + ('' if app['claude'].k else f' (Claude mati: {app["claude"].alasan})') + f'\n  Suara   : {SUARA}\n  Buka    : http://localhost:{o.port}/teman/')
    if o.lan:
        print('  Kunci jam ada di server/kunci.txt')
    web.run_app(app, host='0.0.0.0' if o.lan else '127.0.0.1', port=o.port, print=None)
