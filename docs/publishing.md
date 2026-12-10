# Publish a Short and a Reel

Use the same checked MP4 and separate platform copy in `video/post.json`. Preparation works offline. Each upload command submits one public-facing post to the selected professional account. Run it when the owner is ready to publish.

## Set up the publisher

Use Python 3.11+ and put `ffprobe` from FFmpeg on the path. From the repository root in PowerShell, install the two direct dependencies in a private user-local environment. On macOS or Linux use a virtual environment and its `bin/python` executable.

```powershell
$runtime = Join-Path $env:LOCALAPPDATA 'PriyaYadavPublishing\venv'
python -m venv $runtime
$python = Join-Path $runtime 'Scripts\python.exe'
& $python -m pip install -r requirements-publish.txt
& $python scripts/publish.py prepare video/post.json
```

`prepare` checks the file hash, media streams, duration, dimensions, frame rate, cover timestamp and copy limits. An optional top-level `sha256` pins the export. The `video` path is relative to the manifest. If the render is stored elsewhere, set `PRIYA_VIDEO` to its absolute path. The current cross-platform export profile is MP4, H.264/AAC, square or vertical, 3–180 seconds. YouTube classifies qualifying vertical and square uploads as Shorts. A Short over one minute with an active Content ID claim can be blocked globally. [YouTube Shorts eligibility](https://support.google.com/youtube/answer/15424877)

### YouTube

1. Enable YouTube Data API v3 for an owner-controlled Google Cloud project. Configure its OAuth audience, add the channel owner as a test user if the consent app is in Testing, then create a **Desktop app** OAuth client. Save its JSON outside the checkout and any shared drive. [Google desktop OAuth setup](https://developers.google.com/identity/protocols/oauth2/native-app)
2. Set `PRIYA_YOUTUBE_CLIENT` to the full JSON path. Run `& $python scripts/connect_youtube.py`. Open the private consent URL it prints in a browser on that computer and select the intended Priya Yadav channel. The local callback completes the connection. Set `PRIYA_YOUTUBE_CHANNEL_ID` to the channel ID shown after consent and check it against YouTube Studio.
3. If a new owner is using the checkout, authorize that owner's channel on the publishing machine. The access scopes are `youtube.upload` and `youtube.readonly`. The publisher checks the selected channel before sending bytes and requests public visibility explicitly. The receipt includes YouTube's returned privacy and processing status. [Upload method](https://developers.google.com/youtube/data/reference/rest/v3/videos/insert) · [Quota and audit guidance](https://developers.google.com/youtube/data/guides/quota_and_compliance_audits)

### Instagram

Use a Creator or Business account. Set `PRIYA_IG_ACCOUNT_ID` to its numeric Instagram **professional account ID**, and `PRIYA_IG_USERNAME` to its username. Load `PRIYA_IG_TOKEN` privately from a secret manager or PowerShell 7's `Read-Host -MaskInput` into the process environment. Use the token and permission set for your app's login type. The publisher verifies the returned account ID and username before creating a Reel. [Meta publishing requirements and permissions](https://developers.facebook.com/documentation/instagram-platform/content-publishing)

| Login type | Owner setup | Media transfer |
| --- | --- | --- |
| Instagram Login (default) | Configure Instagram Login in Meta's App Dashboard, connect the professional account, and grant `instagram_business_basic` and `instagram_business_content_publish`. Supply its Instagram User access token. | Set `PRIYA_VIDEO_URL` to a stable, directly downloadable HTTPS URL for this exact export. The publisher verifies the bytes against the local SHA-256 before Meta fetches them. Keep the file available through processing. |
| Facebook Login for Business | Link a Facebook Page to the professional Instagram account. Set `PRIYA_IG_LOGIN=facebook` and supply its Page token with `instagram_basic`, `instagram_content_publish` and `pages_read_engagement`. Check Meta's additional role-specific requirements. | Streams the local MP4 to Meta's returned upload URI. |

The implementation uses Graph v27.0. Set `PRIYA_IG_VERSION` when your Meta app requires another supported version. Renew the owner's token through the app when it expires. [Meta account and API overview](https://developers.facebook.com/documentation/instagram-platform/overview)

## Publish and verify

`prepare` checks the public title, description and caption for the project owner's personal GitHub account, and `upload` repeats the check for its chosen platform. To check a manual bio, profile link or Buffer caption, save just the proposed viewer-facing text in a UTF-8 file and run `python scripts/publish.py check-copy draft.txt`. Use Priya's verified channel links and direct original-source citations in those fields. Git remotes, release downloads and `PRIYA_VIDEO_URL` continue to serve the production workflow.

```powershell
& $python scripts/publish.py upload video/post.json --platform youtube
& $python scripts/publish.py verify video/post.json --platform youtube
& $python scripts/publish.py upload video/post.json --platform instagram
& $python scripts/publish.py verify video/post.json --platform instagram
& $python scripts/publish.py status video/post.json
```

`verify` fetches the post from the platform and checks ownership. Check for `public` and `processed` on YouTube, then open its permalink. If processing is pending, rerun `verify` later. Instagram verification returns the Reel permalink. A successful upload receipt can precede public playback. Add any supplied subtitles in YouTube Studio under **Subtitles → Add language → Upload file** and review the rendered text.

To prepare another story, copy the manifest and edit `video`, YouTube title, description and `made_for_kids`, and Instagram caption. Update or remove any hash pinned to the previous export. Optional fields are `youtube.contains_synthetic_media`, `instagram.is_ai_generated`, and `instagram.thumb_offset_ms` for the cover frame. Set disclosure flags according to the finished story and each platform's guidance. [YouTube disclosure guidance](https://support.google.com/youtube/answer/14328491) · [Meta publishing fields](https://developers.facebook.com/documentation/instagram-platform/content-publishing)

`youtube.audio_language` sets the language spoken in the original track (`snippet.defaultAudioLanguage`). `youtube.metadata_language` sets the language of the title and description (`snippet.defaultLanguage`). Both are optional BCP 47 strings, for example `hi` or `en-US`. For this Hindi-led Hinglish episode both are `hi`, including its Hindi title written in Latin script. Preparation checks tag syntax locally. YouTube determines support for individual languages when it processes the request. Supplied fields are sent with the original resumable `videos.insert` request. Both belong to the writable `snippet` part. Omitting a field leaves its selection to YouTube. [Insert rules](https://developers.google.com/youtube/data/reference/rest/v3/videos/insert) · [Language fields](https://developers.google.com/youtube/data/reference/rest/v3/videos#snippet.defaultAudioLanguage)


## Resume or reconcile

One publishing machine maintains the in-flight receipts and exclusive writer lock. The private state location is `%LOCALAPPDATA%\PriyaYadavPublishing` on Windows or `~/.local/state/PriyaYadavPublishing` on macOS/Linux. Set `PRIYA_STATE_DIR` to another private local directory if needed. Keep OAuth files, session URLs and SQLite databases out of shared folders and public Git. Use a single active writer across machines. To move an in-progress job, stop the writer, transfer its receipt database securely and reconnect the accounts.

Confirmed public posts can also be recorded in the shared receipt file under the export's SHA-256 and platform. With this episode's MP4 restored, `status` and `upload` return the published Short or Reel even when the private ledger is empty. The YouTube receipt stores the channel and video IDs. The Instagram receipt stores the profile handle, Reel URL and public shortcode. To enable authenticated verification and Insights for a Reel first shared in the app, retrieve its numeric Graph media ID from the owner's `/media?fields=id,permalink` response. The publisher accepts `record --remote-id` for this Reel only when the verified permalink matches its public shortcode. [Shared receipts](../video/public-receipts.json)

The duplicate check uses the exact file SHA-256 and platform. Rerunning `upload` returns the existing post ID or resumes the saved session. A re-encode has a different hash. Check native post history before submitting a replacement. YouTube resumes at the byte offset it reports. Instagram polls the same container at one-minute intervals. If the final publish response was lost, check the profile before acting.

- If the post exists, run `record video/post.json --platform youtube --remote-id VIDEO_ID` or the Instagram equivalent after `& $python scripts/publish.py`. This checks ownership. For Instagram use the numeric media ID from the professional account's Graph `/media?fields=id,permalink` response.
- If an interrupted session expired and the owner verified that the job never published, run `& $python scripts/publish.py release video/post.json --platform instagram --confirmed-absent` (or `youtube`) and restart. Clearing an unresolved receipt allows another submission. [Google resumable protocol](https://developers.google.com/youtube/data/guides/using_resumable_upload_protocol) · [Meta container status](https://developers.facebook.com/documentation/instagram-platform/content-publishing)

## Compare results

Read the native analytics for each post at 24 hours and again after seven days. Record the post ID and observation time. On YouTube record engaged views, stayed-to-watch percentage and average percentage viewed for Shorts. On Instagram record accounts reached, watch time, shares and saves when available. Compare several similar-length posts on the same platform at the same age before changing one element, such as the opening question. [YouTube content analytics](https://support.google.com/youtube/answer/12220281) · [Instagram Reels insights](https://business.facebook.com/business/news/instagram/introducing-instagram-reels-and-live-insights-tools)

## Implementation sources

Reviewed 10 December 2026. The Google OAuth helper handles browser consent, PKCE and refresh. Requests sends the documented API calls. The private ledger can therefore persist transfer state independently of library objects.

| Upstream | Decision and observed maintenance |
| --- | --- |
| [google-auth-oauthlib source](https://github.com/googleapis/google-cloud-python/tree/4407e992881b32e0947bc1240350e39bfbc64b12/packages/google-auth-oauthlib) · [1.5.0 release](https://pypi.org/project/google-auth-oauthlib/1.5.0/) | Adopted 1.5.0, released September 2026, Apache-2.0. Provides the desktop OAuth flow and refresh support through google-auth. |
| [Requests 2.34.2](https://github.com/psf/requests/tree/v2.34.2) | Adopted 2.34.2, released May 2026, Apache-2.0. Reuses Google Auth's HTTP dependency for both providers. |
| [Google API Python client 2.204.0](https://github.com/googleapis/google-api-python-client/tree/v2.204.0) | Reviewed the December 2026 release, Apache-2.0. Its discovery documents cover many APIs; this project uses only a few fixed endpoints. |
| [Meta Reels example](https://github.com/fbsamples/reels_publishing_apis/tree/7bf98f94e75d841ecc9612c0061881d1d713c6bd/insta_reels_publishing_api_sample) · [license](https://github.com/fbsamples/reels_publishing_apis/blob/7bf98f94e75d841ecc9612c0061881d1d713c6bd/LICENSE) | Reviewed its September 2026 revision for Meta's container and binary-upload sequence. Its custom Facebook Platform license covers use with Facebook services. No sample code is included. |
| [Meta Python Business SDK](https://github.com/meta/facebook-python-business-sdk/tree/896b2218b4df906f52c768e2282617e7ec571c10) · [license](https://github.com/meta/facebook-python-business-sdk/blob/896b2218b4df906f52c768e2282617e7ec571c10/LICENSE) | Reviewed the December 2026 revision and v27 release line, custom Facebook Platform license. Its generated marketing endpoints add no required capability to these two upload paths. |
