"""A review compares like-for-like native observations using an explicit cutoff."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))
from channel_review import summarize


AS_OF = datetime(2026, 12, 10, 12, tzinfo=timezone.utc)


def sample(hour, count, **overrides):
    return {"platform": "youtube", "metric": "Shorts feed views", "post": "fixture",
            "denominator_unit": "views", "window": "since-published", "traffic_scope": "organic-filtered",
            "observed_utc": f"2026-12-10T{hour:02d}:00:00+00:00", "post_age_hours": None,
            "approximate_observation_time": False, "source_count": count, "total": None,
            "native_percent": None, "share_pct": None, "share_basis": None, **overrides}


class ChannelReviewTests(unittest.TestCase):
    def test_past_only_and_comparable_cumulative_counts(self):
        rows = [sample(1, 2), sample(2, 41, post="other-post"), sample(3, 20, denominator_unit="accounts reached"),
                sample(4, 7, traffic_scope="paid"), sample(5, 9, window="last-48h"),
                sample(6, 8, approximate_observation_time=True), sample(13, 900)]
        reports = summarize(rows[::-1], AS_OF)
        self.assertEqual(len(reports), 5)
        [report] = [entry for entry in reports if entry["prior"] is not None]
        self.assertEqual(report["latest"]["source_count"], 8)
        self.assertEqual(report["latest"]["age_hours"], 6)
        self.assertTrue(report["latest"]["approximate_observation_time"])
        self.assertEqual(report["prior"]["source_count"], 2)
        self.assertIn("+6", report["assessment"])
        with self.assertRaises(ValueError):
            summarize(rows, AS_OF.replace(tzinfo=None))

    def test_each_native_context_keeps_its_latest_reading_even_when_timestamps_match(self):
        rows = [sample(1, 2), sample(5, 6), sample(6, 3, window="last-60m"),
                sample(6, 4, traffic_scope="paid"), sample(6, 1, denominator_unit="accounts reached"),
                sample(6, 12, platform="instagram"), sample(6, 15, metric="Channel pages views"),
                sample(6, 11, post="other-post")]
        result = summarize(rows, AS_OF)
        self.assertEqual(summarize(rows[::-1], AS_OF), result)
        self.assertEqual(len(result), 7)
        keyed = {(r["platform"], r["post"], r["metric"], r["window"], r["traffic_scope"], r["denominator_unit"]): r
                 for r in result}
        lifetime = keyed[("youtube", "fixture", "Shorts feed views", "since-published", "organic-filtered", "views")]
        rolling = keyed[("youtube", "fixture", "Shorts feed views", "last-60m", "organic-filtered", "views")]
        self.assertEqual((lifetime["latest"]["source_count"], lifetime["prior"]["source_count"]), (6, 2))
        self.assertEqual(rolling["latest"]["source_count"], 3)
        self.assertIsNone(rolling["prior"])
        self.assertEqual(len([r for r in result if r["latest"]["age_hours"] == 6]), 6)

    def test_fixed_windows_are_revisions_and_rolling_or_unknown_contexts_stand_alone(self):
        for window in ("first-24h", "first-7d"):
            with self.subTest(window=window):
                [entry] = summarize([sample(6, 9, window=window), sample(8, 6, window=window)], AS_OF)
                self.assertEqual(entry["prior"]["source_count"], 9)
                self.assertIn("revision", entry["assessment"])
        for context in ({"window": "last-60m"}, {"window": "last-48h"}, {"window": "not-shown"},
                        {"traffic_scope": "all-or-unknown"}):
            with self.subTest(context=context):
                [entry] = summarize([sample(7, 1, **context), sample(8, 5, **context)], AS_OF)
                self.assertIsNone(entry["prior"])
                self.assertNotIn("+4", entry["assessment"])

    def test_native_unavailable_zero_and_distinct_share_populations(self):
        [unknown] = summarize([sample(1, 20), sample(2, None)], AS_OF)
        self.assertEqual(unknown["latest"]["availability"], "unavailable")
        self.assertIsNone(unknown["prior"])
        [zero] = summarize([sample(1, 20), sample(2, 0)], AS_OF)
        self.assertEqual(zero["latest"]["availability"], "observed")
        self.assertEqual(zero["latest"]["source_count"], 0)
        percentages = [sample(1, None, native_percent=30, share_pct=30, total=20),
                       sample(2, None, native_percent=60, share_pct=60, total=100)]
        [entry] = summarize(percentages, AS_OF)
        self.assertIn("cannot", entry["assessment"])
        self.assertNotIn("+30", entry["assessment"])

    def test_cli_reads_only_temporary_state_and_outputs_the_same_review_for_equivalent_cutoffs(self):
        with tempfile.TemporaryDirectory() as directory:
            state = Path(directory) / "private"
            env = {k: v for k, v in os.environ.items() if not k.startswith("PRIYA_")}
            env.update(PRIYA_STATE_DIR=str(state), PYTHONUTF8="1")

            def invoke(script, *arguments):
                return subprocess.run([sys.executable, "-BS", str(SCRIPTS / script), *arguments],
                                      cwd=ROOT, env=env, check=True, capture_output=True, encoding="utf-8").stdout

            initial = json.loads(invoke("channel_review.py", "--as-of", AS_OF.isoformat(), "--format", "json"))
            self.assertEqual(set(initial["platforms"]), {"youtube", "instagram"})
            self.assertTrue(all(p["metrics"] == [] and p["receipt"]["permalink"] for p in initial["platforms"].values()))
            self.assertFalse(state.exists())
            for time, value in (("01:00", "3"), ("13:00", "999")):
                invoke("discovery.py", "record", "nonfollower-views", "--window", "not-shown",
                       "--traffic", "all-or-unknown", "--count", value, "--observed-at", f"2020-01-01T{time}:00Z")
            invoke("discovery.py", "record", "nonfollower-views", "--window", "since-published",
                   "--traffic", "organic-filtered", "--count", "6", "--observed-at", "2020-01-01T01:00:00Z")
            raw = invoke("channel_review.py", "--format", "json", "--as-of", "2020-01-01T12:00:00Z")
            self.assertEqual(raw, invoke("channel_review.py", "--format", "json", "--as-of", "2020-01-01T17:30:00+05:30"))
            result = json.loads(raw)
            self.assertEqual(result["platforms"]["youtube"]["metrics"], [])
            metrics = result["platforms"]["instagram"]["metrics"]
            self.assertEqual(len(metrics), 2)
            by_window = {entry["window"]: entry for entry in metrics}
            entry = by_window["not-shown"]
            self.assertEqual(entry["latest"]["source_count"], 3)
            self.assertEqual(entry["latest"]["age_hours"], 11)
            self.assertEqual(by_window["since-published"]["latest"]["source_count"], 6)
            text = invoke("channel_review.py", "--as-of", "2020-01-01T12:00:00Z")
            self.assertIn("count 3", text)
            self.assertIn("count 6", text)
            self.assertNotIn("999", text)


if __name__ == "__main__":
    unittest.main()
