"""Prepare a vertical MP4 and submit it to the owner's YouTube or Instagram account."""

import argparse
import hashlib
import json
import os
import re
import sqlite3
import subprocess
import sys
import unicodedata
from contextlib import closing, contextmanager
from fractions import Fraction
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
PLATFORMS = ("youtube", "instagram")
PUBLIC_RECEIPTS = ROOT / "video" / "public-receipts.json"
PROJECT_OWNER = re.compile(r"(?<![\w-])reaperxd67(?![\w-])", re.IGNORECASE)
RETIRED_LANGUAGE_LABEL = re.compile(r"(?<!\w)(?:hing[ -]?lish|हिंग्?लिश)(?!\w)", re.IGNORECASE)

# RFC 5646, section 2.1. Include irregular grandfathered tags separately.
LANGUAGE_TAG = re.compile(r"""
    (?:[a-z]{2,3}(?:-[a-z]{3}){0,3}|[a-z]{4,8})
    (?:-[a-z]{4})? (?:-(?:[a-z]{2}|[0-9]{3}))?
    (?P<variants>(?:-(?:[a-z0-9]{5,8}|[0-9][a-z0-9]{3}))*)
    (?P<extensions>(?:-[0-9a-wy-z](?:-[a-z0-9]{2,8})+)*)
    (?:-x(?:-[a-z0-9]{1,8})+)?
""", re.VERBOSE | re.ASCII | re.IGNORECASE)
IRREGULAR_TAGS = {
    "en-gb-oed", "i-ami", "i-bnn", "i-default", "i-enochian", "i-hak", "i-klingon",
    "i-lux", "i-mingo", "i-navajo", "i-pwn", "i-tao", "i-tay", "i-tsu",
    "sgn-be-fr", "sgn-be-nl", "sgn-ch-de",
}


def well_formed_language_tag(value):
    if not isinstance(value, str) or not value.isascii():
        return False
    tag = value.lower()
    if tag in IRREGULAR_TAGS or re.fullmatch(r"x(?:-[a-z0-9]{1,8})+", tag):
        return True
    match = LANGUAGE_TAG.fullmatch(tag)
    if not match:
        return False
    variants = match["variants"].split("-")[1:]
    extensions = [part for part in match["extensions"].split("-") if len(part) == 1]
    return len(variants) == len(set(variants)) and len(extensions) == len(set(extensions))


def require(value, message):
    if not value:
        raise ValueError(message)
    return value


def check_public_copy(text):
    normalized = unicodedata.normalize("NFKC", unquote(text))
    require(not PROJECT_OWNER.search(normalized),
            "Public copy contains the project owner's personal GitHub account. Use the original source or an official channel link.")
    require(not RETIRED_LANGUAGE_LABEL.search(normalized),
            "Remove the retired language label from public copy. Introduce the subject directly.")


def private_dir(*, create=True):
    base = Path(os.environ.get("LOCALAPPDATA") or (Path.home() / ".local" / "state"))
    path = Path(os.environ.get("PRIYA_STATE_DIR", base / "PriyaYadavPublishing")).resolve()
    require(not path.is_relative_to(ROOT), "Keep PRIYA_STATE_DIR outside the repository.")
    if create:
        path.mkdir(mode=0o700, parents=True, exist_ok=True)
    return path


def load_post(manifest):
    doc = json.loads(manifest.read_text(encoding="utf-8-sig"))
    path = (manifest.parent / os.environ.get("PRIYA_VIDEO", doc["video"])).resolve()
    require(path.is_file(), "Video missing. Place the export beside the manifest or set PRIYA_VIDEO.")
    yt, ig = doc["youtube"], doc["instagram"]
    for value, label, maximum in ((yt["title"], "Title", 100), (ig["caption"], "Caption", 2200)):
        require(isinstance(value, str) and value.strip() and len(value) <= maximum,
                f"{label} must be nonempty and at most {maximum} characters.")
    require(isinstance(yt["description"], str) and len(yt["description"].encode("utf-8")) <= 5000,
            "YouTube description exceeds 5,000 bytes or is invalid.")
    require(not any(c in yt["title"] + yt["description"] for c in "<>"),
            "YouTube title and description may not contain angle brackets.")
    require(type(yt["made_for_kids"]) is bool, "Set youtube.made_for_kids to true or false.")
    for field in ("audio_language", "metadata_language"):
        if field in yt:
            require(well_formed_language_tag(yt[field]),
                    f"youtube.{field} must be a well-formed BCP 47 language tag, such as hi or en-US.")
    for section, field in ((yt, "contains_synthetic_media"), (ig, "is_ai_generated")):
        if field in section:
            require(type(section[field]) is bool, f"{field} must be true or false.")
    if "thumb_offset_ms" in ig:
        require(type(ig["thumb_offset_ms"]) is int and ig["thumb_offset_ms"] >= 0,
                "instagram.thumb_offset_ms must be a nonnegative integer.")
    with path.open("rb") as source:
        digest = hashlib.file_digest(source, "sha256").hexdigest()
    if "sha256" in doc:
        require(doc["sha256"] == digest, "File differs from the manifest's SHA-256.")
    return doc, path, digest


def probe(path, thumb_offset_ms=0):
    result = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format",
                             "-of", "json", str(path)], capture_output=True, check=True)
    metadata = json.loads(result.stdout)
    streams = metadata["streams"]
    videos = [s for s in streams if s["codec_type"] == "video" and not s["disposition"]["attached_pic"]]
    audios = [s for s in streams if s["codec_type"] == "audio"]
    require(len(videos) == len(audios) == 1, "Expected one video stream and one audio stream.")
    v, a = videos[0], audios[0]
    duration = float(metadata["format"]["duration"])
    fps = float(Fraction(v["avg_frame_rate"]))
    require("mp4" in metadata["format"]["format_name"].split(",") and path.suffix.lower() == ".mp4",
            "Export as MP4.")
    require(v["codec_name"] == "h264" and a["codec_name"] == "aac",
            "Use H.264 video and AAC audio for this cross-platform workflow.")
    require(0 < v["width"] <= v["height"] and v["width"] <= 1920,
            "Use square or vertical frames, up to 1920 pixels wide.")
    require(3 <= duration <= 180 and 23 <= fps <= 60.001,
            "Use 3–180 seconds at 23–60 fps for this workflow.")
    require(thumb_offset_ms < duration * 1000, "Instagram thumbnail time falls outside the video.")
    require(path.stat().st_size <= 1_000_000_000, "Export a file smaller than 1 GB.")
    return {"width": v["width"], "height": v["height"], "seconds": duration, "fps": round(fps, 3),
            "video_codec": v["codec_name"], "audio_codec": a["codec_name"], "bytes": path.stat().st_size}


@contextmanager
def ledger():
    home = private_dir()
    # A separate SQLite transaction acts as a cross-process mutex. OS process exit releases it.
    with closing(sqlite3.connect(home / "writer.lock.sqlite", timeout=1)) as lock:
        try:
            lock.execute("BEGIN EXCLUSIVE")
        except sqlite3.OperationalError as exc:
            raise ValueError("Another publisher holds the local ledger. Retry when it finishes.") from exc
        with closing(sqlite3.connect(home / "receipts.sqlite", isolation_level=None)) as db:
            db.execute("CREATE TABLE IF NOT EXISTS posts (hash TEXT, platform TEXT, data TEXT NOT NULL,"
                       " PRIMARY KEY(hash,platform))")
            yield db


def reel_shortcode(permalink):
    url = urlsplit(permalink)
    if url.scheme != "https" or url.netloc not in {"instagram.com", "www.instagram.com"}:
        return None
    match = re.fullmatch(r"/(?:[A-Za-z0-9_.]+/)?(?:reel|p)/([A-Za-z0-9_-]+)/?", url.path)
    return match[1] if match else None


def saved(db, digest, platform, public_receipts):
    row = db.execute("SELECT data FROM posts WHERE hash=? AND platform=?", (digest, platform)).fetchone()
    local = json.loads(row[0]) if row else {}
    receipt = public_receipts.get(digest, {}).get(platform)
    if receipt is None:
        return local
    if platform == "instagram" and receipt.get("shortcode"):
        shortcode = receipt["shortcode"]
        require(receipt.get("account_handle") and reel_shortcode(receipt.get("permalink", "")) == shortcode,
                "Invalid Reel receipt. Check its public account, shortcode and permalink.")
        # A Reel shared in-app has a public shortcode. Only Meta can supply its Graph media ID.
        if local.get("remote_id") and local.get("permalink"):
            require(reel_shortcode(local["permalink"]) == shortcode,
                    "Private and public receipts disagree about the Reel permalink.")
            return {**receipt, **local}
        return {**receipt, "phase": "published", "source": "public receipt"}
    require(receipt.get("remote_id") and receipt.get("account") and receipt.get("permalink"),
            "Incomplete public receipt. Check video/public-receipts.json before publishing.")
    if local.get("remote_id"):
        require(local["remote_id"] == receipt["remote_id"] and local.get("account", receipt["account"]) == receipt["account"],
                "Private and public receipts disagree. Check the account and post IDs before continuing.")
        return {**receipt, **local}
    return {**receipt, "phase": "published", "source": "public receipt"}


def summary(state):
    return {k: v for k, v in state.items() if k in
            {"phase", "account", "account_handle", "remote_id", "shortcode", "privacy", "upload_status",
             "permalink", "container", "published_on", "source"}}


def show(data):
    print(json.dumps(data, indent=2, ensure_ascii=True))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("command", choices=("prepare", "status", "upload", "verify", "record", "release", "check-copy"))
    cli.add_argument("manifest", type=Path, help="Episode manifest, or a UTF-8 public-copy draft for check-copy")
    cli.add_argument("--platform", choices=PLATFORMS)
    cli.add_argument("--remote-id", help="Existing post ID for record")
    cli.add_argument("--confirmed-absent", action="store_true", help="For release after native verification")
    args = cli.parse_args()
    if args.command == "check-copy":
        check_public_copy(args.manifest.read_text(encoding="utf-8-sig"))
        print("Public-copy check passed.")
        return
    doc, path, digest = load_post(args.manifest)
    if args.command in ("prepare", "upload"):
        if args.command == "prepare" or args.platform == "youtube":
            check_public_copy(doc["youtube"]["title"] + "\n" + doc["youtube"]["description"])
        if args.command == "prepare" or args.platform == "instagram":
            check_public_copy(doc["instagram"]["caption"])
    if args.command == "prepare":
        show({"sha256": digest, **probe(path, doc["instagram"].get("thumb_offset_ms", 0)), "title": doc["youtube"]["title"],
              **{k: doc["youtube"][k] for k in ("audio_language", "metadata_language") if k in doc["youtube"]},
              "description_bytes": len(doc["youtube"]["description"].encode()),
              "caption_characters": len(doc["instagram"]["caption"])})
        return
    if args.command != "status":
        require(args.platform, "Choose --platform youtube or instagram.")
    public_receipts = json.loads(PUBLIC_RECEIPTS.read_text(encoding="utf-8-sig"))
    with ledger() as db:
        if args.command == "status":
            show({p: summary(saved(db, digest, p, public_receipts)) or {"phase": "no local receipt"} for p in PLATFORMS})
            return
        platform = args.platform
        state = saved(db, digest, platform, public_receipts)

        def save(**updates):
            state.update(updates)
            db.execute("INSERT OR REPLACE INTO posts VALUES (?,?,?)",
                       (digest, platform, json.dumps(state)))

        if args.command == "release":
            require(state and args.confirmed_absent and not (state.get("remote_id") or state.get("shortcode")),
                    "Release requires an unresolved receipt and --confirmed-absent after checking the platform.")
            db.execute("DELETE FROM posts WHERE hash=? AND platform=?", (digest, platform))
            show({"phase": "released"})
            return
        if args.command == "upload" and (state.get("remote_id") or state.get("shortcode")):
            show(summary(state))
            return
        if args.command == "verify" and state.get("shortcode") and not state.get("remote_id"):
            raise ValueError("This Reel has a public receipt. Use record --remote-id with its numeric Instagram Graph media ID to enable API verification.")
        import publish_services as api
        if args.command in ("record", "verify"):
            post_id = args.remote_id if args.command == "record" else state.get("remote_id")
            require(post_id, "Provide the existing post ID for record, or record the post first for verify.")
            require(not state.get("remote_id") or post_id == state["remote_id"],
                    "This file already has a different recorded post.")
            observed = api.verify(platform, post_id)
            if state.get("shortcode"):
                require(reel_shortcode(observed.get("permalink", "")) == state["shortcode"],
                        "The supplied Graph media ID resolves to another Reel.")
            save(phase="recorded", **observed)
        else:
            probe(path, doc["instagram"].get("thumb_offset_ms", 0))
            method = api.upload_youtube if platform == "youtube" else api.upload_instagram
            key = hashlib.sha256(json.dumps(doc[platform], sort_keys=True).encode()).hexdigest()
            require(state.get("metadata_hash", key) == key, "Restore the original metadata for this in-flight post.")
            method(path, doc[platform], digest, state, lambda **updates: save(metadata_hash=key, **updates))
        show(summary(state))


if __name__ == "__main__":
    os.umask(0o077)
    try:
        main()
    except ModuleNotFoundError as exc:
        sys.exit(f"Missing {exc.name}. Install requirements-publish.txt in the publishing environment.")
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError, sqlite3.Error) as exc:
        sys.exit(str(exc))
