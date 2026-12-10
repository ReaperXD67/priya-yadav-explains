"""Show the latest discovery reading within each native reporting context on Priya's verified episode."""

import argparse
import json
import sqlite3
from collections import defaultdict
from datetime import datetime, timezone

from creator_reports import local_report
from discovery import instant


CONTEXT_FIELDS = ("platform", "post", "metric", "window", "traffic_scope", "denominator_unit")


def snapshot(row, as_of, observed):
    measured = row["source_count"] is not None or row["native_percent"] is not None
    elapsed = as_of - observed
    return {**row, "availability": "observed" if measured else "unavailable",
            "age_hours": round(elapsed.total_seconds() / 3600, 2)}


def comparison(latest, earlier):
    if latest["availability"] == "unavailable":
        return None, "The latest native value was unavailable. A direction cannot be determined."
    if latest["window"] in ("last-60m", "last-48h"):
        return None, "Each rolling window covers a different interval. This snapshot gives no growth trend."
    if latest["window"] == "not-shown" or latest["traffic_scope"] == "all-or-unknown":
        return None, "The reporting window or traffic filter was unspecified. A like-for-like direction is unknown."
    for prior in earlier:
        if prior["availability"] == "unavailable":
            continue
        both_counts = latest["source_count"] is not None and prior["source_count"] is not None
        both_shares = latest["share_pct"] is not None and prior["share_pct"] is not None
        if not (both_counts or both_shares):
            continue
        if latest["window"] in ("first-24h", "first-7d"):
            return prior, "Both readings cover the same completed interval. Any difference is a reporting revision."
        if both_counts:
            delta = latest["source_count"] - prior["source_count"]
            return prior, f"Recorded cumulative count change {delta:+d}. Growth in the discovery rate requires equal-duration intervals."
        return prior, "These shares describe cumulative audiences at different times. A growth direction cannot be established."
    return None, "There is no earlier comparable observation for this post, measure, window and traffic scope."


def summarize(rows, as_of):
    if as_of.utcoffset() is None:
        raise ValueError("Supply an as-of time with a UTC offset.")
    groups = defaultdict(list)
    for row in rows:
        observed = datetime.fromisoformat(row["observed_utc"])
        if observed <= as_of:
            context = tuple(row[field] for field in CONTEXT_FIELDS)
            groups[context].append((observed, snapshot(row, as_of, observed)))
    results = []
    for context, group in sorted(groups.items()):
        ordered = sorted(group, key=lambda item: item[0], reverse=True)
        latest_time, latest = ordered[0]
        earlier = (row for observed, row in ordered if observed < latest_time)
        prior, assessment = comparison(latest, earlier)
        results.append({**dict(zip(CONTEXT_FIELDS, context)), "latest": latest, "prior": prior, "assessment": assessment})
    return results


def format_snapshot(row):
    def value(name):
        return "unavailable" if row[name] is None else str(row[name])

    share = "unavailable" if row["share_pct"] is None else f'{row["share_pct"]:g}%'
    if row["share_pct"] is None and row["native_percent"] is not None:
        share += f' (native display {row["native_percent"]:g}%)'
    approximate = "~" if row["approximate_observation_time"] else ""
    return (f'count {value("source_count")} / total {value("total")} {row["denominator_unit"]}, share {share}'
            f' | {row["window"]} · {row["traffic_scope"]} | {approximate}{row["observed_utc"]} ({row["age_hours"]:g} h ago)')


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--as-of", type=instant, help="Only observations at or before this timestamp with UTC offset")
    cli.add_argument("--format", choices=("text", "json"), default="text")
    args = cli.parse_args()
    as_of = datetime.fromisoformat(args.as_of) if args.as_of else datetime.now(timezone.utc).replace(microsecond=0)
    platforms = {}
    for platform in ("youtube", "instagram"):
        report = local_report(platform)
        platforms[platform] = {"account": report["account"], "receipt": report["receipt"],
                               "metrics": summarize(report["observations"], as_of)}
    if args.format == "json":
        print(json.dumps({"as_of_utc": as_of.isoformat(), "platforms": platforms}, indent=2))
        return
    print(f"Discovery review as of {as_of.isoformat()}")
    for platform, data in platforms.items():
        display_name = {"youtube": "YouTube", "instagram": "Instagram"}[platform]
        print(f'\n{display_name} · {data["receipt"]["permalink"]}')
        if not data["metrics"]:
            print("No recorded observations through this time.")
        for entry in data["metrics"]:
            print(f'{entry["metric"]} | {format_snapshot(entry["latest"])}')
            if entry["prior"]:
                print("  Previous | " + format_snapshot(entry["prior"]))
            print("  " + entry["assessment"])


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, sqlite3.Error, KeyError) as exc:
        raise SystemExit(str(exc))
