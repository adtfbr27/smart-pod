import matplotlib.pyplot as plt
import matplotlib.patches as patches

# Set publication style
plt.rcParams['font.sans-serif'] = 'Arial'
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['figure.dpi'] = 300

fig, ax = plt.subplots(figsize=(10.5, 4.2))
ax.set_xlim(0, 105)
ax.set_ylim(0, 42)
ax.axis('off')

# 4 Tiers definition (x, y, w, h, title, items, color)
tiers = [
    (2, 4, 23, 34, "Tier 1: Physical Edge Node", 
     ["• ESP8266 NodeMCU (80 MHz)", "• u-blox Neo-6M GPS Receiver", "• RC522 13.56 MHz RFID Reader", "• Mifare 1K / e-KTP Token", "• Non-blocking FSM Logic"],
     "#E8EEF5", "#1A365D"),
    (27, 4, 23, 34, "Tier 2: Transport & Telemetry", 
     ["• 4G/LTE Mobile Hotspot", "• MQTT Broker (broker.hivemq.com)", "• TCP Port 1883 (QoS 0)", "• 384-Byte JSON Telemetry", "• HTTP REST Photo Upload"],
     "#E8F5E9", "#1B5E20"),
    (52, 4, 24, 34, "Tier 3: Cloud & Backend Engine", 
     ["• FastAPI High-Speed Ingestion", "• Haversine Distance Engine", "• 50 m Geofence Enforcement", "• PostgreSQL Relational DB", "• Audit Trail Persistence"],
     "#FFF3E0", "#E65100"),
    (78, 4, 25, 34, "Tier 4: Analytics & Presentation", 
     ["• Random Forest Delay Model", "• 100 Trees (B=100 Ensemble)", "• Dispatch Delay Probability", "• Leaflet.js Live GIS Map", "• Driver & Package Tracking"],
     "#F3E5F5", "#4A148C")
]

for x, y, w, h, title, items, bg, border in tiers:
    # Outer box
    box = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.8",
                                 ec=border, fc=bg, lw=1.8, zorder=2)
    ax.add_patch(box)
    # Header bar
    hbar = patches.Rectangle((x+0.5, y+h-4.5), w-1.0, 4.0, fc=border, zorder=3)
    ax.add_patch(hbar)
    ax.text(x + w/2, y + h - 2.5, title, ha='center', va='center',
            fontsize=8.5, fontweight='bold', color='#FFFFFF', zorder=4)
    # Items
    y_pos = y + h - 8.0
    for item in items:
        ax.text(x + 1.8, y_pos, item, ha='left', va='center',
                fontsize=7.5, color='#263238', zorder=4)
        y_pos -= 5.0

# Connecting inter-tier arrows
connections = [
    (25, 21, 27, 21, "MQTT Telemetry\n(Wi-Fi / 4G)"),
    (50, 21, 52, 21, "Ingest JSON\n& Photo Pair"),
    (76, 21, 78, 21, "Predict Risk\n& Map Render")
]

for x1, y1, x2, y2, label in connections:
    ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="->", color="#1A237E", lw=2.0), zorder=5)
    ax.text((x1 + x2)/2, y1 + 3.0, label, ha='center', va='bottom',
            fontsize=6.8, fontweight='bold', color='#1A237E', zorder=5)

plt.tight_layout()
plt.savefig('Figure_1_System_Architecture_Wide.png', dpi=300)
print('Generated Figure_1_System_Architecture_Wide.png!')
