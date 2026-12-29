# Skrip Presentasi 20 Menit — Smart Proof-of-Delivery
**File PPT:** `Smart_Proof_of_Delivery_Revised.pptx` (23 Slide, English)  
**Target Waktu:** **15 Menit Presentasi + 5 Menit Tanya Jawab (Maks. 3 Pertanyaan) = 20 Menit**  
**Gaya Penyampaian:** Bahasa Indonesia semi-formal akademik (istilah teknis tetap English sesuai slide).

---

## Peta Pembagian Waktu & Pembicara (Disarankan 3–4 Orang)

| Bagian | Slide | Fokus Materi | Durasi | Pembicara |
|---|---|---|---|---|
| **Opening & Latar Belakang** | Slide 1–4 | Judul, Background, Objectives, System Concept | **2 menit 30 detik** | Speaker 1 |
| **Blok Diagram, Hardware & Perkiraan Gambar** | Slide 5–7 | System Architecture, Hardware/Firmware, Estimated System Visualization | **3 menit 00 detik** | Speaker 2 |
| **Flowchart & Rencana Tabel Data** | Slide 8–10 | Data Acquisition, Standard Flowchart (Yes/No), PoD Data Structure | **3 menit 00 detik** | Speaker 2 / 3 |
| **Machine Learning, Dashboard & Tech Stack** | Slide 11–15 | ML Delay Risk, Dataset & Model Eval, Web Dashboard, User Flow, Tech Stack | **3 menit 00 detik** | Speaker 3 |
| **Pengujian, Skenario, Novelty & Penutup** | Slide 16–23 | Research Stages, Testing, Test Scenarios, Results, Novelty, Future Dev, Conclusion | **3 menit 30 detik** | Speaker 4 |
| **Sesi Tanya Jawab (Q&A)** | Slide 23 | Maksimal 3 Pertanyaan (Audiens / Dosen) | **5 menit 00 detik** | Semua |
| **TOTAL** | **23 Slide** | | **20 menit 00 detik** | |

> **Tips Pace:** Rata-rata bicara normal adalah ~130 kata/menit. Jangan membaca teks slide kata per kata—fokus pada **alasan teknis** dan **poin utama** yang ada di skrip di bawah ini.

---

## BAGIAN 1: OPENING & LATAR BELAKANG (Speaker 1 — 2 Menit 30 Detik)

### Slide 01 — Title: Smart Proof-of-Delivery *(30 detik)*
> "Selamat pagi/siang Bapak/Ibu dosen dan teman-teman semua. Perkenalkan kami dari kelompok YNTKTS. Hari ini kami akan mempresentasikan rancangan proyek IoT kami yang berjudul **Smart Proof-of-Delivery**: sebuah sistem verifikasi serah terima paket berbasis IoT dengan autentikasi dua faktor (*two-factor*), dilengkapi prediksi keterlambatan menggunakan *Machine Learning*, dan monitoring berbasis web."

### Slide 02 — `01 • Background` *(50 detik)*
> "Latar belakang proyek ini berangkat dari masalah paling mahal dan paling rawan konflik di logistik, yaitu tahap *last-mile delivery*. Saat ini bukti serah terima paket masih mengandalkan tanda tangan kertas atau foto lewat HP yang sangat rawan dimanipulasi—sering terjadi kasus *phantom delivery*, di mana kurir menandai paket 'terkirim' padahal tidak pernah bertemu penerima atau salah alamat.
> Oleh karena itu, kami membutuhkan sistem *two-factor physical verification* yang tidak bisa dipalsukan: pertama bukti lokasi fisik lewat GPS, dan kedua bukti kehadiran penerima lewat tap kartu RFID. Solusi kami menggabungkan node ESP8266 berbiaya rendah dengan analitik *Random Forest* dan *web dashboard*."

### Slide 03 — `02 • Project Objectives` *(35 detik)*
> "Tujuan utama proyek ini ada empat: pertama, mencatat serah terima secara digital ke database PostgreSQL yang tahan manipulasi; kedua, memvalidasi lokasi kurir secara *real-time* menggunakan GPS Neo-6M berbasis *geofencing*; ketiga, memverifikasi penerima lewat tap kartu RFID RC522; dan keempat, memprediksi risiko keterlambatan sejak paket diberangkatkan menggunakan model *Machine Learning*."

### Slide 04 — `03 • System Concept` *(35 detik)*
> "Secara konsep, alurnya menyatu dalam empat tahap: saat paket sampai di depan pintu, penerima melakukan tap kartu RFID ke alat kurir; node ESP8266 langsung menggabungkan UID kartu, koordinat GPS, dan *timestamp*; data dikirim ke *backend* untuk dicek geofence dan skor risiko keterlambatannya; lalu hasilnya langsung tampil di *dashboard* monitoring secara *real-time*."

---

## BAGIAN 2: BLOK DIAGRAM, HARDWARE & PERKIRAAN GAMBAR SISTEM (Speaker 2 — 3 Menit 00 Detik)

### Slide 05 — `04 • System Architecture` *(Blok Diagram Sistem — 55 detik)*
> "Masuk ke blok diagram arsitektur sistem pada Slide 5. Sistem kami terbagi menjadi empat tier yang saling terhubung:
> 1. **IoT Physical Node**, berisi ESP8266 NodeMCU yang membaca GPS Neo-6M dan RFID RC522.
> 2. **Operator / Web Client**, di sisi kurir untuk scan QR paket dan foto bukti fisik.
> 3. **Backend Server**, menggunakan FastAPI, MQTT Broker, dan *Geofence Validator* berbasis rumus Haversine.
> 4. **Analytics & ML Tier**, tempat model *Random Forest* berjalan untuk mengklasifikasikan risiko keterlambatan sebelum ditampilkan ke dashboard."

### Slide 06 — `05 • Hardware + Firmware` *(50 detik)*
> "Untuk komponen *hardware*, kami menggunakan **ESP8266 NodeMCU** sebagai mikrokontroler utama karena sudah punya Wi-Fi bawaan dan sangat hemat biaya. Untuk lokasi kami pakai **u-blox Neo-6M GPS** via *SoftwareSerial*, dan untuk autentikasi fisik penerima kami pakai **RFID RC522 13.56 MHz** via SPI yang bisa membaca kartu Mifare maupun e-KTP. Tambahan komponen di luar ESP8266 totalnya kurang dari Rp 75.000, sehingga realistis untuk skala armada kurir."

### Slide 07 — `06 • Estimated System Visualization` *(Perkiraan Gambar Sistem — 1 menit 15 detik)*
> "Di Slide 7 ini adalah **perkiraan gambar sistem** kami secara menyeluruh.
> Di **panel sebelah kiri**, terlihat ilustrasi rangkaian *portable edge node*: ESP8266 NodeMCU dihubungkan ke Neo-6M GPS melalui pin UART D1/D2 dan ke RFID RC522 melalui pin SPI D5 sampai D8 serta D0. Penting dicatat, RC522 wajib memakai jalur 3.3V agar IC tidak rusak. Alat ini ditenagai *power bank* 5V sehingga mudah dibawa kurir di lapangan.
> Saat terjadi *tap* kartu, data 384-byte JSON dikirim lewat protokol ringan **MQTT QoS 0** melalui hotspot 4G kurir menuju **panel sebelah kanan**, yaitu mockup *Web Monitoring Dashboard*. Di dashboard ini dispatcher bisa langsung melihat ringkasan paket, peta interaktif *Leaflet.js* lengkap dengan lingkaran geofence radius 50 meter, panel prediksi keterlambatan *Random Forest*, serta *Live Audit Log* yang langsung menandai status *Verified On-Time*, *Delayed*, atau *Geofence Alert*."

---

## BAGIAN 3: FLOWCHART & RENCANA TABEL DATA (Speaker 2 / 3 — 3 Menit 00 Detik)

### Slide 08 — `07 • Data Acquisition Process` *(40 detik)*
> "Secara ringkas di Slide 8, satu transaksi pengiriman melewati tahapan dari scan QR, akuisisi koordinat GPS, tap RFID penerima, pengemasan JSON, pengiriman MQTT, validasi server, hingga penyimpanan audit log di PostgreSQL."

### Slide 09 — `08 • System Verification Flowchart` *(Flowchart Standar Yes/No — 1 menit 25 detik)*
> "Nah, untuk detail logika percabangannya bisa dilihat pada **flowchart standar** di Slide 9. Kami memisahkan proses di sisi **Edge Node** (kiri) dan **Cloud Backend** (kanan):
> - Mulai dari **START**, ESP8266 menginisialisasi SPI, UART, Wi-Fi, dan MQTT sambil terus membaca sinyal NMEA GPS.
> - Masuk ke *decision* pertama: **Apakah kartu RFID di-tap dan jeda waktu *debounce* lebih dari 2,5 detik?** Jika **No**, sistem kembali memantau agar tidak terjadi pembacaan ganda. Jika **Yes**, lanjut ke *decision* kedua: **Apakah GPS Fix sudah terkunci dengan HDOP < 2,5?** Jika **Yes**, koordinat langsung dikunci bersama UID RFID. Jika **No** (misalnya di dalam gedung), sistem memasang *indoor fallback flag* agar alat tidak *hang*.
> - Data JSON kemudian dikirim via **MQTT QoS 0** ke FastAPI.
> - Di sisi Cloud ada dua *decision* anti-fraud: pertama, **apakah jarak Haversine $\le 50$ meter?** Jika **No**, transaksi langsung ditolak sebagai **REJECTED: GEOFENCE ALERT**. Jika **Yes**, dicek lagi: **apakah UID RFID terdaftar?** Jika **No**, ditolak sebagai **AUTH FAILED**. Hanya jika keduanya **Yes**, paket berstatus **VERIFIED PoD**, disimpan ke PostgreSQL, dinilai skor risikonya, lalu meng-update dashboard sebelum **END**."

### Slide 10 — `09 • Proof-of-Delivery Data Structure` *(Rencana Tabel Data 1 — 55 detik)*
> "Untuk **rencana tabel data** pertama, Slide 10 menampilkan struktur record transaksi Proof-of-Delivery yang disimpan di PostgreSQL. Setiap baris menyimpan `Delivery ID`, `Package ID`, `Recipient RFID UID`, koordinat GPS (`latitude`, `longitude`), nilai `HDOP` & jumlah satelit, *timestamp*, serta status validasi. Kombinasi inilah yang menjadi bukti *non-repudiation* untuk mencegah sengketa paket."

---

## BAGIAN 4: MACHINE LEARNING, DASHBOARD & TECH STACK (Speaker 3 — 3 Menit 00 Detik)

### Slide 11 — `10 • Machine Learning / Delay Risk Prediction` *(40 detik)*
> "Selain verifikasi di titik akhir, sistem ini juga proaktif memprediksi keterlambatan menggunakan **Random Forest Classifier** dengan 100 pohon keputusan. Fitur inputnya tersedia sejak paket diberangkatkan—yaitu jarak rute, jam keberangkatan, kondisi cuaca, kecepatan historis kurir, dan berat paket—sehingga *dispatcher* bisa mengambil tindakan sebelum *deadline* terlewati."

### Slide 12 — `11 • Dataset & Model Evaluation` *(Rencana Tabel Data 2 — 55 detik)*
> "Slide 12 menunjukkan **rencana tabel dataset** berisi 1.000 sampel transaksi pengiriman dengan kolom `POD ID`, jarak, jam sibuk, cuaca, kecepatan kurir, jadwal, dan status aktual. Kami membandingkan tiga algoritma: *Random Forest*, *Decision Tree*, dan *Logistic Regression*. Hasilnya, **Random Forest** unggul signifikan dengan akurasi di atas 91%, jauh mengungguli *Decision Tree* (84,5%) dan *Logistic Regression* (78%) karena mampu menangkap hubungan non-linear antar fitur."

### Slide 13 — `12 • Web Dashboard` *(30 detik)*
> "Di Slide 13, *Web Dashboard* menjadi pusat kendali armada yang menampilkan metrik paket terkirim, tepat waktu, prediksi terlambat, peta geofence 50 meter berbasis *Leaflet.js*, serta log audit yang bisa diekspor."

### Slide 14 — `13 • User Flow` *(25 detik)*
> "Dari sisi pengguna di Slide 14, alur kurir dirancang sangat ringkas—dari login, pilih paket, scan QR, *GPS fix*, tap RFID, foto, hingga masuk dashboard—dengan target durasi serah terima di bawah 15 detik agar tidak menghambat kerja kurir."

### Slide 15 — `14 • Technology Stack` *(30 detik)*
> "Secara keseluruhan, *technology stack* kami pada Slide 15 memakai ekosistem *open-source* sepenuhnya: Arduino C++ untuk ESP8266, MQTT dan REST API untuk komunikasi, Python FastAPI untuk backend, Scikit-Learn untuk *Machine Learning*, serta PostgreSQL dan Leaflet.js untuk web."

---

## BAGIAN 5: PENGUJIAN, SKENARIO, NOVELTY & PENUTUP (Speaker 4 — 3 Menit 30 Detik)

### Slide 16 — `15 • Development & Research Stages` *(25 detik)*
> "Tahapan pengembangan penelitian kami pada Slide 16 mengikuti alur sistematis mulai dari analisis masalah, desain rangkaian & database, implementasi firmware dan backend, pengujian lapangan, hingga evaluasi untuk publikasi ilmiah."

### Slide 17 — `16 • Experimental & System Testing` *(45 detik)*
> "Pada Slide 17, kami menetapkan empat parameter pengujian kuantitatif yang ketat: akurasi GPS (target *mean radial error* dalam meter), performa baca RFID (jarak 0–4 cm dan waktu respons cepat), perbandingan latensi jaringan **MQTT vs HTTP** di jaringan 4G, serta *Packet Delivery Ratio*."

### Slide 18 — `17 • Test Scenarios & Validation Cases` *(50 detik)*
> "Slide 18 memaparkan skenario validasi lapangan kami:
> - **Scenario 1 (Nominal On-Time):** Kurir di dalam radius geofence dan tap RFID valid sebelum jadwal → status *Verified On-Time*.
> - **Scenario 2 (Delayed):** Lokasi dan RFID valid tapi melewati jadwal → status *Verified Delayed* tanpa dituduh fiktif.
> - **Scenario 3 (Spoofing/Fraud):** Kurir mencoba konfirmasi dari jarak 350 meter di luar geofence atau dengan token tidak valid → sistem langsung menolak dan memicu *Fraud Alert*."

### Slide 19 — `18 • Expected Research Results` *(30 detik)*
> "Target luaran penelitian kami di Slide 19 mencakup prototipe fisik ESP8266 yang fungsional, akurasi GPS dengan error rata-rata di bawah 4,5 meter, latensi autentikasi RFID di bawah 150 ms, penghematan bandwidth lewat MQTT, dan akurasi prediksi keterlambatan di atas 91%."

### Slide 20 — `19 • System Benefits & Academic Novelty` *(30 detik)*
> "Kebaruan akademik (*novelty*) proyek ini terletak pada integrasi *end-to-end* antara autentikasi fisik dua faktor anti-fraud, telemetri MQTT berbiaya sangat rendah, dan analitik prediksi keterlambatan dalam satu ekosistem terpadu."

### Slide 21 — `20 • Future Development` *(20 detik)*
> "Untuk pengembangan ke depan, sistem ini dapat diperluas dengan sensor suhu DHT22 untuk *cold-chain*, konektivitas NB-IoT, *TinyML* di perangkat, serta pencatatan hash bukti pengiriman di *Blockchain*."

### Slide 22 — `21 • Conclusion` *(25 detik)*
> "Sebagai kesimpulan, **Smart Proof-of-Delivery** menggabungkan tiga pilar utama—*IoT Edge Node*, *Predictive Machine Learning*, dan *Web Dashboard*—untuk mengubah bukti pengiriman manual yang rawan manipulasi menjadi ekosistem digital yang aman, terverifikasi, dan terjangkau."

### Slide 23 — `THANK YOU / Q&A` *(15 detik)*
> "Sekian presentasi dari kelompok kami. Selanjutnya kami membuka sesi tanya jawab untuk maksimal **3 pertanyaan**. Silakan jika ada tanggapan atau pertanyaan dari Bapak/Ibu dosen maupun teman-teman. Terima kasih."

---

## BOCORAN Q&A (Siap Pakai untuk Maksimal 3 Pertanyaan — 5 Menit)

1. **Q: Kenapa pakai ESP8266, bukan ESP32? Apakah pinnya cukup untuk GPS dan RFID?**
   - **A:** "ESP8266 kami pilih karena tersedia dari kampus dan biaya komponen tambahannya di bawah Rp 75.000. Pinnya sangat cukup: RFID RC522 memakai Hardware SPI (`D5–D8` dan `D0`), sedangkan GPS Neo-6M memakai SoftwareSerial (`D1` & `D2`). Pin strapping bootloader seperti `D3/D4` tetap aman sehingga tidak terjadi *boot loop*."

2. **Q: Bagaimana kalau penerimaan paket dilakukan di dalam gedung atau apartemen yang tidak dapat sinyal GPS?**
   - **A:** "Sesuai flowchart di Slide 9, firmware kami bersifat *non-blocking*. Jika GPS tidak mendapat *fix* (`HDOP` tidak valid), alat tidak akan *hang* melainkan otomatis mengirim *indoor fallback flag* dengan tetap merekam UID kartu RFID penerima dan bukti foto dari HP kurir, lalu ditandai di dashboard untuk verifikasi tambahan."

3. **Q: Kenapa pakai MQTT QoS 0 dibanding HTTP? Bagaimana kalau paket data hilang di jalan?**
   - **A:** "MQTT QoS 0 memiliki *overhead* payload 67,5% lebih kecil (384 byte vs 1.180 byte di HTTP) dan latensi 72% lebih cepat karena tidak perlu *handshake* berulang di jaringan 4G. Untuk mencegah data hilang tanpa diketahui, kami menerapkan konfirmasi di level aplikasi: setelah *backend* menerima payload MQTT, status langsung muncul di layar kurir dan indikator LED menyala."
