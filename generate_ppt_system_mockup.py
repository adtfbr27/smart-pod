import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

plt.rcParams['font.sans-serif'] = 'Arial'
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['figure.dpi'] = 300

fig, ax = plt.subplots(figsize=(11.8, 5.1))
ax.set_xlim(0, 118)
ax.set_ylim(0, 51)
ax.axis('off')
fig.patch.set_facecolor('#FFFFFF')
ax.set_facecolor('#FFFFFF')

NAVY = '#0B1B3D'
TEAL = '#00A896'
RED = '#E63946'
AMBER = '#D97706'
GREEN = '#16A34A'
SLATE = '#475569'
BORDER = '#CBD5E1'

# =========================================================================
# LEFT PANEL: HARDWARE PROTOTYPE & WIRING ILLUSTRATION (x: 1 to 55)
# =========================================================================
left_card = patches.FancyBboxPatch((1.2, 1.5), 53.5, 48.0, boxstyle="round,pad=0.3",
                                   ec=BORDER, fc='#F8FAFC', lw=1.3, zorder=0)
ax.add_patch(left_card)
ax.text(28.0, 47.4, "A. PORTABLE IoT EDGE PROTOTYPE (ESTIMATED HARDWARE)",
        ha='center', va='center', fontsize=8.8, fontweight='bold', color=NAVY)

# 1. ESP8266 NodeMCU Board (Center-left)
mcu = patches.FancyBboxPatch((16.5, 16.0), 21.0, 15.5, boxstyle="round,pad=0.2",
                             ec='#1E293B', fc='#0F172A', lw=1.8, zorder=2)
ax.add_patch(mcu)
# Metallic RF shield on ESP8266
shield = patches.Rectangle((19.0, 21.0), 8.5, 7.5, ec='#94A3B8', fc='#CBD5E1', lw=1.2, zorder=3)
ax.add_patch(shield)
ax.text(23.25, 24.8, "ESP-12E\nWi-Fi", ha='center', va='center', fontsize=6.5, fontweight='bold', color='#1E293B', zorder=4)
# PCB antenna trace
ax.plot([17.5, 17.5, 18.4, 18.4, 17.5], [22.0, 28.0, 28.0, 23.5, 23.5], color='#EAB308', lw=1.5, zorder=4)
# USB Micro port
usb = patches.Rectangle((35.5, 22.0), 2.3, 3.6, ec='#64748B', fc='#E2E8F0', lw=1.0, zorder=3)
ax.add_patch(usb)
ax.text(27.0, 18.2, "ESP8266 NodeMCU v3", ha='center', va='center', fontsize=7.6, fontweight='bold', color='#FFFFFF', zorder=4)
# Pin headers (top & bottom rows of gold dots)
for px in np.linspace(18.5, 35.0, 11):
    ax.add_patch(patches.Circle((px, 30.6), 0.35, fc='#FACC15', ec='#854D0E', lw=0.4, zorder=4))
    ax.add_patch(patches.Circle((px, 16.9), 0.35, fc='#FACC15', ec='#854D0E', lw=0.4, zorder=4))

# 2. Neo-6M GPS Module (Top-Left)
gps_pcb = patches.FancyBboxPatch((3.2, 34.0), 17.5, 10.2, boxstyle="round,pad=0.2",
                                 ec='#1D4ED8', fc='#2563EB', lw=1.6, zorder=2)
ax.add_patch(gps_pcb)
# Ceramic patch antenna
ant = patches.Rectangle((4.5, 35.6), 6.2, 6.2, ec='#92400E', fc='#FDE68A', lw=1.2, zorder=3)
ax.add_patch(ant)
ax.add_patch(patches.Circle((7.6, 38.7), 0.9, fc='#D97706', ec='#78350F', lw=0.8, zorder=4))
ax.text(15.6, 40.3, "u-blox\nNeo-6M", ha='center', va='center', fontsize=7.5, fontweight='bold', color='#FFFFFF', zorder=4)
ax.text(15.6, 36.4, "GPS Fix\n(9600 bps)", ha='center', va='center', fontsize=6.4, color='#DBEAFE', zorder=4)

# 3. RC522 RFID Reader (Top-Right)
rfid_pcb = patches.FancyBboxPatch((33.5, 34.0), 18.8, 10.2, boxstyle="round,pad=0.2",
                                  ec='#0369A1', fc='#0284C7', lw=1.6, zorder=2)
ax.add_patch(rfid_pcb)
# Concentric antenna coil
for r_off in [0.0, 0.7, 1.4]:
    coil = patches.Rectangle((35.0+r_off, 35.5+r_off), 7.2-2*r_off, 7.2-2*r_off,
                             fill=False, ec='#BAE6FD', lw=0.9, zorder=3)
    ax.add_patch(coil)
ax.text(47.2, 40.2, "RC522\n13.56MHz", ha='center', va='center', fontsize=7.3, fontweight='bold', color='#FFFFFF', zorder=4)
ax.text(47.2, 36.2, "SPI Reader", ha='center', va='center', fontsize=6.4, color='#E0F2FE', zorder=4)

# Tap RFID Card / e-KTP badge floating near RC522
card = patches.FancyBboxPatch((37.0, 41.2), 7.5, 4.3, boxstyle="round,pad=0.15",
                              ec=TEAL, fc='#FFFFFF', lw=1.4, zorder=5)
ax.add_patch(card)
ax.text(40.75, 43.35, "e-KTP /\nRFID Card", ha='center', va='center', fontsize=6.0, fontweight='bold', color=NAVY, zorder=6)

# 4. 5V Power Bank / Li-Po Supply (Bottom-Right)
pwr = patches.FancyBboxPatch((36.5, 4.2), 15.5, 7.5, boxstyle="round,pad=0.2",
                             ec='#334155', fc='#E2E8F0', lw=1.4, zorder=2)
ax.add_patch(pwr)
ax.text(44.25, 8.8, "5V Power Bank / USB", ha='center', va='center', fontsize=7.1, fontweight='bold', color=NAVY, zorder=3)
ax.text(44.25, 6.0, "Portable Courier Power", ha='center', va='center', fontsize=6.2, color=SLATE, zorder=3)

# 5. Status LED + Enclosure note (Bottom-Left)
led_box = patches.FancyBboxPatch((3.2, 4.2), 27.5, 7.5, boxstyle="round,pad=0.2",
                                 ec=TEAL, fc='#E6F7F5', lw=1.3, zorder=2)
ax.add_patch(led_box)
ax.add_patch(patches.Circle((6.2, 8.0), 1.4, fc=GREEN, ec='#14532D', lw=1.0, zorder=3))
ax.text(18.5, 9.2, "Compact Handheld Enclosure", ha='center', va='center', fontsize=7.3, fontweight='bold', color=NAVY, zorder=3)
ax.text(18.5, 6.2, "BOM < Rp 75.000 • LED Verification Indicator", ha='center', va='center', fontsize=6.3, color=SLATE, zorder=3)

# Wiring connections with pin labels
# GPS -> ESP8266 (UART D1/D2)
ax.plot([12.0, 12.0, 21.5, 21.5], [33.9, 32.2, 32.2, 31.6], color='#2563EB', lw=1.8, zorder=3)
ax.text(10.5, 31.3, "UART (D1/D2)\n3.3V & GND", ha='center', va='top', fontsize=6.2, fontweight='bold', color='#1D4ED8',
        bbox=dict(boxstyle='round,pad=0.15', fc='#EFF6FF', ec='#BFDBFE', lw=0.7), zorder=5)

# RC522 -> ESP8266 (SPI D5-D8, D0)
ax.plot([42.0, 42.0, 32.0, 32.0], [33.9, 32.2, 32.2, 31.6], color='#0284C7', lw=1.8, zorder=3)
ax.text(44.8, 31.3, "SPI (D5-D8, D0)\n3.3V & GND", ha='center', va='top', fontsize=6.2, fontweight='bold', color='#0369A1',
        bbox=dict(boxstyle='round,pad=0.15', fc='#F0F9FF', ec='#BAE6FD', lw=0.7), zorder=5)

# Power -> USB
ax.plot([44.2, 44.2, 37.8], [11.8, 23.8, 23.8], color='#475569', lw=1.6, ls='--', zorder=3)
ax.text(45.2, 18.0, "5V USB", ha='left', va='center', fontsize=6.3, fontweight='bold', color=SLATE)

# =========================================================================
# BRIDGE ARROW: MQTT / 4G CELLULAR UPLINK (x: 55 to 61.5)
# =========================================================================
ax.annotate('', xy=(61.8, 25.5), xytext=(54.8, 25.5),
            arrowprops=dict(arrowstyle="-|>", color=TEAL, lw=2.6), zorder=5)
ax.text(58.3, 29.8, "MQTT QoS 0\n4G Hotspot\n(384 B JSON)", ha='center', va='center',
        fontsize=6.6, fontweight='bold', color=TEAL,
        bbox=dict(boxstyle='round,pad=0.2', fc='#E6F7F5', ec=TEAL, lw=0.9), zorder=6)

# =========================================================================
# RIGHT PANEL: WEB MONITORING DASHBOARD MOCKUP (x: 62 to 116.8)
# =========================================================================
right_card = patches.FancyBboxPatch((62.0, 1.5), 54.8, 48.0, boxstyle="round,pad=0.3",
                                    ec=BORDER, fc='#F8FAFC', lw=1.3, zorder=0)
ax.add_patch(right_card)
ax.text(89.4, 47.4, "B. WEB MONITORING DASHBOARD (LEAFLET.JS + RANDOM FOREST)",
        ha='center', va='center', fontsize=8.8, fontweight='bold', color=TEAL)

# Browser window frame
win = patches.FancyBboxPatch((63.8, 3.2), 51.2, 42.0, boxstyle="round,pad=0.15",
                             ec='#94A3B8', fc='#FFFFFF', lw=1.4, zorder=1)
ax.add_patch(win)
# Top dark navbar
nav = patches.Rectangle((63.8, 41.2), 51.2, 4.0, fc=NAVY, zorder=2)
ax.add_patch(nav)
# Window dots
for idx_d, col_d in enumerate(['#EF4444', '#F59E0B', '#22C55E']):
    ax.add_patch(patches.Circle((65.5 + idx_d*1.6, 43.2), 0.5, fc=col_d, zorder=3))
ax.text(72.0, 43.2, "Smart PoD • Live Logistics Fleet & Anti-Fraud Console",
        ha='left', va='center', fontsize=7.1, fontweight='bold', color='#FFFFFF', zorder=3)

# KPI Summary Row (3 mini cards)
kpis = [
    (65.0, "DISPATCHED", "150", NAVY, '#EEF2F7'),
    (81.5, "VERIFIED ON-TIME", "122 (81%)", GREEN, '#DCFCE7'),
    (98.0, "DELAY RISK (RF)", "28 (19%)", AMBER, '#FEF3C7')
]
for kx, klabel, kval, kcol, kbg in kpis:
    kb = patches.FancyBboxPatch((kx, 34.4), 15.2, 5.4, boxstyle="round,pad=0.15",
                                ec=kcol, fc=kbg, lw=1.0, zorder=2)
    ax.add_patch(kb)
    ax.text(kx + 7.6, 38.2, klabel, ha='center', va='center', fontsize=5.8, fontweight='bold', color=SLATE, zorder=3)
    ax.text(kx + 7.6, 35.8, kval, ha='center', va='center', fontsize=8.2, fontweight='bold', color=kcol, zorder=3)

# Left inner panel: Leaflet.js Map Mockup
map_box = patches.FancyBboxPatch((65.0, 14.5), 29.0, 18.6, boxstyle="round,pad=0.1",
                                 ec='#CBD5E1', fc='#E2E8F0', lw=1.0, zorder=2)
ax.add_patch(map_box)
# Simulated map roads
ax.plot([65.5, 93.5], [22.0, 27.5], color='#FFFFFF', lw=2.8, zorder=3)
ax.plot([72.0, 82.0], [15.0, 32.8], color='#FFFFFF', lw=2.5, zorder=3)
ax.plot([83.0, 93.0], [15.0, 24.5], color='#FFFFFF', lw=2.0, zorder=3)
# Route line
ax.plot([69.5, 76.0, 83.2], [17.8, 24.2, 25.6], color='#2563EB', lw=2.2, ls='--', zorder=4)
# 50m Geofence Circle
geo = patches.Circle((83.2, 25.6), 4.2, fc='#22C55E', alpha=0.22, ec=GREEN, lw=1.4, ls='--', zorder=4)
ax.add_patch(geo)
# Destination marker & Courier dot
ax.add_patch(patches.Circle((83.2, 25.6), 0.9, fc=GREEN, ec='#FFFFFF', lw=1.0, zorder=5))
ax.add_patch(patches.Circle((69.5, 17.8), 0.9, fc='#2563EB', ec='#FFFFFF', lw=1.0, zorder=5))
# Map Popup Card
pop = patches.FancyBboxPatch((66.2, 26.8), 16.5, 5.2, boxstyle="round,pad=0.12",
                             ec=NAVY, fc='#FFFFFF', lw=1.0, zorder=6)
ax.add_patch(pop)
ax.text(74.45, 30.3, "POD-0881 • VERIFIED", ha='center', va='center', fontsize=6.0, fontweight='bold', color=GREEN, zorder=7)
ax.text(74.45, 28.2, "d = 12.4 m (<50m) | UID OK", ha='center', va='center', fontsize=5.6, color=NAVY, zorder=7)
ax.text(87.0, 16.2, "Leaflet.js GIS", ha='center', va='center', fontsize=5.8, fontweight='bold', color='#475569',
        bbox=dict(boxstyle='round,pad=0.12', fc='#FFFFFF', ec='none', alpha=0.8), zorder=6)

# Right inner panel: Random Forest Delay Prediction Widget
rf_box = patches.FancyBboxPatch((95.2, 14.5), 18.6, 18.6, boxstyle="round,pad=0.1",
                                ec='#CBD5E1', fc='#FFFFFF', lw=1.0, zorder=2)
ax.add_patch(rf_box)
ax.text(104.5, 31.4, "ML Delay Predictor", ha='center', va='center', fontsize=6.8, fontweight='bold', color=NAVY, zorder=3)
ax.text(104.5, 29.2, "Random Forest (91.5%)", ha='center', va='center', fontsize=5.8, color=TEAL, fontweight='bold', zorder=3)

# Mini bars for feature importance inside dashboard widget
feats = [("Distance", 0.39, NAVY), ("Hour", 0.29, TEAL), ("Speed", 0.18, '#2563EB'), ("Weather", 0.11, AMBER)]
fy = 25.8
for fname, fval, fcol in feats:
    ax.text(96.0, fy, fname, ha='left', va='center', fontsize=5.6, color=SLATE, zorder=3)
    ax.add_patch(patches.Rectangle((102.2, fy-0.7), fval*26, 1.4, fc=fcol, zorder=3))
    fy -= 2.8

# Bottom panel: Real-time PoD Audit Log Table
log_box = patches.FancyBboxPatch((65.0, 4.4), 48.8, 8.8, boxstyle="round,pad=0.1",
                                 ec='#CBD5E1', fc='#F8FAFC', lw=1.0, zorder=2)
ax.add_patch(log_box)
ax.text(66.2, 11.7, "LIVE POSTGRESQL AUDIT LOG", ha='left', va='center', fontsize=6.2, fontweight='bold', color=NAVY, zorder=3)
logs = [
    ("POD-0881 | UID: A3-F4-89-2B | GPS: 12.4 m", "VERIFIED ON-TIME", GREEN, '#DCFCE7', 9.3),
    ("POD-0882 | UID: 7C-19-20-4A | GPS: 18.6 m", "VERIFIED DELAYED", AMBER, '#FEF3C7', 7.3),
    ("POD-0883 | UID: A3-F4-89-2B | GPS: 345.0 m", "GEOFENCE ALERT", RED, '#FDE8EA', 5.3)
]
for ltxt, lbadge, lcol, lbg, ly in logs:
    ax.text(66.2, ly, ltxt, ha='left', va='center', fontsize=5.8, family='monospace', color='#1E293B', zorder=3)
    badge = patches.FancyBboxPatch((100.5, ly-0.75), 12.4, 1.5, boxstyle="round,pad=0.08",
                                   ec=lcol, fc=lbg, lw=0.7, zorder=3)
    ax.add_patch(badge)
    ax.text(106.7, ly, lbadge, ha='center', va='center', fontsize=5.3, fontweight='bold', color=lcol, zorder=4)

plt.tight_layout(pad=0.3)
plt.savefig('Figure_PPT_System_Prototype_Mockup.png', dpi=300, facecolor='#FFFFFF')
print('Generated Figure_PPT_System_Prototype_Mockup.png!')
