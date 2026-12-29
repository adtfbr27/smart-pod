import matplotlib.pyplot as plt
import numpy as np

# Set publication style
plt.rcParams['font.sans-serif'] = 'Arial'
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['figure.dpi'] = 300

features = [
    'Parcel Weight',
    'Weather at Dispatch',
    'Courier Speed History',
    'Dispatch Hour',
    'Planned Route Distance'
]
importances = [3.3, 11.2, 17.5, 29.4, 38.6]

colors = ['#90caf9', '#64b5f6', '#42a5f5', '#1e88e5', '#0d47a1']

fig, ax = plt.subplots(figsize=(8, 4.5))

bars = ax.barh(features, importances, color=colors, edgecolor='none', height=0.6, zorder=3)

# Grid and spines
ax.grid(axis='x', linestyle='--', alpha=0.5, zorder=0)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.spines['left'].set_color('#333333')
ax.spines['bottom'].set_color('#333333')

# Labels and title
ax.set_xlabel('Gini Feature Importance (%)', fontsize=11, fontweight='bold', labelpad=8)
ax.set_title('Random Forest Feature Importance Distribution for Delivery Delay Prediction', fontsize=12, fontweight='bold', pad=12)
ax.set_xlim(0, 45)

# Value annotations on bars
for bar in bars:
    w = bar.get_width()
    y = bar.get_y() + bar.get_height() / 2
    ax.text(w + 0.8, y, f'{w:.1f}%', va='center', ha='left', fontsize=10, fontweight='bold', color='#1a237e')

plt.tight_layout()
plt.savefig('Figure_4_Feature_Importance.png', dpi=300)
print('Figure 4 generated successfully as Figure_4_Feature_Importance.png!')
