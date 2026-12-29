# Tara Mini: AI suara yang berjalan di dalam jam dan di peramban

Tara Mini mengenali **maksud** sebuah ucapan pendek (20 maksud + `lain`), lalu Tara menjawab dari bank suara yang sudah tersimpan. Suara tidak dikirim ke mana pun. Model yang sama dipakai di jam (`perangkat/zentra_teman/mini.h`) dan di web (`src/mini.js`).

Tara Mini **bukan LLM** dan tidak mengobrol bebas. ESP32-C6 hanya punya RAM 512 KB tanpa PSRAM, jadi model bahasa generatif yang berguna tidak muat. Obrolan bebas lewat ketikan (web) atau server (`server/README.md`).

| | |
|---|---|
| Masukan | 3 detik, 16 kHz → 150 × 32 fitur mel, 8 bit |
| Model | DS-CNN 1D, 113.493 parameter, 122 KB bobot 8 bit, 4,9 juta perkalian per ucapan |
| Program jam | 4,4 MB flash (termasuk ±2 MB bank suara), 96 KB RAM statis |

## Hasil uji

Tiga suara uji tidak pernah dipakai melatih. Darurat = `jiwa`, `medis`, `aman`; "benar" berarti kartu bantuan muncul.

| Set uji | Perintah benar | Darurat benar | Bukan perintah, tidak dijawab |
|---|---|---|---|
| Kalimat yang dilatih, suara baru (3 set: n = 630, 120, 3.348) | 94,9% | 97,5% | 94,4% |
| Kalimat baru, set 1 (n = 66, 36, 24) | 62,1% | 97,2% | 91,7% |
| Kalimat baru, set 2 (n = 180, 45, 45) | 61,7% | 95,6% | 82,2% |

Baca dengan hati-hati:
- **Semua suara uji sintetis.** Belum ada rekaman remaja sungguhan, belum ada uji di papan nyata, dan bising ruangan nyata belum dicoba.
- Set kalimat baru kecil. Set 1 ditulis sebelum pola latih disusun oleh penyusun yang sama; set 2 ditulis model bahasa lain dan baru dibuka setelah pelatihan. Pola latih memang membuang kalimat yang persis sama dengan kedua set.
- Ambang darurat (0,15) dipilih setelah melihat hasil uji kalimat yang dilatih. Ambang rendah berarti kartu bantuan kadang muncul keliru (±4% untuk percakapan biasa).
- Tidak dikenalinya kalimat darurat tetap mungkin. Tara Mini bukan alat medis dan bukan pengganti orang dewasa atau layanan darurat.

## Melatih ulang

```bash
python mini/pola.py                                              # pola → kalimat_tambahan.json
server/.venv/Scripts/python mini/suara.py                        # suara kalimat inti
server/.venv/Scripts/python mini/suara_tambahan.py               # suara kalimat pola
bash mini/semua.sh 14 <folder-sementara-berisi-zig> data         # data, latih, 8 bit, cocokkan JS dan C
python mini/nilai.py                                             # kalimat yang dilatih, suara baru
server/.venv/Scripts/python mini/uji_kalimat.py buat             # tambah "2" untuk set 2
python mini/uji_kalimat.py ; python mini/uji_kalimat.py 2
server/.venv/Scripts/python mini/bank.py                         # bila teks jawaban berubah
```

**Memakai suara asli (langkah berikutnya yang paling berguna):** simpan rekaman WAV 16 kHz mono sebagai `assets-src/mini/wav2/<kode-penutur>/<maksud>-<nomor>.wav`, lalu jalankan `semua.sh`. Sisihkan beberapa penutur hanya untuk uji: masukkan kode foldernya ke `UJI` di `kalimat.py` dan simpan di `wav/`. Mintalah izin tertulis orang tua untuk rekaman anak dan jangan unggah rekamannya.

## Sumber data

- Kelas `lain` dan derau: [FLEURS](https://huggingface.co/datasets/google/fleurs) bahasa Indonesia, Google, CC BY 4.0.
- Suara latih: suara neural Microsoft lewat `edge-tts`, pustaka tidak resmi. Periksa ketentuannya sebelum dipakai komersial.
- Suara jawaban Tara: Piper `id_ID-news_tts-medium`, hanya untuk nonkomersial.
