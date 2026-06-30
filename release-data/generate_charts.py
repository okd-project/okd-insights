import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(SCRIPT_DIR, "charts")
os.makedirs(OUT, exist_ok=True)

plt.rcParams.update({
    'figure.facecolor': 'white',
    'axes.facecolor': '#fafbfc',
    'axes.edgecolor': '#d0d7de',
    'axes.grid': True,
    'grid.color': '#e8ecf0',
    'grid.alpha': 0.7,
    'font.family': 'sans-serif',
    'font.size': 10,
    'axes.titlesize': 13,
    'axes.titleweight': 'bold',
})

GREEN = '#2d8a54'
RED = '#c03030'
BLUE = '#2c5aa0'
ORANGE = '#d08020'
GRAY = '#8899aa'

releases = [
    ("4.20.0-okd-scos.16", "Accepted", "2026-01-05", "4.20", 0, 0, 0, 0, None),
    ("4.20.0-okd-scos.17", "Accepted", "2026-01-12", "4.20", 2, 0, 0, 9, 7),
    ("4.21.0-okd-scos.0",  "Accepted", "2026-01-16", "4.21", 0, 1, 2, 160, 4),
    ("4.21.0-okd-scos.1",  "Accepted", "2026-01-19", "4.21", 15, 0, 0, 4, 2),
    ("4.21.0-okd-scos.2",  "Accepted", "2026-01-26", "4.21", 6, 0, 0, 19, 6),
    ("4.21.0-okd-scos.3",  "Accepted", "2026-02-02", "4.21", 5, 0, 4, 15, 7),
    ("4.21.0-okd-scos.4",  "Accepted", "2026-02-09", "4.21", 2, 0, 2, 21, 7),
    ("4.21.0-okd-scos.5",  "Accepted", "2026-02-10", "4.21", 7, 0, 167, 10, 1),
    ("4.21.0-okd-scos.6",  "Accepted", "2026-02-16", "4.21", 9, 0, 3, 8, 5),
    ("4.21.0-okd-scos.7",  "Accepted", "2026-02-23", "4.21", 8, 0, 176, 11, 7),
    ("4.21.0-okd-scos.8",  "Rejected", "2026-03-18", "4.21", 1, 0, 123, 47, 23),
    ("4.21.0-okd-scos.9",  "Accepted", "2026-03-18", "4.21", 10, 0, 121, 49, 0),
    ("4.21.0-okd-scos.10", "Accepted", "2026-04-17", "4.21", 15, 0, 122, 40, 29),
    ("4.21.0-okd-scos.11", "Accepted", "2026-05-07", "4.21", 11, 0, 4, 36, 20),
    ("4.22.0-okd-scos.0",  "Accepted", "2026-05-11", "4.22", 6, 1, 7, 154, 3),
]

months = ["Jan", "Feb", "Mar", "Apr", "May"]
okd_monthly = [5, 5, 2, 1, 2]
okd_acc = [5, 5, 1, 1, 2]
okd_rej = [0, 0, 1, 0, 0]
ocp_monthly = [3, 4, 4, 6, 8]

# ===== 1. Monthly Volume (OKD accepted vs rejected) =====
fig, ax = plt.subplots(figsize=(7, 3.5))
x = np.arange(len(months))
ax.bar(x, okd_acc, color=GREEN, label='Accepted', width=0.5)
ax.bar(x, okd_rej, bottom=okd_acc, color=RED, label='Rejected', width=0.5)
for i, (a, r) in enumerate(zip(okd_acc, okd_rej)):
    ax.text(i, a + r + 0.15, str(a + r), ha='center', fontweight='bold', fontsize=11)
ax.set_xticks(x)
ax.set_xticklabels(months)
ax.set_ylabel('Releases')
ax.set_title('OKD Monthly Release Volume (Jan–May 2026)')
ax.legend(loc='upper right')
ax.set_ylim(0, 7)
plt.tight_layout()
plt.savefig(f'{OUT}/01_monthly_volume.png', dpi=180)
plt.close()

# ===== 2. Release Outcome Donut =====
fig, ax = plt.subplots(figsize=(4, 4))
sizes = [14, 1]
colors = [GREEN, RED]
wedges, texts, autotexts = ax.pie(sizes, labels=['Accepted (14)', 'Rejected (1)'],
    colors=colors, autopct='%1.0f%%', startangle=90,
    pctdistance=0.75, wedgeprops=dict(width=0.4))
for t in autotexts:
    t.set_fontweight('bold')
    t.set_color('white')
ax.set_title('Release Outcome')
plt.tight_layout()
plt.savefig(f'{OUT}/02_outcome_donut.png', dpi=180)
plt.close()

# ===== 3. Release Cadence =====
cadence_labels = [r[0].replace('4.20.0-okd-scos.', '4.20.').replace('4.21.0-okd-scos.', '4.21.').replace('4.22.0-okd-scos.', '4.22.') for r in releases if r[8] is not None]
cadence_values = [r[8] for r in releases if r[8] is not None]

fig, ax = plt.subplots(figsize=(10, 3.5))
x = np.arange(len(cadence_labels))
colors_bar = [ORANGE if v >= 15 else BLUE for v in cadence_values]
bars = ax.bar(x, cadence_values, color=colors_bar, width=0.6)
for i, v in enumerate(cadence_values):
    ax.text(i, v + 0.5, str(v), ha='center', fontsize=9, fontweight='bold')
ax.set_xticks(x)
ax.set_xticklabels(cadence_labels, rotation=45, ha='right', fontsize=8)
ax.set_ylabel('Days')
ax.set_title('Release Cadence — Days Between Consecutive Releases')
ax.axhline(y=8.7, color=BLUE, linestyle='--', alpha=0.5, label='Avg (8.7d)')
ax.legend()
plt.tight_layout()
plt.savefig(f'{OUT}/03_cadence.png', dpi=180)
plt.close()

# ===== 4. Cumulative Releases =====
dates = [r[2] for r in releases]
cumulative = list(range(1, len(releases) + 1))
fig, ax = plt.subplots(figsize=(8, 3.5))
ax.fill_between(range(len(dates)), cumulative, alpha=0.15, color=GREEN)
ax.plot(range(len(dates)), cumulative, color=GREEN, marker='o', markersize=5, linewidth=2)
ax.set_xticks(range(len(dates)))
ax.set_xticklabels([d[5:] for d in dates], rotation=45, ha='right', fontsize=8)
ax.set_ylabel('Cumulative Releases')
ax.set_title('Cumulative OKD Stable Releases (Jan–May 2026)')
plt.tight_layout()
plt.savefig(f'{OUT}/04_cumulative.png', dpi=180)
plt.close()

# ===== 5. Image Changes Stacked Bar =====
labels = [r[0].replace('4.20.0-okd-scos.', '4.20.').replace('4.21.0-okd-scos.', '4.21.').replace('4.22.0-okd-scos.', '4.22.') for r in releases]
updated = [r[7] for r in releases]
rebuilt = [r[6] for r in releases]
new_img = [r[5] for r in releases]

fig, ax = plt.subplots(figsize=(10, 4))
x = np.arange(len(labels))
ax.bar(x, updated, color=BLUE, label='Updated', width=0.6)
ax.bar(x, rebuilt, bottom=updated, color=GRAY, label='Rebuilt', width=0.6)
ax.bar(x, new_img, bottom=[u+r for u,r in zip(updated, rebuilt)], color=GREEN, label='New', width=0.6)
ax.set_xticks(x)
ax.set_xticklabels(labels, rotation=45, ha='right', fontsize=8)
ax.set_ylabel('Images')
ax.set_title('Container Image Changes Per Release')
ax.legend()
plt.tight_layout()
plt.savefig(f'{OUT}/05_image_changes.png', dpi=180)
plt.close()

# ===== 6. Upgrade Test Matrix =====
succ = [r[4] for r in releases]
fail_data = [0, 0, 1, 6, 3, 2, 3, 0, 2, 1, 4, 17, 15, 12, 7]

fig, ax = plt.subplots(figsize=(10, 3.5))
x = np.arange(len(labels))
ax.bar(x, succ, color=GREEN, label='Successes', width=0.6)
ax.bar(x, fail_data, bottom=succ, color=RED, label='Failures', width=0.6)
ax.set_xticks(x)
ax.set_xticklabels(labels, rotation=45, ha='right', fontsize=8)
ax.set_ylabel('Upgrade Runs')
ax.set_title('Upgrade Test Results Per Release')
ax.legend()
plt.tight_layout()
plt.savefig(f'{OUT}/06_upgrade_tests.png', dpi=180)
plt.close()

# ===== 7. OKD vs OCP Monthly Volume =====
fig, ax = plt.subplots(figsize=(7, 4))
x = np.arange(len(months))
w = 0.3
ax.bar(x - w/2, okd_monthly, w, color=BLUE, label='OKD')
ax.bar(x + w/2, ocp_monthly, w, color=GREEN, label='OCP')
for i in range(len(months)):
    ax.text(i - w/2, okd_monthly[i] + 0.15, str(okd_monthly[i]), ha='center', fontsize=10, fontweight='bold', color=BLUE)
    ax.text(i + w/2, ocp_monthly[i] + 0.15, str(ocp_monthly[i]), ha='center', fontsize=10, fontweight='bold', color=GREEN)
ax.set_xticks(x)
ax.set_xticklabels(months)
ax.set_ylabel('Releases')
ax.set_title('Monthly Release Volume: OKD vs OCP (Jan–May 2026)')
ax.legend()
ax.set_ylim(0, 10)
plt.tight_layout()
plt.savefig(f'{OUT}/07_okd_vs_ocp_monthly.png', dpi=180)
plt.close()

# ===== 8. OKD vs OCP Cumulative =====
okd_cum = [5, 10, 12, 13, 15]
ocp_cum = [3, 7, 11, 17, 26]
fig, ax = plt.subplots(figsize=(7, 3.5))
ax.fill_between(range(len(months)), okd_cum, alpha=0.1, color=BLUE)
ax.plot(range(len(months)), okd_cum, color=BLUE, marker='o', linewidth=2, label='OKD')
ax.fill_between(range(len(months)), ocp_cum, alpha=0.1, color=GREEN)
ax.plot(range(len(months)), ocp_cum, color=GREEN, marker='s', linewidth=2, label='OCP')
ax.set_xticks(range(len(months)))
ax.set_xticklabels(months)
ax.set_ylabel('Cumulative Releases')
ax.set_title('Cumulative Releases: OKD vs OCP')
ax.legend()
plt.tight_layout()
plt.savefig(f'{OUT}/08_okd_vs_ocp_cumulative.png', dpi=180)
plt.close()

# ===== 9. Cadence Distribution Comparison =====
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(8, 3.5))
okd_buckets = [3, 7, 0, 4]
ocp_buckets = [2, 14, 8, 0]
bucket_labels = ['0–3d', '4–7d', '8–14d', '15+d']
colors_pie = [BLUE, GREEN, ORANGE, RED]

ax1.pie(okd_buckets, labels=bucket_labels, colors=colors_pie, autopct=lambda p: f'{p:.0f}%' if p > 0 else '',
        startangle=90, wedgeprops=dict(width=0.4), pctdistance=0.75)
ax1.set_title('OKD Cadence Distribution')

ax2.pie(ocp_buckets, labels=bucket_labels, colors=colors_pie, autopct=lambda p: f'{p:.0f}%' if p > 0 else '',
        startangle=90, wedgeprops=dict(width=0.4), pctdistance=0.75)
ax2.set_title('OCP Cadence Distribution')

plt.tight_layout()
plt.savefig(f'{OUT}/09_cadence_comparison.png', dpi=180)
plt.close()

# ===== TELEMETRY DATA (sample data — replace with fetch_telemetry.py output) =====

telemetry_sizes = [
    ("1-3 nodes", 89),
    ("4-10 nodes", 34),
    ("11-25 nodes", 12),
    ("26-50 nodes", 5),
    ("51-100 nodes", 2),
    ("100+ nodes", 1),
]

telemetry_versions = [
    ("4.21", 78),
    ("4.20", 35),
    ("4.19", 18),
    ("4.22", 6),
    ("4.18", 4),
    ("4.17", 2),
]

telemetry_platforms = [
    ("AWS", 52),
    ("VSphere", 31),
    ("BareMetal", 24),
    ("Azure", 15),
    ("GCP", 9),
    ("OpenStack", 6),
    ("Unknown", 4),
    ("oVirt", 2),
]

# ===== 10. Deployment Sizes =====
size_labels = [s[0] for s in telemetry_sizes]
size_counts = [s[1] for s in telemetry_sizes]

fig, ax = plt.subplots(figsize=(7, 3.5))
y = np.arange(len(size_labels))
bars = ax.barh(y, size_counts, color=BLUE, height=0.5)
for i, v in enumerate(size_counts):
    ax.text(v + 1, i, str(v), va='center', fontweight='bold', fontsize=10)
ax.set_yticks(y)
ax.set_yticklabels(size_labels)
ax.set_xlabel('Clusters')
ax.set_title('OKD Deployment Sizes (Q2 2026)')
ax.invert_yaxis()
plt.tight_layout()
plt.savefig(f'{OUT}/10_deployment_sizes.png', dpi=180)
plt.close()

# ===== 11. Versions in Use =====
ver_labels = [v[0] for v in telemetry_versions]
ver_counts = [v[1] for v in telemetry_versions]

fig, ax = plt.subplots(figsize=(7, 3.5))
y = np.arange(len(ver_labels))
bars = ax.barh(y, ver_counts, color=GREEN, height=0.5)
for i, v in enumerate(ver_counts):
    ax.text(v + 1, i, str(v), va='center', fontweight='bold', fontsize=10)
ax.set_yticks(y)
ax.set_yticklabels(ver_labels)
ax.set_xlabel('Clusters')
ax.set_title('OKD Versions in Use (Q2 2026)')
ax.invert_yaxis()
plt.tight_layout()
plt.savefig(f'{OUT}/11_versions.png', dpi=180)
plt.close()

# ===== 12. Platforms =====
plat_labels = [p[0] for p in telemetry_platforms]
plat_counts = [p[1] for p in telemetry_platforms]
plat_colors = [BLUE, GREEN, ORANGE, '#6a5acd', '#20b2aa', GRAY, '#aaa', RED]

fig, ax = plt.subplots(figsize=(7, 4))
y = np.arange(len(plat_labels))
bars = ax.barh(y, plat_counts, color=plat_colors[:len(plat_labels)], height=0.5)
for i, v in enumerate(plat_counts):
    ax.text(v + 1, i, str(v), va='center', fontweight='bold', fontsize=10)
ax.set_yticks(y)
ax.set_yticklabels(plat_labels)
ax.set_xlabel('Clusters')
ax.set_title('OKD Platforms in Use (Q2 2026)')
ax.invert_yaxis()
plt.tight_layout()
plt.savefig(f'{OUT}/12_platforms.png', dpi=180)
plt.close()

print("All charts generated successfully.")
print(f"Output: {OUT}/")
for f in sorted(os.listdir(OUT)):
    print(f"  {f}")
