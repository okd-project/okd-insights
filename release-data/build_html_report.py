import argparse
import base64
import os
import sys

from report_data import load_and_compute

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
_charts_dir = os.path.join(SCRIPT_DIR, "charts")


def img_tag(filename, alt=""):
    path = os.path.join(_charts_dir, filename)
    if not os.path.exists(path):
        return f'<div style="color:#888;font-style:italic;padding:20px;text-align:center">[Chart not available: {filename}]</div>'
    with open(path, 'rb') as f:
        b64 = base64.b64encode(f.read()).decode()
    return f'<img src="data:image/png;base64,{b64}" alt="{alt}" style="max-width:100%;height:auto;border-radius:6px;margin:8px 0">'


def callout(style, title, body):
    return f'<div class="callout callout-{style}"><b>{title}</b><p>{body}</p></div>'


def pill(text, style="g"):
    return f'<span class="pill pill-{style}">{text}</span>'


def phase_pill(phase):
    if phase == "Accepted":
        return pill("Accepted", "g")
    elif phase == "Rejected":
        return pill("Rejected", "r")
    elif phase == "Ready":
        return pill("Ready", "b")
    return pill(phase, "b")


def row_class(release):
    if release["phase"] == "Rejected":
        return ' class="danger"'
    versions = release.get("version", "")
    if versions and versions.split(".")[1] >= "22":
        return ' class="info"'
    return ' class="success"' if release["phase"] == "Accepted" else ''


def stat_tile(value, label, color=""):
    color_attr = f' class="{color}"' if color else ''
    return f'<div class="stat"><div class="stat-value"{color_attr}>{value}</div><div class="stat-label">{label}</div></div>'


def render_css():
    return """<style>
  * { margin:0; padding:0; box-sizing:border-box; }
  body { font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif; color:#1a1a2e; line-height:1.6; background:#fff; }
  .container { max-width:900px; margin:0 auto; padding:32px 24px; }
  h1 { font-size:22px; font-weight:700; margin-bottom:2px; color:#1a1a2e; }
  h2 { font-size:16px; font-weight:700; margin:24px 0 10px; color:#2c5aa0; border-bottom:2px solid #e8ecf0; padding-bottom:4px; }
  h3 { font-size:13px; font-weight:600; margin:14px 0 6px; }
  .subtitle { color:#666; font-size:12px; margin-bottom:20px; }
  a { color:#2c5aa0; }

  .tabs { display:flex; gap:6px; margin-bottom:20px; flex-wrap:wrap; border-bottom:2px solid #e8ecf0; padding-bottom:8px; }
  .tab { padding:6px 14px; border-radius:6px 6px 0 0; border:1px solid #d0d7de; border-bottom:none; background:#f6f8fa; color:#57606a; cursor:pointer; font-size:12px; font-family:inherit; font-weight:500; }
  .tab:hover { background:#eef1f5; }
  .tab.active { background:#fff; color:#2c5aa0; font-weight:700; border-bottom:2px solid #fff; margin-bottom:-2px; }

  .stats { display:grid; grid-template-columns:repeat(4,1fr); gap:12px; margin:16px 0; }
  .stat { text-align:center; padding:14px 8px; border:1px solid #d0d7de; border-radius:8px; background:#f6f8fa; }
  .stat-value { font-size:26px; font-weight:700; }
  .stat-label { font-size:10px; color:#57606a; text-transform:uppercase; letter-spacing:0.5px; margin-top:2px; }
  .green { color:#1a7f37; }
  .blue { color:#2c5aa0; }
  .orange { color:#bf6a20; }

  table { width:100%; border-collapse:collapse; font-size:12px; margin:10px 0 16px; }
  th { background:#f6f8fa; color:#57606a; font-weight:600; font-size:10px; text-transform:uppercase; letter-spacing:0.4px; padding:8px 10px; text-align:left; border:1px solid #d0d7de; }
  td { padding:6px 10px; border:1px solid #d0d7de; }
  tr:nth-child(even) td { background:#fafbfc; }
  tr.success td { background:#dafbe1; }
  tr.danger td { background:#ffebe9; }
  tr.info td { background:#ddf4ff; }

  .callout { padding:10px 14px; margin:8px 0; border-left:3px solid; border-radius:4px; font-size:12px; }
  .callout-s { border-color:#1a7f37; background:#dafbe1; }
  .callout-i { border-color:#2c5aa0; background:#ddf4ff; }
  .callout-w { border-color:#bf6a20; background:#fff8c5; }
  .callout-n { border-color:#656d76; background:#f6f8fa; }
  .callout b { font-size:12px; }
  .callout p { color:#444; margin-top:3px; font-size:11px; }

  .pill { display:inline-block; padding:1px 8px; border-radius:10px; font-size:10px; font-weight:600; }
  .pill-g { background:#dafbe1; color:#1a7f37; }
  .pill-r { background:#ffebe9; color:#cf222e; }
  .pill-b { background:#ddf4ff; color:#2c5aa0; }

  .divider { border:none; border-top:1px solid #e8ecf0; margin:20px 0; }
  .grid-2 { display:grid; grid-template-columns:1fr 1fr; gap:16px; }
  .section { display:none; }
  .section.active { display:block; }

  @media print {
    .tabs { display:none; }
    .section { display:block !important; page-break-inside:avoid; }
    .section + .section { page-break-before:always; }
  }
  @media (max-width:700px) {
    .stats { grid-template-columns:repeat(2,1fr); }
    .grid-2 { grid-template-columns:1fr; }
  }
</style>"""


def render_summary(data):
    s = data["okd_summary"]
    c = data["okd_cadence"]
    versions = s["versions_shipped"]

    html = '<div id="summary" class="section active">\n'
    html += '<div class="stats">\n'
    html += stat_tile(s["total"], "Total Releases")
    html += stat_tile(f'{s["acceptance_rate"]}%', "Acceptance Rate", "green")
    html += stat_tile(f'{c["avg"]}d', "Avg Cadence", "blue")
    html += stat_tile(len(versions), "Versions Shipped")
    html += '</div>\n'

    html += '<div class="grid-2">\n'
    html += f'<div>{img_tag("01_monthly_volume.png", "Monthly Release Volume")}</div>\n'
    html += f'<div>{img_tag("02_outcome_donut.png", "Release Outcome")}</div>\n'
    html += '</div>\n'

    html += '<h2>Key Takeaways</h2>\n'
    for co in data["callouts"]:
        html += callout(co["style"], co["title"], co["body"])

    html += '<h2>Version Coverage</h2>\n'
    html += '<table>\n<tr><th>OKD Version</th><th>Releases</th><th>First Ship</th><th>Last Ship</th><th>Kubernetes</th><th>CoreOS</th></tr>\n'
    for vc in data["version_coverage"]:
        html += f'<tr><td>{vc["version"]}</td><td>{vc["releases"]}</td><td>{vc["first_ship"]}</td>'
        html += f'<td>{vc["last_ship"]}</td><td>{vc["k8s_range"]}</td><td>{vc["coreos_range"]}</td></tr>\n'
    html += '</table>\n'
    html += '</div>\n'
    return html


def render_timeline(data):
    c = data["okd_cadence"]
    releases = data["okd_releases"]

    html = '<div id="timeline" class="section">\n'
    html += '<h2>Release Cadence</h2>\n'
    html += img_tag('03_cadence.png', 'Release Cadence')

    html += '<div class="stats">\n'
    html += stat_tile(c["avg"], "Avg Days Between", "blue")
    html += stat_tile(c["median"], "Median Days")
    html += stat_tile(c["max"], "Longest Gap", "orange")
    html += stat_tile(c["min"], "Shortest Gap", "green")
    html += '</div>\n'

    html += '<hr class="divider">\n<h2>Cumulative Releases Over Time</h2>\n'
    html += img_tag('04_cumulative.png', 'Cumulative Releases')

    html += '<hr class="divider">\n<h2>Image Changes Per Release</h2>\n'
    html += img_tag('05_image_changes.png', 'Image Changes')
    html += '</div>\n'
    return html


def render_quality(data):
    s = data["okd_summary"]
    releases = data["okd_releases"]

    html = '<div id="quality" class="section">\n'
    html += '<div class="stats">\n'
    html += stat_tile(f'{s["acceptance_rate"]}%', "Release Acceptance", "green")
    html += stat_tile(f'{data["blocking_job_pass_rate"]}%', "Blocking Job Pass Rate", "green")
    html += stat_tile(data["total_upgrade_paths"], "Upgrade Paths Tested")
    html += stat_tile(data["total_upgrade_runs"], "Total Upgrade Runs")
    html += '</div>\n'

    job_names = sorted(set(j for r in releases for j in r["blocking_jobs"].keys()))

    html += '<h2>Blocking CI Jobs Per Release</h2>\n'
    html += '<table>\n<tr><th>Release</th><th>Date</th>'
    for j in job_names:
        html += f'<th>{j}</th>'
    html += '<th>Outcome</th></tr>\n'

    for r in releases:
        cls = row_class(r)
        dt = r["created"][5:].replace("-", "/") if len(r["created"]) >= 10 else r["created"]
        from datetime import date as _date
        try:
            d = _date.fromisoformat(r["created"])
            dt = d.strftime("%b %-d")
        except (ValueError, TypeError):
            pass
        html += f'<tr{cls}><td>{r["name"]}</td><td>{dt}</td>'
        for j in job_names:
            jd = r["blocking_jobs"].get(j, {})
            state = jd.get("state", "N/A")
            if state == "Succeeded":
                html += '<td>Succeeded</td>'
            elif state == "Failed":
                html += '<td><b>Failed</b></td>'
            else:
                html += f'<td>{state}</td>'
        html += f'<td>{phase_pill(r["phase"])}</td></tr>\n'
    html += '</table>\n'

    html += callout("i", "Note on upgrade test failures.",
                    "Upgrade failures in \"upgradesTo\" include community-triggered launch tests, "
                    "not only blocking CI jobs. A release can be Accepted with upgrade failures if "
                    "the blocking jobs passed.")

    rejected = [r for r in releases if r["phase"] == "Rejected"]
    for r in rejected:
        html += f'<h2>The Rejection: {r["name"]}</h2>\n'
        html += '<table>\n'
        html += f'<tr><td>Release</td><td>{r["name"]}</td></tr>\n'
        html += f'<tr><td>Created</td><td>{r["created"]}</td></tr>\n'
        for j, jd in r["blocking_jobs"].items():
            state = jd.get("state", "N/A")
            cls = ' class="danger"' if state == "Failed" else ' class="success"' if state == "Succeeded" else ''
            html += f'<tr{cls}><td>Blocking {j} job</td><td>{state}</td></tr>\n'
        idx = next((i for i, rel in enumerate(releases) if rel["name"] == r["name"]), None)
        if idx is not None and idx + 1 < len(releases):
            nxt = releases[idx + 1]
            if nxt["phase"] == "Accepted":
                html += f'<tr class="success"><td>Recovery</td><td>{nxt["name"]} shipped ({nxt["created"]}, Accepted)</td></tr>\n'
        html += '</table>\n'

    html += '</div>\n'
    return html


def render_comparison(data):
    if not data["comparison"]:
        return '<div id="compare" class="section">\n' + callout("n", "OCP data not available.", "Run fetch_ocp_releases.py to include comparison data.") + '</div>\n'

    comp = data["comparison"]
    ocp_releases = data["ocp_releases"]

    html = '<div id="compare" class="section">\n'
    html += callout("i", "OKD is the upstream community distribution of OpenShift.",
                    "OKD (Origin) is the upstream project. OCP (OpenShift Container Platform) is "
                    "Red Hat's downstream commercial product. This comparison uses 4-scos-stable (OKD) "
                    f'and 4-stable (OCP) for {data["date_range"]["label"]}.')

    html += '<h2>Head-to-Head Summary</h2>\n'
    html += '<table>\n<tr><th>Metric</th><th>OKD (4-scos-stable)</th><th>OCP (4-stable)</th><th>Delta</th></tr>\n'
    for row in comp["head_to_head"]:
        html += f'<tr><td>{row["metric"]}</td><td>{row["okd"]}</td><td>{row["ocp"]}</td><td>{row["delta"]}</td></tr>\n'
    html += '</table>\n'

    html += '<h2>Monthly Release Volume: OKD vs OCP</h2>\n'
    html += img_tag('07_okd_vs_ocp_monthly.png', 'OKD vs OCP Monthly')

    html += '<h2>Cumulative Releases</h2>\n'
    html += img_tag('08_okd_vs_ocp_cumulative.png', 'OKD vs OCP Cumulative')

    html += '<h2>Cadence Distribution</h2>\n'
    html += img_tag('09_cadence_comparison.png', 'Cadence Distribution')

    html += '<h2>Version Lifecycle Comparison</h2>\n'
    html += '<table>\n<tr><th>Version</th><th>OKD First Ship</th><th>OCP First Ship</th><th>OKD Lead</th><th>OKD Releases</th><th>OCP Releases</th></tr>\n'
    for vl in comp["version_lifecycle"]:
        html += f'<tr><td>{vl["version"]}</td><td>{vl["okd_first"]}</td><td>{vl["ocp_first"]}</td>'
        html += f'<td>{vl["okd_lead"]}</td><td>{vl["okd_count"]}</td><td>{vl["ocp_count"]}</td></tr>\n'
    html += '</table>\n'

    html += '<h2>OCP 4-stable: Full Release List</h2>\n'
    html += '<table>\n<tr><th>Release</th><th>Date</th><th>Phase</th><th>Version</th></tr>\n'
    for r in ocp_releases:
        from datetime import date as _date
        try:
            d = _date.fromisoformat(r["created"])
            dt = d.strftime("%b %-d")
        except (ValueError, TypeError):
            dt = r["created"]
        ver = r.get("version", "")
        is_rc = "rc" in r["name"].lower()
        cls = ' class="info"' if is_rc else ' class="success"' if r["phase"] == "Accepted" else ''
        html += f'<tr{cls}><td>{r["name"]}</td><td>{dt}</td><td>{phase_pill(r["phase"])}</td><td>{ver}</td></tr>\n'
    html += '</table>\n'

    html += '</div>\n'
    return html


def render_detail(data):
    releases = data["okd_releases"]

    html = f'<div id="detail" class="section">\n'
    html += f'<h2>All OKD Releases ({data["date_range"]["label"]})</h2>\n'
    html += '<table>\n<tr><th>Release</th><th>Date</th><th>Phase</th><th>Version</th><th>K8s</th><th>Image Changes</th><th>Upgrade Paths (pass/total)</th></tr>\n'

    for r in releases:
        cls = row_class(r)
        from datetime import date as _date
        try:
            d = _date.fromisoformat(r["created"])
            dt = d.strftime("%b %-d")
        except (ValueError, TypeError):
            dt = r["created"]
        ic = r["image_changes"]
        total_changes = ic.get("new", 0) + ic.get("rebuilt", 0) + ic.get("updated", 0)
        up = r["upgrades"]
        html += f'<tr{cls}><td>{r["name"]}</td><td>{dt}</td><td>{phase_pill(r["phase"])}</td>'
        html += f'<td>{r["version"]}</td><td>{r["k8s_version"]}</td><td>{total_changes}</td>'
        html += f'<td>{up["total_successes"]}/{up["total_paths"]}</td></tr>\n'
    html += '</table>\n'

    html += '<h2>Kubernetes Version Progression</h2>\n'
    html += '<table>\n<tr><th>K8s Version</th><th>First Seen</th><th>Last Seen</th><th>Releases</th></tr>\n'
    for k in data["k8s_versions"]:
        html += f'<tr><td>{k["version"]}</td><td>{k["first_seen"]}</td><td>{k["last_seen"]}</td><td>{k["releases"]}</td></tr>\n'
    html += '</table>\n'

    html += '<h2>CentOS Stream CoreOS Progression</h2>\n'
    html += '<table>\n<tr><th>CoreOS Build</th><th>First Seen</th><th>Releases</th></tr>\n'
    for c in data["coreos_builds"]:
        html += f'<tr><td>{c["build"]}</td><td>{c["first_seen"]}</td><td>{c["releases"]}</td></tr>\n'
    html += '</table>\n'

    html += '</div>\n'
    return html


def render_telemetry(data):
    t = data.get("telemetry")
    html = '<div id="telemetry" class="section">\n'

    if not t:
        html += callout("n", "Telemetry data not available.",
                        "Run fetch_telemetry.py with Snowflake access to include deployment metrics.")
        html += '</div>\n'
        return html

    html += callout("i", "Snowflake Telemetry Data.",
                    "Deployment metrics from OKD clusters reporting telemetry. "
                    "Data source: TELEMETRY_DB.MARTS via Snowflake.")

    html += '<div class="stats">\n'
    html += stat_tile(f'{t["unique_clusters"]:,}', "Unique Clusters", "blue")
    html += stat_tile(f'{t["total_cluster_days"]:,}', "Total Cluster-Days")
    html += stat_tile(t["avg_nodes"], "Avg Nodes/Cluster")
    html += stat_tile(t["median_nodes"], "Median Nodes")
    html += '</div>\n'

    total_clusters = t["unique_clusters"] or 1

    if t["sizes"]:
        html += '<h2>Deployment Sizes</h2>\n'
        html += '<div class="grid-2">\n'
        html += f'<div>{img_tag("10_deployment_sizes.png", "Deployment Sizes")}</div>\n'
        html += '<div>\n<table>\n<tr><th>Cluster Size</th><th>Clusters</th><th>Share</th></tr>\n'
        for name, count in t["sizes"]:
            share = round(count / total_clusters * 100)
            html += f'<tr><td>{name}</td><td>{count}</td><td>{share}%</td></tr>\n'
        html += '</table>\n'
        html += callout("n", "Summary stats.",
                        f'Avg: {t["avg_nodes"]} nodes &nbsp;|&nbsp; Median: {t["median_nodes"]} '
                        f'&nbsp;|&nbsp; Min: {t["min_nodes"]} &nbsp;|&nbsp; Max: {t["max_nodes"]}')
        html += '</div>\n</div>\n'

    if t["versions"]:
        html += '<hr class="divider">\n<h2>OKD Versions in Use</h2>\n'
        html += '<div class="grid-2">\n'
        html += f'<div>{img_tag("11_versions.png", "Versions in Use")}</div>\n'
        html += '<div>\n<table>\n<tr><th>Version</th><th>Clusters</th><th>Share</th></tr>\n'
        for name, count in t["versions"]:
            share = round(count / total_clusters * 100)
            html += f'<tr><td>{name}</td><td>{count}</td><td>{share}%</td></tr>\n'
        html += '</table>\n</div>\n</div>\n'

    if t["platforms"]:
        html += '<hr class="divider">\n<h2>Platforms</h2>\n'
        html += '<div class="grid-2">\n'
        html += f'<div>{img_tag("12_platforms.png", "Platforms")}</div>\n'
        html += '<div>\n<table>\n<tr><th>Platform</th><th>Clusters</th><th>Share</th></tr>\n'
        for name, count in t["platforms"]:
            share = round(count / total_clusters * 100)
            html += f'<tr><td>{name}</td><td>{count}</td><td>{share}%</td></tr>\n'
        html += '</table>\n</div>\n</div>\n'

    if t["top_operators"]:
        html += '<hr class="divider">\n<h2>Top Operators</h2>\n'
        html += '<table>\n<tr><th>#</th><th>Operator</th><th>Clusters</th></tr>\n'
        for i, (name, count) in enumerate(t["top_operators"][:20], 1):
            html += f'<tr><td>{i}</td><td>{name}</td><td>{count}</td></tr>\n'
        html += '</table>\n'

    html += callout("n", "Data source.",
                    "All telemetry data is queried from <code>TELEMETRY_DB.MARTS</code> via "
                    "<code>snow sql --connection red_hat_telemetry</code>. "
                    "See <code>fetch_telemetry.py</code> for the full query definitions.")

    html += '</div>\n'
    return html


def build_html(data):
    label = data["date_range"]["long_label"]
    tabs = [
        ("summary", "Executive Summary"),
        ("timeline", "Release Timeline"),
        ("quality", "Quality &amp; Testing"),
        ("compare", "OKD vs OCP"),
        ("detail", "Release Detail"),
        ("telemetry", "Telemetry"),
    ]

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>OKD SCOS Stable Release Report — {label}</title>
{render_css()}
</head>
<body>
<div class="container">
  <h1>OKD SCOS Stable Release Report</h1>
  <p class="subtitle">4-scos-stable stream &nbsp;|&nbsp; {label} &nbsp;|&nbsp;
    Source: <a href="https://amd64.origin.releases.ci.openshift.org/releasestream/4-scos-stable">OKD Release Controller</a></p>

  <div class="tabs">
"""
    for i, (tab_id, tab_label) in enumerate(tabs):
        active = ' active' if i == 0 else ''
        html += f'    <button class="tab{active}" onclick="showTab(\'{tab_id}\')">{tab_label}</button>\n'
    html += '  </div>\n\n'

    html += render_summary(data)
    html += render_timeline(data)
    html += render_quality(data)
    html += render_comparison(data)
    html += render_detail(data)
    html += render_telemetry(data)

    html += """</div>

<script>
function showTab(id) {
  document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));
  document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
  document.getElementById(id).classList.add('active');
  event.target.classList.add('active');
}
</script>
</body>
</html>"""
    return html


def main():
    global _charts_dir

    parser = argparse.ArgumentParser(description="Build self-contained HTML report from JSON data")
    parser.add_argument("--data-dir", default=os.path.join(SCRIPT_DIR, "data"),
                        help="Directory containing JSON data files")
    parser.add_argument("--charts-dir", default=os.path.join(SCRIPT_DIR, "charts"),
                        help="Directory containing chart PNGs")
    parser.add_argument("--output", help="Output HTML file path (default: auto-generated)")
    args = parser.parse_args()

    _charts_dir = args.charts_dir

    okd_path = os.path.join(args.data_dir, "okd_releases.json")
    ocp_path = os.path.join(args.data_dir, "ocp_releases.json")
    telemetry_path = os.path.join(args.data_dir, "telemetry.json")

    if not os.path.exists(okd_path):
        print(f"ERROR: {okd_path} not found. Run fetch_releases.py first.", file=sys.stderr)
        sys.exit(1)

    ocp_path = ocp_path if os.path.exists(ocp_path) else None
    telemetry_path = telemetry_path if os.path.exists(telemetry_path) else None

    data = load_and_compute(okd_path, ocp_path, telemetry_path)

    if args.output:
        dest = args.output
    else:
        label = data["date_range"]["label"].replace(" ", "_").replace("–", "-")
        dest = os.path.join(SCRIPT_DIR, f"OKD_Release_Report_{label}.html")

    html = build_html(data)

    with open(dest, 'w') as f:
        f.write(html)

    print(f"Written: {dest}")
    print(f"Size: {os.path.getsize(dest) / 1024:.0f} KB")


if __name__ == "__main__":
    main()
