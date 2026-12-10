"""Store native per-post discovery observations in the owner's private SQLite directory."""

import argparse
import json
import math
import os
import sqlite3
import sys
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

from publish import PUBLIC_RECEIPTS, ROOT, private_dir

# Each name fixes both the numerator and the denominator; reach counts unique accounts.
METRICS = {
    "shorts-feed-views": ("youtube", "Shorts feed views", "views"),
    "youtube-search-views": ("youtube", "YouTube search views", "views"),
    "channel-page-views": ("youtube", "Channel pages views", "views"),
    "other-youtube-views": ("youtube", "Other traffic source views", "views"),
    "reels-tab-views": ("instagram", "Reels tab views", "views"),
    "explore-views": ("instagram", "Explore views", "views"),
    "nonfollower-views": ("instagram", "Non-follower views", "views"),
    "follower-views": ("instagram", "Follower views", "views"),
    "nonfollower-reach": ("instagram", "Non-followers reached", "accounts reached"),
}
WINDOWS = ("since-published", "first-24h", "first-7d", "last-48h", "last-60m", "not-shown")
SCOPES = ("organic-filtered", "unpromoted", "all-or-unknown", "paid")


def instant(value):
    moment = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if moment.utcoffset() is None:
        raise ValueError("Supply a time with UTC offset, for example 2026-12-10T18:30:00+05:30.")
    return moment.astimezone(timezone.utc).replace(microsecond=0).isoformat()


def episode_posts(manifest):
    digest = json.loads(manifest.read_text(encoding="utf-8-sig"))["sha256"]
    receipts = json.loads(PUBLIC_RECEIPTS.read_text(encoding="utf-8-sig")).get(digest, {})
    return {platform: receipt["permalink"] for platform, receipt in receipts.items() if receipt.get("permalink")}


def record(db, posts, args):
    platform, _, _ = METRICS[args.metric]
    if platform not in posts:
        raise ValueError(f"The manifest has no verified {platform} permalink.")
    now = datetime.now(timezone.utc)
    observed = args.observed_at or now.replace(microsecond=0).isoformat()
    if datetime.fromisoformat(observed) > now:
        raise ValueError("An observation cannot be in the future.")
    if args.published_at and args.published_at > observed:
        raise ValueError("Publication must precede the observation.")
    if args.published_at and args.window in ("first-24h", "first-7d"):
        hours = (datetime.fromisoformat(observed) - datetime.fromisoformat(args.published_at)).total_seconds() / 3600
        if hours < {"first-24h": 24, "first-7d": 168}[args.window]:
            raise ValueError("This fixed window has not yet elapsed. Record a since-published observation.")
    if args.total is not None and (args.total < 0 or args.unavailable or
                                   (args.count is not None and not 0 <= args.count <= args.total)):
        raise ValueError("Use a nonnegative total from the same visible report with its count or percentage.")
    if args.count is not None and args.count < 0:
        raise ValueError("A count cannot be negative.")
    if args.percent is not None and (not math.isfinite(args.percent) or not 0 <= args.percent <= 100):
        raise ValueError("A displayed percentage must be between 0 and 100.")
    if args.total == 0 and args.percent not in (None, 0):
        raise ValueError("A nonzero percentage cannot have a zero denominator.")
    key = (posts[platform], args.metric, args.window, args.traffic, observed)
    values = (args.published_at, args.count, args.total, args.percent, int(args.approximate_time))
    db.execute("BEGIN IMMEDIATE")
    existing = db.execute("SELECT published_at, source_count, total, native_percent, approximate_time FROM samples "
                          "WHERE post=? AND metric=? AND window=? AND traffic=? AND observed_at=?", key).fetchone()
    if existing == values:
        return
    if existing is not None and existing != values and not args.correct:
        raise ValueError("A different observation exists at that timestamp. Use --correct to replace it.")
    db.execute("INSERT OR REPLACE INTO samples VALUES (?,?,?,?,?,?,?,?,?,?)", (*key, *values))


def report(db, posts, args):
    rows = []
    for platform, post in posts.items():
        samples = db.execute("SELECT metric, window, traffic, observed_at, published_at, source_count, total, native_percent, approximate_time "
                             "FROM samples WHERE post=? ORDER BY observed_at, metric", (post,))
        for metric, window, traffic, observed, published, count, total, pct, approximate in samples:
            if (args.window and window != args.window) or (args.traffic and traffic != args.traffic):
                continue
            age = None
            if published:
                age = round((datetime.fromisoformat(observed) - datetime.fromisoformat(published)).total_seconds() / 3600, 2)
            observed_share = pct if pct is not None and total != 0 else (round(100 * count / total, 4) if total else None)
            rows.append({"platform":platform, "post":post, "metric":METRICS[metric][1], "denominator_unit":METRICS[metric][2],
                         "window":window, "traffic_scope":traffic, "observed_utc":observed, "post_age_hours":age,
                         "approximate_observation_time":bool(approximate),
                         "source_count":count, "total":total, "native_percent":pct, "share_pct":observed_share,
                         "share_basis":("native percentage" if pct is not None else "count / total") if observed_share is not None else None})
    return sorted(rows, key=lambda row: (row["observed_utc"], row["platform"], row["metric"]))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest="command", required=True)
    add = commands.add_parser("record")
    read = commands.add_parser("report")
    for cmd in (add, read):
        cmd.add_argument("--manifest", type=Path, default=ROOT / "video/post.json")
        cmd.add_argument("--window", choices=WINDOWS, required=cmd is add)
        cmd.add_argument("--traffic", choices=SCOPES, required=cmd is add)
    add.add_argument("metric", choices=METRICS)
    value = add.add_mutually_exclusive_group(required=True)
    value.add_argument("--count", type=int, help="Number attributed to the selected discovery source")
    value.add_argument("--percent", type=float, help="Native percentage as displayed, e.g. 22.7")
    value.add_argument("--unavailable", action="store_true", help="Metric was missing or suppressed")
    add.add_argument("--total", type=int, help="Optional denominator from exactly the same report")
    add.add_argument("--observed-at", type=instant, help="Observation time with offset; defaults to now")
    add.add_argument("--approximate-time", action="store_true", help="The observation time was estimated")
    add.add_argument("--published-at", type=instant, help="Exact native publication time, when known")
    add.add_argument("--correct", action="store_true", help="Replace a conflicting entry with the same key")
    args = cli.parse_args()
    posts = episode_posts(args.manifest)
    path = private_dir() / "discovery.sqlite"
    if args.command == "report" and not path.exists():
        print("[]")
        return
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS samples (post TEXT, metric TEXT, window TEXT, traffic TEXT, observed_at TEXT,"
                   " published_at TEXT, source_count INTEGER, total INTEGER, native_percent REAL, approximate_time INTEGER DEFAULT 0,"
                   " PRIMARY KEY(post,metric,window,traffic,observed_at))")
        if args.command == "record":
            record(db, posts, args)
            print("Observation saved in the private discovery ledger.")
        else:
            print(json.dumps(report(db, posts, args), indent=2))


if __name__ == "__main__":
    os.umask(0o077)
    try:
        main()
    except (ValueError, KeyError, OSError, sqlite3.Error, OverflowError) as exc:
        sys.exit(str(exc))
