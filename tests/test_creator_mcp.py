"""Verify the project's real stdio server using synthetic private state."""

import asyncio
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))
HAS_SDK = importlib.util.find_spec("mcp") is not None
RECEIPTS = json.loads((ROOT / "video/public-receipts.json").read_text(encoding="utf-8"))
DIGEST = json.loads((ROOT / "video/post.json").read_text(encoding="utf-8"))["sha256"]
EPISODE = RECEIPTS[DIGEST]


@unittest.skipUnless(HAS_SDK, "Run with the private MCP environment for stdio checks")
class CreatorMcpWireTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.state = Path(temp.name) / "state"
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("PRIYA_")}
        self.env.update(PRIYA_STATE_DIR=str(self.state), PYTHONDONTWRITEBYTECODE="1")
        project = tomllib.loads((ROOT / ".codex/config.toml").read_text(encoding="utf-8"))
        config = project["mcp_servers"]["priya_creator"]
        self.process = await asyncio.create_subprocess_exec(
            config["command"], *config.get("args", []), cwd=ROOT, env=self.env,
            stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.DEVNULL,
        )
        self.addAsyncCleanup(self.close_server)
        self.request_id = 0

    async def close_server(self):
        self.process.stdin.close()
        try:
            await asyncio.wait_for(self.process.wait(), timeout=5)
        except asyncio.TimeoutError:
            self.process.kill()
            await self.process.wait()

    async def send(self, method, params, notification=False):
        message = {"jsonrpc": "2.0", "method": method, "params": params}
        if not notification:
            self.request_id += 1
            message["id"] = self.request_id
        self.process.stdin.write((json.dumps(message) + "\n").encode("utf-8"))
        await self.process.stdin.drain()
        if notification:
            return None
        async with asyncio.timeout(15):
            while True:
                line = await self.process.stdout.readline()
                self.assertTrue(line, "Configured MCP process closed stdout before replying")
                reply = json.loads(line)
                if "id" in reply:
                    self.assertEqual(reply["id"], self.request_id)
                    self.assertNotIn("error", reply)
                    return reply["result"]

    async def call(self, name, **arguments):
        result = await self.send("tools/call", {"name": name, "arguments": arguments})
        self.assertFalse(result.get("isError"), result.get("content"))
        return result.get("structuredContent") or json.loads(result["content"][0]["text"])

    async def test_negotiation_isolation_and_credentialless_calls(self):
        initialized = await self.send("initialize", {
            "protocolVersion": "2025-11-25", "clientInfo": {"name": "offline-test", "version": "1"},
            "capabilities": {},
        })
        self.assertIn("tools", initialized["capabilities"])
        self.assertEqual(initialized["protocolVersion"], "2025-11-25")
        await self.send("notifications/initialized", {}, notification=True)
        listing = (await self.send("tools/list", {}))["tools"]
        tools = {item["name"]: item for item in listing}
        self.assertEqual(set(tools), {"youtube_report", "instagram_report", "youtube_live_metrics", "instagram_live_metrics"})
        self.assertNotIn("media_id", tools["instagram_live_metrics"]["inputSchema"].get("required", []))
        for item in listing:
            self.assertTrue(item["annotations"]["readOnlyHint"])
        for platform in ("youtube", "instagram"):
            empty = await self.call(platform + "_report")
            self.assertEqual(empty["platform"], platform)
            self.assertEqual(empty["status"], "no_observations")
            self.assertEqual(empty["observations"], [])
            self.assertEqual(empty["receipt"]["permalink"], EPISODE[platform]["permalink"])
        for name, arguments in (
            ("youtube_live_metrics", {"start_date": "2026-12-10", "end_date": "2026-12-10"}),
            ("instagram_live_metrics", {"media_id": "1234"}),
        ):
            result = await self.call(name, **arguments)
            self.assertEqual(result["status"], "authorization_required")
        self.assertFalse(self.state.exists(), "Read-only MCP created private state on an empty installation")

        for metric in ("shorts-feed-views", "nonfollower-views"):
            await asyncio.to_thread(subprocess.run, [sys.executable, str(SCRIPTS / "discovery.py"), "record",
                                    metric, "--count", "3", "--total", "8", "--window", "not-shown",
                                    "--traffic", "all-or-unknown", "--observed-at", "2026-12-10T00:00:00Z",
                                    "--approximate-time"], cwd=ROOT, env=self.env, check=True, capture_output=True)
        ledger = self.state / "discovery.sqlite"
        before = ledger.read_bytes()
        for platform in ("youtube", "instagram"):
            report = await self.call(platform + "_report")
            self.assertEqual(report["status"], "observed")
            self.assertTrue(report["source"])
            self.assertEqual(len(report["observations"]), 1)
            row = report["observations"][0]
            self.assertEqual((row["platform"], row["post"]), (platform, EPISODE[platform]["permalink"]))
            self.assertEqual((row["window"], row["traffic_scope"]), ("not-shown", "all-or-unknown"))
            self.assertEqual((row["source_count"], row["total"], row["share_pct"]), (3, 8, 37.5))
            self.assertTrue(row["approximate_observation_time"])
            self.assertEqual(report["latest_observed_utc"], row["observed_utc"])
        self.assertEqual(before, ledger.read_bytes(), "Reporting changed the discovery ledger")


@unittest.skipUnless(HAS_SDK, "Run with the private MCP environment for identity checks")
class CreatorMcpIdentityTests(unittest.TestCase):
    def test_wrappers_stop_before_network_for_a_conflicting_account(self):
        import creator_mcp

        with patch.dict(os.environ, {"PRIYA_YOUTUBE_CHANNEL_ID": "wrong-channel", "PRIYA_IG_USERNAME": "wrong_creator",
                                     "PRIYA_IG_ACCOUNT_ID": "11", "PRIYA_IG_INSIGHTS_TOKEN": "synthetic",
                                     "PRIYA_YT_ANALYTICS_TOKEN": "synthetic"}, clear=True), \
             patch.object(creator_mcp.analytics_fetch, "get") as get:
            with self.assertRaisesRegex(ValueError, "identity mismatch"):
                creator_mcp.youtube_live_metrics("2026-12-10", "2026-12-10")
            with self.assertRaisesRegex(ValueError, "identity mismatch"):
                creator_mcp.instagram_live_metrics("12")
            get.assert_not_called()

    def test_youtube_live_report_uses_receipted_video_and_requested_window(self):
        import creator_mcp

        channel = EPISODE["youtube"]["account"]
        video = EPISODE["youtube"]["remote_id"]
        names = ("day", "views", "engagedViews", "estimatedMinutesWatched", "averageViewDuration",
                 "averageViewPercentage", "shares")
        replies = [{"items": [{"id": channel}]}, {"items": [{"id": video, "snippet": {"channelId": channel}}]},
                   {"columnHeaders": [{"name": field} for field in names], "rows": [["2026-12-10", 20, 9, 15, 45, 70, 1]]}]
        with patch.dict(os.environ, {"PRIYA_YT_ANALYTICS_TOKEN": "synthetic-test-token"}, clear=True), \
             patch.object(creator_mcp.analytics_fetch, "get", side_effect=replies) as get:
            result = creator_mcp.youtube_live_metrics("2026-12-10", "2026-12-11")
        self.assertEqual(result["status"], "fetched")
        self.assertEqual(result["account"], channel)
        self.assertTrue(result["fetched_at_utc"])
        self.assertNotIn("synthetic-test-token", json.dumps(result))
        self.assertEqual(result["rows"][0]["video_id"], video)
        self.assertEqual(result["rows"][0]["watch_hours"], 0.25)
        self.assertEqual(get.call_args.kwargs["filters"], "video==" + video)
        self.assertEqual((get.call_args.kwargs["startDate"], get.call_args.kwargs["endDate"]),
                         ("2026-12-10", "2026-12-11"))

    def test_instagram_live_report_resolves_numeric_id_and_keeps_unknown_metrics(self):
        import creator_mcp

        username = EPISODE["instagram"]["account_handle"]
        replies = [{"id": "11", "username": username},
                   {"id": "12", "owner": {"id": "11"}, "media_product_type": "REELS",
                    "permalink": EPISODE["instagram"]["permalink"]},
                   {"data": [{"name": "reach", "period": "lifetime", "values": [{"value": 0}]}]}]
        with patch.dict(os.environ, {"PRIYA_IG_ACCOUNT_ID": "11", "PRIYA_IG_INSIGHTS_TOKEN": "synthetic-test-token"},
                        clear=True), patch.object(creator_mcp.analytics_fetch, "get", side_effect=replies) as get:
            result = creator_mcp.instagram_live_metrics("12")
        self.assertEqual((result["status"], result["window"], result["account"]), ("fetched", "lifetime", username))
        self.assertTrue(result["fetched_at_utc"])
        self.assertNotIn("synthetic-test-token", json.dumps(result))
        self.assertEqual(result["rows"][0]["media_id"], "12")
        self.assertEqual(result["rows"][0]["reach"], 0)
        self.assertIsNone(result["rows"][0]["shares"])
        self.assertTrue(get.call_args.args[0].endswith("/12/insights"))

    def test_instagram_finds_verified_reel_on_a_later_page(self):
        import creator_mcp

        receipt = EPISODE["instagram"]
        owned = {"id": "12", "owner": {"id": "11"}, "media_product_type": "REELS", "permalink": receipt["permalink"]}
        replies = [{"id": "11", "username": receipt["account_handle"]},
                   {"data": [{**owned, "media_product_type": "FEED"}],
                    "paging": {"next": "https://example.invalid/next", "cursors": {"after": "second"}}},
                   {"data": [owned]}, owned, {"data": [{"name": "views", "period": "lifetime", "values": [{"value": 8}]}]}]
        with patch.dict(os.environ, {"PRIYA_IG_ACCOUNT_ID": "11", "PRIYA_IG_INSIGHTS_TOKEN": "synthetic"},
                        clear=True), patch.object(creator_mcp.analytics_fetch, "get", side_effect=replies) as get:
            result = creator_mcp.instagram_live_metrics()
        self.assertEqual(result["rows"][0]["media_id"], "12")
        self.assertEqual(result["rows"][0]["views"], 8)
        self.assertEqual(get.call_args_list[2].kwargs["after"], "second")
        self.assertTrue(all(call.args[0].startswith("https://graph.instagram.com/") for call in get.call_args_list))

    def test_instagram_media_search_is_bounded_when_the_verified_reel_is_absent(self):
        import creator_mcp

        pages = [{"data": [], "paging": {"next": "more", "cursors": {"after": str(i)}}} for i in range(5)]
        with patch.dict(os.environ, {"PRIYA_IG_ACCOUNT_ID": "11", "PRIYA_IG_INSIGHTS_TOKEN": "synthetic"}, clear=True), \
             patch.object(creator_mcp.analytics_fetch, "get",
                          side_effect=[{"id": "11", "username": EPISODE["instagram"]["account_handle"]}, *pages]) as get:
            with self.assertRaisesRegex(ValueError, "absent"):
                creator_mcp.instagram_live_metrics()
            self.assertEqual(get.call_count, 6)
            self.assertTrue(all(call.args[0].endswith("/11/media") for call in get.call_args_list[1:]))

    def test_receipt_rejects_another_account_or_conflicting_permalink(self):
        from creator_reports import validate_receipt

        for platform, field, value in (
            ("youtube", "account", "UC0000000000000000000000"),
            ("youtube", "permalink", "https://www.youtube.com/shorts/Other012345"),
            ("instagram", "account_handle", "anothercreator"),
            ("instagram", "permalink", "https://www.instagram.com/anothercreator/reel/OtherCode/"),
        ):
            with self.subTest(platform=platform, field=field), self.assertRaises(ValueError):
                validate_receipt(platform, {**EPISODE[platform], field: value})

    def test_same_instagram_owner_different_reel_stops_before_insights(self):
        import analytics_fetch

        config = {"PRIYA_IG_ACCOUNT_ID": "11", "PRIYA_IG_USERNAME": EPISODE["instagram"]["account_handle"],
                  "PRIYA_IG_INSIGHTS_TOKEN": "synthetic", "PRIYA_IG_LOGIN": "instagram"}
        replies = [{"id": "11", "username": config["PRIYA_IG_USERNAME"]},
                   {"id": "12", "owner": {"id": "11"}, "media_product_type": "REELS",
                    "permalink": "https://www.instagram.com/reel/OtherCode/"}]
        with patch.dict(os.environ, config, clear=True), patch.object(analytics_fetch, "get", side_effect=replies) as get:
            with self.assertRaises(ValueError):
                analytics_fetch.instagram("12", expected_shortcode=EPISODE["instagram"]["shortcode"])
            self.assertEqual(get.call_count, 2)


if __name__ == "__main__":
    unittest.main()
