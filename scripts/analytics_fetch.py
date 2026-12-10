"""Fetch owner-authorized, read-only per-video insights into a private CSV."""

import argparse
import csv
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

from analytics import parse_date
from publish import ROOT, private_dir, reel_shortcode, require
from publish_services import YOUTUBE, env, http, ok


def get(url, headers, **params):
    return ok(http("GET", url, headers=headers, params=params)).json()


def youtube_token(connect):
    # A short-lived access token is held only in memory. Unattended callers can supply it privately.
    if not connect:
        return env("PRIYA_YT_ANALYTICS_TOKEN")
    from google_auth_oauthlib.flow import InstalledAppFlow
    from oauthlib.oauth2 import OAuth2Error
    client = Path(os.getenv("PRIYA_YOUTUBE_CLIENT", private_dir() / "desktop-client.json")).resolve()
    require(client.is_file() and not client.is_relative_to(ROOT),
            "Set PRIYA_YOUTUBE_CLIENT to the private Google Desktop OAuth client JSON.")
    scopes = ["https://www.googleapis.com/auth/yt-analytics.readonly", "https://www.googleapis.com/auth/youtube.readonly"]
    flow = InstalledAppFlow.from_client_secrets_file(str(client), scopes, autogenerate_code_verifier=True)
    try:
        creds = flow.run_local_server(host="127.0.0.1", port=0, timeout_seconds=300, open_browser=False,
                                      authorization_prompt_message="Open this Google consent URL in your chosen browser: {url}",
                                      prompt="select_account", access_type="online")
    except OAuth2Error as exc:
        raise ValueError("Google read-only consent failed or was declined.") from exc
    return creds.token


def youtube(post, start, end, connect=False, expected_channel=None):
    require(re.fullmatch(r"[A-Za-z0-9_-]{11}", post), "Supply the 11-character YouTube video ID.")
    require(start <= end, "End date must be on or after start date.")
    expected = expected_channel or env("PRIYA_YOUTUBE_CHANNEL_ID")
    headers = {"Authorization": "Bearer " + youtube_token(connect)}
    channels = get(YOUTUBE + "/channels", headers, part="id", mine="true").get("items", [])
    require([c["id"] for c in channels] == [expected], "The token is connected to a different channel.")
    videos = get(YOUTUBE + "/videos", headers, part="snippet", id=post).get("items", [])
    require(videos and videos[0]["snippet"]["channelId"] == expected, "Video is missing or belongs to another channel.")
    if expected_channel:
        require(len(videos) == 1 and videos[0].get("id") == post, "The video ID does not match the verified Short.")
    metrics = "views,engagedViews,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,shares"
    params = dict(ids="channel==MINE", startDate=start.isoformat(), endDate=end.isoformat(), dimensions="day",
                  filters="video==" + post, metrics=metrics, sort="day", maxResults=200)
    rows = []
    while True:
        data = get("https://youtubeanalytics.googleapis.com/v2/reports", headers, startIndex=len(rows) + 1, **params)
        page = data.get("rows", [])
        cols = [c["name"] for c in data.get("columnHeaders", [])]
        if page:
            require({"day", *metrics.split(",")} <= set(cols), "Google returned an unexpected report schema.")
        for raw in page:
            entry = dict(zip(cols, raw, strict=True))
            rows.append({"video_id":post, "date":entry["day"], "views":entry["views"], "engaged_views":entry["engagedViews"],
                         "watch_hours":entry["estimatedMinutesWatched"] / 60, "avg_view_seconds":entry["averageViewDuration"],
                         "avg_viewed_pct":entry["averageViewPercentage"], "shares":entry["shares"]})
        if len(page) < params["maxResults"]:
            break
    require(rows, "The API returned no data for this video and window. Check dates and reporting lag.")
    return rows


def find_reel(base, account, headers, shortcode):
    cursor = {}
    for _ in range(5):
        page = get(base + account + "/media", headers, fields="id,permalink,media_product_type", limit=50, **cursor)
        for media in page.get("data", []):
            if media.get("media_product_type") == "REELS" and reel_shortcode(media.get("permalink") or "") == shortcode:
                media_id = str(media.get("id", ""))
                require(re.fullmatch(r"[0-9]+", media_id), "Meta returned an invalid media ID.")
                return media_id
        paging = page.get("paging", {})
        after = paging.get("cursors", {}).get("after")
        if not paging.get("next") or not after or cursor.get("after") == after:
            break
        cursor = {"after": after}
    raise ValueError("The verified Reel was absent from the recent media pages. Supply its Graph media ID.")


def instagram(post, expected_shortcode=None, expected_username=None):
    require((post is None and expected_shortcode) or (isinstance(post, str) and re.fullmatch(r"[0-9]+", post)),
            "Supply the Reel's numeric media ID.")
    account = env("PRIYA_IG_ACCOUNT_ID")
    version = os.getenv("PRIYA_IG_VERSION", "v27.0")
    mode = os.getenv("PRIYA_IG_LOGIN", "instagram")
    require(re.fullmatch(r"[0-9]+", account) and re.fullmatch(r"v\d+\.\d+", version) and mode in ("instagram", "facebook"),
            "Invalid Instagram API configuration.")
    headers = {"Authorization": "Bearer " + env("PRIYA_IG_INSIGHTS_TOKEN")}
    base = f"https://graph.{mode}.com/{version}/"
    profile = get(base + account, headers, fields="id,username")
    username = expected_username or env("PRIYA_IG_USERNAME")
    require(str(profile.get("id")) == account and str(profile.get("username", "")).casefold() ==
            username.lstrip("@").casefold(), "Instagram account differs from the configured profile.")
    if post is None:
        post = find_reel(base, account, headers, expected_shortcode)
    fields = "id,owner,media_product_type" + (",permalink" if expected_shortcode else "")
    media = get(base + post, headers, fields=fields)
    require(str(media.get("owner", {}).get("id")) == account and media.get("media_product_type") == "REELS",
            "This media is not a Reel owned by the configured account.")
    if expected_shortcode:
        require(str(media.get("id")) == post and reel_shortcode(media.get("permalink") or "") == expected_shortcode,
                "The Graph media ID or permalink does not match the verified Reel.")
    wanted = {"views":"views", "reach":"reach", "shares":"shares", "saved":"saves"}
    result = get(base + post + "/insights", headers, metric=",".join(wanted))
    metrics = {}
    for item in result.get("data", []):
        if item.get("name") not in wanted or item.get("period") != "lifetime":
            continue
        values = item.get("values", [])
        if len(values) == 1:
            metrics[wanted[item["name"]]] = values[0].get("value")
    require(any(isinstance(v, (int,float)) for v in metrics.values()), "Meta returned no lifetime metrics for this Reel.")
    return [{"media_id":post, "as_of":datetime.now(timezone.utc).date().isoformat(),
             **{v:metrics.get(v) for v in wanted.values()}}]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    modes = p.add_subparsers(dest="platform", required=True)
    yt = modes.add_parser("youtube")
    ig = modes.add_parser("instagram")
    for cmd in (yt, ig):
        cmd.add_argument("post_id")
        cmd.add_argument("--output", type=Path, required=True, help="New CSV outside the public checkout")
    yt.add_argument("--start", type=parse_date, required=True)
    yt.add_argument("--end", type=parse_date, required=True)
    yt.add_argument("--connect", action="store_true", help="Request a one-session read-only Google token in the browser")
    args = p.parse_args()
    dest = args.output.expanduser().resolve()
    require(not dest.is_relative_to(ROOT) and not dest.exists(), "Choose a new private CSV path outside the checkout.")
    rows = (youtube(args.post_id, args.start, args.end, args.connect)
            if args.platform == "youtube" else instagram(args.post_id))
    with dest.open("x", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Saved {len(rows)} observed row(s).")


if __name__ == "__main__":
    os.umask(0o077)
    try:
        main()
    except (ValueError, KeyError, OSError) as exc:
        sys.exit(str(exc))
