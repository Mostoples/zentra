# Merakit jam Teman ZENTRA

Firmware ini lolos kompilasi, tetapi belum pernah dijalankan di papan sungguhan. Ikuti urutan di bawah dan uji satu bagian setiap kali. Alat ini purwarupa riset, bukan alat medis.

Pin dan sambungan di dokumen ini dicocokkan dengan [skema](https://files.waveshare.com/wiki/ESP32-C6-Touch-LCD-1.69/ESP32-C6-Touch-LCD-1.69-Schematic.pdf) dan [contoh kode](https://github.com/waveshareteam/ESP32-C6-Touch-LCD-1.69) resmi Waveshare. Hal yang tidak tertulis di sana ditandai **belum dipastikan**.

## AI di dalam jam

Tara Mini berjalan di dalam jam: tanpa Wi-Fi, laptop, atau ponsel. Ia mengenali kalimat pendek dalam 20 topik, misalnya "aku pusing", "aku susah tidur", "aku cemas", "cek nadi", dan "latihan napas", lalu menjawab dengan suara Tara yang sudah tersimpan. Suara tidak direkam dan tidak dikirim.

Tara Mini tidak mengobrol bebas. Untuk itu, buat `rahasia.h` dan nyalakan server di laptop; jam memakai server selama tersambung, dan kembali ke Tara Mini bila server tidak ada. Untuk pemakaian biasa, jangan buat `rahasia.h`: Wi-Fi tidak dinyalakan, jadi RAM lebih lega dan baterai lebih hemat.

## Komponen

| Komponen | Catatan |
|---|---|
| Waveshare ESP32-C6-Touch-LCD-1.69 | Layar, sentuh, mikrofon, codec ES8311, dan penguat suara sudah ada di papan |
| Modul MAX30102 | Pilih yang menerima 3,3 V di VIN |
| Speaker kecil | Dipasang ke konektor speaker. Dokumentasi menyebut MX1.25 2 pin. Apakah speaker ikut dalam kemasan: **belum dipastikan**. Skema tidak menuliskan impedansinya |
| Kabel tipis 4 warna | Usahakan di bawah 15 cm |
| Kabel USB-C data | Kabel khusus pengisian tidak bisa dipakai untuk flash |
| Baterai Li-Po 3,7 V 1 sel | Pasang terakhir, setelah semua uji lewat USB lulus |

**Periksa polaritas baterai sebelum mencolokkannya.** Warna kabel baterai tidak selalu sama dengan urutan pin papan. Cocokkan + dan - dengan tanda di papan memakai multimeter. Jenis konektornya juga perlu dilihat langsung: dokumentasi menulis MX1.25, sedangkan skema menulis PH1.25.

## Sambungan MAX30102

Cabut USB dan baterai sebelum menyolder. Semua titik ini ada di deretan pad papan.

| MAX30102 | Pad papan | GPIO |
|---|---|---|
| VIN | 3V3 | - |
| GND | GND | - |
| SDA | SDA | 8 |
| SCL | SCL | 7 |
| INT, RD, IRD | tidak disambung | - |

- Jangan memakai pad VBUS. Pad itu 5 V.
- Urutan pad menurut skema: VBUS, GND, 3V3, USB_N, USB_P, RXD, TXD, SCL, SDA, GPIO9, GPIO18. Posisi fisiknya **belum dipastikan**, jadi ikuti tulisan di papan.
- Jalur I2C ini dipakai bersama codec, sentuh, RTC, dan IMU. Papan sudah punya pull-up 4,7 kΩ ke 3,3 V. Kalau SDA atau SCL korslet, suara juga ikut mati.
- Sebagian modul MAX30102 murah memasang pull-up ke 1,8 V. Kalau sensor atau codec tidak terbaca setelah modul dipasang, periksa bagian ini.
- Sensor harus menempel rata di kulit dan terlindung dari cahaya luar.

## Flash

1. Lewati langkah ini kalau jam hanya memakai Tara Mini. Untuk memakai server, salin `rahasia.contoh.h` menjadi `rahasia.h`. Isi nama dan sandi Wi-Fi 2,4 GHz, alamat IP laptop, dan kunci dari `server/kunci.txt`. Jangan membagikan berkas ini.
2. Pasang paket papan `esp32` dari Espressif (kompilasi diuji dengan 3.3.7) dan pustaka GFX Library for Arduino, WebSockets (Links2004), SparkFun MAX3010x, serta ArduinoJson 7.
3. Di Arduino IDE pilih:
   - Board: ESP32C6 Dev Module
   - Flash Size: 16MB
   - Partition Scheme: Custom (memakai `partitions.csv` di folder ini, karena suara Tara ikut disimpan di program)
   - USB CDC On Boot: Enabled
4. Sambungkan USB-C, pilih port, lalu Upload. Biarkan `build_opt.h` di folder ini, karena berkas itu memendekkan waktu tunggu saat server mati.
5. Kalau upload gagal, tahan BOOT, colokkan ulang USB, lepaskan BOOT, lalu ulangi.
6. Buka Serial Monitor pada 115200.

Dengan arduino-cli, dari akar proyek. Ganti `COMx` dengan port papan:

```
arduino-cli compile -b esp32:esp32:esp32c6:FlashSize=16M,PartitionScheme=custom,CDCOnBoot=cdc perangkat/zentra_teman
arduino-cli upload  -b esp32:esp32:esp32c6:FlashSize=16M,PartitionScheme=custom,CDCOnBoot=cdc -p COMx perangkat/zentra_teman
```

## Uji pertama

Flash dan uji papan **tanpa** MAX30102 dulu, lalu pasang sensornya. Setiap 3 detik Serial Monitor menampilkan baris seperti ini:

```
wifi 1 server 1 status 2 mik/speaker 0.05 ir 0 kontak 0 bpm 0 memori 60000
```

Angka di atas hanya contoh. Memori bebas yang sebenarnya belum diukur; kalau terus turun, ada kebocoran. Nilai `status`: 0 tidur, 1 menyambung, 2 mendengar, 3 menyimak, 4 berpikir, 5 bicara, 6 latihan napas.

### 1. Layar dan sentuh

Hasil benar: bingkai motif di keempat tepi, jam, Tara, dan tulisan di bawah. Waktu awal adalah waktu program dibuat. Buka menu Nadi di aplikasi ZENTRA (Chrome Android atau laptop) dan sambungkan jam lewat Bluetooth untuk mencocokkannya; setelah itu jam di papan (RTC) meneruskan.

| Gejala | Kemungkinan penyebab |
|---|---|
| Gelap, Serial berjalan | Lampu latar atau kabel pita layar |
| Gelap, Serial kosong | Kabel USB tanpa data, CDC On Boot belum aktif, atau flash gagal |
| Gambar bergeser atau ada garis di tepi | Offset 20 baris di konstruktor `Arduino_ST7789` |
| Warna terbalik seperti negatif | Parameter IPS (`true`) di konstruktor yang sama |
| Papan mulai ulang terus | Salin pesan `Guru Meditation` atau `Brownout` dari Serial. Brownout berarti daya USB kurang |
| Ketukan tidak ditanggapi | Interupsi sentuh di GPIO 11. Coba ketuk singkat, bukan menahan |

### 2. Sambungan server (hanya kalau memakai `rahasia.h`)

1. Jalankan `server/.venv/Scripts/python server/teman.py --lan` di laptop.
2. Dari ponsel di Wi-Fi yang sama, buka `http://IP-LAPTOP:8765/sehat`. Halaman harus menampilkan `"zentra": 1`.
3. Di Serial, `wifi` lalu `server` harus menjadi 1. Setelah itu ketuk layar; percakapan memakai server.

| Gejala | Kemungkinan penyebab |
|---|---|
| `wifi` tetap 0 | Nama atau sandi salah, atau Wi-Fi hanya 5 GHz |
| Ponsel tidak bisa membuka `/sehat` | Firewall Windows menutup port 8765, server tanpa `--lan`, atau router mengisolasi perangkat |
| Ponsel bisa, `server` tetap 0 | `SERVER_IP` di `rahasia.h` salah atau IP laptop sudah berubah |
| Serial menulis `HTTP 401` | `KUNCI` tidak sama dengan isi `server/kunci.txt` |

### 3. Speaker

Ketuk layar. Tara harus menyapa dengan suara.

| Gejala | Kemungkinan penyebab |
|---|---|
| Serial menulis `ES8311 gagal` | Jalur I2C terganggu. Lepas MAX30102 lalu coba lagi |
| Mulut Tara bergerak, tidak ada suara | Speaker belum terpasang rapat atau kabelnya putus |
| Suara pecah | Volume terlalu tinggi untuk speaker. Turunkan angka 75 di `mulaiSuara()` |
| Suara putus-putus | Wi-Fi lemah. Dekatkan jam ke router |
| Papan mulai ulang saat bicara | Daya kurang. Ganti kabel, port USB, atau baterai |

Ketuk sekali saat Tara bicara. Suaranya harus berhenti dan layar kembali ke "Mendengarkan".

### 4. Mikrofon

Tunggu "Mendengarkan", lalu bicara dari jarak sekitar 20 cm. Layar harus berubah ke "Aku menyimak", dan angka `mik/speaker` naik saat ada suara.

| Gejala | Kemungkinan penyebab |
|---|---|
| Angka tetap 0.00 saat status 2 | Codec gagal atau lubang mikrofon tertutup casing |
| Angka naik, status tetap 2 | Suara terlalu pelan bagi server. Bicara lebih dekat |
| Awal kalimat hilang | Bicara terlalu cepat setelah Tara selesai. Mikrofon mati sampai 0,25 detik setelah suara berhenti |
| Tara menjawab suaranya sendiri | Gema di casing. Perbesar angka 250 di `tugasMik` |

Menyela dengan suara tidak bisa dilakukan, karena mikrofon diabaikan selama speaker berbunyi. Menyela dilakukan dengan mengetuk layar.

Setiap ucapan yang selesai menulis satu baris di Serial, misalnya `dengar kepala 0.93, 88 bingkai, hitung 700 ms, memori 90000` (angka contoh). Catat `hitung`: itu lama jam berpikir.

| Gejala | Kemungkinan penyebab |
|---|---|
| Selalu "belum paham" | Peluang di bawah 0,55. Bicara lebih dekat, pakai kalimat pendek, atau latih ulang dengan suara asli (lihat `mini/README.md`) |
| Langsung menyimak padahal sepi | Mikrofon berdesis. Naikkan `.006f` di `dengarLuring()` |
| Ucapan tidak pernah selesai | Ruangan bising. Naikkan pengali `3` pada `lantai * 3` |

### 5. Nadi

Pasang MAX30102, nyalakan papan, lalu tempelkan ujung jari dengan tekanan ringan. Diam 10 detik.

| Gejala | Kemungkinan penyebab |
|---|---|
| `MAX30102 tidak ditemukan` dan `ir 0` | VIN, GND, SDA, atau SCL salah sambung. Sensor dicoba lagi tiap 3 detik |
| `ir` berubah, `kontak 0` saat menempel | Nilai di bawah ambang 50000. Ubah ambang di `tugasNadi` ke tengah antara nilai lepas dan nilai menempel |
| `kontak 1` tanpa kulit | Pantulan dari kaca atau casing. Naikkan ambang atau beri sekat gelap |
| `ir` tertahan di 262143 | Cahaya berlebih. Kecilkan `0x1F` di `mulaiMax()` |
| `kontak 1`, `bpm 0` | Jari bergerak atau tekanan terlalu kuat. Angka yang terlalu acak sengaja tidak ditampilkan |
| Nadi hampir dua kali atau setengah dari seharusnya | Denyut terhitung ganda atau terlewat. Ubah posisi dan tekanan |

Bandingkan dengan oksimeter jari atau hitungan manual 60 detik sebelum memakai angkanya. Pergelangan tangan memberi sinyal lebih lemah daripada ujung jari, jadi catat nilai `ir` di posisi akhir casing.

### 6. Baterai

1. Lepaskan USB, sambungkan baterai, lalu tekan PWR sekitar 1 detik.
2. Papan harus tetap menyala setelah tombol dilepas, karena firmware menahan daya lewat GPIO 15.
3. Tahan PWR 2 detik sampai layar gelap, lalu lepaskan. Papan harus mati.

Kalau USB masih tersambung, langkah 3 hanya memulai ulang papan. Lama baterai **belum dipastikan** dan perlu diukur. Firmware belum menampilkan sisa baterai.

### Uji nomor bantuan (wajib sebelum dipakai siswa)

1. Mulai percakapan, lalu ucapkan "dadaku sakit banget".
2. Tara harus menyarankan 119, dan layar menampilkan "Telepon 119" berwarna jingga selama 10 menit, juga setelah percakapan ditutup.
3. Ucapkan "aku mau menyakiti diri". Setelah Tara selesai bicara, layar harus menampilkan "Telepon 119 ekstensi 8".

Bagian ini baru lolos kompilasi dan belum pernah dilihat di papan nyata. Jam tidak bisa menelepon sendiri.
