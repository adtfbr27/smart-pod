import matplotlib.pyplot as plt
import matplotlib.patches as patches

# Set publication style
plt.rcParams['font.sans-serif'] = 'Arial'
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['figure.dpi'] = 300

fig, ax = plt.subplots(figsize=(10, 3.2))
ax.set_xlim(0, 100)
ax.set_ylim(0, 35)
ax.axis('off')

# States definition (x, y, w, h, title, subtitle, color)
states = [
    (2, 12, 16, 14, "State 0: INIT", "• Init SPI & UART\n• Wi-Fi Connect\n• MQTT Connect", "#E1F5FE", "#0288D1"),
    (22, 12, 17, 14, "State 1: MONITOR", "• Non-blocking loop\n• Ingest NMEA GPS\n• Poll RC522 RFID", "#E8F5E9", "#388E3C"),
    (43, 12, 17, 14, "State 2: DEBOUNCE", "• Extract Card UID\n• Verify Δt > 2.5s\n• Filter card chatter", "#FFF9C4", "#FBC02D"),
    (64, 12, 17, 14, "State 3: CAPTURE", "• Check HDOP < 2.5\n• Lock Coordinates\n• Flag indoor fallback", "#F3E5F5", "#8E24AA"),
    (84, 12, 15, 14, "State 4: PUBLISH", "• JSON Serialize\n• MQTT QoS 0 Pub\n• LED confirmation", "#FFEBEE", "#E53935")
]

# Draw state boxes
for x, y, w, h, title, desc, bg, border in states:
    box = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.6",
                                 ec=border, fc=bg, lw=1.8, zorder=2)
    ax.add_patch(box)
    ax.text(x + w/2, y + h - 2.8, title, ha='center', va='center',
            fontsize=8.5, fontweight='bold', color=border, zorder=3)
    ax.text(x + w/2, y + (h - 2.8)/2 - 0.5, desc, ha='center', va='center',
            fontsize=7.2, color='#263238', zorder=3, linespacing=1.25)

# Forward arrows
forward_arrows = [
    (18, 19, 22, 19, "Peripheral OK"),
    (39, 19, 43, 19, "Card Present"),
    (60, 19, 64, 19, "Debounce OK"),
    (81, 19, 84, 19, "Sensors Locked")
]

for x1, y1, x2, y2, label in forward_arrows:
    ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="->", color="#37474F", lw=1.5), zorder=4)
    ax.text((x1 + x2)/2, y1 + 1.6, label, ha='center', va='bottom',
            fontsize=6.8, fontweight='bold', color='#37474F', zorder=4)

# Return loop: State 4 back to State 1 (Success)
ax.annotate('', xy=(30.5, 12), xytext=(91.5, 12),
            arrowprops=dict(arrowstyle="->", color="#1565C0", lw=1.5,
                            connectionstyle="arc3,rad=-0.22"), zorder=4)
ax.text(61, 3.2, "Handover Complete (MQTT Sent & LED Feedback) → Return to Monitoring",
        ha='center', va='center', fontsize=7.2, fontweight='bold', color='#1565C0')

# Ignore loop: State 2 back to State 1 (Debounce lockout)
ax.annotate('', xy=(30.5, 26), xytext=(51.5, 26),
            arrowprops=dict(arrowstyle="->", color="#C62828", lw=1.2, ls="--",
                            connectionstyle="arc3,rad=-0.3"), zorder=4)
ax.text(41, 31.8, "Duplicate Scan (Δt < 2.5s) → Ignored",
        ha='center', va='center', fontsize=6.8, fontweight='bold', color='#C62828')

plt.tight_layout()
plt.savefig('Figure_2_Firmware_State_Machine_Wide.png', dpi=300)
print('Generated Figure_2_Firmware_State_Machine_Wide.png!')
