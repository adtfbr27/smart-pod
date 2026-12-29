# PANDUAN LENGKAP WIRING HARDWARE & FIRMWARE ESP8266
## Proyek: Smart Proof-of-Delivery (IoT Handover Verification Node)
**Mata Kuliah:** Pemrograman IoT (Semester 7) • Tahun Akademik 2026  
**Target Publikasi:** Jurnal Ilmiah Terakreditasi Nasional (Minimal SINTA-4)  

---

## 1. Ringkasan Proyek & Konsep Kerja

Dokumen ini merupakan panduan teknis perakitan perangkat keras (*hardware assembly*) dan pengunggahan program (*firmware flashing*) untuk perangkat IoT **Smart Proof-of-Delivery**. 

Perangkat ini berfungsi sebagai **validator fisik serah terima paket logistik berbasis Two-Factor Authentication**:
1. **Faktor 1 (Spatial/Geofence):** Modul GPS Neo-6M mengunci koordinat fisik lokasi kurir secara real-time.
2. **Faktor 2 (Physical Token / Digital Signature):** Modul RFID RC522 membaca kartu RFID / e-KTP milik penerima paket saat serah terima.

Ketika penerima melakukan *tap* kartu pada perangkat kurir:
1. ESP8266 membaca UID unik kartu RFID.
2. ESP8266 membekukan (*lock*) koordinat GPS saat itu juga.
3. ESP8266 memaketkan data tersebut menjadi format **JSON Telemetry**.
4. Data dikirimkan secara instan ke Cloud / Backend Server menggunakan protokol ringan **MQTT** via koneksi WiFi/Tethering HP kurir.

---

## 2. Bill of Materials (Daftar Komponen & Estimasi Biaya)

Berikut daftar komponen yang dibutuhkan oleh kelompok. Seluruh komponen dipilih agar **sangat ramah di kantong mahasiswa**:

| No | Nama Komponen | Spesifikasi / Tipe | Estimasi Harga (Shopee/Tokopedia) | Keterangan |
|---|---|---|---|---|
| 1 | **ESP8266 WeMos D1 R1** | ESP-12E, Arduino Uno Form Factor, USB-Serial **CH340G** (Micro-USB) | **Rp 0,-** | Pinjaman dari Kampus *(Shield HY-M302 dilepas / tidak dipasang)* |
| 2 | **Modul GPS Neo-6M** | `GY-GPS6MV2` (u-blox Neo-6M) + Antena Keramik | Rp 40.000 – Rp 48.000 | Pembaca koordinat satelit (UART, konektor u.FL) |
| 3 | **Modul RFID RC522** | 13.56 MHz Reader + 1 Kartu + 1 Tag Biru | Rp 18.000 – Rp 22.000 | Token fisik penerima (SPI) |
| 4 | **Breadboard** | Breadboard MB-102 830 Titik | Rp 12.000 – Rp 15.000 | Papan rangkaian distribusi daya & GPS (WeMos ditaruh di samping) |
| 5 | **Kabel Jumper** | 10× Male-to-Male + 10× Male-to-Female (Dupont) | Rp 10.000 | Penghubung pin header female WeMos D1 R1 ke modul & breadboard |
| 6 | **Kabel Micro-USB** | Tipe Data (bukan kabel charger biasa) | Rp 10.000 (milik pribadi) | Flashing firmware & daya 5V |
| **TOTAL BIAYA PATUNGAN** | | | **± Rp 68.000 – Rp 75.000** | *(Dibagi per anggota kelompok)* |

---

## 3. Skema Wiring & Penjelasan Pinout

> [!IMPORTANT]
> **PERINGATAN TEGANGAN & SHIELD PADA WeMos D1 R1:**  
> - Modul RFID RC522 **WAJIB** dihubungkan ke pin **3.3V** pada ESP8266. **JANGAN PERNAH** menghubungkan VCC RC522 ke pin 5V/VIN karena dapat merusak IC MFRC522 secara permanen!  
> - **JANGAN pasang/tumpuk Shield HY-M302** ke atas WeMos D1 R1 saat merakit Smart PoD karena pin sensor shield tersebut bentrok dengan jalur SPI RFID & UART GPS.  
> - **Pin kembar WeMos D1 R1:** `D15=D3` (GPIO 5), `D14=D4` (GPIO 4), `D13=D5` (GPIO 14), `D12=D6` (GPIO 12), dan `D11=D7` (GPIO 13) terhubung fisik ke GPIO yang sama — pakai salah satu saja!

### A. Tabel Sambungan Pinout Lengkap (WeMos D1 R1)

| Modul Sensor | Pin Modul | Terhubung ke Pin **WeMos D1 R1** | GPIO | Fungsi / Alasan Pemilihan Pin |
|---|---|---|---|---|
| **RFID-RC522** | **3.3V** | **3.3V** | - | Tegangan operasional 3.3V DC (**WAJIB 3.3V**) |
| | **GND** | **GND** | - | Jalur massa bersama |
| | **RST** | **D2** | GPIO 16 | Pin Reset SPI (Bebas dari konflik bootloader — *bukan D0!*) |
| | **MISO** | **D12/MISO** *(atau `D12/MISO/D6`)* | GPIO 12 | Hardware SPI - MISO |
| | **MOSI** | **D11/MOSI** *(atau `D11/MOSI/D7`)* | GPIO 13 | Hardware SPI - MOSI |
| | **SCK** | **D13/SCK** *(atau `D13/SCK/D5`)* | GPIO 14 | Hardware SPI - Clock |
| | **SDA (SS)** | **D10/SS** | GPIO 15 | Hardware SPI - Chip Select / Slave Select (*bukan D8!*) |
| | **IRQ** | *Kosong* | - | Tidak digunakan |
| **GPS Neo-6M** (`GY-GPS6MV2`) | **VCC** | **3.3V** *(atau **5V** khusus GPS jika LED redup)* | - | Modul memiliki on-board regulator 3.3V |
| | **GND** | **GND** | - | Jalur massa bersama |
| | **TX** | **D15/SCL** *(atau `D15/SCL/D3`)* | GPIO 5 | Mengirim serial NMEA dari GPS ke Software RX ESP (*bukan D1!*) |
| | **RX** | **D14/SDA** *(atau `D14/SDA/D4`)* | GPIO 4 | Menerima konfigurasi dari ESP Software TX (*bukan D2!*) |
| **Status LED** | Built-in | **TX1/D9** (Onboard LED) | GPIO 2 | Active LOW (kedip 2× siap, 1× scan, 3× MQTT terkirim) |

### B. Analisis Teknis Bebas Konflik Bootloader (Poin Ilmiah Paper)
ESP8266 memiliki pin-pin khusus (*strapping pins*) yang menentukan mode booting saat dinyalakan:
* **GPIO 15 (`D10/SS` pada WeMos D1 R1):** Harus berada pada logika **LOW** saat booting agar ESP8266 masuk ke flash mode. Pada skema ini, pin `D10/SS` terhubung ke CS RFID yang secara pasif memiliki pull-down alami pada modul.
* **GPIO 0 (`D8` pada WeMos D1 R1) & GPIO 2 (`TX1/D9`):** Tidak digunakan untuk jalur kritis sensor agar tidak memicu kegagalan booting (*boot loop*).
* **UART0 (`RX<-D0` / GPIO 3 & `TX->D1` / GPIO 1):** Dibiarkan tetap bebas untuk chip USB-Serial **CH340G**, sehingga tim dapat terus melakukan flashing dan debugging lewat **Serial Monitor 115200 baud**.

---

## 4. Diagram Arsitektur Hardware

```
                      +-----------------------------+
                      |   KARTU RFID / e-KTP        |
                      |   (Token Fisik Penerima)    |
                      +--------------+--------------+
                                     | (13.56 MHz Radio Frequency)
                                     v
+------------------+ SPI Bus +---------------+
|  RFID RC522      |-------->|               |
|  - SCK  -> D13   |         |               |
|  - MISO -> D12   |         |               |
|  - MOSI -> D11   |         |    ESP8266    |           WiFi / Hotspot HP
|  - SDA  -> D10   |         |  WeMos D1 R1  |==================================> [ MQTT BROKER ]
|  - RST  -> D2    |         |  (ESP-12E /   |                                    (broker.hivemq.com)
+------------------+         |               |                                             |
                             |               |                                             v
+------------------+  UART   |               |                                    [ BACKEND SERVER ]
|  GPS Neo-6M      |-------->|               |                                    (FastAPI / Node.js)
|  - TX   -> D15   | (9600)  +---------------+                                             |
|  - RX   -> D14   |                 | (Active LOW)                                        v
+------------------+                 v                                            [ WEB DASHBOARD ]
                             [ Onboard LED ]                                      (Leaflet.js Map)
                             (GPIO 2 / TX1/D9)
```

---

## 5. Panduan Konfigurasi Arduino IDE

Sebelum meng-upload kode program, pastikan setiap anggota kelompok telah menginstal driver dan library yang diperlukan:

### Langkah 0: Driver USB-Serial & Pilihan Board
- **Driver USB-Serial:** Install **`CH340G`** (`CH341SER.EXE` resmi dari WCH), karena WeMos D1 R1 menggunakan chip CH340G.
- **Board:** Setelah install core ESP8266, pilih **Tools → Board → esp8266 → `LOLIN(WeMos) D1 R1`** (bukan `NodeMCU 1.0`).

### Langkah 1: Instalasi Board ESP8266 pada Arduino IDE
1. Buka Arduino IDE.
2. Masuk ke menu **File** $\to$ **Preferences**.
3. Pada kolom *Additional Boards Manager URLs*, masukkan link berikut:  
   `http://arduino.esp8266.com/stable/package_esp8266com_index.json`
4. Klik **OK**.
5. Buka **Tools** $\to$ **Board** $\to$ **Boards Manager**.
6. Cari kata kunci `esp8266` dan klik **Install** pada paket karya *ESP8266 Community*.

### Langkah 2: Instalasi Library Wajib
Buka menu **Sketch** $\to$ **Include Library** $\to$ **Manage Libraries...**, lalu cari dan instal library berikut:

1. **MFRC522** *(oleh GithubCommunity / Miguel Balboa)* — Versi terbaru.
2. **TinyGPSPlus** *(oleh Mikal Hart)* — Parser data koordinat NMEA GPS.
3. **ArduinoJson** *(oleh Benoit Blanchon)* — **Install versi `6.21.5`** (kompatibel langsung dengan `StaticJsonDocument<384>`).
4. **PubSubClient** *(oleh Nick O'Leary)* — Komunikasi protokol MQTT *(bugfix `mqttClient.setBufferSize(512);` sudah diterapkan di firmware)*.

---

## 6. Lokasi File Firmware

File source code utama sudah disiapkan di folder proyek:
📂 **`firmware/Smart_Proof_of_Delivery_NodeMCU/Smart_Proof_of_Delivery_NodeMCU.ino`**

### Parameter yang Perlu Disesuaikan Sebelum Upload:
Buka file `.ino` tersebut di Arduino IDE, lalu sesuaikan bagian konfigurasi Wi-Fi:
```cpp
// Sesuaikan dengan nama hotspot HP kurir / Wi-Fi ruangan kalian
const char* WIFI_SSID       = "IoT_Delivery_Hotspot"; 
const char* WIFI_PASSWORD   = "delivery1234";

// Broker MQTT publik untuk pengujian (Bisa diganti jika sudah punya server sendiri)
const char* MQTT_BROKER     = "broker.hivemq.com"; 
const int   MQTT_PORT       = 1883;
```

---

## 7. Format Payload Telemetry JSON (Output Pengujian)

Setiap kali kartu RFID di-tap, firmware akan secara otomatis mencetak dan mengirimkan paket bukti digital berstruktur standar industri:

```json
{
  "device_id": "ESP8266-POD-NODE-01",
  "event_type": "PROOF_OF_DELIVERY_TAP",
  "rfid_uid": "4A:7C:9B:12",
  "timestamp": "2026-11-23T19:15:30Z",
  "millis_uptime": 45210,
  "location": {
    "latitude": -6.208845,
    "longitude": 106.845612,
    "hdop": 1.15,
    "satellites": 7,
    "is_gps_lock": true
  }
}
```

> **Keunggulan untuk Paper SINTA:**  
> Nilai `hdop` (*Horizontal Dilution of Precision*) dan jumlah satelit (*satellites*) menjadi parameter kuantitatif yang bisa dimasukkan ke grafik hasil uji akurasi posisi serah terima pada jurnal.

---

## 8. Panduan Pengujian Langkah Demi Langkah (Testing Checklist)

1. **Pengujian Tanpa Internet (Uji Serial & Sensor):**
   * Hubungkan ESP8266 ke laptop via kabel USB.
   * Buka **Serial Monitor** pada Arduino IDE dengan baudrate **115200**.
   * Periksa pesan inisialisasi:
     * Jika muncul `[RFID OK]`, berarti sambungan kabel SPI sudah benar.
     * Jika muncul `[RFID WARNING]`, periksa kembali sambungan pin D5, D6, D7, D8, dan 3.3V.
2. **Pengujian Modul GPS:**
   * Di dalam ruangan tertutup (gedung/kamar beton), GPS biasanya butuh waktu 3–10 menit untuk mendapatkan sinyal satelit.
   * Untuk pengetesan tercepat, letakkan modul GPS di dekat jendela atau di luar ruangan.
   * Jika LED kecil pada modul GPS Neo-6M mulai **berkedip merah/hijau per 1 detik**, itu tandanya satelit sudah berhasil di-*lock*.
   * Firmware sudah dilengkapi mode *fallback* cerdas: jika belum lock di dalam ruangan, koordinat simulasi tetap dikeluarkan agar kelompok tetap bisa menguji flow serah terima!
3. **Pengujian Tap Kartu RFID:**
   * Dekatkan kartu putih atau gantungan kunci biru RFID (atau bahkan e-KTP kalian!).
   * Amati LED onboard ESP8266 yang akan berkedip 1x.
   * Serial monitor akan langsung menampilkan data UID kartu dan mencetak JSON payload.
4. **Pengujian Transmisi MQTT:**
   * Buka web [HiveMQ Websocket Client](https://www.hivemq.com/demos/websocket-client/).
   * Klik **Connect**.
   * Klik **Add New Topic Subscription**, masukkan topik: `iot/pod/telemetry`.
   * Lakukan tap kartu pada perangkat ESP8266 kalian, dan lihat payload JSON muncul secara real-time di layar monitor HiveMQ!

---

## 9. Troubleshooting & Solusi Cepat (FAQ Kelompok)

* **Tanya: Serial Monitor mengeluarkan karakter aneh (tulisan alien)?**  
  *Solusi:* Pastikan pengaturan baudrate di pojok kanan bawah Serial Monitor Arduino IDE disetel ke **115200 baud**.
* **Tanya: Modul RFID tidak mendeteksi kartu sama sekali?**  
  *Solusi:* Periksa pin **RST (`D2`)** dan **SDA (`D10/SS`)** pada WeMos D1 R1, plus pastikan kabel SPI (`D11/D12/D13`) terpasang kuat dan VCC masuk ke **`3.3V`**.
* **Tanya: ESP8266 restart terus-menerus (Boot Loop)?**  
  *Solusi:* Cabut dulu kabel `D10/SS` (SDA RFID), lalu colokkan kabel USB ke PC. Setelah ESP8266 menyala normal, pasang kembali kabel `D10/SS` ke modul. Ini karena pin `D10/SS` (GPIO 15) tidak boleh menerima sinyal HIGH saat proses boot pertama kali. Pastikan juga tidak ada Shield **HY-M302** yang masih tertumpuk di atas WeMos D1 R1.
* **Tanya: Apakah e-KTP asli aman untuk ditempelkan?**  
  *Solusi:* Sangat aman! IC MFRC522 bekerja pada frekuensi standar NFC/RFID 13.56 MHz (ISO 14443A). Firmware hanya membaca nomor seri (UID) publik kartu tanpa mengubah atau merusak data chip di dalam e-KTP.

