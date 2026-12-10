"""Check editorial rules for viewer-facing profiles, titles, descriptions and captions."""

import io
import json
import os
import re
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import publish


class PublicCopyTests(unittest.TestCase):
    def test_current_post_and_profile_copy(self):
        post = json.loads((ROOT / "video/post.json").read_text(encoding="utf-8-sig"))
        guide = (ROOT / "docs/channel.md").read_text(encoding="utf-8")
        for name in ("Instagram bio", "YouTube description", "English YouTube translation"):
            block = re.search(rf"^\*\*(?:Prepared|Published) {name}\*\*\n\n```text\n(.+?)\n```$", guide, flags=re.MULTILINE | re.DOTALL)
            self.assertIsNotNone(block, name)
            publish.check_public_copy(block[1])
        english = json.loads((ROOT / "video/localizations.en.json").read_text(encoding="utf-8-sig"))
        for value in (post["youtube"]["title"], post["youtube"]["description"], post["instagram"]["caption"],
                      english["title"], english["description"]):
            publish.check_public_copy(value)

    def test_personal_links_and_mentions(self):
        for text in ("github.com/ReaperXD67", "https://github.com/REAPERXD67/priya-yadav-explains/releases",
                     "https://raw.githubusercontent.com/%52eaperXD67/project/main/file", "@reaperxd67",
                     "https://reaperxd67.github.io"):
            with self.subTest(text=text), self.assertRaisesRegex(ValueError, "personal GitHub"):
                publish.check_public_copy(text)
        publish.check_public_copy("Sources: https://egazette.gov.in and https://github.com/example/open-data")
        publish.check_public_copy("https://www.youtube.com/@priyayadavexplains")

    def test_retired_branding_in_public_copy(self):
        devanagari_spellings = [f"हिंग{virama}लिश" for virama in ("्", "")]
        for label in ("#ＨＩＮＧＬＩＳＨ", "Hing-lish", "Hing%6Cish", *devanagari_spellings):
            with self.subTest(label=label), self.assertRaisesRegex(ValueError, "retired language label"):
                publish.check_public_copy(f"{label} explainers")
        publish.check_public_copy("Indian civics and geopolitics. Hindi and English subtitles available.")

    def test_manual_profile_and_upload_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            draft = Path(tmp) / "profile.txt"
            draft.write_text("https://github.com/reaperxd67", encoding="utf-8-sig")
            with patch.object(sys, "argv", ["publish.py", "check-copy", str(draft)]), self.assertRaisesRegex(ValueError, "personal GitHub"):
                publish.main()
            draft.write_text("Priya Yadav", encoding="utf-8")
            with patch.object(sys, "argv", ["publish.py", "check-copy", str(draft)]), redirect_stdout(io.StringIO()):
                publish.main()

    def test_public_caption_and_private_media_url_are_checked_independently(self):
        release = "https://github.com/ReaperXD67/priya-yadav-explains/releases/download/v1/foo.mp4"
        with tempfile.TemporaryDirectory() as tmp:
            manifest = Path(tmp) / "post.json"
            media = Path(tmp) / "fixture.mp4"
            media.write_bytes(b"fixture")
            doc = {"video": media.name, "youtube": {"title":"Test", "description":"Read the Gazette", "made_for_kids":False},
                   "instagram":{"caption":release}}
            manifest.write_text(json.dumps(doc), encoding="utf-8")
            with patch.dict(os.environ, {"PRIYA_VIDEO_URL":release, "PRIYA_VIDEO":str(media)}):
                for args in (("prepare",), ("upload", "--platform", "instagram")):
                    with self.subTest(args=args), patch.object(sys, "argv", ["publish.py",args[0],str(manifest),*args[1:]]):
                        with self.assertRaisesRegex(ValueError, "personal GitHub"):
                            publish.main()
                doc["instagram"]["caption"] = "Cite the original document."
                manifest.write_text(json.dumps(doc), encoding="utf-8")
                with patch.object(sys,"argv",["publish.py","prepare",str(manifest)]), patch.object(publish, "probe", return_value={}), redirect_stdout(io.StringIO()):
                    publish.main()


if __name__ == "__main__":
    unittest.main()
