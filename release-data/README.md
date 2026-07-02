# OKD Release Data & Report

Scripts and reports for tracking OKD SCOS stable release metrics, Snowflake telemetry data, cadence, quality, and comparison with OCP (OpenShift Container Platform).

## Quick Start

```bash
cd release-data

# Generate a YTD report (default)
python3 run_report.py

# Or use a preset
python3 run_report.py --preset prev-quarter
python3 run_report.py --preset current-quarter
python3 run_report.py --preset last-30d

# Custom date range
python3 run_report.py --start-date 2026-01-01 --end-date 2026-06-30

# Skip Snowflake telemetry (if you don't have access)
python3 run_report.py --skip-telemetry

# Re-generate report from cached data (skip fetching)
python3 run_report.py --skip-fetch
```

This produces a self-contained interactive HTML report that can be opened in any browser.

## Date Range Presets

| Preset | Range |
|--------|-------|
| `ytd` (default) | Jan 1 of current year – today |
| `prev-quarter` | Previous calendar quarter |
| `current-quarter` | Current quarter start – today |
| `last-30d` | Last 30 days |

Custom ranges via `--start-date` and `--end-date` override presets.

## Running Scripts Individually

```bash
# 1. Fetch release data (with date range)
python3 fetch_releases.py --start-date 2026-01-01 --end-date 2026-06-30 > data/okd_releases.json

# 2. (Optional) Fetch OCP data for comparison
python3 fetch_ocp_releases.py --start-date 2026-01-01 --end-date 2026-06-30 > data/ocp_releases.json

# 3. (Optional) Fetch telemetry data from Snowflake
python3 fetch_telemetry.py --start-date 2026-04-01 --end-date 2026-06-30 > data/telemetry.json

# 4. Generate chart images
python3 generate_charts.py --data-dir data/

# 5. Build the self-contained HTML report
python3 build_html_report.py --data-dir data/
```

## Data Flow

```
run_report.py --preset ytd
  ├── fetch_releases.py      → data/okd_releases.json
  ├── fetch_ocp_releases.py  → data/ocp_releases.json
  ├── fetch_telemetry.py     → data/telemetry.json  (optional)
  ├── generate_charts.py     → charts/*.png
  └── build_html_report.py   → OKD_Release_Report_<range>.html
```

Shared module `report_data.py` loads the JSON files and computes all derived stats — imported by both chart and HTML generators.

## Data Sources

### Release Controller APIs

All release data is pulled live from the OKD Release Controller APIs:

- **OKD**: https://amd64.origin.releases.ci.openshift.org/
- **OCP** (for comparison): https://amd64.ocp.releases.ci.openshift.org/

Key endpoints used:
- `/api/v1/releasestream/{stream}/tags` — all tags with phase and pullSpec
- `/api/v1/releasestream/{stream}/release/{tag}` — detailed release info (changelog, upgrade tests, CI results)

### Snowflake Telemetry

Deployment and adoption data is queried from the Snowflake telemetry database:

- **Database**: `TELEMETRY_DB`, **Schema**: `MARTS`
- **Connection**: `red_hat_telemetry` (via `snow sql` CLI)
- **Tables**: `TELEMETRY`, `TELEMETRY_OPERATOR_SUCCEEDED`

Queries cover: deployment counts, cluster sizes, OKD versions in use, top operators, and platform distribution. See `fetch_telemetry.py` for the full SQL definitions.

## Files

| File | Purpose |
|------|---------|
| `run_report.py` | CLI orchestrator with date range presets |
| `report_data.py` | Shared data loading and stats computation module |
| `fetch_releases.py` | Fetches detailed release data from the OKD 4-scos-stable stream |
| `fetch_ocp_releases.py` | Fetches release data from OCP 4-stable for comparison |
| `fetch_telemetry.py` | Fetches OKD telemetry data from Snowflake |
| `generate_charts.py` | Generates matplotlib chart images (PNG) from JSON data |
| `build_html_report.py` | Assembles the final self-contained HTML report from JSON data |
| `data/` | Fetched JSON data files (generated) |
| `charts/` | Generated chart images (PNG) |

## Report Sections

1. **Executive Summary** — total releases, acceptance rate, cadence, versions shipped
2. **Release Timeline** — cadence chart, cumulative releases, image changes per release
3. **Quality & Testing** — blocking CI job results, upgrade test matrix
4. **OKD vs OCP** — head-to-head comparison of release velocity, cadence, and acceptance
5. **Release Detail** — full inventory with K8s versions, CoreOS builds, upgrade paths
6. **Telemetry** — Snowflake-sourced deployment metrics: cluster counts, sizes, version adoption, operator usage, platform distribution

## Requirements

- Python 3.10+
- `matplotlib` (for chart generation)
- `snowflake-cli` (for telemetry queries — optional, only needed for `fetch_telemetry.py`)
- No other external dependencies — data fetching uses stdlib `urllib`

```bash
pip install matplotlib
```
