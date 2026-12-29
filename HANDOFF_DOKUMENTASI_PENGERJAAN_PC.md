# DOKUMENTASI HANDOFF & PANDUAN LANJUT PENGERJAAN DI PC
## Proyek: Smart Proof-of-Delivery (Smart PoD)
*Terakhir diperbarui: 28 Desember 2026*

Dokumen ini dibuat agar kamu bisa memindahkan seluruh proyek **Smart Proof-of-Delivery** dari laptop ke PC via flashdisk dan langsung melanjutkan tahap perakitan, *flashing* firmware, pengujian sensor, pembangunan backend/dashboard, hingga penyelesaian data jurnal **tanpa kehilangan konteks sedikit pun**.

---

## 1. Identitas & Ringkasan Proyek

- **Nama Proyek:** **Smart Proof-of-Delivery (Smart PoD)** — Two-Factor IoT Handover Verification System with Machine Learning Delay Prediction and Web Monitoring.
- **Arsitektur Utama:**
  - **Edge Node:** ESP8266 WeMos D1 R1 (CH340G, Arduino Uno form factor) + u-blox Neo-6M GPS (`GY-GPS6MV2`, UART) + RFID RC522 13.56 MHz (SPI)
  - **Transport:** MQTT QoS 0 (`broker.hivemq.com`, port `1883`) + HTTP REST (untuk upload foto paket & QR)
  - **Backend & Validasi:** FastAPI (Python) + Haversine Geofence Validator ($d \le 50\text{ m}$) + PostgreSQL / SQLite
  - **Web Dashboard:** Leaflet.js GIS (peta + radius geofence + live audit log)
  - **Machine Learning:** Random Forest Classifier (prediksi risiko keterlambatan *dispatch-time*, pembanding Decision Tree & Logistic Regression)
- **Kelompok:** YNTKTS (Semester 7, Mata Kuliah Pemrograman IoT).
- **Target Publikasi:** Jurnal Ilmiah Terakreditasi Nasional minimal **SINTA 4** (Bahasa Inggris, format IEEE/IMRaD).
- **Link Google Doc Kelompok:** `https://docs.google.com/document/d/1EK_yqiD7gFhW8a77YMihfPo7q3mWg2dEdbztakztuwE/edit?usp=sharing`

---

## 2. Status Progress Proyek (Per 28 Desember 2026)

### A. Sudah Selesai (Done)
- [x] **Slide Presentasi (23 Slide, English):** `Smart_Proof_of_Delivery_Revised.pptx` — sudah lengkap mencakup Judul, Background, Blok Diagram Arsitektur, Perkiraan Gambar Sistem (`Figure_PPT_System_Prototype_Mockup.png`), Flowchart Standar Yes/No (`Figure_PPT_Standard_Flowchart.png`), Rencana Tabel Data, dan Q&A.
- [x] **Skrip Presentasi 20 Menit + 3 Bocoran Q&A:** `Presentation_Script_20_Minutes.md` dan versi cetak rapi `Presentation_Script_20_Minutes.pdf`.
- [x] **Draf Paper Jurnal (Bab 1–4 + 20 Referensi IEEE):**
  - `Tugas_Jurnal_IoT_YNTKTS_Bab1-Bab3.docx` (file Word lengkap siap diedit/disinkronkan dengan data asli).
  - File sumber Markdown: `Revised_Chapter_1_Introduction.md`, `Chapter_2_Section_2.1_and_2.2.md`, dan `Chapter_3_Results_and_Discussion_and_Conclusion.md`.
- [x] **Firmware Awal ESP8266 (Non-Blocking):** `firmware/Smart_Proof_of_Delivery_NodeMCU/Smart_Proof_of_Delivery_NodeMCU.ino`.
- [x] **Panduan Wiring & BOM:** `Smart_Proof_of_Delivery_Hardware_Wiring_and_Firmware_Guide.md` dan `alat.md`.
- [x] **Dataset ML Sintetis & Grafik Publikasi:**
  - `logistics_delivery_dataset.csv` (1.000 baris sintetis) & `benchmark_results.json`.
  - Grafik 300 DPI: `Figure_1_System_Architecture_Wide.png`, `Figure_2_Firmware_State_Machine_Wide.png`, `Figure_4_Feature_Importance.png`, `Figure_PPT_Standard_Flowchart.png`, `Figure_PPT_System_Prototype_Mockup.png`.
- [x] **Seluruh Hardware Sudah Dibeli & Tiba (foto tersimpan & sudah di-rename di `Barang-Barang IoT/`):**
  - **ESP8266 WeMos D1 R1** (pinjaman kampus, bentuk Arduino Uno, chip USB-Serial **`CH340G`**, header female) — *bukan NodeMCU!*
  - Shield sensor multifungsi **HY-M302** (PCB hitam) — **disimpan terpisah, JANGAN dipasang** agar tidak bentrok pin dengan RFID/GPS
  - Modul GPS u-blox Neo-6M (`GY-GPS6MV2`) + antena keramik (konektor u.FL belum diklik, 4 pin belum disolder)
  - Modul RFID RC522 13.56 MHz (header sudah disolder rapi + kartu putih & tag biru)
  - Breadboard MB-102 830 titik
  - Kabel Jumper **10× Male-to-Male + 10× Male-to-Female** (total 20 kabel)

### B. Belum Selesai / Target Pengerjaan di PC (Next Phases)
- [ ] **Fase 1:** Solder 4 pin GPS Neo-6M (`VCC, RX, TX, GND`) & rakit wiring lengkap di breadboard.
- [ ] **Fase 2:** Setup Arduino IDE + driver USB di PC, terapkan bugfix `mqttClient.setBufferSize(512)` & ubah Wi-Fi, lalu upload firmware ke ESP8266.
- [ ] **Fase 3:** Uji sensor nyata (RFID tap kartu/e-KTP, GPS lock outdoor, verifikasi payload JSON masuk ke `broker.hivemq.com`).
- [ ] **Fase 4:** Bangun Backend FastAPI + MQTT Subscriber + Haversine 50 m + SQLite/PostgreSQL + Model Random Forest + Web Dashboard Leaflet.js.
- [ ] **Fase 5:** Pengambilan data uji fisik asli, foto prototipe fisik (**Figure 5**), screenshot web dashboard asli (**Figure 6**), lalu sinkronisasi angka ke dokumen Word & Google Doc sebelum *submit* jurnal.

> **Catatan Konsistensi Penting untuk Jurnal:**  
> Di `benchmark_results.json` (hasil run Python dataset sintetis) terdapat angka metrik yang berbeda dari teks draf `Chapter_3_Results_and_Discussion_and_Conclusion.md` dan `Smart_Proof_of_Delivery_Revised.pptx`. Saat masuk Fase 4–5 di PC, jalankan ulang script evaluasi ML secara reproducible dan samakan semua angka di Word, PPT, dan Google Doc dengan output eksekusi asli.

---

## 3. Panduan Copy Folder ke Flashdisk

**Cara paling aman:** Copy **seluruh folder `IoT`** (`c:\Users\Administrator\Documents\Kuliah\Semester-7\IoT`) ke flashdisk — ukurannya sangat kecil (hanya beberapa MB).

### Daftar File & Folder WAJIB Ikut
- `firmware/` (berisi `Smart_Proof_of_Delivery_NodeMCU/Smart_Proof_of_Delivery_NodeMCU.ino`)
- `.agent/` dan `.agents/` (kumpulan *skills* lokal untuk AI/Antigravity)
- `HANDOFF_DOKUMENTASI_PENGERJAAN_PC.md` (dokumen ini)
- `Smart_Proof_of_Delivery_Hardware_Wiring_and_Firmware_Guide.md`
- `alat.md`
- `Smart_Proof_of_Delivery_Revised.pptx`
- `Presentation_Script_20_Minutes.md` & `Presentation_Script_20_Minutes.pdf`
- `Tugas_Jurnal_IoT_YNTKTS_Bab1-Bab3.docx`
- `Revised_Chapter_1_Introduction.md`
- `Chapter_2_Section_2.1_and_2.2.md`
- `Chapter_3_Results_and_Discussion_and_Conclusion.md`
- `logistics_delivery_dataset.csv` & `benchmark_results.json`
- Semua file `Figure_*.png`
- Script generator (jika mau regen grafik/dokumen): `generate_*.py`, `build_*.py`, `update_pptx_with_visuals.py`, `render_script_pdf.py`

### File Sementara (Boleh Diabaikan / Tidak Perlu Ikut)
- `__pycache__/`
- `test_init.docx`, `test_table_helper.docx`, `test_table_helper.py`
- `fetched_doc_*.txt`, `c2_extracted.txt`, `original_chapter1_gdoc.txt`

---

## 4. Checklist Software yang Harus Diinstall di PC Baru

1. **Arduino IDE 2.x**
   - Masuk ke **File → Preferences → Additional Boards Manager URLs**, tambahkan:
     ```
     http://arduino.esp8266.com/stable/package_esp8266com_index.json
     ```
   - Buka **Tools → Board → Boards Manager**, cari `esp8266` lalu install paket dari **ESP8266 Community**.
   - Pilih board: **`LOLIN(WeMos) D1 R1`** *(BUKAN `NodeMCU 1.0`, terkonfirmasi dari foto fisik board di `Barang-Barang IoT/`)*.

2. **Driver USB-to-Serial ESP8266** *(cek di Device Manager Windows bagian `Ports (COM & LPT)` saat kabel dicolok)*
   - **`CH340G`** — **terkonfirmasi fisik** pada board **WeMos D1 R1** (IC 16-pin memanjang dekat port Micro-USB). Download/install `CH341SER.EXE` resmi WCH.
   - *Pastikan pakai kabel **Micro-USB DATA** (bukan kabel charger saja).*

3. **4 Library Arduino IDE** *(via Library Manager)*
   - **`MFRC522`** (oleh GithubCommunity / Miguel Balboa)
   - **`TinyGPSPlus`** (oleh Mikal Hart)
   - **`PubSubClient`** (oleh Nick O'Leary)
   - **`ArduinoJson`** (oleh Benoit Blanchon) — **DISARANKAN install versi `6.21.5`** agar 100% kompatibel dengan `StaticJsonDocument<384>` di firmware saat ini.  
     *(Jika terlanjut memakai ArduinoJson v7, ubah `StaticJsonDocument<384> doc;` menjadi `JsonDocument doc;` dan `doc.createNestedObject("location")` menjadi `doc["location"].to<JsonObject>()`.)*

4. **Python 3.10–3.13** + Library Backend & ML
   Jalankan di terminal PC:
   ```powershell
   pip install fastapi uvicorn paho-mqtt scikit-learn pandas numpy joblib pydantic python-multipart
   ```

5. **Database**
   - Untuk demo lokal cepat & bebas ribet di PC: gunakan **SQLite** (bawaan Python, tanpa install server tambahan).
   - Untuk versi final sesuai arsitektur jurnal: install **PostgreSQL** (opsional bisa pakai `psycopg2-binary` atau `sqlalchemy`).

---

## 5. Referensi Cepat Wiring Hardware (WeMos D1 R1 — Sesuai Firmware `.ino`)

> **PERINGATAN KERAS:**  
> - Pin `3.3V` pada modul **RFID-RC522 WAJIB** dihubungkan ke **`3.3V`** di ESP8266. **DILARANG** menghubungkan VCC RC522 ke `5V` / `VIN` karena dapat merusak IC MFRC522 secara permanen!  
> - Board fisik lo adalah **`WeMos D1 R1`** (**BUKAN NodeMCU**). Label pin `D0–D15` di board ini **berbeda jauh** dari NodeMCU — **jangan** pakai tabel lama `D0/D1/D2/D8` karena bisa salah colok ke `RX<-D0`, `TX->D1`, dan pin boot Flash `D8` (GPIO 0).  
> - **Pin kembar WeMos D1 R1:** `D15=D3`, `D14=D4`, `D13=D5`, `D12=D6`, `D11=D7` tersambung ke GPIO yang sama — pakai salah satu saja.  
> - **Shield HY-M302 (PCB hitam):** **JANGAN dipasang/ditumpuk** saat merakit proyek Smart PoD.

### A. Jalur Daya di Breadboard
- `3.3V` WeMos D1 R1 → rel merah (`+`) breadboard *(jumper Male-to-Male)*
- `GND` WeMos D1 R1 → rel biru (`-`) breadboard *(jumper Male-to-Male)*

### B. Tabel Sambungan Pinout Lengkap (WeMos D1 R1)

| Modul | Pin Modul | Sambung ke **WeMos D1 R1** / Breadboard | GPIO | Keterangan |
|---|---|---|---|---|
| **RFID-RC522** | `3.3V` | Rel `+` (**`3.3V`**) | - | Wajib 3.3V |
| **RFID-RC522** | `GND` | Rel `-` (**`GND`**) | - | Ground bersama |
| **RFID-RC522** | `RST` | **`D2`** | GPIO 16 | Reset SPI (*bukan D0!*) |
| **RFID-RC522** | `SDA (SS)` | **`D10/SS`** | GPIO 15 | SPI Chip Select (*bukan D8!*) |
| **RFID-RC522** | `SCK` | **`D13/SCK`** *(atau `D13/SCK/D5`)* | GPIO 14 | SPI Clock |
| **RFID-RC522** | `MOSI` | **`D11/MOSI`** *(atau `D11/MOSI/D7`)* | GPIO 13 | SPI MOSI |
| **RFID-RC522** | `MISO` | **`D12/MISO`** *(atau `D12/MISO/D6`)* | GPIO 12 | SPI MISO |
| **RFID-RC522** | `IRQ` | *Kosong (tidak dipakai)* | - | — |
| **GPS Neo-6M** (`GY-GPS6MV2`) | `VCC` | Rel `+` (**`3.3V`**) | - | Jika kurang daya / LED redup, **khusus GPS** boleh pindah ke `5V` |
| **GPS Neo-6M** | `GND` | Rel `-` (**`GND`**) | - | Ground bersama |
| **GPS Neo-6M** | `TX` | **`D15/SCL`** *(atau `D15/SCL/D3`)* | GPIO 5 | TX GPS → SoftwareSerial RX ESP (*bukan D1!*) |
| **GPS Neo-6M** | `RX` | **`D14/SDA`** *(atau `D14/SDA/D4`)* | GPIO 4 | RX GPS → SoftwareSerial TX ESP (*bukan D2!*) |
| **Status LED** | Built-in | **`TX1/D9`** (Onboard LED) | GPIO 2 | Active LOW (kedip 2× siap, 1× scan, 3× MQTT terkirim) |

### C. Tips Perakitan Fisik
- **Tata letak WeMos D1 R1 + Breadboard MB-102:** Karena WeMos D1 R1 memakai **header female** (gaya Arduino Uno), board **tidak ditancapkan ke breadboard** — taruh di samping breadboard lalu tarik kabel jumper.
- **Alokasi kabel jumper (10× M-M + 10× M-F = 20 kabel, cukup untuk 11 jalur):**
  - 2× **M-M** untuk distribusi `3.3V` & `GND` dari WeMos ke rel breadboard.
  - 7× **M-F** untuk **RFID-RC522** (male ke WeMos/breadboard, female ke pin header RC522).
  - 4× **M-M** untuk **GPS Neo-6M** (setelah ditancap ke breadboard).
- **Solder 4 pin GPS Neo-6M (`GY-GPS6MV2`):** Tancapkan pin header 4-kaki (`VCC RX TX GND`, kaki panjang ke bawah) ke breadboard biar lurus & diam, taruh PCB GPS di atasnya, solder tiap kaki ~2 detik, pastikan timah **tidak saling menempel (short)**, lalu **klik lurus konektor u.FL/IPEX antena keramik** ke soket kecil di kanan bawah PCB GPS.

---

## 6. Konfigurasi & Bugfix Wajib di Firmware Sebelum Flash

File firmware: **`firmware/Smart_Proof_of_Delivery_NodeMCU/Smart_Proof_of_Delivery_NodeMCU.ino`**

### 1. Ubah Kredensial Wi-Fi / Hotspot HP (baris 50–51)
```cpp
const char* WIFI_SSID     = "NAMA_HOTSPOT_HP_ATAU_WIFI";
const char* WIFI_PASSWORD = "PASSWORD_HOTSPOT";
```
*(Pastikan hotspot HP diset ke band **2.4 GHz**, karena ESP8266 tidak mendukung Wi-Fi 5 GHz.)*

### 2. CRITICAL BUGFIX — Buffer MQTT `[SUDAH DITERAPKAN DI FIRMWARE]`
Default buffer library **`PubSubClient`** hanya **256 byte**, sedangkan payload JSON yang dihasilkan firmware bisa mencapai **±260–350 byte**. Baris **`mqttClient.setBufferSize(512);`** **sudah ditambahkan** di fungsi `setup()` tepat setelah `mqttClient.setServer(MQTT_BROKER, MQTT_PORT);` di `Smart_Proof_of_Delivery_NodeMCU.ino`. *(Sisa sebelum flash: cukup ganti `WIFI_SSID` & `WIFI_PASSWORD` ke hotspot 2.4 GHz.)*

### 3. Parameter Komunikasi Aktual di Firmware
- **MQTT Broker:** `broker.hivemq.com`
- **MQTT Port:** `1883`
- **Topic Telemetry:** `iot/pod/telemetry` *(payload dipublish dengan `retained = true`)*
- **Topic Status:** `iot/pod/status`
- **Serial Monitor Baudrate:** `115200`
- **GPS SoftwareSerial Baudrate:** `9600`
- **Debounce RFID:** `2500 ms`

### 4. Schema JSON Aktual yang Dikirim Firmware
Backend Python yang akan dibangun di PC harus membaca struktur key berikut agar sinkron 1:1 dengan ESP8266:
```json
{
  "device_id": "ESP8266-POD-NODE-01",
  "event_type": "PROOF_OF_DELIVERY_TAP",
  "rfid_uid": "4A:7C:9B:12",
  "timestamp": "2026-12-28T12:30:45Z",
  "millis_uptime": 48210,
  "location": {
    "latitude": -6.208800,
    "longitude": 106.845600,
    "hdop": 1.20,
    "satellites": 7,
    "is_gps_lock": true
  }
}
```
> *Catatan:* Pada firmware saat ini, jika GPS belum *lock* (`NO_FIX`), koordinat menggunakan nilai *fallback* `-6.208800, 106.845600` dan `is_gps_lock: false`. Di sisi backend nanti, selalu cek flag `location.is_gps_lock` supaya data *indoor fallback* tidak dianggap fix satelit sungguhan.

---

## 7. Roadmap Step-by-Step Implementasi di PC (Fase 3 – Fase 5)

### Fase 3 — Uji Hardware & Verifikasi MQTT Live
1. Upload firmware ke ESP8266 (setelah fix `setBufferSize(512)` & isi Wi-Fi 2.4 GHz).
2. Buka **Serial Monitor** pada baudrate **`115200`**:
   - Cek baris `[RFID] MFRC522 Firmware Version: 0x92` (atau `0x91`). **Tidak boleh `0x00` atau `0xFF`** (jika `0x00`/`0xFF`, cek kabel SPI & tegangan `3V3`).
   - Pastikan `[WIFI OK]` menampilkan IP address.
   - Pastikan `[MQTT] ... BERHASIL!`.
3. **Tes Tap RFID:** Dekatkan kartu putih, tag biru, atau e-KTP ke RC522 (jarak 0–4 cm) → pastikan UID tercetak, LED berkedip 1× lalu 3× cepat, dan muncul `[MQTT SUCCESS]`.
4. **Tes GPS Outdoor:** Bawa rangkaian ke luar ruangan / dekat langit terbuka (daya dari Power Bank 5V). Tunggu *cold start* **1–5 menit** sampai LED pada modul GPS berkedip (tanda *fix* satelit) dan Serial Monitor menampilkan `[GPS LOCK] Lat: ... | Lon: ... | Satelit: ... | HDOP: ...`.
5. **Pantau Broker MQTT:** Buka HiveMQ WebSocket Client di browser → connect ke `broker.hivemq.com` → subscribe topic `iot/pod/#` → pastikan payload JSON masuk secara *real-time* setiap kali kartu di-tap.

### Fase 4 — Bangun Backend FastAPI + ML + Web Dashboard
Struktur folder yang disarankan di dalam folder `IoT`:
```text
backend/
├── main.py                # FastAPI REST API + WebSocket/polling + serve frontend
├── mqtt_worker.py         # Subscriber paho-mqtt ke iot/pod/telemetry & iot/pod/status
├── geofence.py            # Rumus Haversine & validasi radius d <= 50.0 m
├── database.py            # SQLite / PostgreSQL (tabel deliveries, registered_tokens, orders)
├── train_ml.py            # Training Random Forest, Decision Tree, Logistic Regression -> rf_model.joblib
├── rf_model.joblib        # Model terlatih hasil train_ml.py
└── static/
    └── index.html         # Web Dashboard (Leaflet.js map + geofence circle + audit log + upload foto)
```
Alur pengujian lokal:
1. Jalankan `python backend/train_ml.py` (pastikan angka metrik disimpan rapi untuk sinkronisasi jurnal).
2. Jalankan `uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000`.
3. Buka `http://localhost:8000` → daftarkan UID kartu putih/tag biru kamu sebagai penerima sah → tap kartu di alat ESP8266 → lihat status **VERIFIED ON-TIME / DELAYED / GEOFENCE ALERT / AUTH FAILED** langsung berubah di peta Leaflet.js.

### Fase 5 — Pengambilan Data Uji Riil untuk Jurnal SINTA 4
Catat hasil uji nyata untuk menggantikan angka estimasi/simulasi di manuskrip jurnal:
- [ ] **Uji RFID (n = 50 tap):** jumlah berhasil dibaca (`read rate %`), jarak baca efektif (cm), dan waktu respons (ms).
- [ ] **Uji GPS Outdoor:** koordinat hasil Neo-6M vs koordinat referensi titik uji (Google Maps/survey), hitung error radial Haversine rata-rata (m), persentil ke-95 (m), HDOP rata-rata, dan jumlah satelit.
- [ ] **Benchmark Komunikasi (MQTT vs HTTP):** latensi *round-trip* (ms), *Packet Delivery Ratio* (%), dan ukuran payload (byte) lewat hotspot 4G.
- [ ] **Uji 4 Skenario Verifikasi:**
  1. Scenario 1: Nominal On-Time (dalam 50 m + UID terdaftar + sebelum deadline)
  2. Scenario 2: Legitimate Delayed (dalam 50 m + UID terdaftar + lewat deadline)
  3. Scenario 3: Geofence Mismatch (di luar 50 m + UID terdaftar → *REJECTED: GEOFENCE ALERT*)
  4. Scenario 4: Unregistered / Counterfeit Token (dalam 50 m + kartu tidak terdaftar → *REJECTED: AUTH FAILED*)
- [ ] **Dokumentasi Visual Wajib:**
  - Foto prototipe fisik asli (ESP8266 + Neo-6M + RC522 + Power Bank + kartu) → untuk **Figure 5**.
  - Screenshot web dashboard Leaflet.js asli saat menampilkan pin & log transaksi nyata → untuk **Figure 6**.
- [ ] **Sinkronisasi Akhir:** Update semua tabel & angka di `Tugas_Jurnal_IoT_YNTKTS_Bab1-Bab3.docx`, Google Doc kelompok, dan (bila perlu) `Smart_Proof_of_Delivery_Revised.pptx`.

---

## 8. Prompt Siap Copas (Untuk Lanjut di PC dengan Antigravity / AI)

Setelah folder `IoT` dicopy ke PC dan dibuka di workspace Antigravity/editor, tinggal paste prompt di bawah ini di chat baru:

```text
Halo, gue lanjutin project IoT "Smart Proof-of-Delivery" di PC ini.
Tolong baca dulu file dokumentasi handoff lengkap di:
HANDOFF_DOKUMENTASI_PENGERJAAN_PC.md
dan firmware saat ini di:
firmware/Smart_Proof_of_Delivery_NodeMCU/Smart_Proof_of_Delivery_NodeMCU.ino

Semua hardware (ESP8266 NodeMCU, GPS Neo-6M, RFID RC522, breadboard MB-102 830 titik, kabel jumper male-male & male-female) sudah siap.
Tolong bantu lanjut step by step mulai dari:
1. Cek koneksi / port USB & driver ESP8266 di PC ini
2. Perbaiki firmware (tambahkan mqttClient.setBufferSize(512) & sesuaikan Wi-Fi)
3. Upload & uji Serial Monitor (RFID tap + GPS lock + MQTT HiveMQ)
4. Bangun backend FastAPI + MQTT subscriber + Haversine 50m + Random Forest + dashboard Leaflet.js.
```
