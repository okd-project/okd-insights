import json
import re
import statistics
from collections import OrderedDict
from datetime import date, datetime


MONTH_NAMES = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
               "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

MONTH_FULL = ["January", "February", "March", "April", "May", "June",
              "July", "August", "September", "October", "November", "December"]


def load_and_compute(okd_path, ocp_path=None, telemetry_path=None):
    with open(okd_path) as f:
        raw_okd = json.load(f)

    raw_ocp = []
    if ocp_path:
        try:
            with open(ocp_path) as f:
                raw_ocp = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            pass

    raw_telemetry = None
    if telemetry_path:
        try:
            with open(telemetry_path) as f:
                raw_telemetry = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            pass

    okd_releases = _enrich_releases(raw_okd, is_okd=True)
    ocp_releases = _enrich_releases(raw_ocp, is_okd=False)

    date_range = _compute_date_range(okd_releases)
    okd_summary = _compute_summary(okd_releases)
    okd_cadence = _compute_cadence(okd_releases)
    okd_monthly = _compute_monthly(okd_releases)

    ocp_summary = _compute_summary(ocp_releases) if ocp_releases else None
    ocp_cadence = _compute_cadence(ocp_releases) if ocp_releases else None
    ocp_monthly = _compute_monthly(ocp_releases) if ocp_releases else None

    comparison = None
    if ocp_releases:
        comparison = _compute_comparison(
            okd_releases, ocp_releases,
            okd_summary, ocp_summary,
            okd_cadence, ocp_cadence,
            okd_monthly, ocp_monthly,
        )

    version_coverage = _compute_version_coverage(okd_releases)
    k8s_versions = _compute_k8s_progression(okd_releases)
    coreos_builds = _compute_coreos_progression(okd_releases)
    telemetry = _parse_telemetry(raw_telemetry) if raw_telemetry else None

    blocking_job_pass_rate = _compute_blocking_pass_rate(okd_releases)
    total_upgrade_paths = sum(r["upgrades"]["total_paths"] for r in okd_releases)
    total_upgrade_runs = sum(
        r["upgrades"]["total_successes"] + r["upgrades"]["total_failures"]
        for r in okd_releases
    )

    callouts = _generate_callouts(okd_summary, okd_cadence, okd_releases)

    return {
        "date_range": date_range,
        "okd_releases": okd_releases,
        "okd_summary": okd_summary,
        "okd_cadence": okd_cadence,
        "okd_monthly": okd_monthly,
        "blocking_job_pass_rate": blocking_job_pass_rate,
        "total_upgrade_paths": total_upgrade_paths,
        "total_upgrade_runs": total_upgrade_runs,
        "version_coverage": version_coverage,
        "k8s_versions": k8s_versions,
        "coreos_builds": coreos_builds,
        "callouts": callouts,
        "ocp_releases": ocp_releases,
        "ocp_summary": ocp_summary,
        "ocp_cadence": ocp_cadence,
        "ocp_monthly": ocp_monthly,
        "comparison": comparison,
        "telemetry": telemetry,
    }


def _parse_date(created_str):
    if not created_str or created_str.startswith("0001"):
        return None
    try:
        return datetime.fromisoformat(created_str.replace("Z", "+00:00")).date()
    except (ValueError, TypeError):
        return None


def _extract_version(name):
    m = re.match(r"(\d+\.\d+)", name)
    return m.group(1) if m else "unknown"


def _shorten_name(name):
    m = re.match(r"(\d+\.\d+)\.0-okd-scos\.(\d+)", name)
    if m:
        return f"{m.group(1)}.{m.group(2)}"
    return name


def _extract_k8s_version(components):
    for c in components:
        if c.get("name") == "Kubernetes":
            return c.get("version", "unknown")
    return "unknown"


def _extract_coreos_build(components):
    for c in components:
        if c.get("name", "").startswith("CentOS Stream CoreOS"):
            v = c.get("version", "unknown")
            return v.rstrip("-0") if v.endswith("-0") else v
    return "unknown"


def _enrich_releases(raw, is_okd=True):
    releases = []
    for r in raw:
        if r.get("error"):
            continue
        dt = _parse_date(r.get("created", ""))
        if dt is None:
            continue
        components = r.get("components", [])
        releases.append({
            "name": r["name"],
            "short_name": _shorten_name(r["name"]) if is_okd else r["name"],
            "phase": r.get("phase", "Unknown"),
            "created": dt.isoformat(),
            "created_date": dt,
            "version": _extract_version(r["name"]),
            "k8s_version": _extract_k8s_version(components) if is_okd else "N/A",
            "coreos_build": _extract_coreos_build(components) if is_okd else "N/A",
            "image_changes": r.get("imageChanges", {"new": 0, "rebuilt": 0, "updated": 0}),
            "upgrades": r.get("upgrades", {"total_paths": 0, "total_successes": 0, "total_failures": 0}),
            "blocking_jobs": r.get("blockingJobs", {}),
        })

    releases.sort(key=lambda r: r["created_date"])

    for i, r in enumerate(releases):
        if i == 0:
            r["cadence_days"] = None
        else:
            r["cadence_days"] = (r["created_date"] - releases[i - 1]["created_date"]).days

    return releases


def _compute_date_range(releases):
    if not releases:
        today = date.today()
        return {
            "start": date(today.year, 1, 1).isoformat(),
            "end": today.isoformat(),
            "label": str(today.year),
            "long_label": str(today.year),
        }

    dates = [r["created_date"] for r in releases]
    start = min(dates)
    end = max(dates)

    start_month = MONTH_NAMES[start.month - 1]
    end_month = MONTH_NAMES[end.month - 1]

    if start.year == end.year:
        if start.month == end.month:
            label = f"{start_month} {start.year}"
        else:
            label = f"{start_month}–{end_month} {start.year}"
        long_label = f"{MONTH_FULL[start.month - 1]} – {MONTH_FULL[end.month - 1]} {start.year}"
    else:
        label = f"{start_month} {start.year}–{end_month} {end.year}"
        long_label = f"{MONTH_FULL[start.month - 1]} {start.year} – {MONTH_FULL[end.month - 1]} {end.year}"

    return {
        "start": start.isoformat(),
        "end": end.isoformat(),
        "label": label,
        "long_label": long_label,
    }


def _compute_summary(releases):
    total = len(releases)
    accepted = sum(1 for r in releases if r["phase"] == "Accepted")
    rejected = sum(1 for r in releases if r["phase"] == "Rejected")
    versions = sorted(set(r["version"] for r in releases))
    rate = round(accepted / total * 100, 1) if total else 0

    return {
        "total": total,
        "accepted": accepted,
        "rejected": rejected,
        "acceptance_rate": rate,
        "versions_shipped": versions,
    }


def _compute_cadence(releases):
    values = [r["cadence_days"] for r in releases if r["cadence_days"] is not None]
    if not values:
        return {"avg": 0, "median": 0, "min": 0, "max": 0, "values": []}

    return {
        "avg": round(statistics.mean(values), 1),
        "median": round(statistics.median(values), 1),
        "min": min(values),
        "max": max(values),
        "values": values,
    }


def _compute_monthly(releases):
    if not releases:
        return {"months": [], "total": [], "accepted": [], "rejected": [], "cumulative": []}

    dates = [r["created_date"] for r in releases]
    start_month = min(dates).replace(day=1)
    end_month = max(dates).replace(day=1)

    months_ordered = []
    current = start_month
    while current <= end_month:
        months_ordered.append(current)
        if current.month == 12:
            current = current.replace(year=current.year + 1, month=1)
        else:
            current = current.replace(month=current.month + 1)

    month_labels = []
    totals = []
    accepted = []
    rejected = []

    for m in months_ordered:
        label = MONTH_NAMES[m.month - 1]
        if len(months_ordered) > 12 or months_ordered[0].year != months_ordered[-1].year:
            label = f"{label} {m.year}"
        month_labels.append(label)

        month_releases = [r for r in releases if r["created_date"].year == m.year and r["created_date"].month == m.month]
        totals.append(len(month_releases))
        accepted.append(sum(1 for r in month_releases if r["phase"] == "Accepted"))
        rejected.append(sum(1 for r in month_releases if r["phase"] == "Rejected"))

    cumulative = []
    running = 0
    for t in totals:
        running += t
        cumulative.append(running)

    return {
        "months": month_labels,
        "total": totals,
        "accepted": accepted,
        "rejected": rejected,
        "cumulative": cumulative,
    }


def _compute_cadence_buckets(values):
    buckets = [0, 0, 0, 0]
    for v in values:
        if v <= 3:
            buckets[0] += 1
        elif v <= 7:
            buckets[1] += 1
        elif v <= 14:
            buckets[2] += 1
        else:
            buckets[3] += 1
    return buckets


def _compute_comparison(okd_releases, ocp_releases, okd_sum, ocp_sum, okd_cad, ocp_cad, okd_mon, ocp_mon):
    def _delta_pct(a, b, metric_name):
        if a == 0 and b == 0:
            return "Same"
        if a == 0:
            return f"OCP has {b}"
        if b == 0:
            return f"OKD has {a}"
        if b > a:
            return f"OCP {metric_name} {round((b - a) / a * 100)}% more"
        elif a > b:
            return f"OKD {metric_name} {round((a - b) / b * 100)}% more"
        return "Same"

    head_to_head = [
        {"metric": "Total releases", "okd": str(okd_sum["total"]), "ocp": str(ocp_sum["total"]),
         "delta": _delta_pct(okd_sum["total"], ocp_sum["total"], "ships")},
        {"metric": "Acceptance rate", "okd": f'{okd_sum["acceptance_rate"]}% ({okd_sum["accepted"]}/{okd_sum["total"]})',
         "ocp": f'{ocp_sum["acceptance_rate"]}% ({ocp_sum["accepted"]}/{ocp_sum["total"]})',
         "delta": f'OCP +{round(ocp_sum["acceptance_rate"] - okd_sum["acceptance_rate"], 1)}pp' if ocp_sum["acceptance_rate"] > okd_sum["acceptance_rate"] else
                  f'OKD +{round(okd_sum["acceptance_rate"] - ocp_sum["acceptance_rate"], 1)}pp' if okd_sum["acceptance_rate"] > ocp_sum["acceptance_rate"] else "Same"},
        {"metric": "Rejections", "okd": str(okd_sum["rejected"]), "ocp": str(ocp_sum["rejected"]),
         "delta": f'OKD had {okd_sum["rejected"]} rejection(s)' if okd_sum["rejected"] > ocp_sum["rejected"] else
                  f'OCP had {ocp_sum["rejected"]} rejection(s)' if ocp_sum["rejected"] > okd_sum["rejected"] else "Same"},
        {"metric": "Avg cadence (days)", "okd": str(okd_cad["avg"]), "ocp": str(ocp_cad["avg"]),
         "delta": f'OCP ships {round((1 - ocp_cad["avg"] / okd_cad["avg"]) * 100)}% faster' if okd_cad["avg"] > ocp_cad["avg"] else
                  f'OKD ships {round((1 - okd_cad["avg"] / ocp_cad["avg"]) * 100)}% faster' if ocp_cad["avg"] > okd_cad["avg"] else "Same"},
        {"metric": "Median cadence (days)", "okd": str(okd_cad["median"]), "ocp": str(ocp_cad["median"]),
         "delta": "Similar" if abs(okd_cad["median"] - ocp_cad["median"]) <= 2 else
                  f'OCP {round(okd_cad["median"] - ocp_cad["median"])}d faster' if okd_cad["median"] > ocp_cad["median"] else
                  f'OKD {round(ocp_cad["median"] - okd_cad["median"])}d faster'},
        {"metric": "Longest gap (days)", "okd": str(okd_cad["max"]), "ocp": str(ocp_cad["max"]),
         "delta": f'OKD {round(okd_cad["max"] / ocp_cad["max"], 1)}x longer gaps' if ocp_cad["max"] and okd_cad["max"] > ocp_cad["max"] else
                  f'OCP {round(ocp_cad["max"] / okd_cad["max"], 1)}x longer gaps' if okd_cad["max"] and ocp_cad["max"] > okd_cad["max"] else "Same"},
        {"metric": "Versions shipped", "okd": ", ".join(okd_sum["versions_shipped"]),
         "ocp": ", ".join(ocp_sum["versions_shipped"]),
         "delta": ""},
    ]

    okd_by_ver = {}
    for r in okd_releases:
        okd_by_ver.setdefault(r["version"], []).append(r)
    ocp_by_ver = {}
    for r in ocp_releases:
        ocp_by_ver.setdefault(r["version"], []).append(r)

    all_versions = sorted(set(list(okd_by_ver.keys()) + list(ocp_by_ver.keys())))
    version_lifecycle = []
    for ver in all_versions:
        okd_v = okd_by_ver.get(ver, [])
        ocp_v = ocp_by_ver.get(ver, [])
        okd_first = min(r["created_date"] for r in okd_v).strftime("%-m/%d") if okd_v else "N/A"
        ocp_first = min(r["created_date"] for r in ocp_v).strftime("%-m/%d") if ocp_v else "N/A"

        if okd_v and ocp_v:
            okd_d = min(r["created_date"] for r in okd_v)
            ocp_d = min(r["created_date"] for r in ocp_v)
            diff = (ocp_d - okd_d).days
            if diff > 0:
                lead = f"OKD {diff}d ahead"
            elif diff < 0:
                lead = f"OCP {-diff}d ahead"
            else:
                lead = "Same day"
        else:
            lead = "N/A"

        version_lifecycle.append({
            "version": ver,
            "okd_first": okd_first,
            "ocp_first": ocp_first,
            "okd_lead": lead,
            "okd_count": len(okd_v),
            "ocp_count": len(ocp_v),
        })

    per_version_rows = []
    for ver in all_versions:
        okd_count = len(okd_by_ver.get(ver, []))
        ocp_count = len(ocp_by_ver.get(ver, []))
        if okd_count or ocp_count:
            delta = ""
            if okd_count and ocp_count:
                if ocp_count > okd_count:
                    delta = f"OCP ships {round((ocp_count - okd_count) / okd_count * 100)}% more patches"
                elif okd_count > ocp_count:
                    delta = f"OKD ships {round((okd_count - ocp_count) / ocp_count * 100)}% more patches"
            head_to_head.append({
                "metric": f"{ver} releases",
                "okd": str(okd_count),
                "ocp": str(ocp_count),
                "delta": delta,
            })

    blocking_row = {
        "metric": "Blocking CI jobs",
        "okd": "2 (upgrade, upgrade-minor)",
        "ocp": "2 (upgrade, upgrade-minor)",
        "delta": "Same gate structure",
    }
    okd_jobs = set()
    for r in okd_releases:
        okd_jobs.update(r["blocking_jobs"].keys())
    ocp_jobs = set()
    for r in ocp_releases:
        ocp_jobs.update(r["blocking_jobs"].keys())
    if okd_jobs or ocp_jobs:
        blocking_row["okd"] = f"{len(okd_jobs)} ({', '.join(sorted(okd_jobs))})" if okd_jobs else "0"
        blocking_row["ocp"] = f"{len(ocp_jobs)} ({', '.join(sorted(ocp_jobs))})" if ocp_jobs else "0"
        blocking_row["delta"] = "Same gate structure" if okd_jobs == ocp_jobs else "Different gates"
    head_to_head.append(blocking_row)

    return {
        "head_to_head": head_to_head,
        "version_lifecycle": version_lifecycle,
        "cadence_buckets": {
            "labels": ["0–3d", "4–7d", "8–14d", "15+d"],
            "okd": _compute_cadence_buckets(okd_cad["values"]),
            "ocp": _compute_cadence_buckets(ocp_cad["values"]),
        },
    }


def _compute_version_coverage(releases):
    by_version = OrderedDict()
    for r in releases:
        v = r["version"]
        if v not in by_version:
            by_version[v] = []
        by_version[v].append(r)

    coverage = []
    for ver, rels in by_version.items():
        dates = [r["created_date"] for r in rels]
        k8s = sorted(set(r["k8s_version"] for r in rels if r["k8s_version"] != "unknown"))
        coreos = sorted(set(r["coreos_build"] for r in rels if r["coreos_build"] != "unknown"))

        coverage.append({
            "version": ver,
            "releases": len(rels),
            "first_ship": min(dates).strftime("%b %-d"),
            "last_ship": max(dates).strftime("%b %-d"),
            "k8s_range": " – ".join(k8s) if len(k8s) > 1 else (k8s[0] if k8s else "unknown"),
            "coreos_range": " – ".join([coreos[0], coreos[-1]]) if len(coreos) > 1 else (coreos[0] if coreos else "unknown"),
        })

    return coverage


def _compute_k8s_progression(releases):
    versions = OrderedDict()
    for r in releases:
        k = r["k8s_version"]
        if k == "unknown":
            continue
        if k not in versions:
            versions[k] = {"version": k, "first_seen": r["name"], "first_date": r["created_date"],
                           "last_seen": r["name"], "last_date": r["created_date"], "count": 0}
        versions[k]["last_seen"] = r["name"]
        versions[k]["last_date"] = r["created_date"]
        versions[k]["count"] += 1

    result = []
    for v in versions.values():
        result.append({
            "version": v["version"],
            "first_seen": f'{v["first_date"].strftime("%b %-d")} ({v["first_seen"]})',
            "last_seen": f'{v["last_date"].strftime("%b %-d")} ({v["last_seen"]})',
            "releases": v["count"],
        })
    return result


def _compute_coreos_progression(releases):
    builds = OrderedDict()
    for r in releases:
        b = r["coreos_build"]
        if b == "unknown":
            continue
        if b not in builds:
            builds[b] = {"build": b, "first_seen": r["name"], "first_date": r["created_date"], "count": 0}
        builds[b]["count"] += 1

    result = []
    for v in builds.values():
        result.append({
            "build": v["build"],
            "first_seen": f'{v["first_date"].strftime("%b %-d")} ({v["first_seen"]})',
            "releases": v["count"],
        })
    return result


def _compute_blocking_pass_rate(releases):
    total_jobs = 0
    passed_jobs = 0
    for r in releases:
        for job_name, job_data in r["blocking_jobs"].items():
            total_jobs += 1
            if job_data.get("state") == "Succeeded":
                passed_jobs += 1
    return round(passed_jobs / total_jobs * 100) if total_jobs else 0


def _generate_callouts(summary, cadence, releases):
    callouts = []

    rate = summary["acceptance_rate"]
    if rate >= 90:
        body = f'{rate}% of releases ({summary["accepted"]} of {summary["total"]}) were accepted.'
        rej = summary["rejected"]
        if rej == 1:
            body += " The single rejection was quickly recovered."
        elif rej > 1:
            body += f" The {rej} rejections were quickly recovered."
        callouts.append({"style": "s", "title": "Strong acceptance rate.", "body": body})
    elif rate >= 75:
        callouts.append({"style": "i", "title": "Moderate acceptance rate.", "body": f'{rate}% of releases accepted.'})
    else:
        callouts.append({"style": "w", "title": "Low acceptance rate.", "body": f'Only {rate}% of releases accepted.'})

    versions = summary["versions_shipped"]
    if len(versions) > 1:
        callouts.append({
            "style": "i",
            "title": "Active version progression.",
            "body": f'{len(versions)} OKD minor versions shipped: {", ".join(versions)}.',
        })

    big_gaps = [(r["short_name"] if "short_name" in r else r["name"], r["cadence_days"])
                for r in releases if r.get("cadence_days") and r["cadence_days"] > 14]
    if big_gaps:
        gap_desc = ", ".join(f'{g[1]}d before {g[0]}' for g in big_gaps[:3])
        callouts.append({
            "style": "w",
            "title": "Cadence gaps detected.",
            "body": f'Notable gaps: {gap_desc}. Average cadence: {cadence["avg"]}d.',
        })
    elif cadence["values"]:
        callouts.append({
            "style": "s",
            "title": "Consistent cadence.",
            "body": f'All gaps within 14 days. Average cadence: {cadence["avg"]}d.',
        })

    return callouts


def _parse_telemetry(raw):
    if not raw or not isinstance(raw, dict):
        return None

    dr = raw.get("date_range", {})
    result = {"date_range": dr}

    dc = raw.get("deployment_count", [])
    if isinstance(dc, list) and dc:
        row = dc[0]
        result["unique_clusters"] = _int_val(row, ["UNIQUE_CLUSTERS", "unique_clusters"])
        result["total_cluster_days"] = _int_val(row, ["TOTAL_CLUSTER_DAYS", "total_cluster_days"])
    else:
        result["unique_clusters"] = 0
        result["total_cluster_days"] = 0

    ds = raw.get("deployment_size_stats", [])
    if isinstance(ds, list) and ds:
        row = ds[0]
        result["avg_nodes"] = _float_val(row, ["AVG_NODES", "avg_nodes"])
        result["median_nodes"] = _float_val(row, ["MEDIAN_NODES", "median_nodes"])
        result["min_nodes"] = _int_val(row, ["MIN_NODES", "min_nodes"])
        result["max_nodes"] = _int_val(row, ["MAX_NODES", "max_nodes"])
    else:
        result["avg_nodes"] = 0
        result["median_nodes"] = 0
        result["min_nodes"] = 0
        result["max_nodes"] = 0

    sizes = raw.get("deployment_sizes", [])
    result["sizes"] = _extract_pairs(sizes, ["CLUSTER_SIZE", "cluster_size"], ["CLUSTER_COUNT", "cluster_count"])

    versions = raw.get("versions", [])
    result["versions"] = _extract_pairs(versions, ["MAJOR_MINOR", "major_minor"], ["CLUSTER_COUNT", "cluster_count"])

    platforms = raw.get("platforms", [])
    result["platforms"] = _extract_pairs(platforms, ["PLATFORM", "platform"], ["CLUSTER_COUNT", "cluster_count"])

    operators = raw.get("top_operators", [])
    result["top_operators"] = _extract_pairs(operators, ["OPERATOR_NAME", "operator_name"], ["CLUSTER_COUNT", "cluster_count"])

    return result


def _int_val(row, keys):
    for k in keys:
        if k in row:
            try:
                return int(row[k])
            except (ValueError, TypeError):
                pass
    return 0


def _float_val(row, keys):
    for k in keys:
        if k in row:
            try:
                return float(row[k])
            except (ValueError, TypeError):
                pass
    return 0.0


def _extract_pairs(data, name_keys, count_keys):
    if not isinstance(data, list):
        return []
    result = []
    for row in data:
        name = None
        for k in name_keys:
            if k in row:
                name = row[k]
                break
        count = 0
        for k in count_keys:
            if k in row:
                try:
                    count = int(row[k])
                except (ValueError, TypeError):
                    pass
                break
        if name is not None:
            result.append((str(name), count))
    return result
