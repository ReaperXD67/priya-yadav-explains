#!/usr/bin/env python3
"""Compare Instagram Reel views against each account's same-age median.

Adapted from Jake Schincariol's MIT-licensed ig-viral/swipe.py.
See ../instagram-agent-skill-LICENSE.txt.
"""
import argparse
import csv
import json
import re
import sys
from contextlib import nullcontext
from pathlib import Path


def number(value, field, line, *, allow_fraction=False):
    value = (value or "").strip()
    pattern = r"(?:[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+)"
    if allow_fraction:
        pattern += r"(?:\.[0-9]+)?"
    if not re.fullmatch(pattern, value):
        raise ValueError(f"Line {line}: {field} needs an exact nonnegative number.")
    raw = value.replace(",", "")
    return float(raw) if "." in raw else int(raw)


def compare(stream, age_hours):
    required = {"account", "age_hours", "views", "median", "hook"}
    reader = csv.DictReader(stream, delimiter="\t")
    missing = required.difference(reader.fieldnames or [])
    if missing:
        raise ValueError("Missing TSV columns: " + ", ".join(sorted(missing)))
    ranked, unranked = [], []
    excluded = 0
    for row in reader:
        if None in row:
            raise ValueError(f"Line {reader.line_num}: unexpected extra column.")
        hours = number(row["age_hours"], "age_hours", reader.line_num)
        if hours <= 0:
            raise ValueError(f"Line {reader.line_num}: age_hours must be positive.")
        if hours != age_hours:
            excluded += 1
            continue
        account = (row["account"] or "").strip()
        hook = (row["hook"] or "").strip()
        if not account or not hook:
            raise ValueError(f"Line {reader.line_num}: account and hook are required.")
        views = number(row["views"], "views", reader.line_num)
        median = (row["median"] or "").strip()
        median = number(median, "median", reader.line_num, allow_fraction=True) if median else None
        ratio = views / median if median else None
        item = dict(account=account, hook=hook, source=(row.get("source") or "").strip(),
                    views=views, median=median, ratio=ratio)
        if ratio is None:
            unranked.append(item)
        else:
            ranked.append(item)
    ranked.sort(key=lambda row: row["ratio"], reverse=True)
    return dict(age_hours=age_hours, ranked=ranked, unranked=unranked, other_age_rows=excluded)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="UTF-8 TSV file, or - for standard input.")
    parser.add_argument("--age-hours", type=int, required=True)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    if args.age_hours <= 0:
        parser.error("--age-hours must be positive.")
    try:
        stream = nullcontext(sys.stdin) if args.input == "-" else Path(args.input).open(
            encoding="utf-8-sig", newline=""
        )
        with stream as source:
            result = compare(source, args.age_hours)
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))

    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(f"Views at {args.age_hours} hours relative to the same account's median")
        for row in result["ranked"] + result["unranked"]:
            ratio = f'{row["ratio"]:.2f}x' if row["ratio"] is not None else "unranked"
            print(f'{ratio}\t{row["account"]}\t{row["views"]}\t{row["hook"]}')
        print(f'Rows outside this age window: {result["other_age_rows"]}')


if __name__ == "__main__":
    main()
