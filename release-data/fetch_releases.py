import argparse
import json
import sys
import urllib.request
import ssl
from datetime import date, datetime

BASE = "https://amd64.origin.releases.ci.openshift.org"
STREAM = "4-scos-stable"


def _make_ssl_context():
    ctx = ssl.create_default_context()
    try:
        import certifi
        ctx.load_verify_locations(certifi.where())
    except (ImportError, Exception):
        pass
    return ctx


_ctx = _make_ssl_context()


def fetch_json(url):
    req = urllib.request.Request(url)
    try:
        with urllib.request.urlopen(req, context=_ctx, timeout=30) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.URLError as e:
        if "CERTIFICATE_VERIFY_FAILED" in str(e):
            ctx = ssl._create_unverified_context()
            with urllib.request.urlopen(req, context=ctx, timeout=30) as resp:
                return json.loads(resp.read().decode())
        raise


def parse_created(created_str):
    if not created_str or created_str.startswith("0001"):
        return None
    return datetime.fromisoformat(created_str.replace("Z", "+00:00")).date()


def main():
    parser = argparse.ArgumentParser(description="Fetch OKD SCOS stable release data")
    parser.add_argument("--start-date", help="Start date YYYY-MM-DD (default: Jan 1 current year)")
    parser.add_argument("--end-date", help="End date YYYY-MM-DD (default: today)")
    args = parser.parse_args()

    start_date = date.fromisoformat(args.start_date) if args.start_date else date(date.today().year, 1, 1)
    end_date = date.fromisoformat(args.end_date) if args.end_date else date.today()

    print(f"Date range: {start_date} to {end_date}", file=sys.stderr)

    tags_data = fetch_json(f"{BASE}/api/v1/releasestream/{STREAM}/tags")
    tags = tags_data["tags"]

    results = []
    for i, tag in enumerate(tags):
        name = tag["name"]
        phase = tag["phase"]
        print(f"[{i+1}/{len(tags)}] Fetching {name}...", file=sys.stderr)
        try:
            detail = fetch_json(f"{BASE}/api/v1/releasestream/{STREAM}/release/{name}")
            created = detail.get("changeLogJson", {}).get("to", {}).get("created", "")
            promoted_from = detail.get("changeLogJson", {}).get("to", {}).get("promotedFrom", "")
            digest = detail.get("changeLogJson", {}).get("to", {}).get("digest", "")

            dt = parse_created(created)
            if dt and dt < start_date:
                print(f"  -> {created} before {start_date}, stopping", file=sys.stderr)
                break

            if dt and dt > end_date:
                print(f"  -> {created} after {end_date}, skipping", file=sys.stderr)
                continue

            blocking_jobs = detail.get("results", {}).get("blockingJobs", {})
            job_results = {}
            for jname, jdata in blocking_jobs.items():
                job_results[jname] = {"state": jdata.get("state", ""), "url": jdata.get("url", "")}

            upgrades_to = detail.get("upgradesTo", [])
            upgrade_summary = {
                "total_paths": len(upgrades_to),
                "total_successes": sum(u.get("Success", 0) for u in upgrades_to),
                "total_failures": sum(u.get("Failure", 0) for u in upgrades_to),
            }

            components = detail.get("changeLogJson", {}).get("components", [])
            new_images = len(detail.get("changeLogJson", {}).get("newImages", []) or [])
            rebuilt_images = len(detail.get("changeLogJson", {}).get("rebuiltImages", []) or [])
            updated_images = len(detail.get("changeLogJson", {}).get("updatedImages", []) or [])

            results.append({
                "name": name,
                "phase": phase,
                "pullSpec": tag["pullSpec"],
                "created": created,
                "promotedFrom": promoted_from,
                "digest": digest,
                "blockingJobs": job_results,
                "upgrades": upgrade_summary,
                "components": components,
                "imageChanges": {
                    "new": new_images,
                    "rebuilt": rebuilt_images,
                    "updated": updated_images,
                }
            })
        except Exception as e:
            print(f"  ERROR: {e}", file=sys.stderr)
            results.append({
                "name": name, "phase": phase, "pullSpec": tag["pullSpec"],
                "created": "", "error": str(e)
            })

    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
