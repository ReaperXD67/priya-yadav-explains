"""Official publishing API calls. Sessions and tokens stay in private local state."""

import hashlib
import json
import os
import re
import tempfile
import time
from pathlib import Path
from urllib.parse import urlsplit

import requests

from publish import ROOT, private_dir, require

YOUTUBE = "https://www.googleapis.com/youtube/v3"
SCOPES = ["https://www.googleapis.com/auth/youtube.upload",
          "https://www.googleapis.com/auth/youtube.readonly"]
CHUNK = 8 * 1024 * 1024


def env(name):
    return require(os.getenv(name), f"Set {name} in the publishing environment.")


def http(method, url, **kwargs):
    try:
        return requests.request(method, url, timeout=(10, 180), allow_redirects=False,
                                auth=lambda request: request, **kwargs)
    except requests.RequestException as exc:
        raise ValueError(f"{urlsplit(url).hostname} connection interrupted. Check the ledger and retry.") from exc


def ok(response):
    if not 200 <= response.status_code < 300:
        # API error payloads and redirect URLs can contain signed URLs and credentials.
        reason = ""
        try:
            error = response.json()["error"]
            code = error.get("errors", [{}])[0].get("reason") or error.get("code")
            if re.fullmatch(r"[\w.-]{1,80}", str(code)):
                reason = f" ({code})"
        except (TypeError, KeyError, ValueError, IndexError, AttributeError):
            pass
        raise ValueError(f"{urlsplit(response.url).hostname} returned HTTP {response.status_code}{reason}.")
    return response


def credentials(connect=False):
    from google.auth.exceptions import GoogleAuthError
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow

    path = private_dir() / "youtube-token.json"
    try:
        if connect:
            client = Path(os.getenv("PRIYA_YOUTUBE_CLIENT", path.with_name("desktop-client.json"))).resolve()
            require(client.is_file() and not client.is_relative_to(ROOT),
                    "Save the Google Desktop OAuth client JSON outside the repo; set PRIYA_YOUTUBE_CLIENT.")
            flow = InstalledAppFlow.from_client_secrets_file(
                str(client), SCOPES, autogenerate_code_verifier=True)
            creds = flow.run_local_server(
                host="127.0.0.1", port=0, timeout_seconds=300, open_browser=False,
                authorization_prompt_message="Open this private consent URL on this computer: {url}",
                prompt="select_account consent", access_type="offline")
            require(creds.refresh_token, "Google did not grant offline access. Reconnect the account.")
        else:
            require(path.is_file(), "Run python scripts/connect_youtube.py first.")
            creds = Credentials.from_authorized_user_file(str(path), scopes=SCOPES)
            if creds.valid:
                return creds
            creds.refresh(Request())
    except GoogleAuthError as exc:
        raise ValueError("Google OAuth failed. Check consent and reconnect with connect_youtube.py.") from exc
    with tempfile.NamedTemporaryFile(dir=path.parent, mode="w", encoding="utf-8", delete=False) as tmp:
        tmp.write(creds.to_json())
    os.replace(tmp.name, path)
    return creds


def channel(connect=False):
    headers = {"Authorization": f"Bearer {credentials(connect).token}"}
    response = ok(http("GET", YOUTUBE + "/channels", headers=headers,
                       params={"mine": "true", "part": "id,snippet"})).json()
    channels = response.get("items", [])
    require(len(channels) == 1, "Select the intended channel during desktop OAuth consent.")
    account = channels[0]
    if not connect:
        require(account["id"] == env("PRIYA_YOUTUBE_CHANNEL_ID"), "OAuth belongs to another YouTube channel.")
    return account, headers


def safe_session_url(url, hosts):
    uri = urlsplit(url)
    require(uri.scheme == "https" and uri.hostname in hosts and uri.port in (None, 443)
            and not uri.username and not uri.password and not uri.fragment,
            "The service returned an unexpected upload location.")
    return url


def youtube_session_url(url):
    hosts = {"www.googleapis.com", "youtube.googleapis.com", "content.googleapis.com"}
    safe_session_url(url, hosts)
    require(urlsplit(url).path in ("/upload/youtube/v3/videos", "/resumable/upload/youtube/v3/videos"),
            "Unexpected YouTube upload path.")
    return url


def next_offset(response, size):
    ack = response.headers.get("Range")
    if not ack:
        return 0
    match = re.fullmatch(r"bytes=0-(\d+)", ack)
    require(match, "Google returned an invalid upload offset.")
    offset = int(match[1]) + 1
    require(0 < offset <= size, "Google returned an out-of-range upload offset.")
    return offset


def youtube_receipt(item, account):
    require(re.fullmatch(r"[A-Za-z0-9_-]{11}", item.get("id", "")), "YouTube returned no valid video ID.")
    status = item.get("status", {})
    return dict(account=account, remote_id=item["id"], privacy=status.get("privacyStatus", "unknown"),
                upload_status=status.get("uploadStatus", "unknown"),
                permalink="https://www.youtube.com/shorts/" + item["id"])


def upload_youtube(path, meta, digest, state, save):
    account, headers = channel()
    account = account["id"]
    require(state.get("account", account) == account, "This upload belongs to a different channel.")
    size = path.stat().st_size
    session = state.get("session")
    if not session:
        snippet = {"title": meta["title"], "description": meta["description"], "categoryId": "27"}
        if "audio_language" in meta:
            snippet["defaultAudioLanguage"] = meta["audio_language"]
        if "metadata_language" in meta:
            snippet["defaultLanguage"] = meta["metadata_language"]
        status = {"privacyStatus": "public", "selfDeclaredMadeForKids": meta["made_for_kids"]}
        if "contains_synthetic_media" in meta:
            status["containsSyntheticMedia"] = meta["contains_synthetic_media"]
        response = ok(http("POST", "https://www.googleapis.com/upload/youtube/v3/videos",
                           headers={**headers, "X-Upload-Content-Length": str(size),
                                    "X-Upload-Content-Type": "video/mp4"},
                           params={"uploadType": "resumable", "part": "snippet,status"},
                           json={"snippet": snippet, "status": status}))
        session = youtube_session_url(response.headers.get("Location", ""))
        save(phase="transferring", account=account, session=session)
        offset = 0
    else:
        youtube_session_url(session)
        response = http("PUT", session, headers={**headers, "Content-Range": f"bytes */{size}"},
                        data=b"")
        if response.status_code != 308:
            item = ok(response).json()
            save(phase="accepted", session=None, **youtube_receipt(item, account))
            return
        offset = next_offset(response, size)
    with path.open("rb") as stream:
        while offset < size:
            stream.seek(offset)
            chunk = stream.read(min(CHUNK, size - offset))
            require(chunk, "Video changed during transfer.")
            end = offset + len(chunk) - 1
            response = http("PUT", session, headers={**headers, "Content-Type": "video/mp4",
                            "Content-Range": f"bytes {offset}-{end}/{size}"}, data=chunk)
            if response.status_code != 308:
                item = ok(response).json()
                save(phase="accepted", session=None, **youtube_receipt(item, account))
                return
            acknowledged = next_offset(response, size)
            require(offset < acknowledged <= end + 1, "No progress. Rerun to query the upload session.")
            offset = acknowledged
    raise ValueError("YouTube has all bytes. Rerun to query the final server response.")


def instagram():
    mode = os.getenv("PRIYA_IG_LOGIN", "instagram")
    require(mode in ("instagram", "facebook"), "PRIYA_IG_LOGIN must be instagram or facebook.")
    version = os.getenv("PRIYA_IG_VERSION", "v27.0")
    require(re.fullmatch(r"v\d+\.\d+", version), "Invalid Graph API version.")
    base = f"https://graph.{mode}.com/{version}"
    headers = {"Authorization": "Bearer " + env("PRIYA_IG_TOKEN")}
    account = env("PRIYA_IG_ACCOUNT_ID")
    require(re.fullmatch(r"\d+", account), "Use the numeric professional Instagram account ID.")
    item = ok(http("GET", f"{base}/{account}", headers=headers, params={"fields": "id,username"})).json()
    require(str(item.get("id")) == account and
            str(item.get("username", "")).casefold() == env("PRIYA_IG_USERNAME").lstrip("@").casefold(),
            "Instagram account ID or username differs from the expected account.")
    return mode, base, headers, account


def check_hosted_video(digest, size):
    url = env("PRIYA_VIDEO_URL")
    current = url
    # Handle common HTTPS CDN redirects without sending credentials to the media host.
    for _ in range(6):
        uri = urlsplit(current)
        require(uri.scheme == "https" and uri.hostname and not uri.username and not uri.password,
                "Use an HTTPS media URL that Meta can fetch without signing in.")
        with http("GET", current, stream=True) as response:
            if response.is_redirect:
                current = requests.compat.urljoin(current, response.headers["Location"])
                continue
            ok(response)
            contents = hashlib.sha256()
            received = 0
            for chunk in response.iter_content(chunk_size=1024 * 1024):
                received += len(chunk)
                require(received <= size, "Hosted file is larger than the local export.")
                contents.update(chunk)
            require(received == size and contents.hexdigest() == digest, "Hosted file differs from local export.")
            return url
    raise ValueError("Too many redirects for the hosted MP4.")


def upload_instagram(path, meta, digest, state, save):
    mode, base, headers, account = instagram()
    require(state.get("account", account) == account and state.get("base", base) == base,
            "This Instagram upload belongs to another account, login method or Graph version.")
    container = state.get("container")
    if not container:
        data = {"media_type": "REELS", "share_to_feed": "true", "caption": meta["caption"]}
        if "thumb_offset_ms" in meta:
            data["thumb_offset"] = str(meta["thumb_offset_ms"])
        if "is_ai_generated" in meta:
            data["is_ai_generated"] = str(meta["is_ai_generated"]).lower()
        if mode == "facebook":
            data["upload_type"] = "resumable"
        else:
            data["video_url"] = check_hosted_video(digest, path.stat().st_size)
        item = ok(http("POST", f"{base}/{account}/media", headers=headers, data=data)).json()
        container = item["id"]
        require(re.fullmatch(r"\d+", str(container)), "Meta returned an invalid container ID.")
        save(phase="container", account=account, base=base, container=container, uri=item.get("uri"))
    if mode == "facebook" and state["phase"] == "container":
        uri = safe_session_url(state.get("uri") or "", {"rupload.facebook.com"})
        require(re.fullmatch(rf"/ig-api-upload/(?:v\d+\.\d+/)?{re.escape(str(container))}", urlsplit(uri).path),
                "Unexpected Meta container upload path.")
        with path.open("rb") as stream:
            save(phase="sending local bytes")
            data = ok(http("POST", uri, headers={"Authorization": "OAuth " + env("PRIYA_IG_TOKEN"),
                           "offset": "0", "file_size": str(path.stat().st_size),
                           "Content-Type": "application/octet-stream"}, data=stream)).json()
            require(data.get("success") is True, "Meta did not confirm receipt of the video bytes.")
        save(phase="processing", uri=None)
    for attempt in range(5):
        result = ok(http("GET", f"{base}/{container}", headers=headers, params={"fields": "status_code"})).json()
        status = result.get("status_code")
        if status == "PUBLISHED" or state["phase"] == "publishing":
            raise ValueError("Publication may already exist. Check the profile, then record its media ID.")
        if status == "FINISHED":
            save(phase="publishing")
            item = ok(http("POST", f"{base}/{account}/media_publish", headers=headers,
                           data={"creation_id": container})).json()
            require(re.fullmatch(r"\d+", str(item.get("id", ""))), "Missing media ID. Check the profile.")
            save(phase="accepted", remote_id=item["id"], uri=None)
            return
        require(status == "IN_PROGRESS", f"Container status {status}. Check the account before releasing the receipt.")
        if attempt < 4:
            time.sleep(60)
    raise ValueError("Instagram is still processing. Rerun later to check this container.")


def verify(platform, post_id):
    if platform == "youtube":
        require(re.fullmatch(r"[A-Za-z0-9_-]{11}", post_id), "Invalid YouTube video ID.")
        account, headers = channel()
        items = ok(http("GET", YOUTUBE + "/videos", headers=headers,
                        params={"id": post_id, "part": "snippet,status"})).json()["items"]
        require(items and items[0]["snippet"]["channelId"] == account["id"],
                "Video does not belong to the configured channel.")
        return youtube_receipt(items[0], account["id"])
    require(re.fullmatch(r"\d+", post_id), "Use Instagram's numeric media ID.")
    _, base, headers, account = instagram()
    item = ok(http("GET", f"{base}/{post_id}", headers=headers,
                   params={"fields": "id,owner,media_product_type,permalink"})).json()
    require(str(item.get("id")) == post_id and str(item.get("owner", {}).get("id")) == account
            and item.get("media_product_type") == "REELS", "This Reel's ownership could not be verified.")
    return dict(account=account, remote_id=post_id, permalink=item["permalink"])
