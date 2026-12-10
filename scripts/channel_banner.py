"""Check or apply this channel's YouTube banner with the existing publisher consent."""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

from publish import ROOT, require


def inspect_image(path):
    require(0 < path.stat().st_size <= 6 * 1024 * 1024, "Banner must be at most 6 MiB.")
    data = path.read_bytes()
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "stream=width,height,codec_name",
         "-of", "json", "pipe:0"], input=data, capture_output=True, check=True)
    streams = json.loads(result.stdout).get("streams", [])
    require(len(streams) == 1, "Expected one JPEG or PNG image.")
    info = streams[0]
    mime = {"mjpeg": "image/jpeg", "png": "image/png"}.get(info["codec_name"])
    require(mime, "Use a JPEG or PNG.")
    width, height = info["width"], info["height"]
    require(width >= 2048 and height >= 1152 and 9 * width == 16 * height,
            "Use a 16:9 image of at least 2048 × 1152 pixels.")
    return data, {"width": width, "height": height, "bytes": len(data), "type": mime,
                  "sha256": hashlib.sha256(data).hexdigest()}


def apply_banner(data, mime):
    from publish_services import YOUTUBE, channel, http, ok

    account, headers = channel()
    uploaded = ok(http("POST", "https://youtube.googleapis.com/upload/youtube/v3/channelBanners/insert",
                       params={"uploadType": "media"}, headers={**headers, "Content-Type": mime},
                       data=data)).json()
    received_url = uploaded.get("url")
    require(isinstance(received_url, str) and received_url.startswith("https://"),
            "YouTube accepted the request but returned no usable image URL. Check Studio before retrying.")
    response = ok(http("GET", YOUTUBE + "/channels", headers=headers,
                       params={"part": "brandingSettings", "mine": "true"})).json()
    matching = [item for item in response.get("items", []) if item.get("id") == account["id"]]
    require(len(matching) == 1, "Could not reread the connected channel. Check the banner in Studio.")
    active = matching[0].get("brandingSettings", {}).get("image", {}).get("bannerExternalUrl")
    return {"channel_id": account["id"], "uploaded": True,
            "verified": active == received_url, "uploaded_url": received_url, "channel_url": active}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "apply"])
    parser.add_argument("--image", type=Path, default=ROOT / "brand" / "priya-yadav-banner.jpg")
    args = parser.parse_args()
    data, report = inspect_image(args.image)
    if args.action == "apply":
        report.update(apply_banner(data, report["type"]))
    print(json.dumps(report, indent=2))
    if report.get("verified") is False:
        sys.exit("Upload acknowledged. Verify the image in YouTube Studio before retrying.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        sys.exit(str(exc))
