"""Keep the public watch page, episode receipt and crawler metadata aligned."""

import json
import unittest
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[1]
ROUTE = "/watch/lok-sabha-delimitation/"


class Page(HTMLParser):
    def __init__(self, relative_path):
        super().__init__()
        self.elements = {}
        self.in_schema = False
        self.schema = ""
        self.feed((ROOT / "site" / relative_path).read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.elements.setdefault(tag, []).append(attrs)
        if tag == "script":
            self.in_schema = attrs.get("type") == "application/ld+json"

    def handle_data(self, data):
        if self.in_schema:
            self.schema += data

    def handle_endtag(self, tag):
        if tag == "script":
            self.in_schema = False

    def links(self):
        return {a["href"] for a in self.elements["a"]}


class WatchPageTests(unittest.TestCase):
    def test_original_player_and_navigation(self):
        page = Page(ROUTE.strip("/") + "/index.html")
        post = json.loads((ROOT / "video/post.json").read_text(encoding="utf-8-sig"))
        receipts = json.loads((ROOT / "video/public-receipts.json").read_text(encoding="utf-8"))
        episode = receipts[post["sha256"]]
        youtube = episode["youtube"]
        schema = json.loads(page.schema)
        player, = page.elements["iframe"]
        self.assertEqual(player["src"], f"https://www.youtube-nocookie.com/embed/{youtube['remote_id']}")
        self.assertEqual(player["referrerpolicy"], "strict-origin-when-cross-origin")
        self.assertTrue(player["title"])
        self.assertNotIn("autoplay", player.get("allow", ""))
        self.assertEqual(player["src"], schema["embedUrl"])
        self.assertEqual(youtube["published_on"], schema["uploadDate"][:10])
        self.assertTrue({youtube["permalink"], episode["instagram"]["permalink"], "/#sources"} <= page.links())
        self.assertIn(ROUTE, Page("index.html").links())

    def test_canonical_and_sitemap_match_video_schema(self):
        page = Page(ROUTE.strip("/") + "/index.html")
        schema = json.loads(page.schema)
        canonical, = [link["href"] for link in page.elements["link"] if link.get("rel") == "canonical"]
        self.assertEqual(schema["url"], canonical)
        self.assertEqual(urlsplit(canonical).path, ROUTE)
        namespaces = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9",
                      "v": "http://www.google.com/schemas/sitemap-video/1.1"}
        sitemap = ET.parse(ROOT / "site/sitemap.xml")
        entries = [e for e in sitemap.findall("sm:url", namespaces)
                   if e.findtext("sm:loc", namespaces=namespaces) == canonical]
        entry, = entries
        for element, key in [("v:player_loc", "embedUrl"), ("v:thumbnail_loc", "thumbnailUrl"),
                             ("v:title", "name"), ("v:description", "description"), ("v:publication_date", "uploadDate")]:
            self.assertEqual(entry.findtext(f"v:video/{element}", namespaces=namespaces), schema[key])
