import argparse
import json
import subprocess
import sys
from datetime import date

CONNECTION = "red_hat_telemetry"
DATABASE = "TELEMETRY_DB"
SCHEMA = "MARTS"

QUERY_DEPLOYMENT_COUNT = """
SELECT
  COUNT(DISTINCT CLUSTER_ID) AS unique_clusters,
  COUNT(*) AS total_cluster_days
FROM {db}.{schema}.TELEMETRY
WHERE OKD_VERSION IS NOT NULL
  AND DATE >= '{start}' AND DATE <= '{end}'
""".strip()

QUERY_DEPLOYMENT_SIZES = """
SELECT
  CASE
    WHEN TOTAL_NODE_COUNT_MAX <= 3 THEN '1-3 nodes'
    WHEN TOTAL_NODE_COUNT_MAX <= 10 THEN '4-10 nodes'
    WHEN TOTAL_NODE_COUNT_MAX <= 25 THEN '11-25 nodes'
    WHEN TOTAL_NODE_COUNT_MAX <= 50 THEN '26-50 nodes'
    WHEN TOTAL_NODE_COUNT_MAX <= 100 THEN '51-100 nodes'
    WHEN TOTAL_NODE_COUNT_MAX > 100 THEN '100+ nodes'
    ELSE 'Unknown'
  END AS cluster_size,
  COUNT(DISTINCT CLUSTER_ID) AS cluster_count
FROM {db}.{schema}.TELEMETRY
WHERE OKD_VERSION IS NOT NULL
  AND DATE >= '{start}' AND DATE <= '{end}'
GROUP BY cluster_size
ORDER BY cluster_count DESC
""".strip()

QUERY_DEPLOYMENT_SIZE_STATS = """
SELECT
  ROUND(AVG(TOTAL_NODE_COUNT_MAX), 1) AS avg_nodes,
  ROUND(MEDIAN(TOTAL_NODE_COUNT_MAX), 1) AS median_nodes,
  MIN(TOTAL_NODE_COUNT_MAX) AS min_nodes,
  MAX(TOTAL_NODE_COUNT_MAX) AS max_nodes
FROM (
  SELECT CLUSTER_ID, MAX(TOTAL_NODE_COUNT_MAX) AS TOTAL_NODE_COUNT_MAX
  FROM {db}.{schema}.TELEMETRY
  WHERE OKD_VERSION IS NOT NULL
    AND DATE >= '{start}' AND DATE <= '{end}'
    AND TOTAL_NODE_COUNT_MAX IS NOT NULL
  GROUP BY CLUSTER_ID
)
""".strip()

QUERY_VERSIONS = """
SELECT
  SPLIT_PART(OKD_VERSION, '.', 1) || '.' || SPLIT_PART(OKD_VERSION, '.', 2) AS major_minor,
  COUNT(DISTINCT CLUSTER_ID) AS cluster_count
FROM {db}.{schema}.TELEMETRY
WHERE OKD_VERSION IS NOT NULL
  AND DATE >= '{start}' AND DATE <= '{end}'
GROUP BY major_minor
ORDER BY cluster_count DESC
""".strip()

QUERY_TOP_OPERATORS = """
SELECT
  op.NAME AS operator_name,
  COUNT(DISTINCT op.CLUSTER_ID) AS cluster_count
FROM {db}.{schema}.TELEMETRY_OPERATOR_SUCCEEDED op
INNER JOIN {db}.{schema}.TELEMETRY t
  ON op.CLUSTER_ID = t.CLUSTER_ID AND op.DATE = t.DATE
WHERE t.OKD_VERSION IS NOT NULL
  AND op.DATE >= '{start}' AND op.DATE <= '{end}'
GROUP BY op.NAME
ORDER BY cluster_count DESC
LIMIT 40
""".strip()

QUERY_PLATFORMS = """
SELECT
  COALESCE(PROVIDER, 'Unknown') AS platform,
  COUNT(DISTINCT CLUSTER_ID) AS cluster_count
FROM {db}.{schema}.TELEMETRY
WHERE OKD_VERSION IS NOT NULL
  AND DATE >= '{start}' AND DATE <= '{end}'
GROUP BY platform
ORDER BY cluster_count DESC
""".strip()

ALL_QUERIES = [
    ("deployment_count", QUERY_DEPLOYMENT_COUNT),
    ("deployment_sizes", QUERY_DEPLOYMENT_SIZES),
    ("deployment_size_stats", QUERY_DEPLOYMENT_SIZE_STATS),
    ("versions", QUERY_VERSIONS),
    ("top_operators", QUERY_TOP_OPERATORS),
    ("platforms", QUERY_PLATFORMS),
]


def current_quarter_range():
    today = date.today()
    q = (today.month - 1) // 3
    start_month = q * 3 + 1
    end_month = start_month + 2
    if end_month == 12:
        end_day = 31
    elif end_month in (4, 6, 9, 11):
        end_day = 30
    elif end_month == 2:
        end_day = 28
    else:
        end_day = 31
    start = date(today.year, start_month, 1)
    end = date(today.year, end_month, end_day)
    return start.isoformat(), end.isoformat()


def run_query(sql):
    cmd = [
        "snow", "sql", "-q", sql,
        "--connection", CONNECTION,
        "--format", "json",
    ]
    print(f"Running: snow sql ...", file=sys.stderr)
    result = subprocess.run(
        cmd,
        capture_output=True, text=True, timeout=120,
    )
    stdout = "\n".join(
        line for line in result.stdout.splitlines()
        if not any(skip in line for skip in [
            "Initiating", "Going to open", "browser window", "Sandbox"
        ])
    )
    if result.returncode != 0:
        print(f"  ERROR: {result.stderr}", file=sys.stderr)
        return []
    try:
        return json.loads(stdout)
    except json.JSONDecodeError:
        print(f"  WARNING: Could not parse JSON output, storing raw", file=sys.stderr)
        return stdout


def main():
    parser = argparse.ArgumentParser(description="Fetch OKD telemetry data from Snowflake")
    parser.add_argument("--start-date", help="Start date (YYYY-MM-DD)")
    parser.add_argument("--end-date", help="End date (YYYY-MM-DD)")
    args = parser.parse_args()

    if args.start_date and args.end_date:
        start, end = args.start_date, args.end_date
    else:
        start, end = current_quarter_range()

    print(f"Date range: {start} to {end}", file=sys.stderr)

    results = {"date_range": {"start": start, "end": end}}

    for name, query_template in ALL_QUERIES:
        sql = query_template.format(db=DATABASE, schema=SCHEMA, start=start, end=end)
        print(f"Query: {name}", file=sys.stderr)
        raw = run_query(sql)
        results[name] = raw

    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
