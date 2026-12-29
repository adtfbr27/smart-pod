import matplotlib.pyplot as plt
import matplotlib.patches as patches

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
SLATE = '#334155'
LIGHT_NAVY = '#EEF2F7'
LIGHT_TEAL = '#E6F7F5'
LIGHT_AMBER = '#FEF3C7'
LIGHT_RED = '#FDE8EA'
LIGHT_GREEN = '#DCFCE7'
GREEN = '#15803D'

# Section background lanes (Edge Node vs Cloud Backend)
lane1 = patches.FancyBboxPatch((1.2, 1.8), 53.3, 47.4, boxstyle="round,pad=0.3", ec='#CBD5E1', fc='#F8FAFC', lw=1.2, ls='--', zorder=0)
lane2 = patches.FancyBboxPatch((56.8, 1.8), 60.0, 47.4, boxstyle="round,pad=0.3", ec='#CBD5E1', fc='#F8FAFC', lw=1.2, ls='--', zorder=0)
ax.add_patch(lane1)
ax.add_patch(lane2)

ax.text(27.8, 47.3, "EDGE NODE (ESP8266 + Neo-6M GPS + RC522 RFID)", ha='center', va='center',
        fontsize=8.5, fontweight='bold', color=NAVY)
ax.text(86.8, 47.3, "CLOUD BACKEND (FastAPI + Haversine + Random Forest + Dashboard)", ha='center', va='center',
        fontsize=8.5, fontweight='bold', color=TEAL)

def draw_oval(cx, cy, w, h, text, fc=NAVY, tc='#FFFFFF'):
    el = patches.FancyBboxPatch((cx - w/2, cy - h/2), w, h,
                                boxstyle=f"round,pad=0.15,rounding_size={h/2}",
                                ec=fc, fc=fc, lw=1.5, zorder=3)
    ax.add_patch(el)
    ax.text(cx, cy, text, ha='center', va='center', fontsize=8.5, fontweight='bold', color=tc, zorder=4)

def draw_box(cx, cy, w, h, text, fc=LIGHT_NAVY, ec=NAVY, tc=NAVY, fs=7.5):
    rect = patches.FancyBboxPatch((cx - w/2, cy - h/2), w, h,
                                  boxstyle="round,pad=0.15,rounding_size=0.6",
                                  ec=ec, fc=fc, lw=1.5, zorder=3)
    ax.add_patch(rect)
    ax.text(cx, cy, text, ha='center', va='center', fontsize=fs, fontweight='bold', color=tc, zorder=4, linespacing=1.2)

def draw_diamond(cx, cy, w, h, text, fc=LIGHT_AMBER, ec=AMBER, tc='#78350F', fs=7.2):
    pts = [(cx, cy + h/2), (cx + w/2, cy), (cx, cy - h/2), (cx - w/2, cy)]
    poly = patches.Polygon(pts, closed=True, ec=ec, fc=fc, lw=1.6, zorder=3)
    ax.add_patch(poly)
    ax.text(cx, cy, text, ha='center', va='center', fontsize=fs, fontweight='bold', color=tc, zorder=4, linespacing=1.15)

def arrow(x1, y1, x2, y2, label="", lx=None, ly=None, col=SLATE):
    ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", color=col, lw=1.45), zorder=4)
    if label:
        tx = lx if lx is not None else (x1 + x2)/2
        ty = ly if ly is not None else (y1 + y2)/2
        ax.text(tx, ty, label, ha='center', va='center', fontsize=7.0, fontweight='bold',
                color=col, bbox=dict(boxstyle='round,pad=0.15', fc='#FFFFFF', ec='none', alpha=0.9), zorder=5)

# --- LEFT LANE: EDGE NODE ---
draw_oval(13, 41.5, 11.5, 4.2, "START", fc=NAVY)
draw_box(13, 33.2, 16.5, 6.0, "Init SPI, UART,\nWi-Fi & MQTT\n+ Stream GPS", fc='#FFFFFF', ec=NAVY)
draw_diamond(13, 19.5, 17.5, 10.6, "RFID Card\nTapped &\nΔt > 2.5s?")
draw_diamond(38, 19.5, 17.5, 10.6, "GPS Fix\nLocked\n(HDOP < 2.5)?")
draw_box(38, 34.0, 17.0, 6.2, "Capture RFID UID\n+ GPS Lat/Lon\n+ ISO Timestamp", fc=LIGHT_TEAL, ec=TEAL, tc=NAVY)
draw_box(38, 6.8, 17.0, 5.2, "Set Indoor\nFallback Flag\n(Keep RFID UID)", fc='#F1F5F9', ec=SLATE, tc=SLATE, fs=7.2)

# Arrows left lane
arrow(13, 39.2, 13, 36.4)
arrow(13, 30.0, 13, 24.9)

# RFID No loop back
ax.plot([4.2, 2.3, 2.3, 4.5], [19.5, 19.5, 33.2, 33.2], color=RED, lw=1.4, zorder=3)
ax.annotate('', xy=(4.6, 33.2), xytext=(2.8, 33.2), arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.4), zorder=4)
ax.text(2.3, 26.5, "No", ha='center', va='center', fontsize=7.0, fontweight='bold', color=RED,
        bbox=dict(boxstyle='round,pad=0.14', fc='#F8FAFC', ec='none'), zorder=5)

# RFID Yes -> GPS Fix?
arrow(21.8, 19.5, 29.2, 19.5, "Yes", lx=25.5, ly=21.2, col=GREEN)
# GPS Yes -> Capture
arrow(38, 24.9, 38, 30.7, "Yes", lx=40.5, ly=27.8, col=GREEN)
# GPS No -> Fallback -> Capture
arrow(38, 14.1, 38, 9.6, "No", lx=40.5, ly=11.9, col=AMBER)
ax.plot([46.7, 51.2, 51.2, 46.8], [6.8, 6.8, 32.5, 32.5], color=SLATE, lw=1.3, ls='--', zorder=3)
ax.annotate('', xy=(46.7, 32.5), xytext=(51.2, 32.5), arrowprops=dict(arrowstyle="-|>", color=SLATE, lw=1.3), zorder=4)

# --- RIGHT LANE: CLOUD BACKEND ---
draw_box(67.5, 34.0, 16.0, 6.2, "Publish MQTT\nJSON (384 B)\n& FastAPI Ingest", fc='#FFFFFF', ec=TEAL, tc=NAVY)
draw_diamond(67.5, 19.5, 17.5, 10.6, "Geofence\nHaversine\nd ≤ 50 m?")
draw_diamond(91.5, 19.5, 17.5, 10.6, "Recipient\nRFID UID\nRegistered?")
draw_box(67.5, 6.8, 17.0, 5.2, "REJECTED:\nGEOFENCE ALERT\n(Flag Fraud)", fc=LIGHT_RED, ec=RED, tc='#991B1B', fs=7.2)
draw_box(91.5, 6.8, 17.0, 5.2, "REJECTED:\nAUTH FAILED\n(Invalid Token)", fc=LIGHT_RED, ec=RED, tc='#991B1B', fs=7.2)
draw_box(91.5, 34.0, 17.5, 6.2, "VERIFIED PoD!\nLog PostgreSQL &\nRF Delay Score", fc=LIGHT_GREEN, ec=GREEN, tc='#14532D', fs=7.3)
draw_box(109.5, 34.0, 11.5, 6.2, "Update\nLeaflet.js\nDashboard", fc=LIGHT_TEAL, ec=TEAL, tc=NAVY, fs=7.3)
draw_oval(109.5, 19.5, 10.0, 4.2, "END", fc=NAVY)

# Bridge Edge -> Cloud
arrow(46.7, 35.0, 59.3, 35.0, "MQTT QoS 0", lx=53.0, ly=37.4, col=TEAL)

# Cloud arrows
arrow(67.5, 30.7, 67.5, 24.9)
arrow(67.5, 14.1, 67.5, 9.6, "No", lx=69.9, ly=11.9, col=RED)
arrow(76.3, 19.5, 82.7, 19.5, "Yes", lx=79.5, ly=21.2, col=GREEN)
arrow(91.5, 14.1, 91.5, 9.6, "No", lx=93.9, ly=11.9, col=RED)
arrow(91.5, 24.9, 91.5, 30.7, "Yes", lx=94.0, ly=27.8, col=GREEN)
arrow(100.4, 34.0, 103.6, 34.0, col=TEAL)
arrow(109.5, 30.7, 109.5, 21.8, col=NAVY)

# Connect Rejected boxes to END cleanly along bottom-right
ax.plot([76.2, 109.5, 109.5], [6.8, 6.8, 17.2], color=RED, lw=1.2, ls=':', zorder=2)
ax.annotate('', xy=(109.5, 17.3), xytext=(109.5, 14.0), arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.2), zorder=4)
# Note: 91.5 rejected box sits right on y=6.8 so route below it at y=3.2
ax.lines[-1].remove()
ax.plot([67.5, 67.5, 109.5, 109.5], [4.0, 2.8, 2.8, 17.2], color=RED, lw=1.2, ls=':', zorder=2)
ax.plot([91.5, 91.5], [4.0, 2.8], color=RED, lw=1.2, ls=':', zorder=2)
ax.text(105.0, 4.4, "Log Alert", fontsize=6.6, fontweight='bold', color=RED, ha='center')

plt.tight_layout(pad=0.3)
plt.savefig('Figure_PPT_Standard_Flowchart.png', dpi=300, facecolor='#FFFFFF')
print('Generated Figure_PPT_Standard_Flowchart.png!')
