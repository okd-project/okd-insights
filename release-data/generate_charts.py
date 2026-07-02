import argparse
import os
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

from report_data import load_and_compute

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(SCRIPT_DIR, "charts")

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


def main():
    parser = argparse.ArgumentParser(description="Generate OKD report charts from JSON data")
    parser.add_argument("--data-dir", default=os.path.join(SCRIPT_DIR, "data"),
                        help="Directory containing JSON data files")
    parser.add_argument("--output-dir", default=OUT, help="Chart output directory")
    args = parser.parse_args()

    os.makedirs(args.output_dir, exist_ok=True)
    out = args.output_dir

    okd_path = os.path.join(args.data_dir, "okd_releases.json")
    ocp_path = os.path.join(args.data_dir, "ocp_releases.json")
    telemetry_path = os.path.join(args.data_dir, "telemetry.json")

    if not os.path.exists(okd_path):
        print(f"ERROR: {okd_path} not found. Run fetch_releases.py first.", file=sys.stderr)
        sys.exit(1)

    ocp_path = ocp_path if os.path.exists(ocp_path) else None
    telemetry_path = telemetry_path if os.path.exists(telemetry_path) else None

    data = load_and_compute(okd_path, ocp_path, telemetry_path)
    label = data["date_range"]["label"]
    monthly = data["okd_monthly"]
    releases = data["okd_releases"]
    cadence = data["okd_cadence"]
    summary = data["okd_summary"]

    # ===== 1. Monthly Volume =====
    fig, ax = plt.subplots(figsize=(7, 3.5))
    x = np.arange(len(monthly["months"]))
    ax.bar(x, monthly["accepted"], color=GREEN, label='Accepted', width=0.5)
    ax.bar(x, monthly["rejected"], bottom=monthly["accepted"], color=RED, label='Rejected', width=0.5)
    for i in range(len(monthly["months"])):
        t = monthly["total"][i]
        ax.text(i, t + 0.15, str(t), ha='center', fontweight='bold', fontsize=11)
    ax.set_xticks(x)
    ax.set_xticklabels(monthly["months"])
    ax.set_ylabel('Releases')
    ax.set_title(f'OKD Monthly Release Volume ({label})')
    ax.legend(loc='upper right')
    ax.set_ylim(0, max(monthly["total"]) + 2)
    plt.tight_layout()
    plt.savefig(f'{out}/01_monthly_volume.png', dpi=180)
    plt.close()

    # ===== 2. Release Outcome Donut =====
    fig, ax = plt.subplots(figsize=(4, 4))
    sizes = [summary["accepted"], summary["rejected"]]
    labels = [f'Accepted ({summary["accepted"]})', f'Rejected ({summary["rejected"]})']
    colors = [GREEN, RED]
    if summary["rejected"] == 0:
        sizes = [summary["accepted"]]
        labels = [f'Accepted ({summary["accepted"]})']
        colors = [GREEN]
    wedges, texts, autotexts = ax.pie(sizes, labels=labels,
        colors=colors, autopct='%1.0f%%', startangle=90,
        pctdistance=0.75, wedgeprops=dict(width=0.4))
    for t in autotexts:
        t.set_fontweight('bold')
        t.set_color('white')
    ax.set_title('Release Outcome')
    plt.tight_layout()
    plt.savefig(f'{out}/02_outcome_donut.png', dpi=180)
    plt.close()

    # ===== 3. Release Cadence =====
    cadence_releases = [r for r in releases if r["cadence_days"] is not None]
    cadence_labels = [r["short_name"] for r in cadence_releases]
    cadence_values = [r["cadence_days"] for r in cadence_releases]

    fig, ax = plt.subplots(figsize=(max(10, len(cadence_labels) * 0.7), 3.5))
    x = np.arange(len(cadence_labels))
    colors_bar = [ORANGE if v >= 15 else BLUE for v in cadence_values]
    ax.bar(x, cadence_values, color=colors_bar, width=0.6)
    for i, v in enumerate(cadence_values):
        ax.text(i, v + 0.5, str(v), ha='center', fontsize=9, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(cadence_labels, rotation=45, ha='right', fontsize=8)
    ax.set_ylabel('Days')
    ax.set_title(f'Release Cadence — Days Between Consecutive Releases')
    if cadence["avg"] > 0:
        ax.axhline(y=cadence["avg"], color=BLUE, linestyle='--', alpha=0.5,
                   label=f'Avg ({cadence["avg"]}d)')
        ax.legend()
    plt.tight_layout()
    plt.savefig(f'{out}/03_cadence.png', dpi=180)
    plt.close()

    # ===== 4. Cumulative Releases =====
    dates = [r["created"] for r in releases]
    cumulative = list(range(1, len(releases) + 1))
    fig, ax = plt.subplots(figsize=(max(8, len(dates) * 0.5), 3.5))
    ax.fill_between(range(len(dates)), cumulative, alpha=0.15, color=GREEN)
    ax.plot(range(len(dates)), cumulative, color=GREEN, marker='o', markersize=5, linewidth=2)
    ax.set_xticks(range(len(dates)))
    ax.set_xticklabels([d[5:] for d in dates], rotation=45, ha='right', fontsize=8)
    ax.set_ylabel('Cumulative Releases')
    ax.set_title(f'Cumulative OKD Stable Releases ({label})')
    plt.tight_layout()
    plt.savefig(f'{out}/04_cumulative.png', dpi=180)
    plt.close()

    # ===== 5. Image Changes Stacked Bar =====
    chart_labels = [r["short_name"] for r in releases]
    updated = [r["image_changes"].get("updated", 0) for r in releases]
    rebuilt = [r["image_changes"].get("rebuilt", 0) for r in releases]
    new_img = [r["image_changes"].get("new", 0) for r in releases]

    fig, ax = plt.subplots(figsize=(max(10, len(chart_labels) * 0.7), 4))
    x = np.arange(len(chart_labels))
    ax.bar(x, updated, color=BLUE, label='Updated', width=0.6)
    ax.bar(x, rebuilt, bottom=updated, color=GRAY, label='Rebuilt', width=0.6)
    ax.bar(x, new_img, bottom=[u + r for u, r in zip(updated, rebuilt)], color=GREEN, label='New', width=0.6)
    ax.set_xticks(x)
    ax.set_xticklabels(chart_labels, rotation=45, ha='right', fontsize=8)
    ax.set_ylabel('Images')
    ax.set_title('Container Image Changes Per Release')
    ax.legend()
    plt.tight_layout()
    plt.savefig(f'{out}/05_image_changes.png', dpi=180)
    plt.close()

    # ===== 6. Upgrade Test Results =====
    succ = [r["upgrades"]["total_successes"] for r in releases]
    fail = [r["upgrades"]["total_failures"] for r in releases]

    fig, ax = plt.subplots(figsize=(max(10, len(chart_labels) * 0.7), 3.5))
    x = np.arange(len(chart_labels))
    ax.bar(x, succ, color=GREEN, label='Successes', width=0.6)
    ax.bar(x, fail, bottom=succ, color=RED, label='Failures', width=0.6)
    ax.set_xticks(x)
    ax.set_xticklabels(chart_labels, rotation=45, ha='right', fontsize=8)
    ax.set_ylabel('Upgrade Runs')
    ax.set_title('Upgrade Test Results Per Release')
    ax.legend()
    plt.tight_layout()
    plt.savefig(f'{out}/06_upgrade_tests.png', dpi=180)
    plt.close()

    # ===== 7–9. OKD vs OCP (skip if no OCP data) =====
    if data["ocp_monthly"] and data["comparison"]:
        ocp_monthly = data["ocp_monthly"]

        # 7. Monthly Volume Comparison
        all_months = sorted(set(monthly["months"]) | set(ocp_monthly["months"]),
                            key=lambda m: monthly["months"].index(m) if m in monthly["months"]
                            else len(monthly["months"]))
        okd_vals = []
        ocp_vals = []
        for m in all_months:
            okd_vals.append(monthly["total"][monthly["months"].index(m)] if m in monthly["months"] else 0)
            ocp_vals.append(ocp_monthly["total"][ocp_monthly["months"].index(m)] if m in ocp_monthly["months"] else 0)

        fig, ax = plt.subplots(figsize=(7, 4))
        x = np.arange(len(all_months))
        w = 0.3
        ax.bar(x - w / 2, okd_vals, w, color=BLUE, label='OKD')
        ax.bar(x + w / 2, ocp_vals, w, color=GREEN, label='OCP')
        for i in range(len(all_months)):
            ax.text(i - w / 2, okd_vals[i] + 0.15, str(okd_vals[i]), ha='center', fontsize=10, fontweight='bold', color=BLUE)
            ax.text(i + w / 2, ocp_vals[i] + 0.15, str(ocp_vals[i]), ha='center', fontsize=10, fontweight='bold', color=GREEN)
        ax.set_xticks(x)
        ax.set_xticklabels(all_months)
        ax.set_ylabel('Releases')
        ax.set_title(f'Monthly Release Volume: OKD vs OCP ({label})')
        ax.legend()
        ax.set_ylim(0, max(max(okd_vals), max(ocp_vals)) + 2)
        plt.tight_layout()
        plt.savefig(f'{out}/07_okd_vs_ocp_monthly.png', dpi=180)
        plt.close()

        # 8. Cumulative Comparison
        okd_cum = monthly["cumulative"]
        ocp_cum = ocp_monthly["cumulative"]
        fig, ax = plt.subplots(figsize=(7, 3.5))
        ax.fill_between(range(len(monthly["months"])), okd_cum, alpha=0.1, color=BLUE)
        ax.plot(range(len(monthly["months"])), okd_cum, color=BLUE, marker='o', linewidth=2, label='OKD')
        ax.fill_between(range(len(ocp_monthly["months"])), ocp_cum, alpha=0.1, color=GREEN)
        ax.plot(range(len(ocp_monthly["months"])), ocp_cum, color=GREEN, marker='s', linewidth=2, label='OCP')
        max_months = max(len(monthly["months"]), len(ocp_monthly["months"]))
        all_labels = monthly["months"] if len(monthly["months"]) >= len(ocp_monthly["months"]) else ocp_monthly["months"]
        ax.set_xticks(range(len(all_labels)))
        ax.set_xticklabels(all_labels)
        ax.set_ylabel('Cumulative Releases')
        ax.set_title('Cumulative Releases: OKD vs OCP')
        ax.legend()
        plt.tight_layout()
        plt.savefig(f'{out}/08_okd_vs_ocp_cumulative.png', dpi=180)
        plt.close()

        # 9. Cadence Distribution
        cb = data["comparison"]["cadence_buckets"]
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(8, 3.5))
        bucket_labels = cb["labels"]
        colors_pie = [BLUE, GREEN, ORANGE, RED]

        for ax_i, vals, title in [(ax1, cb["okd"], "OKD Cadence Distribution"),
                                   (ax2, cb["ocp"], "OCP Cadence Distribution")]:
            if sum(vals) > 0:
                ax_i.pie(vals, labels=bucket_labels, colors=colors_pie,
                         autopct=lambda p: f'{p:.0f}%' if p > 0 else '',
                         startangle=90, wedgeprops=dict(width=0.4), pctdistance=0.75)
            ax_i.set_title(title)

        plt.tight_layout()
        plt.savefig(f'{out}/09_cadence_comparison.png', dpi=180)
        plt.close()
    else:
        print("OCP data not available, skipping charts 7-9", file=sys.stderr)

    # ===== 10–12. Telemetry (skip if not available) =====
    telemetry = data.get("telemetry")
    if telemetry:
        # 10. Deployment Sizes
        if telemetry["sizes"]:
            size_labels = [s[0] for s in telemetry["sizes"]]
            size_counts = [s[1] for s in telemetry["sizes"]]
            fig, ax = plt.subplots(figsize=(7, 3.5))
            y = np.arange(len(size_labels))
            ax.barh(y, size_counts, color=BLUE, height=0.5)
            for i, v in enumerate(size_counts):
                ax.text(v + 1, i, str(v), va='center', fontweight='bold', fontsize=10)
            ax.set_yticks(y)
            ax.set_yticklabels(size_labels)
            ax.set_xlabel('Clusters')
            ax.set_title(f'OKD Deployment Sizes')
            ax.invert_yaxis()
            plt.tight_layout()
            plt.savefig(f'{out}/10_deployment_sizes.png', dpi=180)
            plt.close()

        # 11. Versions in Use
        if telemetry["versions"]:
            ver_labels = [v[0] for v in telemetry["versions"]]
            ver_counts = [v[1] for v in telemetry["versions"]]
            fig, ax = plt.subplots(figsize=(7, 3.5))
            y = np.arange(len(ver_labels))
            ax.barh(y, ver_counts, color=GREEN, height=0.5)
            for i, v in enumerate(ver_counts):
                ax.text(v + 1, i, str(v), va='center', fontweight='bold', fontsize=10)
            ax.set_yticks(y)
            ax.set_yticklabels(ver_labels)
            ax.set_xlabel('Clusters')
            ax.set_title(f'OKD Versions in Use')
            ax.invert_yaxis()
            plt.tight_layout()
            plt.savefig(f'{out}/11_versions.png', dpi=180)
            plt.close()

        # 12. Platforms
        if telemetry["platforms"]:
            plat_labels = [p[0] for p in telemetry["platforms"]]
            plat_counts = [p[1] for p in telemetry["platforms"]]
            plat_colors = [BLUE, GREEN, ORANGE, '#6a5acd', '#20b2aa', GRAY, '#aaa', RED]
            fig, ax = plt.subplots(figsize=(7, 4))
            y = np.arange(len(plat_labels))
            ax.barh(y, plat_counts, color=plat_colors[:len(plat_labels)], height=0.5)
            for i, v in enumerate(plat_counts):
                ax.text(v + 1, i, str(v), va='center', fontweight='bold', fontsize=10)
            ax.set_yticks(y)
            ax.set_yticklabels(plat_labels)
            ax.set_xlabel('Clusters')
            ax.set_title(f'OKD Platforms in Use')
            ax.invert_yaxis()
            plt.tight_layout()
            plt.savefig(f'{out}/12_platforms.png', dpi=180)
            plt.close()
    else:
        print("Telemetry data not available, skipping charts 10-12", file=sys.stderr)

    print("Charts generated successfully.")
    print(f"Output: {out}/")
    for f in sorted(os.listdir(out)):
        if f.endswith('.png'):
            print(f"  {f}")


if __name__ == "__main__":
    main()
