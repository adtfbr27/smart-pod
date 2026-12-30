/**
 * ==============================================================================
 * Project       : Smart Proof-of-Delivery (IoT Handover Verification Node)
 * Microcontroller: ESP8266 WeMos D1 R1 (ESP-12E, Arduino Uno Form Factor, CH340G)
 * Board IDE      : LOLIN(WeMos) D1 R1
 * Peripherals   : GPS Neo-6M GY-GPS6MV2 (UART) + RFID RC522 (SPI)
 * Course        : IoT Programming Course • 2026
 * Target Journal: SINTA-4 / SINTA-3 Indexed Research Publication
 * ==============================================================================
 * 
 * Pin Configuration (WeMos D1 R1 — BUKAN NodeMCU!):
 * -------------------------------------------------------------
 * RFID-RC522 (Hardware SPI):
 *   - 3.3V -> 3.3V (PERINGATAN: JANGAN KE 5V!)
 *   - GND  -> GND
 *   - RST  -> D2 (GPIO 16)
 *   - MISO -> D12/MISO atau D12/MISO/D6 (GPIO 12 - MISO)
 *   - MOSI -> D11/MOSI atau D11/MOSI/D7 (GPIO 13 - MOSI)
 *   - SCK  -> D13/SCK  atau D13/SCK/D5  (GPIO 14 - SCK)
 *   - SDA  -> D10/SS (GPIO 15 - CS/SS)
 *   - IRQ  -> Kosong (tidak dipakai)
 * 
 * GPS Neo-6M (GY-GPS6MV2, SoftwareSerial):
 *   - VCC  -> 3.3V (atau 5V khusus GPS jika LED redup)
 *   - GND  -> GND
 *   - TX   -> D15/SCL atau D15/SCL/D3 (GPIO 5  - ESP8266 Software RX)
 *   - RX   -> D14/SDA atau D14/SDA/D4 (GPIO 4  - ESP8266 Software TX)
 * 
 * Built-in LED: TX1/D9 (GPIO 2 - Onboard Blue LED, Active LOW)
 * 
 * CATATAN PENTING WeMos D1 R1:
 *   - Pin kembar (D15=D3, D14=D4, D13=D5, D12=D6, D11=D7) terhubung ke GPIO yang sama (pakai salah satu saja).
 *   - JANGAN pasang/tumpuk Shield HY-M302 saat menjalankan sistem Smart PoD.
 *   - JANGAN gunakan RX<-D0 (GPIO 3), TX->D1 (GPIO 1), atau D8 (GPIO 0 Flash boot pin).
 * ==============================================================================
 */

#include <SPI.h>
#include <MFRC522.h>
#include <SoftwareSerial.h>
#include <TinyGPSPlus.h>
#include <ESP8266WiFi.h>
#include <ESP8266WiFiMulti.h>
#include <WiFiManager.h>
#include <PubSubClient.h>
#include <ArduinoJson.h>
#include "secrets.h"

// ------------------------------------------------------------------------------
// Pin Definitions
// ------------------------------------------------------------------------------
#define PIN_RC522_RST    16  // WeMos D1 R1: D2 (GPIO 16)
#define PIN_RC522_SS     15  // WeMos D1 R1: D10/SS (GPIO 15)
#define PIN_GPS_RX        5  // WeMos D1 R1: D15/SCL atau D15/SCL/D3 (GPIO 5 -> ke TX GPS Neo-6M)
#define PIN_GPS_TX        4  // WeMos D1 R1: D14/SDA atau D14/SDA/D4 (GPIO 4 -> ke RX GPS Neo-6M)
#define PIN_STATUS_LED    2  // WeMos D1 R1: TX1/D9 / Onboard LED ESP-12 (GPIO 2, Active LOW)

// ------------------------------------------------------------------------------
// Network & MQTT Configuration
// (Sesuaikan dengan Hotspot HP / WiFi kampus dan IP Broker MQTT)
// ------------------------------------------------------------------------------
const char* WIFI_SSID       = WIFI_SSID_SECRET;
const char* WIFI_PASSWORD   = WIFI_PASSWORD_SECRET;
const char* MQTT_BROKER     = "broker.hivemq.com"; // Bisa ganti ke IP server lokal / Mosquitto
const int   MQTT_PORT       = 1883;
const char* MQTT_TOPIC_TELEMETRY = "iot/pod/telemetry";
const char* MQTT_TOPIC_STATUS    = "iot/pod/status";

// Hybrid WiFiMulti + Non-Blocking WiFiManager Captive Portal Settings
const char* PORTAL_AP_NAME                = "SmartPoD-Setup";
const uint16_t PORTAL_TIMEOUT_SEC         = 180;   // Portal closes after 3 min if unused
const unsigned long WIFI_RETRY_MS         = 20000; // Background WiFiMulti retry every 20s
const uint8_t MAX_WIFI_FAIL_BEFORE_PORTAL = 3;     // Auto-open portal after ~60s offline
const unsigned long PORTAL_BLINK_MS       = 500;   // Visual blink interval in portal mode

// ------------------------------------------------------------------------------
// Instance Objects
// ------------------------------------------------------------------------------
MFRC522 rfid(PIN_RC522_SS, PIN_RC522_RST);
SoftwareSerial ssGps(PIN_GPS_RX, PIN_GPS_TX);
TinyGPSPlus gps;
WiFiClient espClient;
PubSubClient mqttClient(espClient);
ESP8266WiFiMulti wifiMulti;
WiFiManager wm;

// ------------------------------------------------------------------------------
// Global State Variables & Non-blocking Timers
// ------------------------------------------------------------------------------
unsigned long lastGpsDebugTime = 0;
const unsigned long GPS_DEBUG_INTERVAL = 3000; // Log GPS status tiap 3 detik
unsigned long lastMqttReconnectAttempt = 0;

bool portalActive = false;
unsigned long lastWifiRetryTime = 0;
unsigned long lastPortalBlinkTime = 0;
uint8_t consecutiveWifiFails = 0;

String lastScannedUid = "";
unsigned long lastScanTime = 0;
const unsigned long DEBOUNCE_TIME = 2500; // Mencegah multi-scan kartu yang sama dalam 2.5s

// ------------------------------------------------------------------------------
// Function Prototypes
// ------------------------------------------------------------------------------
void registerKnownNetworks();
void startPortalMode(const char* reason);
void setupWiFi();
void handleWiFiAndPortal();
void handleSerialCommands();
void connectMQTT();
void processGpsStream();
void handleRfidScan();
void publishDeliveryProof(const String& rfidUid, double lat, double lon, float hdop, int sats, const String& timeIso);
void blinkLed(int times, int delayMs);

// ==============================================================================
// SETUP
// ==============================================================================
void setup() {
  pinMode(PIN_STATUS_LED, OUTPUT);
  digitalWrite(PIN_STATUS_LED, HIGH); // Turn OFF onboard LED initially

  // Inisialisasi Serial Monitor (USB)
  Serial.begin(115200);
  delay(100);
  Serial.println("\n\n=======================================================");
  Serial.println("  Smart Proof-of-Delivery - ESP8266 WeMos D1 R1 Node");
  Serial.println("  Research Prototype for SINTA-4 Publication");
  Serial.println("=======================================================");

  // Inisialisasi SPI Bus & RFID Reader
  SPI.begin();
  rfid.PCD_Init();
  delay(50);
  rfid.PCD_SetAntennaGain(rfid.RxGain_max); // Gain maksimum 48 dB untuk bantu baca e-KTP / 7-byte UID
  byte v = rfid.PCD_ReadRegister(rfid.VersionReg);
  Serial.print("[RFID] MFRC522 Firmware Version: 0x");
  Serial.println(v, HEX);
  if (v == 0x00 || v == 0xFF) {
    Serial.println("[RFID WARNING] Reader RC522 tidak terdeteksi! Periksa kabel SPI.");
  } else {
    Serial.println("[RFID OK] RC522 Reader siap membaca kartu.");
    Serial.println("[RFID] Antenna RxGain diset ke MAX (48 dB).");
  }

  // Inisialisasi SoftwareSerial untuk GPS (Default baudrate Neo-6M: 9600)
  ssGps.begin(9600);
  Serial.println("[GPS OK] Serial GPS diaktifkan pada baudrate 9600 (RX=GPIO5/D15, TX=GPIO4/D14).");

  // Inisialisasi Wi-Fi & MQTT
  setupWiFi();
  mqttClient.setServer(MQTT_BROKER, MQTT_PORT);
  mqttClient.setBufferSize(512); // WAJIB: cegah payload JSON >256B gagal terpublish di PubSubClient
  mqttClient.setSocketTimeout(3); // Cegah reconnect MQTT mem-block polling RFID terlalu lama

  // Indikasi Setup Selesai (Blink 2x)
  blinkLed(2, 100);
  Serial.println("[SYSTEM READY] Silakan dekatkan kartu RFID untuk verifikasi serah terima.\n");
}

// ==============================================================================
// MAIN LOOP (Non-Blocking)
// ==============================================================================
void loop() {
  // 1. Baca aliran data NMEA dari GPS secara terus-menerus
  processGpsStream();

  // 2. Cek deteksi kartu RFID terlebih dahulu agar polling tetap responsif
  handleRfidScan();

  // 3. Kelola koneksi WiFiMulti / captive portal non-blocking & perintah Serial
  handleWiFiAndPortal();
  handleSerialCommands();

  // 4. Jaga koneksi MQTT tetap aktif (hanya saat tidak di mode Portal)
  if (!portalActive && WiFi.status() == WL_CONNECTED) {
    if (!mqttClient.connected()) {
      unsigned long now = millis();
      if (now - lastMqttReconnectAttempt > 10000) {
        lastMqttReconnectAttempt = now;
        connectMQTT();
      }
    } else {
      mqttClient.loop();
    }
  }

  // 5. Log periodik status satelit GPS (setiap 3 detik)
  if (millis() - lastGpsDebugTime >= GPS_DEBUG_INTERVAL) {
    lastGpsDebugTime = millis();
    if (gps.location.isValid()) {
      Serial.printf("[GPS LOCK] Lat: %.6f | Lon: %.6f | Satelit: %d | HDOP: %.2f\n",
                    gps.location.lat(), gps.location.lng(), gps.satellites.value(), gps.hdop.hdop());
    } else {
      Serial.printf("[GPS ACQUIRING] Mencari satelit... Sat: %u | NMEA Chars: %lu | Valid NMEA: %lu | Failed: %lu\n",
                    (unsigned int)gps.satellites.value(),
                    (unsigned long)gps.charsProcessed(),
                    (unsigned long)gps.passedChecksum(),
                    (unsigned long)gps.failedChecksum());
    }
  }

  // Hindari starvation WDT (Watchdog Timer) pada ESP8266
  yield();
}

// ==============================================================================
// Helper Functions
// ==============================================================================

/**
 * Membaca data serial NMEA dari modul GPS Neo-6M
 */
void processGpsStream() {
  while (ssGps.available() > 0) {
    gps.encode(ssGps.read());
  }
}

/**
 * Memeriksa dan membaca kartu RFID saat didekatkan
 */
void handleRfidScan() {
  // Cek kartu via REQA (PICC_IsNewCardPresent), lalu fallback WUPA (PICC_WakeupA) untuk e-KTP/ISO14443A
  bool cardDetected = rfid.PICC_IsNewCardPresent();
  if (!cardDetected) {
    byte atqa[2];
    byte atqaSize = sizeof(atqa);
    MFRC522::StatusCode st = rfid.PICC_WakeupA(atqa, &atqaSize);
    if (st == MFRC522::STATUS_OK || st == MFRC522::STATUS_COLLISION) {
      cardDetected = true;
    }
  }
  if (!cardDetected) {
    return;
  }

  // Baca serial number kartu (mendukung 4-byte, 7-byte e-KTP, 10-byte UID)
  if (!rfid.PICC_ReadCardSerial()) {
    static unsigned long lastFailLog = 0;
    if (millis() - lastFailLog > 1000) {
      lastFailLog = millis();
      Serial.println("[RFID DEBUG] Kartu ISO 14443-A terdeteksi (ATQA OK), gagal baca UID — tempel lebih rapat & tahan 1 detik.");
    }
    return;
  }

  // Konversi UID ke String HEX (contoh: "4A:7C:9B:12")
  String uidStr = "";
  for (byte i = 0; i < rfid.uid.size; i++) {
    if (rfid.uid.uidByte[i] < 0x10) uidStr += "0";
    uidStr += String(rfid.uid.uidByte[i], HEX);
    if (i < rfid.uid.size - 1) uidStr += ":";
  }
  uidStr.toUpperCase();

  // Debouncing agar kartu yang sama tidak terscan berkali-kali
  if (uidStr == lastScannedUid && (millis() - lastScanTime < DEBOUNCE_TIME)) {
    rfid.PICC_HaltA();
    rfid.PCD_StopCrypto1();
    return;
  }

  lastScannedUid = uidStr;
  lastScanTime = millis();

  // Feedback LED kedip 1x panjang menandakan scan berhasil
  blinkLed(1, 200);

  Serial.println("\n-------------------------------------------------------");
  Serial.println("  [EVENT] RFID RECIPIENT TOKEN DETECTED!");
  Serial.print  ("  Token UID    : "); Serial.println(uidStr);
  MFRC522::PICC_Type piccType = rfid.PICC_GetType(rfid.uid.sak);
  Serial.print  ("  Card Type    : "); Serial.print(rfid.PICC_GetTypeName(piccType));
  Serial.printf (" (%d-byte UID)\n", rfid.uid.size);

  // Ambil data koordinat GPS saat event serah terima
  double currentLat = 0.0;
  double currentLon = 0.0;
  float currentHdop = 99.9;
  int satellitesCount = gps.satellites.value();
  String timestampIso = "";

  if (gps.location.isValid()) {
    currentLat = gps.location.lat();
    currentLon = gps.location.lng();
    currentHdop = gps.hdop.hdop();
    Serial.printf("  Coordinates  : Lat %.6f, Lon %.6f\n", currentLat, currentLon);
    Serial.printf("  GPS Accuracy : HDOP %.2f, Satellites: %d\n", currentHdop, satellitesCount);
  } else {
    // Fallback simulasi jika pengujian dilakukan di dalam ruangan tanpa fix satelit
    Serial.println("  [NOTE] GPS belum lock satelit. Menggunakan status NO_FIX / Ruangan.");
    currentLat = -6.208800; // Contoh koordinat referensi
    currentLon = 106.845600;
    currentHdop = 1.20;
  }

  // Format Waktu
  if (gps.time.isValid() && gps.date.isValid()) {
    char timeBuf[30];
    snprintf(timeBuf, sizeof(timeBuf), "%04d-%02d-%02dT%02d:%02d:%02dZ",
             gps.date.year(), gps.date.month(), gps.date.day(),
             gps.time.hour(), gps.time.minute(), gps.time.second());
    timestampIso = String(timeBuf);
  } else {
    timestampIso = "2026-11-23T19:00:00Z"; // Default fallback
  }

  // Publikasikan paket bukti digital ke Cloud/Backend via MQTT
  publishDeliveryProof(uidStr, currentLat, currentLon, currentHdop, satellitesCount, timestampIso);

  // Hentikan komunikasi dengan kartu saat ini
  rfid.PICC_HaltA();
  rfid.PCD_StopCrypto1();
  Serial.println("-------------------------------------------------------\n");
}

/**
 * Menyusun JSON payload dan mengirimkannya melalui MQTT
 */
void publishDeliveryProof(const String& rfidUid, double lat, double lon, float hdop, int sats, const String& timeIso) {
  // Buat dokumen JSON berukuran efisien (ArduinoJson v6/v7 compatible)
  StaticJsonDocument<384> doc;

  doc["device_id"]    = "ESP8266-POD-NODE-01";
  doc["event_type"]   = "PROOF_OF_DELIVERY_TAP";
  doc["rfid_uid"]     = rfidUid;
  doc["timestamp"]    = timeIso;
  doc["millis_uptime"]= millis();

  JsonObject location = doc.createNestedObject("location");
  location["latitude"]    = lat;
  location["longitude"]   = lon;
  location["hdop"]        = hdop;
  location["satellites"]  = sats;
  location["is_gps_lock"] = gps.location.isValid();

  char jsonBuffer[384];
  serializeJson(doc, jsonBuffer);

  Serial.println("[PAYLOAD JSON READY]:");
  Serial.println(jsonBuffer);

  if (mqttClient.connected()) {
    bool pubSuccess = mqttClient.publish(MQTT_TOPIC_TELEMETRY, jsonBuffer, false);
    if (pubSuccess) {
      Serial.println("[MQTT SUCCESS] Payload terkirim ke broker topic: " + String(MQTT_TOPIC_TELEMETRY));
      blinkLed(3, 50); // Blink 3x cepat tanda kirim sukses
    } else {
      Serial.println("[MQTT FAILED] Gagal mempublikasikan payload ke MQTT.");
    }
  } else {
    Serial.println("[MQTT OFFLINE] Broker tidak terhubung. Data dicatat secara lokal pada Serial.");
  }
}

/**
 * Daftarkan Wi-Fi tersimpan di flash + daftar Wi-Fi cadangan dari secrets.h ke ESP8266WiFiMulti
 */
void registerKnownNetworks() {
  // Baca kredensial tersimpan di flash SEBELUM WiFi.persistent(false) dipanggil
  String savedSsid = WiFi.SSID();
  String savedPass = WiFi.psk();
  if (savedSsid.length() > 0) {
    wifiMulti.addAP(savedSsid.c_str(), savedPass.c_str());
    Serial.println("[WIFI] Loaded saved flash SSID: " + savedSsid);
  }

  if (strlen(WIFI_SSID) > 0 && strcmp(WIFI_SSID, "YOUR_WIFI_24GHZ_SSID") != 0) {
    wifiMulti.addAP(WIFI_SSID, WIFI_PASSWORD);
    Serial.println("[WIFI] Registered primary SSID: " + String(WIFI_SSID));
  }

#ifdef WIFI_SSID_2_SECRET
  if (strlen(WIFI_SSID_2_SECRET) > 0) {
    wifiMulti.addAP(WIFI_SSID_2_SECRET, WIFI_PASSWORD_2_SECRET);
    Serial.println("[WIFI] Registered backup SSID #2: " + String(WIFI_SSID_2_SECRET));
  }
#endif

#ifdef WIFI_SSID_3_SECRET
  if (strlen(WIFI_SSID_3_SECRET) > 0) {
    wifiMulti.addAP(WIFI_SSID_3_SECRET, WIFI_PASSWORD_3_SECRET);
    Serial.println("[WIFI] Registered backup SSID #3: " + String(WIFI_SSID_3_SECRET));
  }
#endif
}

/**
 * Buka Captive Portal WiFiManager non-blocking (GPS & RFID tetap jalan)
 */
void startPortalMode(const char* reason) {
  Serial.println("\n[WIFI PORTAL] Membuka AP \"" + String(PORTAL_AP_NAME) + "\" (" + String(reason) + ")");
  Serial.println("[WIFI PORTAL] Konek HP ke Wi-Fi \"" + String(PORTAL_AP_NAME) + "\" -> buka http://192.168.4.1");
  Serial.printf("[WIFI PORTAL] Timeout: %u detik | GPS & RFID tetap aktif.\n", PORTAL_TIMEOUT_SEC);

  // Aktifkan persistence agar Wi-Fi baru yang dipilih lewat HP tersimpan ke flash
  WiFi.persistent(true);
  wm.setDebugOutput(false);
  wm.setConfigPortalBlocking(false);
  wm.setConfigPortalTimeout(PORTAL_TIMEOUT_SEC);
  wm.setConnectTimeout(15);
  wm.setBreakAfterConfig(true);
  wm.setWiFiAutoReconnect(true);
  wm.startConfigPortal(PORTAL_AP_NAME);

  portalActive = true;
  lastPortalBlinkTime = millis();
}

/**
 * Koneksi awal ke Jaringan Wi-Fi (Hybrid ESP8266WiFiMulti + Fallback WiFiManager Portal)
 */
void setupWiFi() {
  WiFi.mode(WIFI_STA);
  WiFi.hostname("SmartPoD-Node-01");
  registerKnownNetworks();

  // Matikan persistence agar wifiMulti.run() tidak menimpa Wi-Fi pilihan user di flash
  WiFi.persistent(false);
  Serial.println("[WIFI] Memindai Wi-Fi dikenal (ESP8266WiFiMulti)...");

  unsigned long startMs = millis();
  while (millis() - startMs < 10000) {
    processGpsStream();
    if (wifiMulti.run(5000) == WL_CONNECTED) {
      break;
    }
    digitalWrite(PIN_STATUS_LED, !digitalRead(PIN_STATUS_LED));
    yield();
  }

  if (WiFi.status() == WL_CONNECTED) {
    digitalWrite(PIN_STATUS_LED, HIGH); // LED OFF
    consecutiveWifiFails = 0;
    Serial.printf("[WIFI OK] Terhubung ke %s | RSSI: %d dBm | IP: %s\n",
                  WiFi.SSID().c_str(), WiFi.RSSI(), WiFi.localIP().toString().c_str());
  } else {
    lastWifiRetryTime = millis();
    startPortalMode("Tidak ada Wi-Fi dikenal ditemukan saat boot");
  }
}

/**
 * Menjaga koneksi WiFiMulti di background dan memproses portal non-blocking
 */
void handleWiFiAndPortal() {
  if (portalActive) {
    wm.process();

    // Kedipkan LED biru pelan (500ms) sebagai indikator visual Portal Mode aktif
    if (millis() - lastPortalBlinkTime >= PORTAL_BLINK_MS) {
      lastPortalBlinkTime = millis();
      digitalWrite(PIN_STATUS_LED, !digitalRead(PIN_STATUS_LED));
    }

    if (WiFi.status() == WL_CONNECTED) {
      portalActive = false;
      digitalWrite(PIN_STATUS_LED, HIGH);
      String newSsid = WiFi.SSID();
      String newPass = WiFi.psk();
      if (newSsid.length() > 0) {
        wifiMulti.addAP(newSsid.c_str(), newPass.c_str());
      }
      WiFi.persistent(false);
      consecutiveWifiFails = 0;
      lastMqttReconnectAttempt = 0; // Segera reconnect MQTT
      Serial.printf("\n[WIFI PORTAL OK] Terhubung ke %s | RSSI: %d dBm | IP: %s\n",
                    newSsid.c_str(), WiFi.RSSI(), WiFi.localIP().toString().c_str());
    } else if (!wm.getConfigPortalActive()) {
      portalActive = false;
      digitalWrite(PIN_STATUS_LED, HIGH);
      WiFi.mode(WIFI_STA);
      WiFi.persistent(false);
      lastWifiRetryTime = millis();
      consecutiveWifiFails = 0;
      Serial.println("\n[WIFI PORTAL] Timeout — lanjut mode offline + background WiFiMulti retry.");
    }
    return;
  }

  if (WiFi.status() == WL_CONNECTED) {
    consecutiveWifiFails = 0;
    return;
  }

  // Background WiFiMulti reconnect setiap WIFI_RETRY_MS (20s)
  unsigned long now = millis();
  if (now - lastWifiRetryTime >= WIFI_RETRY_MS) {
    lastWifiRetryTime = now;
    WiFi.persistent(false);
    Serial.println("[WIFI] Mencoba sambung ulang via WiFiMulti...");
    if (wifiMulti.run(5000) == WL_CONNECTED) {
      consecutiveWifiFails = 0;
      lastMqttReconnectAttempt = 0;
      Serial.printf("[WIFI RECONNECTED] SSID: %s | RSSI: %d dBm | IP: %s\n",
                    WiFi.SSID().c_str(), WiFi.RSSI(), WiFi.localIP().toString().c_str());
    } else {
      consecutiveWifiFails++;
      Serial.printf("[WIFI] Belum terhubung (%u/%u)\n",
                    consecutiveWifiFails, MAX_WIFI_FAIL_BEFORE_PORTAL);
      if (consecutiveWifiFails >= MAX_WIFI_FAIL_BEFORE_PORTAL) {
        consecutiveWifiFails = 0;
        startPortalMode("Wi-Fi terputus >60 detik");
      }
    }
  }
}

/**
 * Perintah Serial Monitor non-blocking: PORTAL | RESETWIFI | STATUS
 */
void handleSerialCommands() {
  static String cmdBuf = "";
  while (Serial.available() > 0) {
    char c = (char)Serial.read();
    if (c == '\r') continue;
    if (c == '\n') {
      cmdBuf.trim();
      cmdBuf.toUpperCase();
      if (cmdBuf == "PORTAL") {
        startPortalMode("Perintah Serial PORTAL");
      } else if (cmdBuf == "RESETWIFI") {
        Serial.println("[WIFI] Menghapus kredensial Wi-Fi tersimpan di flash...");
        WiFi.persistent(true);
        wm.resetSettings();
        startPortalMode("Reset Wi-Fi via Serial");
      } else if (cmdBuf == "STATUS") {
        Serial.printf("[STATUS] WiFi=%s | SSID=%s | IP=%s | RSSI=%d dBm | Portal=%s | MQTT=%s | GPS=%s (Sat:%u)\n",
                      (WiFi.status() == WL_CONNECTED) ? "CONNECTED" : "DISCONNECTED",
                      WiFi.SSID().c_str(),
                      WiFi.localIP().toString().c_str(),
                      WiFi.RSSI(),
                      portalActive ? "OPEN" : "CLOSED",
                      mqttClient.connected() ? "CONNECTED" : "OFFLINE",
                      gps.location.isValid() ? "LOCK" : "NO_FIX",
                      (unsigned int)gps.satellites.value());
      } else if (cmdBuf.length() > 0) {
        Serial.println("[CMD] Perintah dikenal: PORTAL, RESETWIFI, STATUS");
      }
      cmdBuf = "";
    } else if (cmdBuf.length() < 32) {
      cmdBuf += c;
    }
  }
}

/**
 * Reconnect logic untuk MQTT Broker (dengan LWT & Retained ONLINE)
 */
void connectMQTT() {
  if (WiFi.status() != WL_CONNECTED) return;

  Serial.print("[MQTT] Menghubungkan ke Broker MQTT (" + String(MQTT_BROKER) + ")...");
  String clientId = "ESP8266Client-" + String(ESP.getChipId(), HEX);
  const char* willMsg = "{\"device\":\"ESP8266-POD-NODE-01\",\"status\":\"OFFLINE\"}";

  if (mqttClient.connect(clientId.c_str(), MQTT_TOPIC_STATUS, 0, true, willMsg)) {
    Serial.println(" BERHASIL!");
    mqttClient.publish(MQTT_TOPIC_STATUS, "{\"device\":\"ESP8266-POD-NODE-01\",\"status\":\"ONLINE\"}", true);
  } else {
    Serial.print(" GAGAL, rc=");
    Serial.print(mqttClient.state());
    Serial.println(" (Akan dicoba kembali dalam 10 detik)");
  }
}

/**
 * Indikator visual LED
 */
void blinkLed(int times, int delayMs) {
  for (int i = 0; i < times; i++) {
    digitalWrite(PIN_STATUS_LED, LOW);  // ON
    delay(delayMs);
    digitalWrite(PIN_STATUS_LED, HIGH); // OFF
    if (i < times - 1) delay(delayMs);
  }
}

