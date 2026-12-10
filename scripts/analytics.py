"""Read YouTube Studio exports and Instagram Reel Insights CSVs without credentials."""

import argparse
import csv
import html
import json
import math
import re
import sys
import unicodedata
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path


def key(name):
    name = unicodedata.normalize("NFKC", name).strip().casefold().replace("_", " ")
    return " ".join(name.split())


ALIASES = {
    "id": ("Content", "Video ID", "video_id", "Post ID", "Media ID", "Instagram media ID", "कॉन्टेंट", "वीडियो आईडी"),
    "permalink": ("Permalink", "Post permalink", "Permanent link"),
    "title": ("Video title", "Title", "Description", "वीडियो का शीर्षक", "वीडियो का टाइटल"),
    "date": ("Date", "Day", "तारीख", "तारीख़", "दिनांक", "दिन"),
    "as_of": ("As of", "As of UTC"),
    "type": ("Post type", "Media product type", "Media type"),
    "views": ("Views", "व्यू", "व्यूज़", "व्यूज़", "Lifetime views"),
    "engaged_views": ("Engaged views", "engagedViews", "दिलचस्पी वाले व्यू", "एंगेज्ड व्यू"),
    "watch_hours": ("Watch time (hours)", "watch_hours", "देखने का समय (घंटे)", "देखने का कुल समय (घंटे)"),
    "avg_view_seconds": ("Average view duration", "Average view duration (seconds)", "avg_view_seconds",
                         "देखने में बिताया गया औसत समय"),
    "avg_viewed_pct": ("Average percentage viewed (%)", "Average percentage viewed", "avg_viewed_pct",
                       "देखे जाने का औसत प्रतिशत (%)"),
    "stayed_pct": ("Stayed to watch (%)", "Stayed to watch", "stayed_pct", "देखना जारी रखा (%)"),
    "reach": ("Reach", "Accounts reached", "Lifetime reach"),
    "saves": ("Saves", "Saved", "Lifetime saves"),
    "shares": ("Shares", "Lifetime shares", "शेयर"),
    "avg_watch_seconds": ("Average watch time (seconds)", "Average watch time (s)", "avg_watch_seconds"),
}
YT_FIELDS = ("views", "engaged_views", "watch_hours", "avg_view_seconds", "avg_viewed_pct", "stayed_pct", "shares")
IG_FIELDS = ("views", "reach", "saves", "shares", "avg_watch_seconds")
COUNTS = {"views", "engaged_views", "reach", "saves", "shares"}
MISSING = {"", "-", "–", "—", "n/a", "na", "null"}
TOTALS = {"total", "totals", "कुल", "कुल योग"}


def parse_date(value):
    try:
        return date.fromisoformat(value)
    except ValueError:
        for fmt in ("%b %d, %Y", "%B %d, %Y"):
            try:
                return datetime.strptime(value, fmt).date()
            except ValueError:
                pass
    raise ValueError(f"Unsupported date {value!r}. Use YYYY-MM-DD.")


def number(raw, field):
    value = raw.strip().casefold()
    if value in MISSING:
        return None
    if field in ("avg_view_seconds", "avg_watch_seconds") and ":" in value:
        if not re.fullmatch(r"(?:\d+:)?\d+:[0-5]\d(?:\.\d+)?", value):
            raise ValueError(f"Invalid duration {raw!r}")
        parts = value.split(":")
        if len(parts) == 3 and int(parts[-2]) > 59:
            raise ValueError(f"Invalid duration {raw!r}")
        return sum(float(x) * 60**n for n, x in enumerate(reversed(parts)))
    value = value.removesuffix("%").strip() if field.endswith("_pct") else value
    if "," in value:
        if not re.fullmatch(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d{1,2}(?:,\d{2})+,\d{3}(?:\.\d+)?", value):
            raise ValueError(f"Ambiguous number {raw!r}. Use decimal points and ungrouped digits.")
        value = value.replace(",", "")
    val = float(value)
    if not math.isfinite(val) or val < 0 or (field in COUNTS and not val.is_integer()):
        raise ValueError(f"Invalid {field} value {raw!r}")
    if field == "stayed_pct" and val > 100:
        raise ValueError("Stayed-to-watch percentage exceeds 100.")
    return int(val) if field in COUNTS else val


def read_table(path, eligible):
    with path.open("rb") as raw:
        bom = raw.read(2)
    encoding = "utf-16" if bom in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig"
    with path.open(encoding=encoding, newline="") as source:
        sample = source.readline()
        if not sample:
            raise ValueError("CSV is empty.")
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
        except csv.Error:
            dialect = csv.excel
        source.seek(0)
        reader = csv.reader(source, dialect)
        headers = next(reader)
        aliases = {key(alias): field for field in eligible for alias in (*ALIASES[field], field)}
        mapped = [aliases.get(key(header)) for header in headers]
        used = [field for field in mapped if field]
        if len(used) != len(set(used)):
            raise ValueError("Multiple columns name the same field. Keep one column per metric.")
        if not (set(used) & (set(YT_FIELDS) | set(IG_FIELDS))):
            raise ValueError("No supported metrics in this table. Use a native table export or the documented headers.")
        for row in reader:
            if not any(cell.strip() for cell in row):
                continue
            if len(row) != len(mapped):
                raise ValueError(f"Unexpected number of cells in row {reader.line_num}.")
            yield reader.line_num, {field: value.strip() for field, value in zip(mapped, row) if field}


def collect(platform, path, start=None, end=None, as_of=None, video_id=None):
    youtube = platform == "youtube"
    if youtube and (not start or not end or start > end or as_of):
        raise ValueError("YouTube needs the inclusive --start and --end dates of the export.")
    if not youtube and (not as_of or start or end or video_id):
        raise ValueError("Instagram lifetime snapshots need only --as-of.")
    fields = YT_FIELDS if youtube else IG_FIELDS
    eligible = {"id", "title", *fields} | ({"date"} if youtube else {"permalink", "type", "as_of"})
    groups = defaultdict(list)
    seen = set()
    skipped_types = 0
    daily = None
    for line, row in read_table(path, eligible):
        if any(row.get(f, "").casefold() in TOTALS for f in ("id", "date")):
            continue
        if (not row.get("id") and row.get("title", "").casefold() in TOTALS):
            continue
        if not youtube and row.get("type") and row["type"].casefold() not in ("reel", "reels", "ig reel", "ig reels", "instagram reel"):
            skipped_types += 1
            continue
        try:
            if "as_of" in row and parse_date(row["as_of"]) != as_of:
                raise ValueError("Mixed or mismatched observation dates.")
            item = row.get("id") or row.get("permalink")
            daily = "date" in row
            day = parse_date(row["date"]) if daily else None
            if day and not start <= day <= end:
                continue
            if youtube and video_id and item and item != video_id:
                continue
            if not item:
                if youtube and daily and "id" not in row:
                    item = video_id or "Selected Studio view"
                else:
                    raise ValueError("Missing video/post ID. Export a Content or Date breakdown.")
            if (item, day) in seen:
                raise ValueError("Duplicate record for this post and date. Use one breakdown and one export window.")
            seen.add((item, day))
            values = {f: number(row.get(f, ""), f) for f in fields}
            groups[item].append((row.get("title") or "", day, values))
        except ValueError as exc:
            raise ValueError(f"Row {line}: {exc}") from exc
    if not groups:
        raise ValueError("No matching rows. Check post IDs, dates, post types and your export breakdown.")
    items = []
    for item, records in groups.items():
        values = [r[2] for r in records]
        result = {}
        for f in fields:
            series = [v[f] for v in values]
            if None in series:
                result[f] = None
            elif len(series) == 1:
                result[f] = series[0]
            elif f in COUNTS or f == "watch_hours":
                result[f] = sum(series)
            elif f in ("avg_view_seconds", "avg_viewed_pct") and all(v["engaged_views"] is not None for v in values):
                weights = [v["engaged_views"] for v in values]
                result[f] = sum(v * w for v, w in zip(series, weights)) / sum(weights) if sum(weights) else None
            else:
                result[f] = None
        if youtube:
            result["shares_per_1000_engaged_views"] = (
                result["shares"] * 1000 / result["engaged_views"]
                if result["shares"] is not None and result["engaged_views"] else None)
        else:
            for f in ("saves", "shares"):
                result[f + "_per_1000_reached"] = (
                    result[f] * 1000 / result["reach"] if result[f] is not None and result["reach"] else None)
        days = sorted(r[1] for r in records if r[1])
        items.append(dict(id=item, title=next((r[0] for r in records if r[0]), ""), rows=len(records),
                          first_observed_day=days[0].isoformat() if days else None,
                          last_observed_day=days[-1].isoformat() if days else None, **result))
    items.sort(key=lambda x: (x.get("views") is None, -(x.get("views") or 0), x["id"]))
    return {"platform": platform, "window": f"{start} through {end}" if youtube else f"Lifetime as of {as_of}",
            "basis": "observed daily rows" if daily else "per-post totals", "skipped_non_reel_rows": skipped_types, "posts": items}


def format_report(report):
    labels = {"views":"Views", "engaged_views":"Engaged views", "watch_hours":"Watch hours",
              "avg_view_seconds":"Avg view (s)", "avg_viewed_pct":"Avg viewed (%)", "stayed_pct":"Stayed (%)",
              "reach":"Reached", "saves":"Saves", "shares":"Shares", "avg_watch_seconds":"Avg watch (s)",
              "saves_per_1000_reached":"Saves / 1k reached", "shares_per_1000_reached":"Shares / 1k reached",
              "shares_per_1000_engaged_views":"Shares / 1k engaged views"}
    rows = report["posts"]
    fields = [f for f in labels if any(row.get(f) is not None for row in rows)]
    daily = report["basis"] == "observed daily rows"
    headings = ["Content", "Rows", *(["Observed dates"] if daily else []), *(labels[f] for f in fields)]
    output = [f"# {report['platform'].title()} performance", "", f"{report['window']} · {report['basis']}.", "",
              "| " + " | ".join(headings) + " |", "| " + " | ".join("---" for _ in headings) + " |"]
    for row in rows:
        name = html.escape(row["title"] or row["id"]).replace("|", "\\|")
        name = " ".join(name.split())
        cells = [name, str(row["rows"])]
        if daily:
            cells.append(f"{row['first_observed_day']} to {row['last_observed_day']}")
        for field in fields:
            n = row.get(field)
            cells.append(f"{n:,.2f}".rstrip("0").rstrip(".") if n is not None else "—")
        output.append("| " + " | ".join(cells) + " |")
    output.extend(["", "Rows are ordered by reported views. A dash means the metric was unavailable or its denominator was zero."])
    if report["skipped_non_reel_rows"]:
        output.append(f"Excluded {report['skipped_non_reel_rows']} rows with another post type.")
    return "\n".join(output) + "\n"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("platform", choices=("youtube", "instagram"))
    p.add_argument("csv", type=Path)
    for flag in ("start", "end", "as-of"):
        p.add_argument("--"+flag, type=parse_date)
    p.add_argument("--video-id", help="Filter or label a single-video YouTube report")
    p.add_argument("--format", choices=("markdown", "json"), default="markdown")
    p.add_argument("--output", type=Path, help="Create a new report file; default is standard output")
    args = p.parse_args()
    report = collect(args.platform, args.csv, args.start, args.end, args.as_of, args.video_id)
    result = (json.dumps(report, indent=2, ensure_ascii=False) + "\n" if args.format == "json" else format_report(report))
    if args.output:
        with args.output.open("x", encoding="utf-8") as stream:
            stream.write(result)
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        print(result, end="")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, csv.Error) as exc:
        sys.exit(str(exc))
