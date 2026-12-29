// ZENTRA: MAX30102 + ESP32 -> Bluetooth LE Heart Rate Service (0x180D)
// Pustaka: "SparkFun MAX3010x Pulse and Proximity Sensor Library". Papan: ESP32 Dev Module.
// Kabel: VIN-3V3, GND-GND, SDA-GPIO21, SCL-GPIO22
// Purwarupa riset, bukan alat medis. Belum divalidasi terhadap alat acuan.
#include <Wire.h>
#include "MAX30105.h"
#include "heartRate.h"
#include <BLEDevice.h>
#include <BLEServer.h>
#include <BLEUtils.h>
#include <BLE2902.h>

const long IR_KULIT = 50000;   // di bawah ini sensor dianggap tidak menempel; sesuaikan dengan casing
const byte N = 8;              // jumlah jarak antardenyut yang diambil mediannya

MAX30105 sensor;
BLECharacteristic *hrm;
bool terhubung = false;
float jarak[N];
byte isi = 0, pos = 0;
unsigned long denyutTerakhir = 0, kirimTerakhir = 0;

class Status : public BLEServerCallbacks {
  void onConnect(BLEServer *) override { terhubung = true; }
  void onDisconnect(BLEServer *) override { terhubung = false; BLEDevice::startAdvertising(); }
};

float medianBpm() {
  if (isi < 4) return 0;
  float a[N];
  memcpy(a, jarak, sizeof(float) * isi);
  for (byte i = 1; i < isi; i++)
    for (byte j = i; j > 0 && a[j - 1] > a[j]; j--) { float t = a[j]; a[j] = a[j - 1]; a[j - 1] = t; }
  float m = isi % 2 ? a[isi / 2] : (a[isi / 2 - 1] + a[isi / 2]) / 2;
  return 60000.0 / m;
}

void setup() {
  Serial.begin(115200);
  Wire.begin(21, 22);
  if (!sensor.begin(Wire, I2C_SPEED_FAST)) {
    Serial.println("MAX30102 tidak ditemukan. Periksa kabel.");
    while (true) delay(1000);
  }
  sensor.setup();
  sensor.setPulseAmplitudeRed(0x0A);
  sensor.setPulseAmplitudeGreen(0);

  BLEDevice::init("ZENTRA");
  BLEServer *server = BLEDevice::createServer();
  server->setCallbacks(new Status());
  BLEService *layanan = server->createService(BLEUUID((uint16_t)0x180D));
  hrm = layanan->createCharacteristic(BLEUUID((uint16_t)0x2A37), BLECharacteristic::PROPERTY_NOTIFY);
  hrm->addDescriptor(new BLE2902());
  layanan->start();
  BLEDevice::getAdvertising()->addServiceUUID(BLEUUID((uint16_t)0x180D));
  BLEDevice::startAdvertising();
}

void loop() {
  long ir = sensor.getIR();
  bool menempel = ir > IR_KULIT;
  unsigned long kini = millis();

  if (!menempel) {
    isi = pos = 0;
    denyutTerakhir = 0;
  } else if (checkForBeat(ir)) {
    unsigned long d = kini - denyutTerakhir;
    if (denyutTerakhir && d > 300 && d < 2000) {   // 30-200 bpm
      jarak[pos] = d;
      pos = (pos + 1) % N;
      if (isi < N) isi++;
    }
    denyutTerakhir = kini;
  }
  if (denyutTerakhir && kini - denyutTerakhir > 3000) isi = pos = 0;   // sinyal hilang

  if (terhubung && kini - kirimTerakhir >= 1000) {
    kirimTerakhir = kini;
    // bit 2: status kontak didukung, bit 1: sensor menempel
    uint8_t paket[2] = { (uint8_t)(menempel ? 0x06 : 0x04), (uint8_t)(medianBpm() + 0.5) };
    hrm->setValue(paket, 2);
    hrm->notify();
  }
}
