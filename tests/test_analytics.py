"""Synthetic fixtures are generated in temporary files, independent of any real channel."""

import os
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import analytics as reader

START = date(2026, 1, 1)
END = date(2026, 1, 3)


class AnalyticsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.csv = Path(self.temp.name) / "fixture.csv"

    def write(self, data, encoding="utf-8-sig"):
        self.csv.write_text(data, encoding=encoding)

    def test_daily_shorts_uses_engaged_weights_and_omits_missing_days(self):
        self.write("Date,Views,Engaged views,Average percentage viewed (%),Average view duration,Stayed to watch (%),Shares\n"
                   "Total,200,100,0,0,0,0\n2026-01-01,50,20,110,0:10,70,2\n2026-01-03,150,80,60,0:20,40,4\n"
                   "2026-01-04,200,100,0,0,0,0\n")
        row = reader.collect("youtube", self.csv, START, END, video_id="abc")["posts"][0]
        self.assertEqual((row["views"], row["engaged_views"], row["avg_viewed_pct"], row["avg_view_seconds"]),
                         (200, 100, 70, 18))
        self.assertEqual((row["rows"], row["first_observed_day"], row["shares_per_1000_engaged_views"]), (2,"2026-01-01",60))
        self.assertIsNone(row["stayed_pct"])

    def test_native_hindi_content_bom_quoted_count(self):
        self.write('कॉन्टेंट,वीडियो का शीर्षक,व्यू\nकुल,,2000\nabc,"संसद, आज","2,000"\n', "utf-16")
        report = reader.collect("youtube", self.csv, START, END)
        self.assertEqual(report["posts"][0]["views"], 2000)
        self.assertIn("संसद, आज", reader.format_report(report))

    def test_zero_denominator_missing_and_reel_filter(self):
        self.write("Post ID;Post type;Reach;Shares;Saves\n001;IG reel;0;0;\n002;IG carousel;20;1;2\n")
        report = reader.collect("instagram", self.csv, as_of=END)
        row = report["posts"][0]
        self.assertEqual(row["id"], "001")
        self.assertEqual(report["skipped_non_reel_rows"], 1)
        self.assertIsNone(row["shares_per_1000_reached"])
        self.assertIsNone(row["saves"])

    def test_mismatched_window_and_duplicate_lifetime_rejected(self):
        self.write("media_id,as_of,reach,shares\n1,2026-01-01,100,3\n")
        with self.assertRaisesRegex(ValueError, "observation dates"):
            reader.collect("instagram", self.csv, as_of=END)
        self.write("media_id,reach,shares\n1,100,3\n1,110,4\n")
        with self.assertRaisesRegex(ValueError,"Duplicate"):
            reader.collect("instagram", self.csv, as_of=END)

    def test_cli_end_to_end_hindi_and_counts(self):
        self.write("Post ID,Reach,Shares,Saves,Description\n001,500,5,3,लोकसभा\n")
        cmd = [sys.executable, str(SCRIPTS / "analytics.py"), "instagram", str(self.csv), "--as-of", str(END)]
        result = subprocess.run(cmd, capture_output=True, encoding="utf-8", check=True)
        self.assertIn("लोकसभा", result.stdout)
        self.assertIn("Shares / 1k reached", result.stdout)
        self.assertIn("10", result.stdout)

    def test_partial_metrics_and_duplicate_dates(self):
        self.write("Date,Views,Shares\n2026-01-01,50,2\n2026-01-02,40,\n")
        row = reader.collect("youtube", self.csv, START, END)["posts"][0]
        self.assertEqual(row["views"], 90)
        self.assertIsNone(row["shares"])
        self.write("Date,Views\n2026-01-01,50\n2026-01-01,50\n")
        with self.assertRaisesRegex(ValueError,"Duplicate"):
            reader.collect("youtube", self.csv, START, END)


class ApiTests(unittest.TestCase):
    def setUp(self):
        try:
            import analytics_fetch
        except ImportError:
            self.skipTest("Optional private publishing dependencies are needed for API adapter checks")
        self.api = analytics_fetch

    def test_youtube_owner_and_metrics(self):
        headers = "day views engagedViews estimatedMinutesWatched averageViewDuration averageViewPercentage shares".split()
        replies = [{"items":[{"id":"channel"}]},{"items":[{"snippet":{"channelId":"channel"}}]},
                   {"columnHeaders":[{"name":v} for v in headers],"rows":[["2026-01-01",200,100,30,18,60,4]]}]
        with patch.dict(os.environ, {"PRIYA_YOUTUBE_CHANNEL_ID":"channel", "PRIYA_YT_ANALYTICS_TOKEN":"test"}), \
             patch.object(self.api, "get", side_effect=replies) as get:
            row = self.api.youtube("01234567890", START, END)[0]
            self.assertEqual(row["watch_hours"],0.5)
            self.assertEqual(get.call_args.kwargs["filters"],"video==01234567890")

    def test_instagram_missing_is_not_zero(self):
        replies = [{"id":"11","username":"test"},{"owner":{"id":"11"},"media_product_type":"REELS"},
                   {"data":[{"name":"reach","period":"lifetime","values":[{"value":10}]}]}]
        cfg = {"PRIYA_IG_ACCOUNT_ID":"11","PRIYA_IG_USERNAME":"test","PRIYA_IG_INSIGHTS_TOKEN":"test"}
        with patch.dict(os.environ,cfg), patch.object(self.api, "get", side_effect=replies):
            row = self.api.instagram("12")[0]
            self.assertEqual(row["reach"],10)
            self.assertIsNone(row["shares"])

    def test_wrong_channel_stops_before_metrics(self):
        with patch.dict(os.environ, {"PRIYA_YOUTUBE_CHANNEL_ID":"expected","PRIYA_YT_ANALYTICS_TOKEN":"test"}), \
             patch.object(self.api, "get", return_value={"items":[{"id":"wrong"}]}) as get:
            with self.assertRaisesRegex(ValueError, "different channel"):
                self.api.youtube("01234567890", START, END)
            self.assertEqual(get.call_count, 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
