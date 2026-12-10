"""A manually published Short must remain protected when the machine's ledger is empty."""

import contextlib
import hashlib
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import publish


class PublicReceiptTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        directory = Path(temp.name)
        media = directory / "test.mp4"
        media.write_bytes(b"fixture")
        self.digest = hashlib.sha256(media.read_bytes()).hexdigest()
        self.receipt = {"account": "fixture-channel", "remote_id": "fixture0001",
                        "permalink": "https://www.youtube.com/shorts/fixture0001", "published_on": "2026-12-10"}
        self.manifest = directory / "post.json"
        self.manifest.write_text(json.dumps({"video": media.name, "sha256": self.digest,
            "youtube": {"title": "Test", "description": "Fixture", "made_for_kids": False},
            "instagram": {"caption": "Fixture"}}))
        self.public = directory / "public.json"
        self.public.write_text(json.dumps({self.digest: {"youtube": self.receipt}}))
        self.enterContext(patch.object(publish, "PUBLIC_RECEIPTS", self.public))
        self.enterContext(patch.dict(os.environ, {"PRIYA_STATE_DIR": str(directory / "private"), "PRIYA_VIDEO": str(media)}))
        self.enterContext(patch.dict(sys.modules, {"publish_services": None}))

    def run_cli(self, command, *flags):
        with patch.object(sys, "argv", ["publish.py", command, str(self.manifest), *flags]), contextlib.redirect_stdout(io.StringIO()) as out:
            publish.main()
            return json.loads(out.getvalue())

    def test_fresh_ledger_returns_only_published_platform_without_api(self):
        statuses = self.run_cli("status")
        self.assertEqual(statuses["youtube"]["remote_id"], self.receipt["remote_id"])
        self.assertEqual(statuses["instagram"], {"phase": "no local receipt"})
        self.assertEqual(self.run_cli("upload", "--platform", "youtube")["source"], "public receipt")
        with self.assertRaisesRegex(ValueError, "unresolved receipt"):
            self.run_cli("release", "--platform", "youtube", "--confirmed-absent")

    def test_existing_inflight_cannot_restart_a_published_file(self):
        with publish.ledger() as db:
            db.execute("INSERT INTO posts VALUES (?,?,?)", (self.digest, "youtube", '{"phase":"transferring"}'))
        self.assertEqual(self.run_cli("upload", "--platform", "youtube")["remote_id"], self.receipt["remote_id"])

    def test_conflicting_local_post_stops(self):
        with publish.ledger() as db:
            db.execute("INSERT INTO posts VALUES (?,?,?)", (self.digest, "youtube", '{"remote_id":"different01"}'))
        with self.assertRaisesRegex(ValueError, "receipts disagree"):
            self.run_cli("upload", "--platform", "youtube")

    def test_another_hash_has_no_receipt(self):
        with publish.ledger() as db:
            result = publish.saved(db, "f" * 64, "youtube", {self.digest: {"youtube": self.receipt}})
        self.assertEqual(result, {})

    def test_shared_reel_skips_upload_and_requires_matching_graph_id(self):
        reel = {"account_handle":"fixture", "shortcode":"ShortCode", "permalink":"https://www.instagram.com/fixture/reel/ShortCode/"}
        self.public.write_text(json.dumps({self.digest: {"instagram":reel}}))
        state = self.run_cli("upload", "--platform", "instagram")
        self.assertEqual(state["shortcode"], "ShortCode")
        self.assertNotIn("remote_id", state)
        with self.assertRaisesRegex(ValueError, "numeric Instagram Graph media ID"):
            self.run_cli("verify", "--platform", "instagram")
        with self.assertRaisesRegex(ValueError, "unresolved receipt"):
            self.run_cli("release", "--platform", "instagram", "--confirmed-absent")
        observed = {"account":"99", "remote_id":"1234", "permalink":"https://www.instagram.com/p/OtherCode/"}
        fake = SimpleNamespace(verify=lambda platform, post_id: observed)
        with patch.dict(sys.modules, {"publish_services":fake}):
            with self.assertRaisesRegex(ValueError, "another Reel"):
                self.run_cli("record", "--platform", "instagram", "--remote-id", "1234")
            observed["permalink"] = "https://www.instagram.com/reel/ShortCode/"
            recorded = self.run_cli("record", "--platform", "instagram", "--remote-id", "1234")
            self.assertEqual(recorded["remote_id"], "1234")
        self.assertEqual(self.run_cli("status")["instagram"]["shortcode"], "ShortCode")


if __name__ == "__main__":
    unittest.main()
