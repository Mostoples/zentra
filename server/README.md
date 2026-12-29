# Server Tara (asisten suara ZENTRA)

Laptop menjadi telinga, otak, dan suara Tara. Jam ESP32-C6 hanya mengirim suara mikrofon dan memutar jawabannya, karena papan ini tidak punya PSRAM untuk menjalankan model suara.

Alur: mikrofon → deteksi ucapan (Silero VAD) → teks (faster-whisper) → jawaban (Claude atau aturan lokal) → suara (Piper) → speaker.

## Pasang (sekali)

Perlu Python 3.12, Node, dan sebaiknya GPU NVIDIA.

```
python -m venv server/.venv
server/.venv/Scripts/python -m pip install aiohttp numpy faster-whisper piper-tts anthropic nvidia-cublas-cu12 nvidia-cudnn-cu12
server/.venv/Scripts/python -m piper.download_voices id_ID-news_tts-medium --download-dir server/model
```

Tanpa GPU, server memakai model Whisper `small` di CPU dan jawabannya lebih lambat.

## Jalankan simulasi

```
server/.venv/Scripts/python server/teman.py
```

Buka http://localhost:8765/teman/ lalu izinkan mikrofon.

## Otak percakapan

Tanpa akun apa pun, Tara menjawab dengan aturan lokal (`src/otak.js`). Untuk obrolan bebas, sambungkan Claude:

```
ant auth login   # or set ANTHROPIC_API_KEY, ant CLI: https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart
```

- Akun dan biayanya sebaiknya dikelola orang dewasa pendamping. Teks percakapan dikirim ke Anthropic dan, untuk model ini, disimpan 30 hari.
- Pesan darurat dan krisis selalu dijawab aturan lokal, bukan Claude.
- Kalau Claude gagal dihubungi, server kembali ke aturan lokal.

| Variabel | Isi |
|---|---|
| `ZENTRA_MODEL` | model Claude, bawaan `claude-opus-5-6` |
| `ZENTRA_WHISPER` | model Whisper |
| `ZENTRA_SUARA` | `piper` (luring) atau `edge` (awan Microsoft, tidak resmi) |

## Sambungkan jam

Papan: Waveshare ESP32-C6-Touch-LCD-1.69. Sensor MAX30102 ke I2C papan: SDA = GPIO 8, SCL = GPIO 7, 3V3, GND. Jangan memakai GPIO 21/22 seperti di sketsa lama; di papan ini keduanya dipakai jalur suara.

1. Jalankan `server/.venv/Scripts/python server/teman.py --lan`. Kunci sambungan dibuat di `server/kunci.txt`.
2. Salin `perangkat/zentra_teman/rahasia.contoh.h` menjadi `rahasia.h`, lalu isi Wi-Fi 2,4 GHz, alamat IP laptop, dan kunci itu.
3. Pasang pustaka WebSockets (Markus Sattler) dan SparkFun MAX3010x, lalu:

```
arduino-cli compile -u -p COM3 -b esp32:esp32:esp32c6:FlashSize=16M,PartitionScheme=custom,CDCOnBoot=cdc perangkat/zentra_teman
```

Papan tidak punya peredam gema, jadi di jam Tara disela dengan mengetuk layar.

## Status

- Diuji di laptop dengan ucapan sintetis. Belum diuji di papan nyata maupun dengan API Claude asli.
- Suara Piper `news_tts` dilatih dari data CC BY-NC-SA 4.0: untuk pemakaian nonkomersial.
- Tara bukan alat medis dan tidak mendiagnosis. Suara dan isi percakapan tidak disimpan oleh server ini.

Uji: `node tools/uji_otak.mjs`, `python tools/uji_teman.py`, `python tools/uji_suara.py`.
