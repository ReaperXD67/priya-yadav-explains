"""Verified episode identities and read-only, dated observations shared by the CLI and MCP."""
import json
import os
import re
import sqlite3
from contextlib import closing
from datetime import date, datetime, timezone
from types import SimpleNamespace

import discovery
from publish import PUBLIC_RECEIPTS, ROOT, private_dir, require

CHANNEL = "UCKDsLvpSBpflea_DDS9EEDg"
HANDLE = "priyayadavexplains"


def validate_receipt(platform, receipt):
    if platform == "youtube":
        channel = os.getenv("PRIYA_YOUTUBE_CHANNEL_ID", CHANNEL)
        require(channel == CHANNEL and receipt.get("account") == CHANNEL, "YouTube channel identity mismatch.")
        video = receipt.get("remote_id")
        require(isinstance(video, str) and re.fullmatch(r"[A-Za-z0-9_-]{11}", video) and
                receipt.get("permalink") == f"https://www.youtube.com/shorts/{video}", "Invalid YouTube Short receipt.")
    elif platform == "instagram":
        username = os.getenv("PRIYA_IG_USERNAME", HANDLE).lstrip("@").casefold()
        require(username == HANDLE and receipt.get("account_handle") == HANDLE, "Instagram profile identity mismatch.")
        code = receipt.get("shortcode")
        require(isinstance(code, str) and re.fullmatch(r"[A-Za-z0-9_-]+", code) and
                receipt.get("permalink") == f"https://www.instagram.com/{HANDLE}/reel/{code}/", "Invalid Instagram Reel receipt.")
    else:
        raise ValueError("Unknown platform.")
    date.fromisoformat(receipt["published_on"])


def resolve_receipt(platform):
    manifest = json.loads((ROOT / "video/post.json").read_text(encoding="utf-8-sig"))
    receipt = json.loads(PUBLIC_RECEIPTS.read_text(encoding="utf-8-sig")).get(manifest["sha256"], {}).get(platform)
    require(isinstance(receipt, dict), "No verified receipt for the episode on this platform.")
    validate_receipt(platform, receipt)
    keys = ("account", "remote_id") if platform == "youtube" else ("account_handle", "shortcode")
    public = {key: receipt[key] for key in (*keys, "permalink", "published_on")}
    return {"platform": platform, "account": CHANNEL if platform == "youtube" else HANDLE,
            "receipt": public, "receipt_source": "video/public-receipts.json", "media_sha256": manifest["sha256"]}


def now_utc():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def local_report(platform):
    result = resolve_receipt(platform)
    state = private_dir(create=False)
    path = (state / "discovery.sqlite").resolve()
    require(path.parent == state, "The discovery database must be inside the private state directory.")
    rows = []
    if path.exists():
        with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
            rows = discovery.report(db, {platform: result["receipt"]["permalink"]}, SimpleNamespace(window=None, traffic=None))
    return {**result, "source":"Owner-recorded native Insights observations in the private discovery ledger",
            "status":"observed" if rows else "no_observations", "read_at_utc":now_utc(),
            "latest_observed_utc":rows[-1]["observed_utc"] if rows else None, "observations":rows,
            "freshness":"Historical snapshots. Each row retains its original time, reporting window and traffic scope."}
