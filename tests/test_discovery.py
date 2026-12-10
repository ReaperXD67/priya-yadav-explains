"""Offline discovery snapshots use temporary, private data."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.env = {**os.environ, "PRIYA_STATE_DIR": self.directory.name}
        self.base = ["--window", "since-published", "--traffic", "organic-filtered",
                     "--observed-at", "2026-12-10T13:00:00+05:30"]

    def run_cmd(self, *args, ok=True):
        result = subprocess.run([sys.executable, "-BS", str(ROOT / "scripts/discovery.py"), *args],
                                cwd=ROOT, env=self.env, capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, ok, result.stderr)
        return result.stdout

    def test_exact_timing_scope_and_denominator(self):
        self.assertEqual(json.loads(self.run_cmd("report")), [])
        self.run_cmd("record", "shorts-feed-views", *self.base, "--count", "7", "--total", "20",
                     "--published-at", "2026-12-10T12:00:00+05:30")
        self.run_cmd("record", "nonfollower-reach", "--window", "not-shown", "--traffic", "all-or-unknown",
                     "--observed-at", "2026-12-10T08:00:00Z", "--approximate-time", "--percent", "37.5", "--total", "80")
        rows = json.loads(self.run_cmd("report"))
        self.assertEqual([r["denominator_unit"] for r in rows], ["views", "accounts reached"])
        self.assertEqual((rows[0]["share_pct"], rows[0]["post_age_hours"]), (35.0, 1))
        self.assertEqual(rows[0]["observed_utc"], "2026-12-10T07:30:00+00:00")
        self.assertEqual((rows[1]["source_count"], rows[1]["share_basis"]), (None, "native percentage"))
        self.assertEqual((rows[1]["approximate_observation_time"],rows[1]["window"],rows[1]["total"]), (True,"not-shown",80))
        self.assertEqual(json.loads(self.run_cmd("report", "--traffic", "organic-filtered")), rows[:1])

    def test_missing_zero_and_repeated_snapshot(self):
        self.run_cmd("record", "shorts-feed-views", *self.base, "--count", "0", "--total", "0")
        self.run_cmd("record", "shorts-feed-views", *self.base, "--count", "0", "--total", "0")
        self.run_cmd("record", "explore-views", *self.base, "--unavailable")
        before = json.loads(self.run_cmd("report"))
        self.assertEqual(len(before), 2)
        self.assertTrue(all(row["share_pct"] is None for row in before))
        self.assertEqual({r["platform"]:r["source_count"] for r in before}, {"youtube":0, "instagram":None})
        self.run_cmd("record", "shorts-feed-views", *self.base, "--count", "1", "--total", "2", ok=False)
        self.run_cmd("record", "shorts-feed-views", *self.base, "--count", "1", "--total", "2","--correct")
        yt = next(r for r in json.loads(self.run_cmd("report")) if r["platform"] == "youtube")
        self.assertEqual(yt["share_pct"], 50)

    def test_bad_scope_and_partial_fixed_windows(self):
        for extra in (["--percent","nan"], ["--count","40","--total","2"], ["--percent","10","--total","0"], ["--unavailable","--total","1"],
                      ["--percent","2","--observed-at","2026-12-09T12:00:00"],
                      ["--percent","25","--window","first-24h","--published-at","2026-12-10T06:00:00Z"]):
            with self.subTest(extra=extra):
                self.run_cmd("record", "shorts-feed-views", *self.base, *extra, ok=False)
        self.assertEqual(json.loads(self.run_cmd("report")), [])


if __name__ == "__main__":
    unittest.main()
