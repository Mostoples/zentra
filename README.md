# ZENTRA

Situs: https://zentra-id.web.app (Firebase Hosting, proyek `zentra-id`)

| Bagian | Lokasi |
|---|---|
| Aplikasi satu alamat (`/`) | `public/index.html`, `src/app.js`, `public/assets/zentra.css`; algoritma di `src/baseline.js`; uji `tools/uji_spa.py [url]`, tangkapan `tools/tangkap_spa.py` |
| Bagian di dalam aplikasi | Tara, jamu, skrining, budaya, simulasi, dan game dimuat ke dalam aplikasi lewat `public/assets/sisip.js` dan `sisip.css`. Dibuka langsung, alamatnya dialihkan ke aplikasi, kecuali dengan `?solo` |
| Halaman riset 3D | `public/riset/`, `src/home.js`, `src/world.js` |
| Game TPS | `public/game/`, `src/game.js` |
| Berkas cetak dan video | `public/media/` |
| Nadi otomatis | `src/sensor.js` (Bluetooth LE Heart Rate 0x180D), program ESP32 + MAX30102 di `perangkat/zentra_max30102/` |
| Aset animasi aplikasi | `tools/anim.py` dan `tools/watch.py -- turn` (Blender) → `tools/pack.py` → `public/assets/anim/`, diputar oleh `src/sprite.js` |
| Tara, asisten suara | simulator `public/teman/`, `src/teman.js`, `src/otak.js`; server `server/` (lihat `server/README.md`); program jam `perangkat/zentra_teman/` |
| Simulasi sehari memakai jam | `public/simulasi/`, `src/simulasi.js`, `src/lengan.js`, `src/tempat.js`; uji `tools/uji_simulasi.py [touch] [url]` |
| Skrining faktor risiko | `public/skrining/`, `src/skrining.js`, rumus FINDRISC dan Framingham di `src/risiko.js` |
| Pustaka jamu dan urutan yang bisa dijelaskan (XAI) | `public/jamu/`, `src/jamu.js`, `src/xai.js`; data `jamu/` → `public/data/jamu.json`; uji `tools/uji_xai.mjs`, `tools/uji_pustaka.py [url]` |
| Game Gerbang Arteri | `src/game.js` (empat tembakan, tombol 1–4; uji `tools/uji_tembak.py`), efek prosedural `src/efek.js`; uji `tools/uji_game.py`, `tools/uji_game_penuh.py` |
| Pemeriksaan terpandu | `src/periksa.js`; uji `tools/uji_periksa.py` |
| Tara Mini, AI di dalam jam dan web | `mini/` (lihat `mini/README.md`) → `src/mini.js`, `perangkat/zentra_teman/mini.h` |
| Maskot Tara | `tools/maskot.py`, `tools/maskot.sh`, `tools/maskot_pack.py` → `public/assets/tara/` |
| Suasana 13 tempat × 4 waktu | `tools/suasana.py` (rumah, alam, cahaya) + `tools/ciri.py` (orang berbaju adat, benda budaya, landmark) → `assets-src/suasana/final` → `python tools/suasana_webp.py` → `public/assets/suasana/`; dipilih menurut jam oleh `src/suasana.js`. Coba waktu lain dengan `?jam=malam` atau menu Saya |
| Video mockup UI 15 detik (Inggris) | `public/media/ZENTRA-UI-mockup-15s-EN.mp4`; panggung `public/showreel/ui-render.html`, `python tools/ui_audio.py`, `python tools/ui_video.py 60` lalu gabungkan dengan ffmpeg |
| Film company profile | `public/media/ZENTRA-company-profile.mp4` |
| Pustaka 13 budaya | `public/budaya/`, `src/budaya.js`, motif di `src/motif.js`, data di `etno/` dan `public/data/` |
| Presentasi dan naskah (tidak ikut di-deploy) | `presentasi/` |
| Paper (tidak ikut di-deploy) | `paper/ZENTRA-Full-Paper-Ethno-Wellness.docx` dan `.pdf` |

## Membangun ulang

```
python tools/motif_png.py             # motif kain untuk Blender (server harus hidup)
blender -b --factory-startup -P tools/suasana.py -- assets-src/suasana/final 1000 64 semua semua
npm install
node build.mjs                      # JS
node tools/serve.mjs                # pratinjau di http://localhost:5055
blender -b --factory-startup -P tools/watch.py -- glb hero front exploded back side
python tools/stills.py              # gambar dunia 3D (server harus hidup)
python tools/print.py               # poster dan brosur
python tools/reel.py <folder-frame> # showreel (server harus hidup)
server/.venv/Scripts/python tools/film_suara.py && python tools/film_audio.py assets-src/film/audio.wav
bash tools/film_render.sh && python tools/film_gabung.py   # film company profile
node --experimental-default-type=module tools/simulate.mjs
bash tools/paper.sh                 # paper DOCX dan PDF
bash tools/deck.sh                  # PPT dan naskah
bash tools/etno_all.sh              # kumpulkan dan ekstrak data budaya (lama)
python tools/etno_build.py          # data budaya + laku (etno/laku.py) ke situs
firebase deploy --only hosting --project zentra-id
```

`cd jamu && PYTHONIOENCODING=utf8 python gabung.py` membangun ulang data jamu dari hasil ekstraksi yang tersimpan.

`tools/docx2pdf.ps1` memperbarui daftar isi dan mengekspor paper ke PDF lewat Word.

## Yang tidak ada di repo

Paper dan presentasi (memuat nama anggota tim), buku sumber jamu, halaman sumber budaya yang diunduh, model suara, dan render mentah tidak disertakan. Skrip yang membutuhkannya hanya berjalan di komputer tim.

## Yang harus dilengkapi

- Gambar suasana, busana, dan benda budaya adalah ilustrasi 3D bergaya, bukan rekonstruksi. Belum ditinjau pemangku adat.
- Ulun Danu Beratan adalah pura, bukan rumah tinggal. Istana, masjid, candi, dan kapal di latar digambar dari bentuk umumnya.
- Nama tim dan institusi untuk paper, PPT, dan naskah ada di `presentasi/tim.json`; logo di `assets-src/logo-smpn1.png`. Nama tim belum dicantumkan di poster dan situs.
- Entri budaya diambil dari sumber terbuka dan belum ditinjau pemangku adat.
- Catatan jamu diekstrak mesin dari buku dan basis data, lalu dicocokkan dengan kutipannya. Terjemahan dan keamanannya belum ditinjau ahli herbal atau tenaga kesehatan.
- Belum ada perangkat fisik atau data manusia. Semua angka kinerja algoritma berasal dari simulasi.
