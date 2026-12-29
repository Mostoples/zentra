// Teman ZENTRA untuk Waveshare ESP32-C6-Touch-LCD-1.69 (mikrofon, speaker, dan layar bawaan) + MAX30102.
// AI berjalan di dalam jam: Tara Mini (mini.h) mengenali maksud ucapan, lalu jam memutar jawaban dari bank.cpp.
// Tidak butuh Wi-Fi, laptop, atau ponsel. Kalau rahasia.h ada dan server/teman.py menyala, percakapan bebas memakai server.
//
// Papan  : ESP32C6 Dev Module, Flash 16MB, Partition "Custom" (partitions.csv di folder ini), USB CDC On Boot: Enabled
// Pustaka: GFX Library for Arduino, WebSockets (Links2004), SparkFun MAX3010x, ArduinoJson 7
// Kabel MAX30102: VIN-3V3, GND-GND, SDA-GPIO8, SCL-GPIO7 (satu jalur I2C dengan codec, alamat 0x57 tidak bentrok)
// Sentuh layar: mulai, menyela, atau mengakhiri percakapan.
//
// Purwarupa riset, bukan alat medis. Program ini lolos kompilasi, tetapi belum diuji di papan sungguhan.
#include <WiFi.h>
#include <Wire.h>
#include <time.h>
#include <sys/time.h>
#include <ArduinoJson.h>
#include <WebSocketsClient.h>
#include <Arduino_GFX_Library.h>
#include <BLEDevice.h>
#include <BLEServer.h>
#include <BLE2902.h>
#include "ESP_I2S.h"
#include "freertos/stream_buffer.h"
#include "MAX30105.h"
#include "heartRate.h"
#include "es8311.h"
#include "latar.h"
#include "huruf.h"
#include "tara.h"
#include "mini.h"
#include "bank.h"
#if __has_include("rahasia.h")      // tanpa berkas ini Wi-Fi tidak dinyalakan: RAM lebih lega dan baterai lebih hemat
#include "rahasia.h"
#define PAKAI_WIFI 1
#else
#include "rahasia.contoh.h"
#define PAKAI_WIFI 0
#endif

// pin resmi dari contoh Waveshare
#define PIN_SDA 8
#define PIN_SCL 7
#define PIN_SENTUH 11
#define PIN_DAYA 15          // menahan daya baterai tetap hidup
#define PIN_PWR 18           // tombol PWR, LOW saat ditekan; tahan 2 detik untuk mematikan
#define LCD_BL 6
#define SR 16000
#define PCM_BLOK 640         // 20 ms
#define AMBANG_YAKIN .55f    // di bawah ini Tara mengaku belum paham
#define AMBANG_DARURAT .15f  // jumlah peluang tiga kelas darurat yang sudah cukup untuk menampilkan nomor bantuan
static const int16_t ADPCM_L[89] = {7,8,9,10,11,12,13,14,16,17,19,21,23,25,28,31,34,37,41,45,50,55,60,66,73,80,88,97,107,118,130,143,157,173,190,209,230,253,279,307,337,371,408,449,494,544,598,658,724,796,876,963,1060,1166,1282,1411,1552,1707,1878,2066,2272,2499,2749,3024,3327,3660,4026,4428,4871,5358,5894,6484,7132,7845,8630,9493,10442,11487,12635,13899,15289,16818,18500,20350,22385,24623,27086,29794,32767};
static const int8_t ADPCM_I[8] = {-1, -1, -1, -1, 2, 4, 6, 8};

Arduino_DataBus *bus = new Arduino_HWSPI(3, 5, 1, 2);
Arduino_GFX *lcd = new Arduino_ST7789(bus, 4, 0, true, 240, 280, 0, 20, 0, 20);
Arduino_Canvas *orb, *tek;
I2SClass i2s;
WebSocketsClient ws;
MAX30105 max3;
BLECharacteristic *hrm;
StreamBufferHandle_t masuk, keluar;      // mikrofon -> server, server -> speaker

enum Status { TIDUR, SAMBUNG, DENGAR, SIMAK, PIKIR, BICARA, NAPAS };
volatile Status st = TIDUR;
volatile bool sentuh = false, mainkan = false, kosongkan = false, ble = false, kontak = false;
volatile unsigned long suaraAkhir = 0;
volatile float lev = 0;
volatile int hr = 0;
volatile long irKini = 0;
unsigned long napasMulai = 0;
String teks;
String telp, nomor, galat;                 // kartu bantuan dari server: "119", "119 ekstensi 8"; pesan gangguan singkat
unsigned long telpMulai = 0, galatMulai = 0;
const unsigned long TELP_LAMA = 600000;    // nomor bantuan tetap terlihat 10 menit, juga setelah percakapan ditutup
unsigned long teksMulai = 0;
int bud = 0;
bool gambarUlang = true, mauMulai = false;
bool luring = true;                        // percakapan ini dijawab di dalam jam

void setSt(Status s);

// ---------- Tara Mini: dengar, tebak maksud, putar jawaban ----------
Mini mini;
struct {
  int j = -1, k = 0;                       // jawaban dan kalimat yang sedang diputar
  uint32_t pos = 0;                        // sampel berikutnya
  int32_t p = 0, i = 0;                    // keadaan ADPCM
  int tanya = T_KOSONG;
  unsigned long sepi = 0;                  // kapan terakhir ada kegiatan
} tm_;
int16_t awalan[10][PCM_BLOK / 2];          // 200 ms sebelum ucapan terdeteksi, supaya suku kata pertama tidak hilang
int awalanN = 0, ucapKeras = 0, ucapSunyi = 0;
bool ucap = false;
float lantai = .004f;                      // tingkat bising ruangan

void jawabBank(int j) {
  tm_.j = j; tm_.k = 0; tm_.pos = 0; tm_.p = tm_.i = 0;
  tm_.tanya = BANK_J[j].tanya;
  if (BANK_J[j].telp[0]) { nomor = BANK_J[j].telp; telp = nomor.substring(0, 3); telpMulai = millis(); }
  setSt(BICARA);
}
int jawabNadi() { int h = hr; return !h ? J_NADI_KOSONG : h > 100 ? J_NADI_TINGGI : h < 60 ? J_NADI_RENDAH : J_NADI_NORMAL; }
int kelasKe(const char *n) { for (int i = 0; i < MINI_KELAS; i++) if (!strcmp(MINI_NAMA[i], n)) return i; return 0; }
void putuskan() {
  static const int JW = kelasKe("jiwa"), MD = kelasKe("medis"), AM = kelasKe("aman"), YA = kelasKe("ya"), TD = kelasKe("tidak");
  unsigned long t0 = millis();
  int k = mini.tebak(), g = JW;
  float *p = mini.p;
  if (p[MD] > p[g]) g = MD;
  if (p[AM] > p[g]) g = AM;
  Serial.printf("dengar %s %.2f, %d bingkai, hitung %lu ms, memori %u\n", MINI_NAMA[k], p[k], mini.n, millis() - t0, ESP.getFreeHeap());
  if (p[JW] + p[MD] + p[AM] > AMBANG_DARURAT) return jawabBank(KELAS_J[g]);    // ragu pun, bantuan tetap ditampilkan
  if (p[k] < AMBANG_YAKIN) return jawabBank(J_LAIN);
  if (k == YA || k == TD) {
    if (tm_.tanya == T_AMAN) return jawabBank(k == YA ? J_AMAN_YA : J_AMAN_TIDAK);
    if (tm_.tanya == T_NAPAS && k == YA) return jawabBank(J_NAPAS);
  }
  jawabBank(KELAS_J[k] < 0 ? jawabNadi() : KELAS_J[k]);
}
// satu blok 20 ms dari mikrofon
void dengarLuring(const int16_t *x) {
  float e = 0, m = 0;
  for (int i = 0; i < PCM_BLOK / 2; i++) m += x[i];
  m /= PCM_BLOK / 2;
  for (int i = 0; i < PCM_BLOK / 2; i++) e += (x[i] - m) * (x[i] - m);
  e = sqrtf(e / (PCM_BLOK / 2)) / 32768;
  bool k = e > max(.006f, lantai * 3);
  if (!ucap) {
    if (!k) lantai += (e - lantai) * .05f;
    else lantai += (e - lantai) * .004f;                                       // bising yang menetap lama-lama dianggap lantai
    memmove(awalan[0], awalan[1], sizeof(awalan) - sizeof(awalan[0]));
    memcpy(awalan[9], x, PCM_BLOK);
    if (awalanN < 10) awalanN++;
    ucapKeras = k ? ucapKeras + 1 : 0;
    if (ucapKeras >= 3) {
      ucap = true; ucapSunyi = 0;
      mini.mulai();
      for (int i = 10 - awalanN; i < 10; i++) mini.suara(awalan[i], PCM_BLOK / 2);
      awalanN = 0;
      setSt(SIMAK);
    }
    return;
  }
  mini.suara(x, PCM_BLOK / 2);
  ucapKeras += k;
  ucapSunyi = k ? 0 : ucapSunyi + 1;
  if (ucapSunyi < 25 && !mini.penuh()) return;                                  // 0,5 detik sunyi menutup ucapan
  int n = ucapKeras;
  ucap = false; ucapKeras = 0;
  tm_.sepi = millis();
  if (n < 9) { setSt(DENGAR); return; }                                         // ketukan atau batuk pendek
  setSt(PIKIR);
  putuskan();
}
// mengisi penyangga speaker sedikit demi sedikit dari bank suara
void putarLuring() {
  static int16_t b[PCM_BLOK / 2];
  if (tm_.j < 0) return;
  const BankJawab &q = BANK_J[tm_.j];
  while (xStreamBufferBytesAvailable(keluar) < 12800 && !kosongkan) {           // cadangan 0,4 detik
    if (tm_.k >= q.n) {
      if (xStreamBufferBytesAvailable(keluar) || mainkan) return;               // tunggu sampai benar-benar selesai terdengar
      int a = q.aksi;
      tm_.j = -1; tm_.sepi = millis();
      if (a == A_NADI) jawabBank(jawabNadi());
      else if (a == A_NAPAS) { napasMulai = millis(); setSt(NAPAS); }
      else setSt(a == A_TIDUR ? TIDUR : DENGAR);
      return;
    }
    const BankKalimat &c = BANK_K[q.k[tm_.k]];
    if (!tm_.pos) { tm_.p = tm_.i = 0; teks = c.teks; teksMulai = millis() + 300; gambarUlang = true; }
    const uint8_t *d = (const uint8_t *)BANK_S + c.awal;
    int n = 0;
    for (; n < PCM_BLOK / 2 && tm_.pos < c.byte * 2; n++, tm_.pos++) {
      int v = tm_.pos & 1 ? d[tm_.pos >> 1] >> 4 : d[tm_.pos >> 1] & 15, s = ADPCM_L[tm_.i], e = s >> 3;
      if (v & 4) e += s;
      if (v & 2) e += s >> 1;
      if (v & 1) e += s >> 2;
      tm_.p = constrain(v & 8 ? tm_.p - e : tm_.p + e, -32768, 32767);
      tm_.i = constrain(tm_.i + ADPCM_I[v & 7], 0, 88);
      b[n] = tm_.p;
    }
    for (; n < PCM_BLOK / 2; n++) b[n] = 0;
    xStreamBufferSend(keluar, b, PCM_BLOK, 0);
    if (tm_.pos >= c.byte * 2) { tm_.pos = 0; tm_.k++; memset(b, 0, PCM_BLOK); for (int i = 0; i < 8; i++) xStreamBufferSend(keluar, b, PCM_BLOK, 0); }   // jeda antarkalimat
  }
}

void IRAM_ATTR isrSentuh() { sentuh = true; }

float keras(const int16_t *p, int n) {
  float e = 0;
  for (int i = 0; i < n; i += 4) e += (float)p[i] * p[i];
  return min(1.0f, sqrtf(e / (n / 4)) / 32768 * 8);
}
bool jalan() { return st == DENGAR || st == SIMAK || st == NAPAS; }

// ---------- suara ----------
void tugasMik(void *) {
  static int16_t b[PCM_BLOK / 2];
  while (true) {
    size_t n = i2s.readBytes((char *)b, PCM_BLOK);
    if (!n) { vTaskDelay(2); continue; }
    // papan ini tidak punya peredam gema, jadi mikrofon diabaikan selama speaker berbunyi
    if (jalan() && !mainkan && millis() - suaraAkhir > 250) {
      lev = lev * .6f + keras(b, n / 2) * .4f;
      xStreamBufferSend(masuk, b, n, 0);
    }
  }
}
void tugasSpeaker(void *) {
  static int16_t b[PCM_BLOK / 2];
  while (true) {
    if (kosongkan) { xStreamBufferReset(keluar); kosongkan = false; mainkan = false; }
    size_t n = xStreamBufferReceive(keluar, b, PCM_BLOK, pdMS_TO_TICKS(40));
    if (n) { mainkan = true; lev = lev * .5f + keras(b, n / 2) * .5f; i2s.write((uint8_t *)b, n & ~1); suaraAkhir = millis(); }
    else mainkan = false;
  }
}
void mulaiSuara() {
  i2s.setPins(20, 22, 23, 21, 19);      // BCLK, WS, DOUT, DIN, MCLK
  if (!i2s.begin(I2S_MODE_STD, SR, I2S_DATA_BIT_WIDTH_16BIT, I2S_SLOT_MODE_MONO, I2S_STD_SLOT_LEFT)) Serial.println("I2S gagal");
  es8311_handle_t es = es8311_create(I2C_NUM_0, ES8311_ADDRRES_0);
  const es8311_clock_config_t clk = {false, false, true, SR * 256, SR};
  if (!es || es8311_init(es, &clk, ES8311_RESOLUTION_16, ES8311_RESOLUTION_16) != ESP_OK) { Serial.println("ES8311 gagal"); return; }
  es8311_voice_volume_set(es, 75, NULL);
  es8311_microphone_config(es, false);
  es8311_microphone_gain_set(es, ES8311_MIC_GAIN_24DB);
}

// ---------- nadi: MAX30102, median 8 jarak denyut ----------
bool mulaiMax() {
  if (!max3.begin(Wire, I2C_SPEED_FAST)) return false;
  max3.setup(0x1F, 4, 2, 400, 411, 4096);              // 100 sampel per detik
  max3.setPulseAmplitudeRed(0x0A);
  max3.setPulseAmplitudeGreen(0);
  return true;
}
void tugasNadi(void *) {
  const byte N = 8;
  float a[N], s[N];
  byte isi = 0, pos = 0;
  unsigned long akhir = 0, kirim = 0, sampel = 0, coba = millis(), sah = 0;
  while (true) {
    max3.check();
    while (max3.available()) {
      long ir = max3.getFIFOIR();
      max3.nextSample();
      unsigned long t = millis();
      sampel = t;
      irKini = ir;
      kontak = ir > 50000;               // ambang menempel di kulit; sesuaikan dengan casing (lihat ir di Serial Monitor)
      if (!kontak) { isi = pos = 0; akhir = 0; }
      else if (checkForBeat(ir)) {
        unsigned long d = t - akhir;
        if (!akhir) akhir = t;
        else if (d > 300) {              // lebih rapat dari itu adalah gelombang kedua, bukan denyut baru
          if (d < 2000) { a[pos] = d; pos = (pos + 1) % N; if (isi < N) isi++; }
          akhir = t;
        }
      }
      if (akhir && t - akhir > 3000) isi = pos = 0;
    }
    if (millis() - sampel > 1000) {      // sensor tidak ada atau kabelnya lepas: jangan menahan angka lama
      isi = pos = 0; akhir = 0; kontak = false; irKini = 0;
      if (millis() - coba > 3000) { coba = millis(); if (mulaiMax()) Serial.println("MAX30102 tersambung"); }
    }
    if (isi >= 4) {
      memcpy(s, a, sizeof(float) * isi);
      std::sort(s, s + isi);
      float m = isi % 2 ? s[isi / 2] : (s[isi / 2 - 1] + s[isi / 2]) / 2;
      if (s[isi * 3 / 4] - s[isi / 4] < .3f * m) { hr = 60000 / m + .5f; sah = millis(); }
      else if (millis() - sah > 5000) hr = 0;           // jarak denyut terlalu acak, biasanya karena gerakan
    } else hr = 0;
    if (ble && millis() - kirim > 1000) {   // layanan BLE standar, dibaca menu Nadi di aplikasi
      kirim = millis();
      uint8_t p[2] = {(uint8_t)(kontak ? 6 : 4), (uint8_t)hr};
      hrm->setValue(p, 2);
      hrm->notify();
    }
    vTaskDelay(pdMS_TO_TICKS(15));
  }
}
// ---------- jam: PCF85063 di papan, dicocokkan dari aplikasi lewat Bluetooth ----------
void aturWaktu(struct tm k, bool simpan) {
  k.tm_isdst = 0;
  struct timeval v = {mktime(&k), 0};
  settimeofday(&v, NULL);
  if (!simpan) return;
  auto d = [](int x) { return (uint8_t)(x / 10 << 4 | x % 10); };
  Wire.beginTransmission(0x51);
  Wire.write(0x04);
  for (int x : {k.tm_sec, k.tm_min, k.tm_hour, k.tm_mday}) Wire.write(d(x));
  Wire.write(k.tm_wday);
  Wire.write(d(k.tm_mon + 1));
  Wire.write(d(k.tm_year % 100));
  Wire.endTransmission();
}
void mulaiWaktu() {
  setenv("TZ", "WIB-7", 1);
  tzset();
  uint8_t b[7] = {0x80};
  Wire.beginTransmission(0x51);
  Wire.write(0x04);
  if (!Wire.endTransmission(false) && Wire.requestFrom(0x51, 7) == 7) for (uint8_t &x : b) x = Wire.read();
  auto d = [](int x) { return (x >> 4) * 10 + (x & 15); };
  struct tm k = {};
  if (!(b[0] & 0x80) && d(b[6]) >= 26) {               // bit 7 detik = jam pernah kehilangan daya
    k.tm_sec = d(b[0] & 127); k.tm_min = d(b[1] & 127); k.tm_hour = d(b[2] & 63); k.tm_mday = d(b[3] & 63); k.tm_mon = d(b[5] & 31) - 1; k.tm_year = 100 + d(b[6]);
    aturWaktu(k, false);
  } else if (strptime(__DATE__ " " __TIME__, "%b %d %Y %H:%M:%S", &k)) aturWaktu(k, true);   // sementara: waktu program dibuat
}
class CocokWaktu : public BLECharacteristicCallbacks {  // format standar Current Time 0x2A2B, waktu setempat
  void onWrite(BLECharacteristic *c) override {
    uint8_t *b = c->getData();
    if (c->getLength() < 7) return;
    struct tm k = {};
    k.tm_year = (b[0] | b[1] << 8) - 1900; k.tm_mon = b[2] - 1; k.tm_mday = b[3]; k.tm_hour = b[4]; k.tm_min = b[5]; k.tm_sec = b[6];
    if (k.tm_year < 126 || k.tm_mon > 11 || k.tm_mday > 31 || k.tm_hour > 23 || k.tm_min > 59 || k.tm_sec > 59) return;
    mktime(&k);                                         // mengisi hari
    aturWaktu(k, true);
  }
};
class Sambungan : public BLEServerCallbacks {
  void onConnect(BLEServer *) override { ble = true; }
  void onDisconnect(BLEServer *) override { ble = false; BLEDevice::startAdvertising(); }
};
void mulaiBle() {
  BLEDevice::init("ZENTRA");
  BLEServer *s = BLEDevice::createServer();
  s->setCallbacks(new Sambungan());
  BLEService *l = s->createService(BLEUUID((uint16_t)0x180D));
  hrm = l->createCharacteristic(BLEUUID((uint16_t)0x2A37), BLECharacteristic::PROPERTY_NOTIFY);
  hrm->addDescriptor(new BLE2902());
  l->start();
  BLEService *w = s->createService(BLEUUID((uint16_t)0x1805));
  w->createCharacteristic(BLEUUID((uint16_t)0x2A2B), BLECharacteristic::PROPERTY_WRITE)->setCallbacks(new CocokWaktu());
  w->start();
  BLEDevice::getAdvertising()->addServiceUUID(BLEUUID((uint16_t)0x180D));
  BLEDevice::startAdvertising();
}

// ---------- server ----------
void kirim(const char *j) { if (ws.isConnected()) ws.sendTXT(j); }
void setSt(Status s) { if (st != s) { st = s; gambarUlang = true; if (s == DENGAR || s == TIDUR || s == PIKIR) teks = ""; } }
String ascii(const char *s) { String r; for (; *s; s++) if (*s >= 32 && *s < 127) r += *s; return r; }

void dariServer(WStype_t jenis, uint8_t *d, size_t n) {
  if (jenis == WStype_CONNECTED) { kirim("{\"t\":\"halo\",\"aec\":false}"); if (mauMulai) { mauMulai = false; kirim("{\"t\":\"mulai\",\"sapa\":true}"); } }
  if (jenis == WStype_DISCONNECTED) {       // HTTP 401 di sini berarti KUNCI salah
    Serial.printf("Server terputus: %.*s\n", (int)n, d ? (const char *)d : "");
    if (!luring) { kosongkan = true; setSt(TIDUR); }
  }
  if (jenis == WStype_BIN && !luring) xStreamBufferSend(keluar, d, n, 0);
  if (jenis != WStype_TEXT) return;
  JsonDocument j;
  if (deserializeJson(j, d, n)) return;
  String t = j["t"] | "";
  if (t == "halo") { const char *e = j["et"] | "jawa"; for (int i = 0; i < N_BUDAYA; i++) if (!strcmp(e, BUDAYA[i].id) && i != bud) { bud = i; bingkai(); } }
  if (luring) return;                        // pesan percakapan yang terlambat tidak mengganggu mode luring
  if (t == "status") {
    String s = j["s"] | "";
    if (s == "tidur") setSt(TIDUR);
    if (s == "dengar" && !(st == NAPAS && millis() - napasMulai < 60000)) setSt(DENGAR);
    if (s == "simak") setSt(SIMAK);
    if (s == "pikir") setSt(PIKIR);
    if (s == "bicara") setSt(BICARA);
  }
  if (t == "zentra") { teks = ascii(j["teks"] | ""); teksMulai = millis(); gambarUlang = true; }
  if (t == "putus") kosongkan = true;
  if (t == "kartu") { telp = ascii(j["tel"] | ""); nomor = ascii(j["teks"][0] | ""); telpMulai = millis(); gambarUlang = true; }
  if (t == "galat") { galat = ascii(j["teks"] | "Ada gangguan. Coba lagi."); galatMulai = millis(); gambarUlang = true; }
  if (t == "aksi" && !strcmp(j["n"] | "", "napas")) { napasMulai = millis(); setSt(NAPAS); }
}
void tekan() {
  if (st == TIDUR) {
    luring = !(PAKAI_WIFI && ws.isConnected());
    if (!luring) { kirim("{\"t\":\"mulai\",\"sapa\":true}"); return; }
    ucap = false; ucapKeras = awalanN = 0;
    jawabBank(J_SAPA);
  }
  else if (st == NAPAS) { tm_.sepi = millis(); setSt(DENGAR); }
  else if (luring) {
    if (st == BICARA || st == PIKIR) { tm_.j = -1; kosongkan = true; tm_.sepi = millis(); setSt(DENGAR); }
    else { tm_.j = -1; setSt(TIDUR); }
  }
  else if (st == BICARA || st == PIKIR) { kosongkan = true; kirim("{\"t\":\"potong\"}"); }
  else { mauMulai = false; kirim("{\"t\":\"akhiri\"}"); setSt(TIDUR); }
}

// ---------- layar ----------
void bingkai() {
  const Budaya &b = BUDAYA[bud];
  uint16_t *pal = (uint16_t *)b.pal;
  uint8_t *p = (uint8_t *)b.bing;
  lcd->fillRect(TEPI, TEPI, 240 - 2 * TEPI, 280 - 2 * TEPI, DASAR);
  lcd->drawIndexedBitmap(0, 0, p, pal, 240, TEPI);
  lcd->drawIndexedBitmap(0, 280 - TEPI, p + 240 * TEPI, pal, 240, TEPI);
  lcd->drawIndexedBitmap(0, TEPI, p + 480 * TEPI, pal, TEPI, 280 - 2 * TEPI);
  lcd->drawIndexedBitmap(240 - TEPI, TEPI, p + 480 * TEPI + TEPI * (280 - 2 * TEPI), pal, TEPI, 280 - 2 * TEPI);
  gambarUlang = true;
}
void tengah(Arduino_GFX *g, const GFXfont *f, const String &s, int cx, int y, uint16_t w) {
  int16_t x1, y1;
  uint16_t lb, tg;
  g->setFont(f);
  g->setTextColor(w);
  g->getTextBounds(s, 0, 0, &x1, &y1, &lb, &tg);
  g->setCursor(cx - lb / 2 - x1, y);
  g->print(s);
}
// Tara: sprite 8 bit terkompresi RLE. Urutan frame: diam 6, simak 4, pikir 4, bicara 4x3, napas 6
void tara(int k) {
  const uint8_t *p = taraPx + taraOff[k];
  uint16_t *d = orb->getFramebuffer();
  for (int i = 0; i < TARA * TARA;) {
    uint8_t v = *p++;
    int n = 1;
    if (v > 127) { n = v - 126; v = *p++; }
    uint16_t w = taraPal[v];
    while (n-- && i < TARA * TARA) d[i++] = w;
  }
}
String halaman() {           // bagian kalimat yang sedang diucapkan
  long t = millis() - teksMulai;
  int i = 0, n = teks.length();
  String h;
  while (i < n) {
    int k = min(n, i + 34);       // muat dua baris
    if (k < n) { int s = teks.lastIndexOf(' ', k); if (s > i) k = s; }
    h = teks.substring(i, k);
    h.trim();
    t -= h.length() * 62;
    if (t < 0) break;
    i = k;
  }
  return h;
}
void gambarTeks(const String &s, uint16_t w) {
  static String lama = "?";
  if (s == lama && !gambarUlang) return;
  lama = s;
  tek->fillScreen(DASAR);
  tek->setFont(&Sedang);
  String b;
  int y = 18, i = 0, n = s.length();
  while (i < n) {
    int k = s.indexOf(' ', i);
    if (k < 0) k = n;
    String c = b.length() ? b + " " + s.substring(i, k) : s.substring(i, k);
    int16_t x1, y1;
    uint16_t lb, tg;
    tek->getTextBounds(c, 0, 0, &x1, &y1, &lb, &tg);
    if (lb > 176 && b.length()) { tengah(tek, &Sedang, b, 90, y, w); y += 20; b = s.substring(i, k); } else b = c;
    i = k + 1;
  }
  tengah(tek, &Sedang, b, 90, y, w);
  tek->flush();
}
void gambarJudul(const char *s, uint16_t w) { lcd->fillRect(TEPI, TEPI, 180, 22, DASAR); tengah(lcd, &Kecil, s, 120, 46, w); }
void gambar() {
  static String jamLama;
  static int hrLama = -1;
  static bool tarikLama, tidurLama = false;
  float t = millis() / 1000.0f;
  if (telp.length() && millis() - telpMulai > TELP_LAMA) { telp = ""; gambarUlang = true; }
  if (galat.length() && millis() - galatMulai > 5000) { galat = ""; gambarUlang = true; }
  String ajak = "Telepon " + telp;
  const uint16_t HIJAU = RGB565(127, 224, 180), JINGGA = RGB565(255, 183, 101);
  if (st == TIDUR) {
    tidurLama = true;
    struct tm k;
    char j[6] = "--.--";
    if (getLocalTime(&k, 0)) strftime(j, 6, "%H.%M", &k);
    if (gambarUlang || jamLama != j || hrLama != hr) {
      jamLama = j;
      hrLama = hr;
      lcd->fillRect(TEPI, TEPI, 180, 220, DASAR);
      if (hr) tengah(lcd, &Kecil, String(hr) + " bpm", 120, 48, JINGGA);
      tengah(lcd, &Besar, j[0] == '-' ? "00.00" : j, 120, 104, RGB565_WHITE);
      tara(0);
      lcd->draw16bitRGBBitmap(50, 110, orb->getFramebuffer(), TARA, 122);
      tengah(lcd, &Kecil, telp.length() ? ajak.c_str() : "Ketuk untuk bicara", 120, 246, telp.length() ? JINGGA : RGB565_WHITE);
      gambarUlang = false;
    }
    return;
  }
  if (tidurLama) { tidurLama = false; gambarUlang = true; lcd->fillRect(TEPI, TEPI, 180, 220, DASAR); }   // sisa angka jam
  bool dgr = st == DENGAR || st == SIMAK;
  int k = 0;
  if (st == NAPAS) {
    float l = (millis() - napasMulai) / 1000.0f, p = fmodf(l, 10);
    bool tarik = p < 4;
    if (l >= 60) { setSt(DENGAR); return; }
    k = 26 + (int)(5 * (tarik ? (1 - cosf(p / 4 * PI)) / 2 : (1 + cosf((p - 4) / 6 * PI)) / 2) + .5f);
    if (gambarUlang || tarik != tarikLama) gambarJudul(tarik ? "Tarik napas" : "Lepaskan", RGB565_WHITE);
    tarikLama = tarik;
    gambarTeks(String((int)ceilf(60 - l)) + " detik", RGB565_WHITE);
  } else {
    if (gambarUlang) gambarJudul(telp.length() ? ajak.c_str() : st == SAMBUNG ? "Menyambung" : st == DENGAR ? "Mendengarkan" : st == SIMAK ? "Aku menyimak" : st == PIKIR ? "Sebentar" : "Ketuk untuk menyela", telp.length() ? JINGGA : dgr ? HIJAU : RGB565_WHITE);
    gambarTeks(st == BICARA ? halaman() : galat.length() ? galat : telp.length() ? "Telepon " + nomor : hr ? String(hr) + " bpm" : String(""), st == BICARA ? RGB565_WHITE : JINGGA);
    if (st == BICARA) k = 14 + (int)(t / 2.6f * 4) % 4 * 3 + (lev < .12f ? 0 : lev < .42f ? 1 : 2);
    else if (st == SIMAK) k = 6 + (int)(t / 3 * 4) % 4;
    else if (st == DENGAR) k = (int)(t / 4 * 6) % 6;
    else k = 10 + (int)(t / 2.4f * 4) % 4;
  }
  gambarUlang = false;
  tara(k);
  if (dgr) for (int i = 0; i < 2 + 4 * lev; i++) orb->drawCircle(70, 70, 69 - i, HIJAU);
  orb->flush();
  if (!mainkan) lev = lev * .92f;
}

// ---------- mulai ----------
void setup() {
  pinMode(PIN_DAYA, OUTPUT);             // paling awal, supaya tombol PWR tidak perlu ditahan lama
  digitalWrite(PIN_DAYA, HIGH);
  pinMode(PIN_PWR, INPUT_PULLUP);
  Serial.begin(115200);
  Wire.begin(PIN_SDA, PIN_SCL, 400000);
  mulaiWaktu();
  lcd->begin(40000000);
  orb = new Arduino_Canvas(TARA, TARA, lcd, 50, 54);
  tek = new Arduino_Canvas(180, 46, lcd, TEPI, 200);
  if (!orb->begin(GFX_SKIP_OUTPUT_BEGIN) || !tek->begin(GFX_SKIP_OUTPUT_BEGIN)) Serial.println("Memori layar kurang");
  bingkai();
  gambar();
  pinMode(LCD_BL, OUTPUT);
  digitalWrite(LCD_BL, HIGH);
  pinMode(PIN_SENTUH, INPUT_PULLUP);
  attachInterrupt(PIN_SENTUH, isrSentuh, FALLING);

  masuk = xStreamBufferCreate(PCM_BLOK * 12, 1);
  keluar = xStreamBufferCreate(SR * 2, PCM_BLOK);        // 1 detik; server mengirim paling cepat 0,45 detik lebih awal
  mulaiSuara();
  xTaskCreate(tugasMik, "mik", 4096, NULL, 6, NULL);
  xTaskCreate(tugasSpeaker, "speaker", 4096, NULL, 6, NULL);

  mini.siap();
  if (!mulaiMax()) Serial.println("MAX30102 tidak ditemukan, dicoba lagi tiap 3 detik. Percakapan tetap bisa dipakai.");
  mulaiBle();
  xTaskCreate(tugasNadi, "nadi", 4096, NULL, 3, NULL);

#if PAKAI_WIFI
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_NAMA, WIFI_SANDI);
  configTime(7 * 3600, 0, "id.pool.ntp.org", "pool.ntp.org");   // WIB
  ws.begin(SERVER_IP, SERVER_PORT, "/ws", "");
  ws.setExtraHeaders("X-Zentra-Kunci: " KUNCI);
  ws.onEvent(dariServer);
  ws.setReconnectInterval(3000);
  ws.enableHeartbeat(15000, 4000, 2);     // laptop mati atau tidur diketahui tanpa menunggu TCP
#endif
  Serial.printf("Memori bebas: %u\n", ESP.getFreeHeap());
}

void loop() {
  alignas(4) static uint8_t b[(WEBSOCKETS_MAX_HEADER_SIZE + 3) / 4 * 4 + PCM_BLOK];
  static unsigned long tGambar = 0, tNadi = 0, tSentuh = 0, tWifi = 0, tLog = 0, tPwr = 0;
  static int sambung = 0, hrKirim = 0;
  static bool pwrLepas = false;
  bool wifi = PAKAI_WIFI && WiFi.isConnected();
  if (wifi || ws.isConnected()) ws.loop();             // tanpa Wi-Fi, percobaan sambung hanya menahan loop
  if (wifi) tWifi = millis();
  else if (PAKAI_WIFI && millis() - tWifi > 30000) { tWifi = millis(); WiFi.disconnect(); WiFi.begin(WIFI_NAMA, WIFI_SANDI); }
  if (sambung != wifi + ws.isConnected()) { sambung = wifi + ws.isConnected(); gambarUlang = true; }
  while (xStreamBufferBytesAvailable(masuk) >= PCM_BLOK) {
    size_t n = xStreamBufferReceive(masuk, b + WEBSOCKETS_MAX_HEADER_SIZE, PCM_BLOK, 0);
    if (luring) { if (n == PCM_BLOK && (st == DENGAR || st == SIMAK)) dengarLuring((int16_t *)(b + WEBSOCKETS_MAX_HEADER_SIZE)); }
    else if (ws.isConnected() && n) ws.sendBIN(b, n, true);
  }
  if (luring) {
    putarLuring();
    if (st == DENGAR && millis() - tm_.sepi > 45000) setSt(TIDUR);
  }
  if (sentuh) {                        // IRQ berulang selama jari menempel, jadi hanya sentuhan setelah jeda yang dihitung
    sentuh = false;
    if (millis() - tSentuh > 300) tekan();
    tSentuh = millis();
  }
  if (digitalRead(PIN_PWR)) { pwrLepas = true; tPwr = millis(); }
  else if (pwrLepas && millis() - tPwr > 2000) {       // daya baterai putus saat tombol dilepas; dengan USB, papan mulai ulang
    digitalWrite(LCD_BL, LOW);
    digitalWrite(PIN_DAYA, LOW);
    while (!digitalRead(PIN_PWR)) delay(10);
    delay(1000);
    ESP.restart();
  }
  if (millis() - tNadi > 2000) {
    tNadi = millis();
    int h = hr;
    if (h || hrKirim) { char j[32]; snprintf(j, 32, "{\"t\":\"nadi\",\"hr\":%d}", h); kirim(j); hrKirim = h; }   // 0 menghapus angka lama di server
  }
  if (millis() - tLog > 3000) {
    tLog = millis();
    if (Serial) Serial.printf("wifi %d server %d status %d mik/speaker %.2f ir %ld kontak %d bpm %d memori %u\n", wifi, ws.isConnected(), (int)st, (float)lev, (long)irKini, kontak, (int)hr, ESP.getFreeHeap());
  }
  if (millis() - tGambar > 70) { tGambar = millis(); gambar(); }
  delay(2);
}
