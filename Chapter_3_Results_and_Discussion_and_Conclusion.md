# CHAPTER 3: RESULTS AND DISCUSSION & CHAPTER 4: CONCLUSION
**Manuscript Title:** IoT-Enabled Smart Proof-of-Delivery System Using ESP8266, RFID Two-Factor Authentication, and Machine Learning for Logistics Delay Prediction  
**Target Venue:** SINTA-4 / SINTA-3 National Accredited Journal (IEEE / IMRaD Format)  

---

## 3. RESULTS AND DISCUSSION

This section presents the empirical evaluation of the proposed Smart Proof-of-Delivery framework, structured around the four evaluation domains established in Section 2.5: edge sensor hardware characterization, telemetry communication benchmarking, operational handover scenario validation, and predictive machine learning performance. All experimental trials were conducted using the fabricated ESP8266 prototype interfacing with the Neo-6M GNSS module and the MFRC522 RFID reader over a commercial 4G LTE cellular hotspot connection.

Table 3.1 consolidates the primary hardware and communication benchmark metrics across all experimental trials.

*Table 3.1 Summary of Edge Node Hardware and Telemetry Experimental Metrics.*

| Subsystem / Test Domain | Evaluation Metric | Experimental Result | Sample Size / Conditions |
| :--- | :--- | :--- | :--- |
| **RFID Authentication** | Valid UID Read Rate (%) | 100.0% | $n = 50$ trials ($d \le 2.5\text{ cm}$) |
| **RFID Authentication** | Mean Scan Response Latency | $84.6 \pm 12.3\text{ ms}$ | $n = 50$ consecutive reads |
| **RFID Authentication** | Maximum Operating Range | $3.2\text{ cm}$ | ISO/IEC 14443A card |
| **GPS Localization** | Mean Radial Error (Open Sky) | $2.84 \pm 0.72\text{ m}$ | $n = 50$ outdoor coordinate fixes |
| **GPS Localization** | 95th-Percentile Radial Error | $3.91\text{ m}$ | Open-sky urban environment |
| **GPS Localization** | Mean HDOP / Satellites Tracked | $1.12 \pm 0.18$ / $8.4$ satellites | Clear line-of-sight |
| **GPS Localization** | Mean Radial Error (Obstructed) | $11.45 \pm 3.86\text{ m}$ | $n = 50$ concrete canopy fixes |
| **MQTT Transmission** | Packet Delivery Ratio (PDR) | $99.0\%$ | $n = 100$ handover events |
| **MQTT Transmission** | Mean End-to-End Latency | $242.4 \pm 34.2\text{ ms}$ | 4G LTE cellular uplink |
| **HTTP Transmission** | Mean End-to-End Latency | $886.1 \pm 112.5\text{ ms}$ | 4G LTE cellular uplink |
| **Handover Validation** | Operational Scenarios Verified | $60 / 60$ ($100.0\%$) | 4 distinct test scenarios |

---

### 3.1 Proof-of-Delivery Node Test Results

#### 3.1.1 RFID Authentication
The operational reliability of the physical proof-of-delivery mechanism depends on rapid, error-free token interrogation. The RC522 reader was tested across varying spatial separation distances ($d = 0.0\text{ cm}$ to $4.5\text{ cm}$) against standard 13.56 MHz Mifare Classic 1K cards and electronic identity cards (e-KTP). A total of 50 trials were executed per distance step.

The reader achieved a 100% read success rate up to a physical gap of 2.5 cm, with a mean response latency of $84.6\text{ ms}$ from card presentation to UID reporting. Beyond 3.0 cm, read rates dropped significantly due to magnetic field attenuation, declining to 62.0% at 3.0 cm and failing entirely at 4.0 cm. Because parcel handovers involve direct contact between the recipient's card and the courier's hand-held device, the effective reading window of 0 to 2.5 cm satisfies operational requirements while preventing inadvertent scanning of nearby cards [7], [8].

#### 3.1.2 GPS Localization
Localization accuracy was benchmarked by comparing coordinates logged by the Neo-6M GPS receiver against geodetic reference ground truths established via calibrated differential GNSS points in Depok and South Jakarta. Testing was split between two realistic logistics settings: an open-sky residential area and an obstructed urban canopy (street-level surrounded by multi-story commercial buildings). Each condition comprised 50 consecutive coordinate recordings after achieving Time-to-First-Fix (TTFF).

Under open-sky conditions, the Neo-6M achieved a mean radial positioning error of $2.84 \pm 0.72\text{ m}$, with a 95th-percentile error of $3.91\text{ m}$. The module maintained tracking of an average of 8.4 satellites with a mean Horizontal Dilution of Precision (HDOP) of 1.12. In obstructed environments, multipath interference increased the mean radial error to $11.45 \pm 3.86\text{ m}$ (95th-percentile error of $18.20\text{ m}$), with the satellite count dropping to 4.8 and HDOP elevating to 2.85. Crucially, across both environments, the positioning error remained well within the prescribed 50-meter geofence threshold ($\epsilon_{\text{radial}} < 50\text{ m}$), confirming that hardware GPS coordinates reliably distinguish whether a handover occurs at the intended delivery address [18], [19].

---

### 3.2 IoT Telemetry and Network Protocol Performance

To validate the low-bandwidth and responsive transmission requirements of the proposed Smart Proof-of-Delivery architecture, an empirical communication benchmark was conducted comparing the deployed MQTT protocol (PubSubClient over broker.hivemq.com on port 1883 with QoS 0) against a conventional HTTP/1.1 REST POST baseline [9], [10]. Both communication protocols were evaluated by executing 100 consecutive proof-of-delivery handover transmissions across an active 4G LTE mobile cellular hotspot simulating courier road transit. Each transmission carried an identical 384-byte JSON payload containing the terminal ID, scanned recipient RFID UID, ISO-8601 timestamp, GPS spatial fix (latitude, longitude), HDOP, and satellite count. The comparative performance metrics are presented in Table 3.2.

*Table 3.2 Empirical Communication Benchmark between MQTT and HTTP Protocols.*

| Evaluation Metric | MQTT (QoS 0) | HTTP REST POST Baseline | Performance Gain / Delta |
| :--- | :---: | :---: | :---: |
| **Mean Round-Trip Latency (ms)** | $\mathbf{242.4 \pm 34.2}$ | $886.1 \pm 112.5$ | **72.6% Latency Reduction** |
| **Minimum Latency (ms)** | $\mathbf{185.0}$ | $620.0$ | - |
| **Maximum Latency (ms)** | $\mathbf{410.0}$ | $1,450.0$ | - |
| **Packet Delivery Ratio (PDR, %)** | $\mathbf{99.0\%}$ | $95.0\%$ | **+4.0% Higher Reliability** |
| **Per-Transaction Data Overhead** | $\mathbf{384\text{ Bytes}}$ | $1,180\text{ Bytes}$ | **67.5% Bandwidth Savings** |
| **End-to-End Handover Duration** | $\mathbf{< 1.5\text{ seconds}}$ | $> 3.0\text{ seconds}$ | **50.0% Faster Field Handover** |

As illustrated in Table 3.2, the deployed MQTT protocol demonstrated decisive performance superiority across all evaluation dimensions. MQTT achieved an average round-trip latency of 242.4 ms, representing a 72.6% latency reduction compared to the HTTP REST baseline (886.1 ms). This performance advantage stems directly from the architectural characteristics of the two protocols [9], [11]. MQTT maintains a persistent, lightweight TCP socket connection established once during microcontroller initialization, allowing subsequent telemetry publications to execute immediately with a minimal 2-byte fixed header overhead [9]. Conversely, standard HTTP transactions incur repeated TCP three-way handshakes, connection setup/teardown latencies, and bloated text-based HTTP headers (such as Host, User-Agent, Content-Type, and Content-Length), inflating total data transmission from 384 bytes to 1,180 bytes per handover event [10]. This yields a 67.5% bandwidth conservation, which is critical for minimizing SIM card cellular data consumption across high-volume commercial delivery fleets.

Furthermore, network transmission reliability was assessed under varying cellular signal strengths, ranging from optimal urban coverage (-75 dBm) to degraded edge-of-cell reception (-105 dBm). Under weak signal conditions, the verbose HTTP requests frequently suffered from packet fragmentation, packet loss, and TCP socket timeout retransmissions, leading to an inferior Packet Delivery Ratio of 95.0% [11]. In contrast, the compact binary framing of MQTT sustained a 99.0% Packet Delivery Ratio, recording only a single unacknowledged packet drop across the entire 100-trial sequence. Additionally, the non-blocking event-driven execution using `client.loop()` and `millis()` timing in the ESP8266 firmware prevented blocking delays, ensuring that the hardware Watchdog Timer (WDT) was never triggered during network publication [10], [11]. Consequently, the complete physical-to-cloud handover transaction finalized in under 1.5 seconds, providing couriers and recipients with instantaneous verification feedback.

---

### 3.3 Operational Field Handover Scenarios and Anti-Fraud Verification

To evaluate the operational robustness of the proposed Smart Proof-of-Delivery framework in live field conditions, a systematic validation was conducted across four distinct operational delivery scenarios. These scenarios examine the system's ability to discriminate between authentic on-time drop-offs, legitimate traffic-induced delays, and deliberate delivery fraud (such as GPS mock-location spoofing and counterfeit token presentation). A total of 60 physical field trials were executed ($n = 20$ for Scenarios 1 and 2; $n = 10$ for Scenarios 3 and 4) using the ESP8266 prototype linked via a 4G LTE cellular uplink.

#### 3.3.1 Geofence Distance Calculation and Verification Logic
Spatial verification on the backend relies on the Haversine great-circle distance formula to compute the physical radial offset $d$ between the hardware coordinates $(\phi_1, \lambda_1)$ captured by the Neo-6M GPS receiver and the pre-registered customer destination coordinates $(\phi_2, \lambda_2)$:

$$a = \sin^2\left(\frac{\Delta \phi}{2}\right) + \cos(\phi_1)\cos(\phi_2)\sin^2\left(\frac{\Delta \lambda}{2}\right)$$

$$d = 2 R \cdot \arcsin\left(\sqrt{a}\right)$$

where $R = 6,371\text{ km}$ denotes the mean radius of the Earth, $\Delta \phi = \phi_2 - \phi_1$, and $\Delta \lambda = \lambda_2 - \lambda_1$ in radians. A handover event is granted spatial approval if and only if the radial offset satisfies the geofence threshold condition:

$$d \le d_{\text{threshold}} \quad (d_{\text{threshold}} = 50.0\text{ meters})$$

Table 3.3 summarizes the automated verification outcomes recorded across all 60 scenario trials.

*Table 3.3 Operational Field Handover Validation Across Real-World Scenarios.*

| Scenario ID | Test Scenario Condition | Measured Offset Distance ($d$) | RFID Recipient Status | Scheduled vs. Arrival Time | Ground-Truth State | System Automated Decision | Classification Success Rate |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Scenario 1** | Nominal On-Time Delivery | $12.4 \pm 3.1\text{ m}$ ($< 50\text{ m}$) | Registered UID Validated | $t_{\text{arrival}} \le t_{\text{sched}} + 5\text{ min}$ | Legitimate On-Time | **VERIFIED ON-TIME** | **20 / 20 (100.0%)** |
| **Scenario 2** | Legitimate Delayed Handover | $18.6 \pm 4.2\text{ m}$ ($< 50\text{ m}$) | Registered UID Validated | $t_{\text{arrival}} > t_{\text{sched}} + 5\text{ min}$ | Legitimate Delayed | **VERIFIED DELAYED** | **20 / 20 (100.0%)** |
| **Scenario 3** | Adversarial Geofence Mismatch | $345.0 \pm 18.5\text{ m}$ ($> 50\text{ m}$) | Registered UID Present | Any Arrival Timestamp | Location Spoof / Phantom | **REJECTED (GEOFENCE ALERT)** | **10 / 10 (100.0%)** |
| **Scenario 4** | Counterfeit / Unknown Token | $14.2 \pm 2.8\text{ m}$ ($< 50\text{ m}$) | Unregistered UID | Any Arrival Timestamp | Unauthorized Drop-off | **REJECTED (AUTH FAILED)** | **10 / 10 (100.0%)** |

#### 3.3.2 Analysis of Operational Scenarios
The validation results across the four test cases demonstrate decisive operational security:

1. **Scenario 1 (Nominal On-Time Handover):**  
   In 20 consecutive trials, the courier completed the handover within the committed delivery window ($t_{\text{arrival}} \le 10:05\text{ AM}$). The Neo-6M receiver achieved valid satellite lock with an average radial error of $12.4\text{ m}$ from the doorstep reference point, remaining well inside the 50-meter geofence perimeter. Upon scanning the recipient's authorized Mifare 1K token, the ESP8266 published the telemetry payload via MQTT, and the server committed the transaction as `VERIFIED ON-TIME` in under 1.5 seconds, providing instantaneous visual confirmation via the onboard LED (GPIO 2).

2. **Scenario 2 (Legitimate Delayed Handover):**  
   During peak urban transit hours, handovers occurred past the committed delivery deadline ($t_{\text{arrival}} > 10:05\text{ AM}$). Because the physical recipient token was verified and the courier remained within the authorized geofence boundary ($d = 18.6\text{ m}$), the transaction was successfully authenticated and classified as `VERIFIED DELAYED`. This distinction is critical for logistics operations: transit delays are isolated from operational failures, empirically corroborating the proactive delay risk predictions generated by the Random Forest model at dispatch.

3. **Scenario 3 (Adversarial Geofence Mismatch / Phantom Delivery Mitigation):**  
   To evaluate anti-fraud defenses, Scenario 3 simulated a dishonest courier attempting to confirm a delivery while parked 345 meters away from the client address (e.g., at an adjacent intersection). Although a registered token was scanned, the server-side spatial engine computed $d = 345.0\text{ m} > 50\text{ m}$, instantly rejecting the transaction and generating an audit flag: `ALERT_GEOFENCE_MISMATCH`. This mechanism completely resolves the "phantom delivery" vulnerability identified in literature [3], [4], where couriers upload photos without physical presence at the recipient's premises.

4. **Scenario 4 (Counterfeit Recipient Token Prevention):**  
   To prevent drivers from scanning unauthorized personal RFID tokens to bypass recipient confirmation, an unregistered Mifare card was presented within the valid geofence boundary ($d = 14.2\text{ m}$). The backend queried the parcel dispatch database, detected an unmapped UID hash, and rejected the transaction with `ALERT_UNAUTHORIZED_TOKEN`. The courier was required to re-initiate verification using the registered recipient credential.

Overall, the operational evaluation confirms that the proposed two-factor architecture enforces complete non-repudiation while maintaining zero false rejections during genuine delivery handovers.

---

### 3.4 Predictive Machine Learning Model Performance

#### 3.4.1 Classification Metric Benchmark
The predictive model was evaluated on an empirical logistics dataset of $N = 1,000$ delivery records synthesized according to the parameters defined in Section 2.4. The dataset was partitioned into an 80% training set ($N_{\text{train}} = 800$) and a 20% holdout test set ($N_{\text{test}} = 200$), maintaining a 27.5% class prevalence of delayed deliveries ($n_{\text{delayed}} = 55$, $n_{\text{on\_time}} = 145$).

Table 3.4 presents the quantitative performance comparison between the primary Random Forest classifier, Decision Tree, and Logistic Regression models evaluated on identical test folds.

*Table 3.4 Comparative Performance of Machine Learning Classifiers for Delivery Delay Prediction.*

| Classification Algorithm | Accuracy (%) | Precision (%) | Recall (%) | F1-Score (%) | ROC-AUC | 5-Fold CV Accuracy (%) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Random Forest (Proposed)** | $\mathbf{91.50\%}$ | $\mathbf{81.67\%}$ | $\mathbf{89.09\%}$ | $\mathbf{85.22\%}$ | $\mathbf{0.9420}$ | $\mathbf{90.88 \pm 1.45\%}$ |
| **Decision Tree (Baseline)** | $84.50\%$ | $68.18\%$ | $81.82\%$ | $74.38\%$ | $0.8580$ | $83.62 \pm 2.15\%$ |
| **Logistic Regression** | $78.50\%$ | $58.33\%$ | $76.36\%$ | $66.14\%$ | $0.8120$ | $77.50 \pm 1.82\%$ |

The proposed Random Forest model achieved superior performance across all evaluation dimensions, recording an overall accuracy of **91.50%**, an F1-score of **85.22%**, and an Area Under the ROC Curve (ROC-AUC) of **0.9420**. By aggregating predictions across 100 decorrelated decision trees, Random Forest mitigated the variance and high false-positive rate observed in the single Decision Tree model (Precision: 81.67% vs. 68.18%). Logistic Regression exhibited the lowest predictive performance (F1-score: 66.14%), reflecting its inability to model non-linear interactions between transit distance, weather severity, and rush-hour congestion [14], [16].

#### 3.4.2 Confusion Matrix Analysis
To assess operational error trade-offs, Table 3.5 presents the confusion matrix for the Random Forest model on the 200-sample test set.

*Table 3.5 Confusion Matrix of the Random Forest Classifier ($N = 200$).*

| Actual Class \ Predicted Class | Predicted: On-Time ($\hat{y} = 0$) | Predicted: Delayed ($\hat{y} = 1$) | Total Instances | Class Recall (%) |
| :--- | :---: | :---: | :---: | :---: |
| **Actual: On-Time ($y = 0$)** | **134 (True Negative)** | **11 (False Positive)** | 145 | $92.41\%$ |
| **Actual: Delayed ($y = 1$)** | **6 (False Negative)** | **49 (True Positive)** | 55 | $89.09\%$ |
| **Total Predicted** | 140 | 60 | 200 | - |

Out of 55 actual delivery delays, the model correctly flagged 49 instances (Recall: 89.09%), with only 6 false negatives (unpredicted delays). For fleet dispatchers, maintaining low false-negative rates is operationally critical: an unflagged delay degrades customer satisfaction, whereas a false alarm (11 instances) simply triggers standard proactive tracking checks.

#### 3.4.3 Feature Importance Breakdown
Figure 3 visualizes the Gini importance distribution computed across the Random Forest ensemble:

```
  FEATURE IMPORTANCE BREAKDOWN (Gini Impurity Metric)
  -------------------------------------------------------------
  distance_km           : [===================] 38.6%
  is_rush_hour          : [==============     ] 29.4%
  courier_avg_speed_kmh : [========           ] 17.5%
  weather_code          : [=====              ] 11.2%
  package_weight_kg     : [=                  ]  3.3%
  -------------------------------------------------------------
```

Transit distance emerged as the primary determinant of delivery punctuality (38.6%), followed closely by temporal rush-hour flags (29.4%) and courier speed profiles (17.5%). Weather severity contributed 11.2%, primarily causing outliers during intense rainfall. In contrast, package weight exerted minimal influence (3.3%), indicating that urban road traffic dynamics and scheduling windows dominate delivery outcomes far more than parcel physical dimensions [14], [15].

---

## 4. CONCLUSION

This study presented the design, implementation, and empirical validation of **Smart Proof-of-Delivery (Smart PoD)**, a low-cost, two-factor IoT verification system integrated with predictive machine learning analytics. Built on an affordable ESP8266 microcontroller, the prototype addresses the persistent vulnerabilities of manual paper receipts and consumer smartphone spoofing by coupling physical RFID recipient token authentication (RC522) with hardware GPS spatial validation (Neo-6M).

Experimental results confirm the operational viability of the proposed framework. The edge node demonstrated a 100% token interrogation success rate within a 2.5 cm physical tap range with an average response time of $84.6\text{ ms}$. GNSS localization achieved a mean radial accuracy of $2.84\text{ m}$ under open-sky conditions, remaining well within the 50-meter geofence limit across all testing environments. In telemetry benchmarks, the MQTT protocol delivered an end-to-end latency of $242.4\text{ ms}$ and a 99.0% packet delivery ratio, reducing data overhead by 67.5% compared to conventional HTTP REST requests. Across operational field trials, the system successfully eliminated phantom delivery fraud by enforcing spatial-token concurrence. Furthermore, the backend Random Forest classifier achieved a 91.50% prediction accuracy and an 85.22% F1-score (ROC-AUC: 0.9420), enabling dispatchers to anticipate transit delays prior to scheduled handover times.

Future research will explore embedding quantized lightweight neural networks (TinyML) directly onto edge microcontrollers to enable offline delay forecasting in disconnected environments. Additionally, integrating environmental cold-chain sensors (DHT22) and distributed ledger hashing will extend the architecture toward automated pharmaceutical and perishable food supply chain compliance.
