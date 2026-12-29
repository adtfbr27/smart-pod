from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

def add_chapter_1(doc, h):
    add_p = h['add_p']
    add_h1 = h['add_h1']
    add_h2 = h['add_h2']
    add_h3 = h['add_h3']

    # 1. INTRODUCTION
    add_h1("1. INTRODUCTION")

    # 1.1 Background
    add_h2("1.1 Background and Operational Context")
    add_p(
        "Last-mile delivery is widely recognized as the most expensive and operationally complex phase of supply chain "
        "logistics, frequently accounting for over half of total shipment costs [1], [2]. Within this final phase, "
        "Proof-of-Delivery (PoD) serves as the indispensable operational and legal evidence certifying that a parcel "
        "was physically surrendered to the intended recipient. Despite widespread automation across warehouse sorting "
        "centers and regional distribution hubs, final handover verification in many developing logistics markets remains "
        "heavily dependent on manual methods, such as paper delivery slips, handwritten signatures, or unstandardized "
        "photos shared over mobile messaging applications. This operational reliance leaves courier services and logistics "
        "enterprises highly vulnerable to lost physical documentation, unverified drop-offs, and \"phantom deliveries\"—a "
        "prevalent dispute scenario where couriers falsely mark packages as delivered without meeting the recipient or after "
        "dropping parcels at incorrect locations [3], [4]. These failures lead to persistent customer friction, delayed "
        "reconciliation cycles, and inflated dispute-investigation overheads."
    )
    add_p(
        "Embedded Internet of Things (IoT) technologies provide a reliable means to replace manual, dispute-prone handovers "
        "with automated, cryptographically stamped digital audit trails [5], [6]. By pairing low-power microcontrollers with "
        "specialized sensing modules, geospatial coordinates can be sampled directly from satellite constellations at the exact "
        "instant of delivery, while recipient identity can be verified through physical contact or near-field tokens such as "
        "Radio-Frequency Identification (RFID) cards [7], [8]. Transmitting these digital verification records via lightweight "
        "telemetry protocols such as Message Queuing Telemetry Transport (MQTT) substantially curtails mobile bandwidth overhead "
        "and eliminates HTTP connection handshakes, which is critical when field drivers navigate areas with constrained or "
        "intermittent cellular coverage [9], [10], [11]. Furthermore, coupling real-time telemetry with predictive machine "
        "learning models enables dispatch managers to estimate in-transit delay risks before committed delivery windows expire, "
        "shifting logistics operations from reactive dispute settlement to proactive route intervention [14], [15], [16]."
    )
    add_p(
        "However, deploying dedicated embedded tracking hardware across large commercial delivery fleets requires stringent "
        "adherence to budgetary constraints. Commercial-off-the-shelf tracking appliances typically rely on expensive cellular "
        "telematics processors and costly subscription platforms that exceed the financial thresholds of local delivery fleets "
        "and small logistics enterprises. To resolve this trade-off between verifiable security and hardware cost, this study "
        "presents Smart Proof-of-Delivery (Smart PoD), an integrated edge IoT architecture developed around a low-cost ESP8266 "
        "microcontroller. The node couples a u-blox Neo-6M GPS receiver for spatial coordinate capture, an RC522 13.56 MHz RFID "
        "reader for physical token validation, an MQTT communication broker for responsive telemetry streaming, and a backend "
        "Random Forest classifier for in-transit delay estimation. By combining affordable edge hardware with predictive data "
        "analytics, the proposed architecture provides a scalable, fraud-resistant framework to minimize delivery disputes in "
        "last-mile operations."
    )

    # 1.2 Operational Principles
    add_h2("1.2 Operational Principles of the Architecture")
    add_p("The proposed Smart PoD framework is grounded in three core engineering principles:")
    
    add_p(
        "Rather than relying on courier self-declaration or easily spoofed smartphone camera snapshots, a delivery is confirmed "
        "only when two independent physical conditions are simultaneously fulfilled: (i) Spatial Verification, where coordinates "
        "reported by the Neo-6M GPS receiver must fall within an allowable 50-meter geofence radius centered on the pre-registered "
        "recipient location; and (ii) Recipient Token Authentication, where the recipient physically presents a dedicated 13.56 MHz "
        "RFID card or electronic identity token (e-KTP) to the courier's edge reader at the delivery doorstep [7], [8].",
        bold_prefix="1. Two-Factor Physical Handover Verification: "
    )
    add_p(
        "To ensure dependable transmission across cellular edge conditions without consuming expensive data plans, the edge node "
        "packages telemetry into compact JSON records and publishes them over MQTT with Quality of Service level 0 (QoS 0) [9], [10]. "
        "This publish-subscribe model eliminates repetitive TCP connection handshakes and hefty HTTP header overheads, preserving "
        "battery life and expediting transaction confirmation [11].",
        bold_prefix="2. Lightweight and Responsive Telemetry Transport: "
    )
    add_p(
        "Complementing edge verification, the centralized logistics backend applies machine learning to evaluate historical dispatch "
        "and trip attributes (e.g., transit distance, dispatch hour, courier speed history, weather conditions, and parcel mass) [14], "
        "[16]. By predicting arrival delay probabilities upon vehicle dispatch, fleet operators can identify high-risk routes "
        "and dynamically reallocate resources prior to missed delivery deadlines [15], [17].",
        bold_prefix="3. In-Transit Predictive Delay Analytics: "
    )

    # 1.3 System Overview
    add_h2("1.3 System Overview and Tier Breakdown")
    add_p(
        "The complete Smart PoD ecosystem is organized into four interconnected architectural tiers designed for modularity and resilience:"
    )
    add_p(
        "Comprises the portable edge unit carried by the courier, featuring an ESP8266 NodeMCU microcontroller connected to an "
        "RC522 RFID reader (via hardware SPI) and a u-blox Neo-6M GPS module (via SoftwareSerial). The node operates on a non-blocking "
        "firmware state machine that samples satellite signals continuously while remaining immediately responsive to RFID card presentations.",
        bold_prefix="• Sensing and Edge Acquisition Tier: "
    )
    add_p(
        "Manages network uplink over a 4G/LTE mobile hotspot. Scanned handover transactions are serialized into 384-byte JSON payloads "
        "and published to a central MQTT broker (HiveMQ) on port 1883 [9]. Simultaneously, secondary proof artifacts (such as parcel barcode "
        "scans and drop-off photos) are transmitted from a courier smartphone web client via secure HTTP REST endpoints [10].",
        bold_prefix="• Handover and Transport Tier: "
    )
    add_p(
        "Hosted on a cloud server running a FastAPI web service, a PostgreSQL relational database, and an interactive Leaflet.js "
        "mapping dashboard [2], [18]. This tier executes the Haversine distance verification engine, pairs MQTT edge records with web photo "
        "uploads, and logs immutable delivery audit entries.",
        bold_prefix="• Storage and Application Tier: "
    )
    add_p(
        "Executes a trained Random Forest classification pipeline that scores newly dispatched delivery orders. Probability scores are "
        "streamed directly to the web dashboard, color-coding active courier routes according to their predicted risk of delay [14], [16].",
        bold_prefix="• Predictive Analytics Tier: "
    )

    # 1.4 Research Questions
    add_h2("1.4 Research Questions")
    add_p("This investigation is directed by four fundamental research questions:")
    add_p(
        "Can a low-cost edge node combining an ESP8266, Neo-6M GPS, and RC522 RFID module meet the spatial accuracy and response-time "
        "benchmarks required for last-mile delivery while adhering to an incremental bill-of-materials (BOM) budget under Rp 75.000?",
        bold_prefix="• RQ1 (Hardware Performance and Cost): "
    )
    add_p(
        "To what degree does MQTT QoS 0 reduce round-trip latency, per-transaction byte overhead, and packet loss compared to conventional "
        "HTTP/1.1 REST POST communication across realistic mobile cellular networks?",
        bold_prefix="• RQ2 (Network Telemetry Efficiency): "
    )
    add_p(
        "How effectively does the two-factor geofence and RFID validation logic eliminate simulated handover anomalies, specifically "
        "location spoofing (phantom deliveries) and counterfeit recipient credentials?",
        bold_prefix="• RQ3 (Anti-Fraud and Verification Robustness): "
    )
    add_p(
        "How accurately can a machine learning ensemble forecast delivery delay risks using pre-handover dispatch variables, and which "
        "logistics operational factors contribute most significantly to delay probability?",
        bold_prefix="• RQ4 (Predictive Delay Modeling): "
    )

    # 1.5 Novelty and Academic Contributions
    add_h2("1.5 Novelty and Academic Contributions")
    add_p(
        "While prior literature has investigated IoT-based supply chain monitoring [1], [5], [6], RFID access validation [7], [8], "
        "lightweight messaging protocols [9], [11], and travel time estimation [14], [16] in isolation, this paper presents three "
        "distinct contributions:"
    )
    add_p(
        "It develops and empirically benchmarks an integrated, end-to-end proof-of-delivery pipeline uniting ultra-low-cost edge hardware, "
        "lightweight MQTT telemetry, and predictive machine learning within an operational logistics framework.",
        bold_prefix="1. Unified Edge-to-Cloud PoD Architecture: "
    )
    add_p(
        "It demonstrates that combining a 50-meter Haversine geofence check with physical 13.56 MHz RFID token validation completely "
        "eliminates courier location spoofing and unauthorized drop-offs without requiring continuous tracking surveillance or costly "
        "cellular telematics terminals.",
        bold_prefix="2. Practical Two-Factor Anti-Fraud Mechanism: "
    )
    add_p(
        "It provides empirical performance benchmarks comparing MQTT and HTTP over active 4G mobile links, alongside a validated "
        "Random Forest delay prediction model evaluated on an operational dataset, establishing clear operational trade-offs for "
        "commercial logistics deployment.",
        bold_prefix="3. Rigorous Empirical Validation: "
    )

    # 1.6 Structure of the Paper
    add_h2("1.6 Structure of the Paper")
    add_p(
        "The remainder of this paper is organized as follows: Section 2 details the system methodology, including hardware selection, "
        "pinout mapping, firmware state machine logic, MQTT payload schema, predictive machine learning formulation, and experimental setups. "
        "Section 3 presents the empirical results and discussion covering node performance, network benchmarks, anti-fraud field scenarios, "
        "and machine learning evaluation. Section 4 concludes the paper with key takeaways, practical deployment guidelines, and future "
        "research trajectories."
    )
    print("Chapter 1 successfully added to document.")
