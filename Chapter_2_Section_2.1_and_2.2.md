# SECTION 2.1 & 2.2: RESEARCH METHODOLOGY
**Manuscript Title:** IoT-Enabled Smart Proof-of-Delivery System Using ESP8266, RFID Two-Factor Authentication, and Machine Learning for Logistics Delay Prediction  
**Target Venue:** SINTA-4 / SINTA-3 National Accredited Journal (IEEE / IMRaD Format)  

---

## 2. RESEARCH METHODOLOGY

### 2.1 System Architecture and Hardware Design

The proposed Smart Proof-of-Delivery system employs a multi-tier architecture designed to balance physical tamper resistance, low hardware cost, and real-time operational monitoring. As illustrated in Figure 1, the architecture is partitioned into four functional tiers: the **IoT Edge Acquisition Node**, the **Mobile/Web Courier Client**, the **Communication and Storage Backend**, and the **Analytical Monitoring Layer**.

```mermaid
flowchart TD
    subgraph Tier1 ["Tier 1: Physical Edge Node (Courier Device)"]
        A["Recipient RFID Card / e-KTP<br/>(13.56 MHz Token)"] -->|"SPI Bus"| B["ESP8266 WeMos D1 R1<br/>(Tensilica 32-bit CPU)"]
        C["Neo-6M GPS Receiver<br/>(NMEA 0183 Satellites)"] -->|"SoftwareSerial (UART)"| B
        B -->|"Status Blink"| D["Onboard LED (GPIO 2)"]
    end

    subgraph Tier2 ["Tier 2: Courier Web Client"]
        E["Courier Mobile Browser"] -->|"Camera Capture"| F["Parcel Condition Photo"]
        E -->|"Barcode / QR Scan"| G["Package Tracking ID"]
    end

    subgraph Tier3 ["Tier 3: Communication & Ingestion Backend"]
        B -->|"MQTT over Wi-Fi / Hotspot"| H["MQTT Broker<br/>(Eclipse Mosquitto / HiveMQ)"]
        E -->|"HTTP / REST API"| I["FastAPI Backend Server"]
        H -->|"Telemetry Bridge"| I
        I -->|"Structured Insert"| J[("PostgreSQL Database")]
    end

    subgraph Tier4 ["Tier 4: Analytical Monitoring Layer"]
        J -->|"Feature Extraction"| K["Random Forest Model<br/>(Delay Risk Classifier)"]
        K -->|"Risk Score"| L["Web Monitoring Dashboard<br/>(Leaflet.js GIS Map)"]
        J -->|"Audit Logs"| L
    end
```
*Figure 1. End-to-end multi-tier architecture of the Smart Proof-of-Delivery system.*

#### 2.1.1 Hardware Component Selection
The physical edge node is built around three low-cost, off-the-shelf electronic modules selected for electrical compatibility and ease of deployment:

1. **Microcontroller Unit (ESP8266 WeMos D1 R1):**  
   The core computing node uses an ESP-12E module housing a 32-bit Tensilica Xtensa L106 RISC processor running at 80 MHz, equipped with 4 MB of SPI flash memory and an integrated 802.11 b/g/n Wi-Fi transceiver [5]. The ESP8266 was selected because it delivers sufficient computational throughput for serial NMEA parsing and cryptographic token handling while remaining highly accessible and cost-effective (< $3 per unit), meeting the economic constraints of delivery fleets in developing countries.

2. **Geospatial Positioning Module (u-blox Neo-6M):**  
   Location data is gathered using a Neo-6M GNSS module paired with a 25 mm ceramic patch antenna. The module tracks up to 50 satellite channels concurrently and outputs standard NMEA 0183 sentences via a 9600-baud UART interface [18]. It provides a typical horizontal positioning accuracy of 2.5 meters Circular Error Probable (CEP), which is sufficient to establish whether a driver is within a 50-meter geofence radius of a client’s address [19].

3. **Contactless Token Reader (RFID-RC522):**  
   Physical recipient authentication is handled by an MFRC522 transceiver IC operating at the 13.56 MHz High-Frequency (HF) band under the ISO/IEC 14443A standard [7], [8]. The reader communicates with the microcontroller over a Serial Peripheral Interface (SPI) bus. It reads 4-byte or 7-byte Unique Identifiers (UIDs) from passive Mifare Classic 1K cards, key fobs, and Indonesian national electronic identity cards (e-KTP). Reading the recipient's card at parcel drop-off confirms that the courier physically interacted with the customer, preventing phantom drop-offs [4].

#### 2.1.2 Pin Mapping and Bootloader Strapping Analysis
A common point of failure when designing with the ESP8266 is electrical contention on bootloader strapping pins (GPIO 0, GPIO 2, and GPIO 15). These pins determine whether the processor enters SPI Flash boot mode or serial flashing mode upon power-up. An improper peripheral connection can tie a strapping pin to an unintended logic level, causing continuous reboot cycles (*boot loops*).

Table 2 details the pin mapping chosen to avoid bootloader conflicts while preserving the primary UART bus for debugging.

*Table 2. Hardware Pin Assignment and Electrical Functionality on ESP8266 WeMos D1 R1.*

| Peripheral Device | Pin Name | WeMos D1 R1 Pin | GPIO Number | Electrical Role / Bus Interface | Bootloader Strapping Constraint & Circuit Analysis |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **RFID-RC522** | **VCC** | **3.3V** | - | Power supply (3.3V DC) | Strictly connected to 3.3V rail. Connecting to 5V will burn the MFRC522 IC. |
| | **GND** | **GND** | - | Common ground reference | Shared common ground plane. |
| | **RST** | **D2** | GPIO 16 | Hardware reset line | Deep-sleep wake pin; neutral high/low logic, completely free from boot conflicts. |
| | **MISO** | **D12/MISO** *(twin: D6)* | GPIO 12 | Hardware SPI (Master In Slave Out) | Dedicated SPI bus line; high impedance during boot. |
| | **MOSI** | **D11/MOSI** *(twin: D7)* | GPIO 13 | Hardware SPI (Master Out Slave In) | Dedicated SPI bus line; high impedance during boot. |
| | **SCK** | **D13/SCK** *(twin: D5)* | GPIO 14 | Hardware SPI (Serial Clock) | Dedicated SPI clock output line; high impedance during boot. |
| | **SDA (SS)**| **D10/SS** | GPIO 15 | Hardware SPI (Slave Select / CS) | **Critical Boot Pin:** Must remain LOW at boot. The RC522 board pull-down keeps this pin LOW during startup, enabling normal flash execution. |
| **GPS Neo-6M** | **VCC** | **3.3V / 5V**| - | Module power supply (3.3V–5V) | Powered via onboard 3.3V regulator on the GY-GPS6MV2 carrier board. |
| | **GND** | **GND** | - | Common ground reference | Shared common ground plane. |
| | **TX** | **D15/SCL** *(twin: D3)* | GPIO 5 | SoftwareSerial RX (Data Input) | Standard I/O pin with no strapping dependencies; receives 9600-baud NMEA string. |
| | **RX** | **D14/SDA** *(twin: D4)* | GPIO 4 | SoftwareSerial TX (Data Output) | Standard I/O pin with no strapping dependencies; sends configuration commands to GPS. |
| **Status LED** | **Anode/Cath**| **TX1/D9** | GPIO 2 | Digital Output (Active LOW) | Onboard blue LED; buffered by internal pull-up, flashes to indicate scan/MQTT status. |
| **USB Serial** | **TX0 / RX0** | **TX->D1 / RX<-D0** | GPIO 1 / 3 | Hardware UART0 (115200 baud) | Kept completely unattached to external sensors for live serial debugging over CH340G USB bridge. |

---

### 2.2 Firmware State Machine and Edge Acquisition Logic

Writing reliable firmware for the ESP8266 requires careful timing management. The ESP8266 relies on a software Watchdog Timer (WDT) enforced by the underlying Non-OS SDK. If a blocking function (such as `delay()` or a waiting loop) holds CPU execution for longer than approximately 1.5 to 2.5 seconds without yielding control back to background Wi-Fi tasks, the hardware watchdog triggers an unhandled reset (`wdt_reset`). 

To guarantee system stability, the firmware in this study is structured as a non-blocking finite state machine (FSM) executed within the main `loop()`, using millisecond delta checks (`millis()`) instead of blocking calls. Figure 2 diagrams the sequential state transitions governing edge data acquisition.

```mermaid
stateDiagram-v2
    [*] --> STATE_INIT : Power On / Reset
    
    STATE_INIT --> STATE_IDLE_MONITOR : Peripheral Init OK (SPI, GPS Serial, Wi-Fi)
    
    state STATE_IDLE_MONITOR {
        [*] --> STREAM_GPS : Ingest NMEA bytes via SoftwareSerial
        STREAM_GPS --> CHECK_MQTT : Keepalive ping (mqttClient.loop)
        CHECK_MQTT --> POLL_RFID : Check for Card Presence
    }
    
    STATE_IDLE_MONITOR --> STATE_READ_CARD : Card Detected (PICC_IsNewCardPresent)
    
    state STATE_READ_CARD {
        [*] --> READ_UID : Extract 4/7-byte UID
        READ_UID --> DEBOUNCE_CHECK : Compare UID & Timestamp
    }
    
    STATE_READ_CARD --> STATE_IDLE_MONITOR : Same Card Scanned (< 2500 ms)
    STATE_READ_CARD --> STATE_PACKAGE_TELEMETRY : Valid New Token
    
    state STATE_PACKAGE_TELEMETRY {
        [*] --> FREEZE_COORDS : Read current Lat, Lon, HDOP, Sats
        FREEZE_COORDS --> SERIALIZE_JSON : Pack into 384-byte StaticJsonDocument
    }
    
    STATE_PACKAGE_TELEMETRY --> STATE_MQTT_PUBLISH : JSON Document Built
    
    state STATE_MQTT_PUBLISH {
        [*] --> TRANSMIT_BROKER : Publish to 'iot/pod/telemetry'
        TRANSMIT_BROKER --> LED_CONFIRMATION : Blink 3x fast (Success Feedback)
    }
    
    STATE_MQTT_PUBLISH --> STATE_IDLE_MONITOR : PICC_HaltA() & Return to Listen
```
*Figure 2. State transition diagram of the non-blocking ESP8266 firmware.*

#### 2.2.1 Operational State Descriptions
The firmware cycles through four operational states during delivery handover:

1. **State 1: Background GPS Streaming and Network Maintenance (`STATE_IDLE_MONITOR`):**  
   The microcontroller reads incoming serial bytes from the Neo-6M GPS via `SoftwareSerial` at 9600 baud and feeds them into the `TinyGPSPlus` parsing engine byte-by-byte (`gps.encode(ssGps.read())`). Simultaneously, the firmware services the MQTT connection via `mqttClient.loop()`. If the cellular hotspot connection drops, a non-blocking timer triggers reconnection attempts every 5000 ms without halting sensor polling. Every 3000 ms, the node outputs GPS diagnostic metrics (latitude, longitude, satellite count, and Horizontal Dilution of Precision / HDOP) to the serial console.

2. **State 2: RFID Token Detection and Debouncing (`STATE_READ_CARD`):**  
   The MFRC522 reader continuously scans its radio-frequency field for cards using `PICC_IsNewCardPresent()`. When a 13.56 MHz card enters the antenna field, the reader reads the serial bytes via `PICC_ReadCardSerial()`. To prevent false duplicate transactions caused by a user holding a card near the reader, a temporal debounce filter is applied:
   $$\Delta t_{\text{scan}} = t_{\text{current}} - t_{\text{last\_scan}}$$
   If the extracted UID matches the previously scanned UID and $\Delta t_{\text{scan}} < 2500\text{ ms}$, the event is discarded, and the card communication is halted immediately (`PICC_HaltA()`).

3. **State 3: Telemetry Freezing and JSON Serialization (`STATE_PACKAGE_TELEMETRY`):**  
   Upon confirming a new, valid token, the node freezes the latest valid GPS coordinates and UTC timestamp parsed by `TinyGPSPlus`. The data is structured into a memory-efficient JSON document using `ArduinoJson` (v6/v7) allocated within a static 384-byte buffer to avoid heap memory fragmentation on the ESP8266:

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
   *Listing 1. Compact JSON telemetry payload published by the ESP8266 node.*

   If satellite signals are temporarily blocked (e.g., during testing under heavy concrete roofing), the firmware sets `"is_gps_lock": false` while populating reference fallback coordinates and an HDOP error code, ensuring the transaction can still be completed and audited.

4. **State 4: MQTT Transmission and Courier Feedback (`STATE_MQTT_PUBLISH`):**  
   The serialized JSON string is published to the broker under the topic `iot/pod/telemetry` using MQTT Quality of Service level 0 (QoS 0) or QoS 1, ensuring low transmission overhead [9], [10]. Upon a successful publish acknowledgment, the firmware triggers three rapid visual blink cycles on the GPIO 2 onboard LED (50 ms on / 50 ms off) to provide immediate physical feedback to the delivery driver and recipient that the handover proof has been recorded. The session is closed by calling `PICC_HaltA()` and `PCD_StopCrypto1()`, returning the node to the idle monitoring state.

