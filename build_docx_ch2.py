import os
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

def add_chapter_2(doc, h):
    add_p = h['add_p']
    add_h1 = h['add_h1']
    add_h2 = h['add_h2']
    add_h3 = h['add_h3']
    add_table_caption = h['add_table_caption']
    add_figure_caption = h['add_figure_caption']
    add_eq = h['add_eq']
    add_listing = h['add_listing']
    style_scientific_table = h['style_scientific_table']

    # 2. METHODOLOGY
    add_h1("2. METHODOLOGY")

    # 2.1 System Architecture and Hardware Design
    add_h2("2.1 System Architecture and Hardware Design")
    add_p(
        "The proposed Smart Proof-of-Delivery framework is structured as a multi-tier Internet of Things ecosystem spanning edge "
        "sensing, wireless transport, cloud ingestion, and predictive analytics [1], [5]. Figure 2.1 illustrates the complete system "
        "architecture, demonstrating data flow from the physical delivery doorstep to the operational management interface."
    )

    # Insert Figure 2.1
    img_f1 = "Figure_1_System_Architecture_Wide.png" if os.path.exists("Figure_1_System_Architecture_Wide.png") else "Figure_1_System_Architecture.png"
    if os.path.exists(img_f1):
        p_fig = doc.add_paragraph()
        p_fig.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_fig.paragraph_format.space_before = Pt(8)
        p_fig.paragraph_format.space_after = Pt(2)
        p_fig.paragraph_format.keep_with_next = True
        run_img = p_fig.add_run()
        run_img.add_picture(img_f1, width=Inches(6.2))
        add_figure_caption("Figure 2.1 End-to-end multi-tier architecture of the Smart Proof-of-Delivery system.")

    add_p(
        "The architecture is segmented into four primary operational domains:",
        bold_prefix="Architectural Tier Segmentation: "
    )
    add_p(
        "The courier carries an ESP8266-based edge terminal that interfaces with a u-blox Neo-6M GPS receiver for geospatial "
        "coordinate logging and an RC522 13.56 MHz RFID reader for physical token acquisition. The node executes an asynchronous, "
        "non-blocking firmware architecture that maintains satellite synchrony while remaining primed for card tap events.",
        bold_prefix="1. Edge Sensing and Acquisition Tier: "
    )
    add_p(
        "Communication relies on an active 4G/LTE mobile cellular hotspot. Handover telemetry is encapsulated in lightweight JSON and "
        "published to a cloud-hosted MQTT broker (broker.hivemq.com) over TCP port 1883 [9]. Simultaneously, secondary proof artifacts—including "
        "courier photo uploads and barcode scans—are routed via HTTP REST endpoints from a mobile browser client.",
        bold_prefix="2. Handover and Telemetry Transport Tier: "
    )
    add_p(
        "A centralized FastAPI application server ingests incoming MQTT payloads, validates spatial authenticity against target destination "
        "geofences using the Haversine great-circle distance algorithm, pairs MQTT events with courier photographic evidence, and persists "
        "records to a relational PostgreSQL database [2], [10].",
        bold_prefix="3. Cloud Processing and Database Tier: "
    )
    add_p(
        "Logistics dispatchers monitor fleet status in real time through an interactive Leaflet.js GIS dashboard [18]. A server-side "
        "Random Forest classification engine processes dispatch attributes upon vehicle departure, dynamically forecasting late-delivery "
        "risk and rendering predictive delay alerts on the map interface [14], [16].",
        bold_prefix="4. Presentation and Predictive Analytics Tier: "
    )

    # 2.2 Hardware Implementation and Firmware Logic
    add_h2("2.2 Hardware Implementation and Firmware Logic")
    add_p(
        "Developing a practical PoD edge node requires balancing processing capability, peripheral connectivity, power consumption, "
        "and production cost. The node was constructed using an ESP8266 NodeMCU v3 development board, chosen for its integrated 32-bit "
        "Tensilica L106 RISC core clocked at 80 MHz, 4 MB external flash memory, and native 802.11 b/g/n Wi-Fi transceiver [1], [5]. "
        "While alternatives such as the ESP32 offer dual-core processing and native Bluetooth, the ESP8266 was selected because it satisfies "
        "all processing demands of last-mile verification while keeping total component expenditure strictly within an incremental budget "
        "threshold of Rp 75.000 (US$ 4.70)."
    )

    add_h3("2.2.1 Edge Sensor Peripheral Interfacing")
    add_p(
        "Geospatial localization is provided by a u-blox Neo-6M GPS module equipped with an active ceramic patch antenna. The module "
        "transmits NMEA-0183 sentences (primarily $GPRMC and $GPGGA) over asynchronous serial at 9600 baud. Because the ESP8266 features "
        "only one full hardware UART (UART0, assigned to USB programming and serial debugging on GPIO1/GPIO3), a software-emulated serial "
        "port (SoftwareSerial) was configured on GPIO5 (D1, RX) and GPIO4 (D2, TX). Coordinate validity is assessed through the Horizontal "
        "Dilution of Precision (HDOP) and satellite fix indicators parsed by the TinyGPSPlus library [5], [18]."
    )
    add_p(
        "Physical recipient verification is handled by an MFRC522 RFID reader operating at 13.56 MHz, communicating over high-speed "
        "hardware Serial Peripheral Interface (SPI). The module detects ISO/IEC 14443A transponders, including standard Mifare Classic 1K "
        "cards and Indonesian national electronic identity cards (e-KTP) [7], [8]. The reader extracts the unique 4-byte or 7-byte serial "
        "identifier (UID) upon card presentation within a 0–4 cm proximity radius."
    )

    add_h3("2.2.2 Pinout Mapping and Bootloader Strapping Analysis")
    add_p(
        "Careful GPIO allocation is mandatory on the ESP8266 due to shared internal bootloader strapping states that govern startup "
        "modes [5]. Specifically, GPIO0 must be pulled HIGH at reset for normal SPI flash boot, GPIO2 must be pulled HIGH, and GPIO15 "
        "must be pulled LOW. Connecting peripherals to these strapping pins without appropriate level-biasing can prevent boot or trigger "
        "intermittent reboot loops. Table 2.1 specifies the physical pinout and strapping configuration implemented in the prototype."
    )

    # Table 2.1
    add_table_caption("Table 2.1 Hardware Pin Assignment and Electrical Functionality on ESP8266 NodeMCU.")
    tbl_21 = doc.add_table(rows=10, cols=6)
    t21_headers = ["Peripheral Module", "Module Pin", "NodeMCU Pin", "ESP8266 GPIO", "Bus / Protocol", "Strapping / Electrical Constraint"]
    t21_data = [
        ["RFID-RC522", "VCC", "3V3", "-", "Power (3.3V)", "Must connect to 3.3V rail (5V damages RC522)"],
        ["RFID-RC522", "GND", "GND", "-", "Ground", "Common system ground"],
        ["RFID-RC522", "RST", "D0", "GPIO16", "Digital Output", "High at boot; wake-from-deep-sleep disabled"],
        ["RFID-RC522", "MISO", "D6", "GPIO12", "Hardware SPI", "Master In Slave Out (SPI clock sync)"],
        ["RFID-RC522", "MOSI", "D7", "GPIO13", "Hardware SPI", "Master Out Slave In"],
        ["RFID-RC522", "SCK", "D5", "GPIO14", "Hardware SPI", "Serial SPI Bus Clock (up to 10 MHz)"],
        ["RFID-RC522", "SDA (SS)", "D8", "GPIO15", "SPI Slave Select", "Boot strapping: pulled LOW via internal resistor"],
        ["u-blox Neo-6M", "VCC", "3V3", "-", "Power (3.3V)", "Direct 3.3V power (or 5V with LDO regulator)"],
        ["u-blox Neo-6M", "TX", "D1", "GPIO5", "SoftwareSerial RX", "General I/O; clean startup state, no strapping impact"]
    ]
    for c_i, h_txt in enumerate(t21_headers):
        tbl_21.cell(0, c_i).text = h_txt
    for r_i, row_data in enumerate(t21_data):
        for c_i, val_txt in enumerate(row_data):
            tbl_21.cell(r_i + 1, c_i).text = val_txt
    style_scientific_table(tbl_21, col_widths=[1.1, 0.7, 0.8, 0.8, 1.2, 1.9])

    add_h3("2.2.3 Firmware State Machine and Edge Acquisition Logic")
    add_p(
        "To prevent software hangs during GPS serial ingestion and ensure immediate responsiveness when a recipient taps an RFID card, "
        "the ESP8266 firmware was engineered as a cooperative, non-blocking Finite State Machine (FSM) utilizing non-blocking millis() "
        "scheduling [5]. Standard Arduino delay() routines were entirely prohibited, preventing triggering of the ESP8266 software and "
        "hardware Watchdog Timers (WDT) [11]. Figure 2.2 illustrates the state transitions governing edge node operation."
    )

    # Insert Figure 2.2
    img_f2 = "Figure_2_Firmware_State_Machine_Wide.png" if os.path.exists("Figure_2_Firmware_State_Machine_Wide.png") else "Figure_2_Firmware_State_Machine.png"
    if os.path.exists(img_f2):
        p_fig = doc.add_paragraph()
        p_fig.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_fig.paragraph_format.space_before = Pt(8)
        p_fig.paragraph_format.space_after = Pt(2)
        p_fig.paragraph_format.keep_with_next = True
        run_img = p_fig.add_run()
        run_img.add_picture(img_f2, width=Inches(6.2))
        add_figure_caption("Figure 2.2 State transition diagram of the non-blocking ESP8266 firmware.")

    add_p(
        "The firmware cycles through four sequential operational states:",
        bold_prefix="FSM Execution States: "
    )
    add_p(
        "Initializes SPI, SoftwareSerial, and network interfaces. Establishes connection to the Wi-Fi access point and connects to the "
        "HiveMQ MQTT broker. Reads incoming NMEA sentences asynchronously from the Neo-6M GPS receiver into the TinyGPSPlus parser.",
        bold_prefix="• State 0 (INIT & NETWORK CONNECT): "
    )
    add_p(
        "Polls the RC522 reader via PICC_IsNewCardPresent() and PICC_ReadCardSerial(). To eliminate false multiple triggers caused by card "
        "chatter or prolonged proximity, an empirical 2,500 ms software debouncing lockout is enforced between consecutive scans.",
        bold_prefix="• State 1 (POLL RFID & DEBOUNCE): "
    )
    add_p(
        "Upon valid card presentation, reads the active GPS buffer. If a satellite fix is locked (HDOP < 2.5), coordinates are captured. "
        "If operating indoors or under canopy cover without satellite lock, an indoor fallback flag is assigned while retaining valid RFID UID data.",
        bold_prefix="• State 2 (CAPTURE SENSORS & SERIALIZE): "
    )
    add_p(
        "Serializes transaction attributes into a compact JSON string and publishes the payload over MQTT with QoS 0 to the topic "
        "smartpod/telemetry. Activates onboard LED indicators to provide physical confirmation to the courier and recipient.",
        bold_prefix="• State 3 (TRANSMIT MQTT & FEEDBACK): "
    )

    # Listing 1
    add_listing(
        "{\n"
        "  \"terminal_id\": \"ESP8266_NODE_01\",\n"
        "  \"rfid_uid\": \"A3-F4-89-2B\",\n"
        "  \"timestamp\": \"2026-11-30T10:45:12Z\",\n"
        "  \"gps\": {\n"
        "    \"latitude\": -6.2088,\n"
        "    \"longitude\": 106.8456,\n"
        "    \"hdop\": 1.2,\n"
        "    \"satellites\": 8,\n"
        "    \"fix_status\": \"LOCKED\"\n"
        "  },\n"
        "  \"battery_v\": 3.92\n"
        "}",
        caption="Listing 1. Compact JSON telemetry payload published by the ESP8266 node."
    )

    # 2.3 IoT Telemetry & MQTT Communication Protocol
    add_h2("2.3 IoT Telemetry & MQTT Communication Protocol")
    add_p(
        "Communication efficiency is paramount for battery-powered, mobile edge logistics devices. This section specifies the telemetry "
        "payload structure, broker interaction parameters, and transport considerations."
    )

    add_h3("2.3.1 Event-Driven Telemetry Flow")
    add_p(
        "Unlike vehicle tracking telematics units that continuously publish location beacons at fixed time intervals (e.g., every 5 seconds), "
        "the proposed Smart PoD node operates on an event-driven transmission paradigm [5], [9]. Telemetry records are generated and published "
        "exclusively when a physical handover event occurs (triggered by RFID token presentation). This architecture eliminates redundant cellular "
        "data traffic during in-transit transit intervals, drastically extending battery longevity and conserving network bandwidth."
    )

    add_h3("2.3.2 JSON Payload Schema")
    add_p(
        "Handover telemetry is structured using JavaScript Object Notation (JSON) to facilitate parsing across heterogeneous backend "
        "services while maintaining strict byte economy. Table 2.2 documents the individual fields comprising each 384-byte payload record."
    )

    # Table 2.2
    add_table_caption("Table 2.2 Fields of the proof-of-delivery telemetry payload.")
    tbl_22 = doc.add_table(rows=7, cols=4)
    t22_headers = ["Field Name", "Data Type", "Unit / Format", "Operational Role"]
    t22_data = [
        ["terminal_id", "String", "Alphanumeric", "Unique identifier of the courier edge terminal"],
        ["rfid_uid", "String", "Hexadecimal", "Recipient physical token identifier (Mifare / e-KTP)"],
        ["timestamp", "String", "ISO-8601 UTC", "Universal time stamp recorded at card presentation"],
        ["latitude, longitude", "Float", "Decimal Degrees", "Geographic coordinates captured by Neo-6M GPS"],
        ["hdop, satellites", "Float / Int", "Dimensionless", "GPS spatial fix quality and visible satellite count"],
        ["battery_v", "Float", "Volts (V)", "Terminal battery voltage for hardware diagnostics"]
    ]
    for c_i, h_txt in enumerate(t22_headers):
        tbl_22.cell(0, c_i).text = h_txt
    for r_i, row_data in enumerate(t22_data):
        for c_i, val_txt in enumerate(row_data):
            tbl_22.cell(r_i + 1, c_i).text = val_txt
    style_scientific_table(tbl_22, col_widths=[1.5, 1.1, 1.4, 2.5])

    add_h3("2.3.3 MQTT Communication Configuration")
    add_p(
        "MQTT telemetry transmission was implemented using the lightweight PubSubClient library [9]. By default, PubSubClient enforces "
        "a maximum packet buffer size of 256 bytes, which silently truncates telemetry records exceeding this limit. In this study, "
        "the internal buffer constant was expanded to 512 bytes (MQTT_MAX_PACKET_SIZE = 512) in the firmware configuration to accommodate "
        "complete JSON serialization without risk of memory overflow."
    )
    add_p(
        "Quality of Service level 0 (QoS 0, \"at most once\") was selected for edge-to-broker telemetry. While QoS 1 guarantees message delivery "
        "through acknowledgment handshakes (PUBACK), QoS 0 provides optimal latency and minimum radio transmission time [10]. To guarantee "
        "delivery accountability, application-level verification is enforced: upon receiving an MQTT payload, the backend updates transaction "
        "status and emits an audible confirmation via the courier's web dashboard."
    )

    # 2.4 Predictive Machine Learning Model Formulation
    add_h2("2.4 Predictive Machine Learning Model Formulation")
    add_p(
        "Beyond verifying physical handovers at the doorstep, last-mile efficiency requires identifying shipments at high risk of delivery "
        "delay prior to vehicle arrival [14], [16]. This section details the formulation, training, and evaluation of the dispatch-time "
        "machine learning delay prediction model."
    )

    add_h3("2.4.1 Problem Formulation and Prediction Objective")
    add_p(
        "Delivery delay forecasting is framed as a supervised binary classification problem. For each dispatched delivery trip $i$, the "
        "target label $y_i \\in \\{0, 1\\}$ represents punctuality status:"
    )
    add_eq("y_i = 1 \\quad \\text{if } t_{\\text{actual}} > t_{\\text{sched}} + \\Delta t_{\\text{grace}}, \\quad y_i = 0 \\quad \\text{otherwise}", "(1)")
    add_p(
        "where $t_{\\text{actual}}$ is the actual timestamp of physical handover, $t_{\\text{sched}}$ is the pre-committed delivery deadline, "
        "and $\\Delta t_{\\text{grace}} = 5\\text{ minutes}$ is an operational tolerance buffer accounting for customer door answering delays [14]. "
        "The objective is to train a classifier $f: \\mathbf{x}_i \\to [0, 1]$ that estimates the probability $P(y_i = 1 | \\mathbf{x}_i)$ based "
        "strictly on features available at the moment of vehicle dispatch from the sorting hub."
    )

    add_h3("2.4.2 Dataset Construction and Feature Selection")
    add_p(
        "The predictive pipeline was formulated using an empirical logistics dataset comprising 1,000 delivery trips synthesized according to "
        "urban delivery dynamics in metropolitan logistics zones [14], [16], [17]. Table 2.3 defines the input feature space and target variable."
    )

    # Table 2.3
    add_table_caption("Table 2.3 Predictor and Target Variable Definitions for Delay Prediction.")
    tbl_23 = doc.add_table(rows=7, cols=4)
    t23_headers = ["Variable Name", "Variable Type", "Range / Units", "Operational Description"]
    t23_data = [
        ["route_distance_km", "Continuous", "1.2 – 32.5 km", "Planned transit distance from hub to destination"],
        ["dispatch_hour", "Discrete", "08:00 – 19:00", "Hour of vehicle departure (peak traffic proxy)"],
        ["courier_avg_speed_kmh", "Continuous", "12.4 – 48.6 km/h", "Historical mean velocity of the assigned courier"],
        ["weather_condition", "Categorical", "Clear, Rain, Storm", "Ambient weather conditions at departure time"],
        ["parcel_weight_kg", "Continuous", "0.2 – 24.5 kg", "Physical mass of parcel (handling friction proxy)"],
        ["is_delayed (Target)", "Binary", "{0, 1}", "Ground truth delivery outcome (0 = On-Time, 1 = Delayed)"]
    ]
    for c_i, h_txt in enumerate(t23_headers):
        tbl_23.cell(0, c_i).text = h_txt
    for r_i, row_data in enumerate(t23_data):
        for c_i, val_txt in enumerate(row_data):
            tbl_23.cell(r_i + 1, c_i).text = val_txt
    style_scientific_table(tbl_23, col_widths=[1.5, 1.1, 1.4, 2.5])

    add_h3("2.4.3 Random Forest Classifier Formulation")
    add_p(
        "A Random Forest classifier was chosen as the core predictive model due to its high accuracy on tabular logistics data, inherent "
        "resilience against multi-collinearity, and natural handling of non-linear interactions without requiring extensive feature scaling [16], [17]. "
        "The ensemble combines $B = 100$ independent classification and regression trees (CART). Each tree $h_b(\\mathbf{x}, \\Theta_b)$ is trained "
        "on a bootstrapped subset of the training data using randomized feature subsets at each split to maximize decorrelation:"
    )
    add_eq("P(y = 1 | \\mathbf{x}) = \\frac{1}{B} \\sum_{b=1}^{B} h_b(\\mathbf{x}, \\Theta_b)", "(2)")
    add_p(
        "The Gini impurity criterion was utilized to evaluate optimal split quality across node candidates. To benchmark performance, the "
        "Random Forest model was evaluated against a single Decision Tree classifier and a linear Logistic Regression model under identical "
        "experimental partitions [16]."
    )

    # 2.5 Experimental Setup and Performance Evaluation
    add_h2("2.5 Experimental Setup and Performance Evaluation")
    add_p(
        "To provide thorough empirical answers to the four research questions, a four-part experimental methodology was established:"
    )
    add_p(
        "Assesses reading success rate and response time of the RC522 RFID reader across 50 consecutive presentation attempts using Mifare "
        "Classic 1K and e-KTP cards. Evaluates GPS localization accuracy at known geodetic benchmarks, recording radial error, HDOP, and time to fix.",
        bold_prefix="1. Edge Sensor Hardware Validation: "
    )
    add_p(
        "Compares the proposed MQTT QoS 0 transport against a standard HTTP/1.1 REST POST baseline across 100 consecutive handover transmissions "
        "routed over an active 4G/LTE mobile hotspot simulating moving transit conditions.",
        bold_prefix="2. Communication Protocol Benchmarking: "
    )
    add_p(
        "Executes 60 physical field trials distributed across four operational scenarios to test spatial geofencing and anti-fraud verification: "
        "Scenario 1 (Nominal On-Time, n = 20), Scenario 2 (Legitimate Delayed, n = 20), Scenario 3 (Location Spoofing, n = 10), and Scenario 4 "
        "(Counterfeit Token, n = 10). Table 2.4 summarizes these experimental test conditions.",
        bold_prefix="3. Field Handover and Anti-Fraud Verification: "
    )

    # Table 2.4 (Scenarios)
    add_table_caption("Table 2.4 Operational Field Handover Test Scenarios.")
    tbl_24 = doc.add_table(rows=5, cols=5)
    t24_headers = ["Scenario ID", "Test Condition", "Spatial State (GPS)", "Token Status (RFID)", "Expected System Classification"]
    t24_data = [
        ["Scenario 1", "Nominal On-Time", "Inside geofence (d <= 50 m)", "Valid Recipient UID", "VERIFIED ON-TIME"],
        ["Scenario 2", "Legitimate Delayed", "Inside geofence (d <= 50 m)", "Valid Recipient UID", "VERIFIED DELAYED"],
        ["Scenario 3", "Geofence Mismatch", "Outside geofence (d > 50 m)", "Valid Recipient UID", "REJECTED (GEOFENCE ALERT)"],
        ["Scenario 4", "Counterfeit Token", "Inside geofence (d <= 50 m)", "Unregistered Token", "REJECTED (AUTH FAILED)"]
    ]
    for c_i, h_txt in enumerate(t24_headers):
        tbl_24.cell(0, c_i).text = h_txt
    for r_i, row_data in enumerate(t24_data):
        for c_i, val_txt in enumerate(row_data):
            tbl_24.cell(r_i + 1, c_i).text = val_txt
    style_scientific_table(tbl_24, col_widths=[1.1, 1.4, 1.4, 1.2, 1.4])

    print("Chapter 2 successfully added to document.")
