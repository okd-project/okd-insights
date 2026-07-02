#!/usr/bin/env python3
import argparse
import os
import subprocess
import sys
from datetime import date, timedelta

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

PRESETS = {
    "ytd": "Year to date (Jan 1 – today)",
    "prev-quarter": "Previous quarter",
    "current-quarter": "Current quarter",
    "last-30d": "Last 30 days",
}


def resolve_date_range(args):
    if args.start_date and args.end_date:
        return date.fromisoformat(args.start_date), date.fromisoformat(args.end_date)

    today = date.today()
    preset = args.preset or "ytd"

    if preset == "ytd":
        return date(today.year, 1, 1), today

    if preset == "last-30d":
        return today - timedelta(days=30), today

    quarter = (today.month - 1) // 3
    q_start_month = quarter * 3 + 1

    if preset == "current-quarter":
        return date(today.year, q_start_month, 1), today

    if preset == "prev-quarter":
        if quarter == 0:
            return date(today.year - 1, 10, 1), date(today.year - 1, 12, 31)
        prev_start_month = (quarter - 1) * 3 + 1
        end_month = prev_start_month + 2
        if end_month in (4, 6, 9, 11):
            end_day = 30
        elif end_month == 2:
            end_day = 28
        else:
            end_day = 31
        return date(today.year, prev_start_month, 1), date(today.year, end_month, end_day)

    print(f"Unknown preset: {preset}", file=sys.stderr)
    sys.exit(1)


def run_script(script, args_list, output_file=None):
    cmd = [sys.executable, os.path.join(SCRIPT_DIR, script)] + args_list
    print(f"\n{'='*60}", file=sys.stderr)
    print(f"Running: {script} {' '.join(args_list)}", file=sys.stderr)
    print(f"{'='*60}", file=sys.stderr)

    if output_file:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        if result.stderr:
            print(result.stderr, end='', file=sys.stderr)
        if result.returncode != 0:
            print(f"WARNING: {script} exited with code {result.returncode}", file=sys.stderr)
            return False
        with open(output_file, 'w') as f:
            f.write(result.stdout)
        print(f"  -> Saved to {output_file}", file=sys.stderr)
        return True
    else:
        result = subprocess.run(cmd, timeout=300)
        return result.returncode == 0


def main():
    parser = argparse.ArgumentParser(
        description="Generate OKD release report with date range presets",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""Date range presets:
  ytd              Year to date (Jan 1 – today) [default]
  prev-quarter     Previous quarter
  current-quarter  Current quarter
  last-30d         Last 30 days

Examples:
  python3 run_report.py                              # YTD report
  python3 run_report.py --preset prev-quarter        # Previous quarter
  python3 run_report.py --start-date 2026-01-01 --end-date 2026-06-30
  python3 run_report.py --skip-telemetry             # Skip Snowflake queries
  python3 run_report.py --skip-fetch                 # Re-generate from cached data
""")
    parser.add_argument("--preset", choices=list(PRESETS.keys()), default="ytd",
                        help="Date range preset (default: ytd)")
    parser.add_argument("--start-date", help="Custom start date (YYYY-MM-DD)")
    parser.add_argument("--end-date", help="Custom end date (YYYY-MM-DD)")
    parser.add_argument("--skip-ocp", action="store_true", help="Skip OCP data fetch")
    parser.add_argument("--skip-telemetry", action="store_true", help="Skip Snowflake telemetry fetch")
    parser.add_argument("--skip-fetch", action="store_true", help="Skip all fetching, use cached data")
    parser.add_argument("--data-dir", help="Data directory (default: release-data/data/)")
    parser.add_argument("--output", help="Output HTML file path")
    args = parser.parse_args()

    start, end = resolve_date_range(args)
    data_dir = args.data_dir or os.path.join(SCRIPT_DIR, "data")
    os.makedirs(data_dir, exist_ok=True)

    print(f"OKD Release Report Generator", file=sys.stderr)
    print(f"Date range: {start} to {end}", file=sys.stderr)
    if args.start_date and args.end_date:
        print(f"Mode: custom range", file=sys.stderr)
    else:
        print(f"Preset: {args.preset or 'ytd'} ({PRESETS.get(args.preset or 'ytd', '')})", file=sys.stderr)

    okd_path = os.path.join(data_dir, "okd_releases.json")
    ocp_path = os.path.join(data_dir, "ocp_releases.json")
    telemetry_path = os.path.join(data_dir, "telemetry.json")

    if not args.skip_fetch:
        date_args = ["--start-date", start.isoformat(), "--end-date", end.isoformat()]

        run_script("fetch_releases.py", date_args, okd_path)

        if not args.skip_ocp:
            run_script("fetch_ocp_releases.py", date_args, ocp_path)

        if not args.skip_telemetry:
            run_script("fetch_telemetry.py", date_args, telemetry_path)

    if not os.path.exists(okd_path):
        print(f"\nERROR: {okd_path} not found. Cannot generate report.", file=sys.stderr)
        sys.exit(1)

    chart_args = ["--data-dir", data_dir]
    run_script("generate_charts.py", chart_args)

    report_args = ["--data-dir", data_dir, "--charts-dir", os.path.join(SCRIPT_DIR, "charts")]
    if args.output:
        report_args += ["--output", args.output]
    run_script("build_html_report.py", report_args)

    print(f"\nDone.", file=sys.stderr)


if __name__ == "__main__":
    main()
