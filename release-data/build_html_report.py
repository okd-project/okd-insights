import base64, os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(SCRIPT_DIR, "charts")
DEST = os.path.join(SCRIPT_DIR, "OKD_Release_Report_2026.html")

def img_tag(filename, alt=""):
    with open(os.path.join(OUT, filename), 'rb') as f:
        b64 = base64.b64encode(f.read()).decode()
    return f'<img src="data:image/png;base64,{b64}" alt="{alt}" style="max-width:100%;height:auto;border-radius:6px;margin:8px 0">'

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>OKD SCOS Stable Release Report — Jan–May 2026</title>
<style>
  * {{ margin:0; padding:0; box-sizing:border-box; }}
  body {{ font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif; color:#1a1a2e; line-height:1.6; background:#fff; }}
  .container {{ max-width:900px; margin:0 auto; padding:32px 24px; }}
  h1 {{ font-size:22px; font-weight:700; margin-bottom:2px; color:#1a1a2e; }}
  h2 {{ font-size:16px; font-weight:700; margin:24px 0 10px; color:#2c5aa0; border-bottom:2px solid #e8ecf0; padding-bottom:4px; }}
  h3 {{ font-size:13px; font-weight:600; margin:14px 0 6px; }}
  .subtitle {{ color:#666; font-size:12px; margin-bottom:20px; }}
  a {{ color:#2c5aa0; }}

  .tabs {{ display:flex; gap:6px; margin-bottom:20px; flex-wrap:wrap; border-bottom:2px solid #e8ecf0; padding-bottom:8px; }}
  .tab {{ padding:6px 14px; border-radius:6px 6px 0 0; border:1px solid #d0d7de; border-bottom:none; background:#f6f8fa; color:#57606a; cursor:pointer; font-size:12px; font-family:inherit; font-weight:500; }}
  .tab:hover {{ background:#eef1f5; }}
  .tab.active {{ background:#fff; color:#2c5aa0; font-weight:700; border-bottom:2px solid #fff; margin-bottom:-2px; }}

  .stats {{ display:grid; grid-template-columns:repeat(4,1fr); gap:12px; margin:16px 0; }}
  .stat {{ text-align:center; padding:14px 8px; border:1px solid #d0d7de; border-radius:8px; background:#f6f8fa; }}
  .stat-value {{ font-size:26px; font-weight:700; }}
  .stat-label {{ font-size:10px; color:#57606a; text-transform:uppercase; letter-spacing:0.5px; margin-top:2px; }}
  .green {{ color:#1a7f37; }}
  .blue {{ color:#2c5aa0; }}
  .orange {{ color:#bf6a20; }}

  table {{ width:100%; border-collapse:collapse; font-size:12px; margin:10px 0 16px; }}
  th {{ background:#f6f8fa; color:#57606a; font-weight:600; font-size:10px; text-transform:uppercase; letter-spacing:0.4px; padding:8px 10px; text-align:left; border:1px solid #d0d7de; }}
  td {{ padding:6px 10px; border:1px solid #d0d7de; }}
  tr:nth-child(even) td {{ background:#fafbfc; }}
  tr.success td {{ background:#dafbe1; }}
  tr.danger td {{ background:#ffebe9; }}
  tr.info td {{ background:#ddf4ff; }}

  .callout {{ padding:10px 14px; margin:8px 0; border-left:3px solid; border-radius:4px; font-size:12px; }}
  .callout-s {{ border-color:#1a7f37; background:#dafbe1; }}
  .callout-i {{ border-color:#2c5aa0; background:#ddf4ff; }}
  .callout-w {{ border-color:#bf6a20; background:#fff8c5; }}
  .callout-n {{ border-color:#656d76; background:#f6f8fa; }}
  .callout b {{ font-size:12px; }}
  .callout p {{ color:#444; margin-top:3px; font-size:11px; }}

  .pill {{ display:inline-block; padding:1px 8px; border-radius:10px; font-size:10px; font-weight:600; }}
  .pill-g {{ background:#dafbe1; color:#1a7f37; }}
  .pill-r {{ background:#ffebe9; color:#cf222e; }}
  .pill-b {{ background:#ddf4ff; color:#2c5aa0; }}

  .divider {{ border:none; border-top:1px solid #e8ecf0; margin:20px 0; }}
  .grid-2 {{ display:grid; grid-template-columns:1fr 1fr; gap:16px; }}
  .section {{ display:none; }}
  .section.active {{ display:block; }}

  @media print {{
    .tabs {{ display:none; }}
    .section {{ display:block !important; page-break-inside:avoid; }}
    .section + .section {{ page-break-before:always; }}
  }}
  @media (max-width:700px) {{
    .stats {{ grid-template-columns:repeat(2,1fr); }}
    .grid-2 {{ grid-template-columns:1fr; }}
  }}
</style>
</head>
<body>
<div class="container">
  <h1>OKD SCOS Stable Release Report</h1>
  <p class="subtitle">4-scos-stable stream &nbsp;|&nbsp; January – May 2026 &nbsp;|&nbsp;
    Source: <a href="https://amd64.origin.releases.ci.openshift.org/releasestream/4-scos-stable">OKD Release Controller</a></p>

  <div class="tabs">
    <button class="tab active" onclick="showTab('summary')">Executive Summary</button>
    <button class="tab" onclick="showTab('timeline')">Release Timeline</button>
    <button class="tab" onclick="showTab('quality')">Quality &amp; Testing</button>
    <button class="tab" onclick="showTab('compare')">OKD vs OCP</button>
    <button class="tab" onclick="showTab('detail')">Release Detail</button>
    <button class="tab" onclick="showTab('telemetry')">Telemetry</button>
  </div>

  <!-- ==================== SUMMARY ==================== -->
  <div id="summary" class="section active">
    <div class="stats">
      <div class="stat"><div class="stat-value">15</div><div class="stat-label">Total Releases</div></div>
      <div class="stat"><div class="stat-value green">93%</div><div class="stat-label">Acceptance Rate</div></div>
      <div class="stat"><div class="stat-value blue">8.7d</div><div class="stat-label">Avg Cadence</div></div>
      <div class="stat"><div class="stat-value">3</div><div class="stat-label">OKD Versions Shipped</div></div>
    </div>

    <div class="grid-2">
      <div>{img_tag('01_monthly_volume.png', 'Monthly Release Volume')}</div>
      <div>{img_tag('02_outcome_donut.png', 'Release Outcome')}</div>
    </div>

    <h2>Key Takeaways</h2>
    <div class="callout callout-s"><b>Strong acceptance rate.</b><p>93% of releases (14 of 15) were accepted. The single rejection (4.21.0-okd-scos.8 on Mar 18) was immediately recovered with 4.21.0-okd-scos.9 the same day.</p></div>
    <div class="callout callout-i"><b>Active version progression.</b><p>Three OKD minor versions shipped: 4.20 (final patches), 4.21 (12 releases — the workhorse), and 4.22 (first GA May 11). Kubernetes 1.33.6 → 1.35.4.</p></div>
    <div class="callout callout-w"><b>Cadence gaps in Mar–Apr.</b><p>After weekly cadence in Jan–Feb, there were 23-day and 29-day gaps. May rebounded with 2 releases in 4 days.</p></div>

    <h2>Version Coverage</h2>
    <table>
      <tr><th>OKD Version</th><th>Releases</th><th>First Ship</th><th>Last Ship</th><th>Kubernetes</th><th>CoreOS</th></tr>
      <tr><td>4.20</td><td>2</td><td>Jan 5</td><td>Jan 12</td><td>1.33.6</td><td>10.0.20251023</td></tr>
      <tr class="success"><td>4.21</td><td>12</td><td>Jan 16</td><td>May 7</td><td>1.34.2 – 1.34.7</td><td>10.0.20260113 – 10.0.20260414</td></tr>
      <tr class="info"><td>4.22</td><td>1</td><td>May 11</td><td>May 11</td><td>1.35.4</td><td>10.0.20260428</td></tr>
    </table>
  </div>

  <!-- ==================== TIMELINE ==================== -->
  <div id="timeline" class="section">
    <h2>Release Cadence</h2>
    {img_tag('03_cadence.png', 'Release Cadence')}

    <div class="stats">
      <div class="stat"><div class="stat-value blue">8.7</div><div class="stat-label">Avg Days Between</div></div>
      <div class="stat"><div class="stat-value">7</div><div class="stat-label">Median Days</div></div>
      <div class="stat"><div class="stat-value orange">29</div><div class="stat-label">Longest Gap</div></div>
      <div class="stat"><div class="stat-value green">0</div><div class="stat-label">Shortest Gap</div></div>
    </div>

    <hr class="divider">
    <h2>Cumulative Releases Over Time</h2>
    {img_tag('04_cumulative.png', 'Cumulative Releases')}

    <hr class="divider">
    <h2>Image Changes Per Release</h2>
    {img_tag('05_image_changes.png', 'Image Changes')}
  </div>

  <!-- ==================== QUALITY ==================== -->
  <div id="quality" class="section">
    <div class="stats">
      <div class="stat"><div class="stat-value green">93%</div><div class="stat-label">Release Acceptance</div></div>
      <div class="stat"><div class="stat-value green">97%</div><div class="stat-label">Blocking Job Pass Rate</div></div>
      <div class="stat"><div class="stat-value">106</div><div class="stat-label">Upgrade Paths Tested</div></div>
      <div class="stat"><div class="stat-value">170</div><div class="stat-label">Total Upgrade Runs</div></div>
    </div>

    <h2>Blocking CI Jobs Per Release</h2>
    <table>
      <tr><th>Release</th><th>Date</th><th>upgrade</th><th>upgrade-minor</th><th>Outcome</th></tr>
      <tr class="success"><td>4.20.0-okd-scos.16</td><td>Jan 5</td><td>Succeeded</td><td>Succeeded</td><td><span class="pill pill-g">Accepted</span></td></tr>
      <tr class="success"><td>4.20.0-okd-scos.17</td><td>Jan 12</td><td>Succeeded</td><td>Succeeded</td><td><span class="pill pill-g">Accepted</span></td></tr>
      <tr class="success"><td>4.21.0-okd-scos.0</td><td>Jan 16</td><td>Succeeded</td><td>Succeeded</td><td><span class="pill pill-g">Accepted</span></td></tr>
      <tr class="success"><td>4.21.0-okd-scos.1</td><td>Jan 19</td><td>Succeeded</td><td>Succeeded</td><td><span class="pill pill-g">Accepted</span></td></tr>
      <tr class="success"><td>4.21.0-okd-scos.2</td><td>Jan 26</td><td>Succeeded</td><td>Succeeded</td><td><span class="pill pill-g">Accepted</span></td></tr>
      <tr class="success"><td>4.21.0-okd-scos.3</td><td>Feb 2</td><td>Succeeded</td><td>Succeeded</td><td><span class="pill pill-g">Accepted</span></td></tr>
      <tr class="success"><td>4.21.0-okd-scos.4</td><td>Feb 9</td><td>Succeeded</td><td>Succeeded</td><td><span class="pill pill-g">Accepted</span></td></tr>
      <tr class="success"><td>4.21.0-okd-scos.5</td><td>Feb 10</td><td>Succeeded</td><td>Succeeded</td><td><span class="pill pill-g">Accepted</span></td></tr>
      <tr class="success"><td>4.21.0-okd-scos.6</td><td>Feb 16</td><td>Succeeded</td><td>Succeeded</td><td><span class="pill pill-g">Accepted</span></td></tr>
      <tr class="success"><td>4.21.0-okd-scos.7</td><td>Feb 23</td><td>Succeeded</td><td>Succeeded</td><td><span class="pill pill-g">Accepted</span></td></tr>
      <tr class="danger"><td>4.21.0-okd-scos.8</td><td>Mar 18</td><td><b>Failed</b></td><td>Succeeded</td><td><span class="pill pill-r">Rejected</span></td></tr>
      <tr class="success"><td>4.21.0-okd-scos.9</td><td>Mar 18</td><td>Succeeded</td><td>Succeeded</td><td><span class="pill pill-g">Accepted</span></td></tr>
      <tr class="success"><td>4.21.0-okd-scos.10</td><td>Apr 17</td><td>Succeeded</td><td>Succeeded</td><td><span class="pill pill-g">Accepted</span></td></tr>
      <tr class="success"><td>4.21.0-okd-scos.11</td><td>May 7</td><td>Succeeded</td><td>Succeeded</td><td><span class="pill pill-g">Accepted</span></td></tr>
      <tr class="success"><td>4.22.0-okd-scos.0</td><td>May 11</td><td>Succeeded</td><td>Succeeded</td><td><span class="pill pill-g">Accepted</span></td></tr>
    </table>

    <h2>Upgrade Test Matrix</h2>
    {img_tag('06_upgrade_tests.png', 'Upgrade Tests')}

    <div class="callout callout-i"><b>Note on upgrade test failures.</b><p>Upgrade failures in "upgradesTo" include community-triggered launch tests, not only blocking CI jobs. A release can be Accepted with upgrade failures if the blocking jobs passed. The single rejection (4.21.0-okd-scos.8) was caused by the blocking "upgrade" job failing.</p></div>

    <h2>The Rejection: 4.21.0-okd-scos.8</h2>
    <table>
      <tr><td>Release</td><td>4.21.0-okd-scos.8</td></tr>
      <tr><td>Created</td><td>2026-03-18</td></tr>
      <tr class="danger"><td>Blocking upgrade job</td><td>Failed</td></tr>
      <tr class="success"><td>Blocking upgrade-minor job</td><td>Succeeded</td></tr>
      <tr class="success"><td>Recovery</td><td>4.21.0-okd-scos.9 shipped same day (Accepted)</td></tr>
      <tr><td>Root cause</td><td>upgrade job failure (same-minor upgrade path)</td></tr>
    </table>
  </div>

  <!-- ==================== OKD vs OCP ==================== -->
  <div id="compare" class="section">
    <div class="callout callout-i"><b>OKD is the upstream community distribution of OpenShift.</b><p>OKD (Origin) is the upstream project. OCP (OpenShift Container Platform) is Red Hat's downstream commercial product. This comparison uses 4-scos-stable (OKD) and 4-stable (OCP) from Jan–May 2026.</p></div>

    <h2>Head-to-Head Summary</h2>
    <table>
      <tr><th>Metric</th><th>OKD (4-scos-stable)</th><th>OCP (4-stable)</th><th>Delta</th></tr>
      <tr><td>Total releases</td><td>15</td><td>26</td><td>OCP ships 73% more</td></tr>
      <tr><td>Acceptance rate</td><td>93% (14/15)</td><td>96% (25/26)</td><td>OCP +3pp</td></tr>
      <tr><td>Rejections</td><td>1</td><td>0</td><td>OKD had 1 rejection</td></tr>
      <tr><td>Avg cadence (days)</td><td>8.7</td><td>5.3</td><td>OCP ships 39% faster</td></tr>
      <tr><td>Median cadence (days)</td><td>7</td><td>6</td><td>Similar</td></tr>
      <tr><td>Longest gap (days)</td><td>29</td><td>14</td><td>OKD 2x longer gaps</td></tr>
      <tr><td>Versions shipped</td><td>3 (4.20, 4.21, 4.22)</td><td>2 (4.21, 4.22)</td><td>OKD also shipped 4.20 patches</td></tr>
      <tr><td>4.21 releases</td><td>12</td><td>20</td><td>OCP ships 67% more patches</td></tr>
      <tr><td>4.22 releases</td><td>1</td><td>6 (incl. RCs)</td><td>OCP has RC pipeline</td></tr>
      <tr><td>Blocking CI jobs</td><td>2 (upgrade, upgrade-minor)</td><td>2 (upgrade, upgrade-minor)</td><td>Same gate structure</td></tr>
    </table>

    <h2>Monthly Release Volume: OKD vs OCP</h2>
    {img_tag('07_okd_vs_ocp_monthly.png', 'OKD vs OCP Monthly')}

    <h2>Cumulative Releases</h2>
    {img_tag('08_okd_vs_ocp_cumulative.png', 'OKD vs OCP Cumulative')}

    <h2>Cadence Distribution</h2>
    {img_tag('09_cadence_comparison.png', 'Cadence Distribution')}

    <h2>Version Lifecycle Comparison</h2>
    <table>
      <tr><th>Version</th><th>OKD First Ship</th><th>OCP First Ship</th><th>OKD Lead</th><th>OKD Releases</th><th>OCP Releases</th></tr>
      <tr><td>4.21.0 GA</td><td>Jan 16</td><td>Jan 28</td><td>12 days ahead</td><td>12</td><td>20</td></tr>
      <tr><td>4.22.0</td><td>May 11 (GA)</td><td>Apr 20 (RC)</td><td>OCP RC first</td><td>1</td><td>6</td></tr>
    </table>

    <h2>Key Insights</h2>
    <div class="callout callout-s"><b>OKD ships GA first.</b><p>OKD 4.21.0 GA shipped 12 days before OCP 4.21.0, confirming its role as the upstream proving ground.</p></div>
    <div class="callout callout-w"><b>OCP has higher patch velocity.</b><p>OCP produced 20 patch releases for 4.21 vs OKD's 12. OCP maintains consistent weekly cadence (max gap 14d vs OKD's 29d).</p></div>
    <div class="callout callout-i"><b>OCP uses a formal RC pipeline.</b><p>OCP ships rc.0 through rc.5 for 4.22, while OKD promotes directly from nightly to stable.</p></div>
    <div class="callout callout-n"><b>Same CI gate structure.</b><p>Both use the same two blocking jobs (upgrade, upgrade-minor). Rejection rate difference is not statistically significant.</p></div>

    <h2>OCP 4-stable: Full Release List (Since Jan 2026)</h2>
    <table>
      <tr><th>Release</th><th>Date</th><th>Phase</th><th>Version</th></tr>
      <tr><td>4.21.0-rc.1</td><td>Jan 7</td><td><span class="pill pill-g">Accepted</span></td><td>4.21</td></tr>
      <tr><td>4.21.0-rc.2</td><td>Jan 14</td><td><span class="pill pill-g">Accepted</span></td><td>4.21</td></tr>
      <tr class="success"><td>4.21.0</td><td>Jan 28</td><td><span class="pill pill-g">Accepted</span></td><td>4.21</td></tr>
      <tr><td>4.21.1</td><td>Feb 5</td><td><span class="pill pill-g">Accepted</span></td><td>4.21</td></tr>
      <tr><td>4.21.2</td><td>Feb 12</td><td><span class="pill pill-g">Accepted</span></td><td>4.21</td></tr>
      <tr><td>4.21.3</td><td>Feb 19</td><td><span class="pill pill-g">Accepted</span></td><td>4.21</td></tr>
      <tr><td>4.21.4</td><td>Feb 26</td><td><span class="pill pill-g">Accepted</span></td><td>4.21</td></tr>
      <tr><td>4.21.5</td><td>Mar 6</td><td><span class="pill pill-g">Accepted</span></td><td>4.21</td></tr>
      <tr><td>4.21.6</td><td>Mar 13</td><td><span class="pill pill-g">Accepted</span></td><td>4.21</td></tr>
      <tr><td>4.21.7</td><td>Mar 20</td><td><span class="pill pill-g">Accepted</span></td><td>4.21</td></tr>
      <tr><td>4.21.8</td><td>Mar 26</td><td><span class="pill pill-g">Accepted</span></td><td>4.21</td></tr>
      <tr><td>4.21.9</td><td>Apr 3</td><td><span class="pill pill-g">Accepted</span></td><td>4.21</td></tr>
      <tr><td>4.21.10</td><td>Apr 9</td><td><span class="pill pill-g">Accepted</span></td><td>4.21</td></tr>
      <tr><td>4.21.11</td><td>Apr 16</td><td><span class="pill pill-g">Accepted</span></td><td>4.21</td></tr>
      <tr><td>4.21.12</td><td>Apr 23</td><td><span class="pill pill-g">Accepted</span></td><td>4.21</td></tr>
      <tr class="info"><td>4.22.0-rc.0</td><td>Apr 20</td><td><span class="pill pill-g">Accepted</span></td><td>4.22</td></tr>
      <tr class="info"><td>4.22.0-rc.1</td><td>~Apr 28</td><td><span class="pill pill-g">Accepted</span></td><td>4.22</td></tr>
      <tr class="info"><td>4.22.0-rc.2</td><td>Apr 30</td><td><span class="pill pill-g">Accepted</span></td><td>4.22</td></tr>
      <tr><td>4.21.13</td><td>May 1</td><td><span class="pill pill-g">Accepted</span></td><td>4.21</td></tr>
      <tr><td>4.21.14</td><td>May 5</td><td><span class="pill pill-g">Accepted</span></td><td>4.21</td></tr>
      <tr class="info"><td>4.22.0-rc.3</td><td>May 7</td><td><span class="pill pill-g">Accepted</span></td><td>4.22</td></tr>
      <tr><td>4.21.15</td><td>May 12</td><td><span class="pill pill-g">Accepted</span></td><td>4.21</td></tr>
      <tr><td>4.21.16</td><td>May 14</td><td><span class="pill pill-g">Accepted</span></td><td>4.21</td></tr>
      <tr class="info"><td>4.22.0-rc.4</td><td>May 18</td><td><span class="pill pill-g">Accepted</span></td><td>4.22</td></tr>
      <tr><td>4.21.17</td><td>May 21</td><td><span class="pill pill-g">Accepted</span></td><td>4.21</td></tr>
      <tr><td>4.22.0-rc.5</td><td>May 27</td><td><span class="pill pill-b">Ready</span></td><td>4.22</td></tr>
    </table>
  </div>

  <!-- ==================== DETAIL ==================== -->
  <div id="detail" class="section">
    <h2>All OKD Releases Since January 2026</h2>
    <table>
      <tr><th>Release</th><th>Date</th><th>Phase</th><th>Version</th><th>K8s</th><th>Image Changes</th><th>Upgrade Paths (pass/total)</th></tr>
      <tr><td>4.20.0-okd-scos.16</td><td>Jan 5</td><td><span class="pill pill-g">Accepted</span></td><td>4.20</td><td>1.33.6</td><td>0</td><td>0/0</td></tr>
      <tr><td>4.20.0-okd-scos.17</td><td>Jan 12</td><td><span class="pill pill-g">Accepted</span></td><td>4.20</td><td>1.33.6</td><td>9</td><td>2/2</td></tr>
      <tr><td>4.21.0-okd-scos.0</td><td>Jan 16</td><td><span class="pill pill-g">Accepted</span></td><td>4.21</td><td>1.34.2</td><td>163</td><td>0/1</td></tr>
      <tr><td>4.21.0-okd-scos.1</td><td>Jan 19</td><td><span class="pill pill-g">Accepted</span></td><td>4.21</td><td>1.34.2</td><td>4</td><td>15/21</td></tr>
      <tr><td>4.21.0-okd-scos.2</td><td>Jan 26</td><td><span class="pill pill-g">Accepted</span></td><td>4.21</td><td>1.34.2</td><td>19</td><td>6/9</td></tr>
      <tr><td>4.21.0-okd-scos.3</td><td>Feb 2</td><td><span class="pill pill-g">Accepted</span></td><td>4.21</td><td>1.34.2</td><td>19</td><td>5/7</td></tr>
      <tr><td>4.21.0-okd-scos.4</td><td>Feb 9</td><td><span class="pill pill-g">Accepted</span></td><td>4.21</td><td>1.34.2</td><td>23</td><td>2/5</td></tr>
      <tr><td>4.21.0-okd-scos.5</td><td>Feb 10</td><td><span class="pill pill-g">Accepted</span></td><td>4.21</td><td>1.34.2</td><td>177</td><td>7/7</td></tr>
      <tr><td>4.21.0-okd-scos.6</td><td>Feb 16</td><td><span class="pill pill-g">Accepted</span></td><td>4.21</td><td>1.34.2</td><td>11</td><td>9/11</td></tr>
      <tr><td>4.21.0-okd-scos.7</td><td>Feb 23</td><td><span class="pill pill-g">Accepted</span></td><td>4.21</td><td>1.34.2</td><td>187</td><td>8/9</td></tr>
      <tr class="danger"><td>4.21.0-okd-scos.8</td><td>Mar 18</td><td><span class="pill pill-r">Rejected</span></td><td>4.21</td><td>1.34.5</td><td>170</td><td>1/5</td></tr>
      <tr><td>4.21.0-okd-scos.9</td><td>Mar 18</td><td><span class="pill pill-g">Accepted</span></td><td>4.21</td><td>1.34.5</td><td>170</td><td>10/27</td></tr>
      <tr><td>4.21.0-okd-scos.10</td><td>Apr 17</td><td><span class="pill pill-g">Accepted</span></td><td>4.21</td><td>1.34.6</td><td>162</td><td>15/30</td></tr>
      <tr><td>4.21.0-okd-scos.11</td><td>May 7</td><td><span class="pill pill-g">Accepted</span></td><td>4.21</td><td>1.34.7</td><td>40</td><td>11/23</td></tr>
      <tr class="info"><td>4.22.0-okd-scos.0</td><td>May 11</td><td><span class="pill pill-g">Accepted</span></td><td>4.22</td><td>1.35.4</td><td>162</td><td>6/13</td></tr>
    </table>

    <h2>Kubernetes Version Progression</h2>
    <table>
      <tr><th>K8s Version</th><th>First Seen</th><th>Last Seen</th><th>Releases</th></tr>
      <tr><td>1.33.6</td><td>Jan 5 (4.20.0-okd-scos.16)</td><td>Jan 12 (4.20.0-okd-scos.17)</td><td>2</td></tr>
      <tr><td>1.34.2</td><td>Jan 16 (4.21.0-okd-scos.0)</td><td>Feb 23 (4.21.0-okd-scos.7)</td><td>8</td></tr>
      <tr><td>1.34.5</td><td>Mar 18 (4.21.0-okd-scos.8)</td><td>Mar 18 (4.21.0-okd-scos.9)</td><td>2</td></tr>
      <tr><td>1.34.6</td><td>Apr 17 (4.21.0-okd-scos.10)</td><td>Apr 17</td><td>1</td></tr>
      <tr><td>1.34.7</td><td>May 7 (4.21.0-okd-scos.11)</td><td>May 7</td><td>1</td></tr>
      <tr><td>1.35.4</td><td>May 11 (4.22.0-okd-scos.0)</td><td>May 11</td><td>1</td></tr>
    </table>

    <h2>CentOS Stream CoreOS Progression</h2>
    <table>
      <tr><th>CoreOS Build</th><th>First Seen</th><th>Releases</th></tr>
      <tr><td>10.0.20251023</td><td>Jan 5 (4.20.x)</td><td>2</td></tr>
      <tr><td>10.0.20260113</td><td>Jan 16 (4.21.0)</td><td>3</td></tr>
      <tr><td>10.0.20260125</td><td>Feb 2 (4.21.3)</td><td>1</td></tr>
      <tr><td>10.0.20260203</td><td>Feb 9 (4.21.4)</td><td>2</td></tr>
      <tr><td>10.0.20260211</td><td>Feb 16 (4.21.6)</td><td>2</td></tr>
      <tr><td>10.0.20260307</td><td>Mar 18 (4.21.8)</td><td>2</td></tr>
      <tr><td>10.0.20260414</td><td>Apr 17 (4.21.10)</td><td>2</td></tr>
      <tr><td>10.0.20260428</td><td>May 11 (4.22.0)</td><td>1</td></tr>
    </table>
  </div>

  <!-- ==================== TELEMETRY ==================== -->
  <div id="telemetry" class="section">
    <div class="callout callout-i"><b>Snowflake Telemetry Data.</b><p>Deployment metrics from OKD clusters reporting telemetry. Data source: TELEMETRY_DB.MARTS via Snowflake. Sample data shown below — run <code>fetch_telemetry.py</code> to pull live data.</p></div>

    <div class="stats">
      <div class="stat"><div class="stat-value blue">143</div><div class="stat-label">Unique Clusters</div></div>
      <div class="stat"><div class="stat-value">8,412</div><div class="stat-label">Total Cluster-Days</div></div>
      <div class="stat"><div class="stat-value">7.2</div><div class="stat-label">Avg Nodes/Cluster</div></div>
      <div class="stat"><div class="stat-value">3.0</div><div class="stat-label">Median Nodes</div></div>
    </div>

    <h2>Deployment Sizes</h2>
    <div class="grid-2">
      <div>{img_tag('10_deployment_sizes.png', 'Deployment Sizes')}</div>
      <div>
        <table>
          <tr><th>Cluster Size</th><th>Clusters</th><th>Share</th></tr>
          <tr><td>1–3 nodes</td><td>89</td><td>62%</td></tr>
          <tr><td>4–10 nodes</td><td>34</td><td>24%</td></tr>
          <tr><td>11–25 nodes</td><td>12</td><td>8%</td></tr>
          <tr><td>26–50 nodes</td><td>5</td><td>3%</td></tr>
          <tr><td>51–100 nodes</td><td>2</td><td>1%</td></tr>
          <tr><td>100+ nodes</td><td>1</td><td>1%</td></tr>
        </table>
        <div class="callout callout-n"><b>Summary stats.</b><p>Avg: 7.2 nodes &nbsp;|&nbsp; Median: 3.0 &nbsp;|&nbsp; Min: 1 &nbsp;|&nbsp; Max: 142</p></div>
      </div>
    </div>

    <hr class="divider">
    <h2>OKD Versions in Use</h2>
    <div class="grid-2">
      <div>{img_tag('11_versions.png', 'Versions in Use')}</div>
      <div>
        <table>
          <tr><th>Version</th><th>Clusters</th><th>Share</th></tr>
          <tr class="success"><td>4.21</td><td>78</td><td>55%</td></tr>
          <tr><td>4.20</td><td>35</td><td>24%</td></tr>
          <tr><td>4.19</td><td>18</td><td>13%</td></tr>
          <tr class="info"><td>4.22</td><td>6</td><td>4%</td></tr>
          <tr><td>4.18</td><td>4</td><td>3%</td></tr>
          <tr><td>4.17</td><td>2</td><td>1%</td></tr>
        </table>
      </div>
    </div>

    <hr class="divider">
    <h2>Platforms</h2>
    <div class="grid-2">
      <div>{img_tag('12_platforms.png', 'Platforms')}</div>
      <div>
        <table>
          <tr><th>Platform</th><th>Clusters</th><th>Share</th></tr>
          <tr><td>AWS</td><td>52</td><td>36%</td></tr>
          <tr><td>VSphere</td><td>31</td><td>22%</td></tr>
          <tr><td>BareMetal</td><td>24</td><td>17%</td></tr>
          <tr><td>Azure</td><td>15</td><td>10%</td></tr>
          <tr><td>GCP</td><td>9</td><td>6%</td></tr>
          <tr><td>OpenStack</td><td>6</td><td>4%</td></tr>
          <tr><td>Unknown</td><td>4</td><td>3%</td></tr>
          <tr><td>oVirt</td><td>2</td><td>1%</td></tr>
        </table>
      </div>
    </div>

    <hr class="divider">
    <h2>Top Operators</h2>
    <table>
      <tr><th>#</th><th>Operator</th><th>Clusters</th></tr>
      <tr><td>1</td><td>openshift-apiserver</td><td>143</td></tr>
      <tr><td>2</td><td>openshift-controller-manager</td><td>143</td></tr>
      <tr><td>3</td><td>kube-apiserver</td><td>142</td></tr>
      <tr><td>4</td><td>etcd</td><td>141</td></tr>
      <tr><td>5</td><td>ingress</td><td>140</td></tr>
      <tr><td>6</td><td>console</td><td>139</td></tr>
      <tr><td>7</td><td>monitoring</td><td>138</td></tr>
      <tr><td>8</td><td>dns</td><td>137</td></tr>
      <tr><td>9</td><td>authentication</td><td>136</td></tr>
      <tr><td>10</td><td>machine-config</td><td>135</td></tr>
      <tr><td>11</td><td>image-registry</td><td>132</td></tr>
      <tr><td>12</td><td>network</td><td>130</td></tr>
      <tr><td>13</td><td>node-tuning</td><td>128</td></tr>
      <tr><td>14</td><td>storage</td><td>125</td></tr>
      <tr><td>15</td><td>cloud-credential</td><td>110</td></tr>
      <tr><td>16</td><td>machine-api</td><td>98</td></tr>
      <tr><td>17</td><td>csi-snapshot-controller</td><td>95</td></tr>
      <tr><td>18</td><td>service-ca</td><td>92</td></tr>
      <tr><td>19</td><td>marketplace</td><td>85</td></tr>
      <tr><td>20</td><td>cluster-autoscaler</td><td>42</td></tr>
    </table>

    <h2>SQL Queries Used</h2>
    <div class="callout callout-n"><b>Data source.</b><p>All telemetry data is queried from <code>TELEMETRY_DB.MARTS</code> via <code>snow sql --connection red_hat_telemetry</code>. See <code>fetch_telemetry.py</code> for the full query definitions.</p></div>
  </div>
</div>

<script>
function showTab(id) {{
  document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));
  document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
  document.getElementById(id).classList.add('active');
  event.target.classList.add('active');
}}
</script>
</body>
</html>"""

with open(DEST, 'w') as f:
    f.write(html)

print(f"Written: {DEST}")
print(f"Size: {os.path.getsize(DEST) / 1024:.0f} KB")
