# Priya’s YouTube and Instagram MCP

`priya_creator` is a project-scoped, read-only stdio server for Priya Yadav’s first published Short and Reel. It uses the episode’s SHA-256 and [public receipts](../video/public-receipts.json) to identify each post. It pins Priya’s YouTube channel ID `UCKDsLvpSBpflea_DDS9EEDg` and Instagram handle `@priyayadavexplains`.

| Tool | What the result means |
| --- | --- |
| `youtube_report()` | Public Short receipt and previously recorded, private YouTube discovery observations. Each row retains its observation time, reporting window, source, denominator and traffic filter. |
| `instagram_report()` | Public Reel receipt and previously recorded, private Instagram discovery observations. The report distinguishes non-follower views from non-follower accounts reached. |
| `youtube_live_metrics(start_date, end_date)` | Owner-authorized YouTube Analytics rows for the verified Short over inclusive ISO dates, up to 366 days. Rows include views, engaged views, watch hours, average duration in seconds, average percentage viewed and shares. The API uses Pacific dates and may revise recent days. |
| `instagram_live_metrics(media_id=None)` | Owner-authorized lifetime snapshot of views, accounts reached, shares and saves. The reader locates the Reel by its verified shortcode in the account’s recent media. It checks the API profile, media owner, ID, Reel type and permalink before querying insights. |

The local tools read the private discovery ledger without creating or updating it. `latest_observed_utc` gives the time of the newest recorded observation. A fresh clone with no ledger returns `no_observations` and an empty list. Missing API credentials produce `authorization_required` and the required environment variable names. Identity mismatches stop the call. Successful API reads include `fetched_at_utc`. [How to record native observations](analytics.md)

## Setup

Open this trusted checkout at its root. The [project MCP configuration](../.codex/config.toml) starts [the launcher](../tools/start_creator_mcp.py) with Python 3.11+. The launcher uses the existing private Python environment. On a new Windows machine:

```powershell
$runtime = Join-Path $env:LOCALAPPDATA 'PriyaYadavPublishing\venv'
if (-not (Test-Path "$runtime\Scripts\python.exe")) { python -m venv $runtime }
& "$runtime\Scripts\python.exe" -m pip install -r requirements-mcp.txt
& "$runtime\Scripts\python.exe" -m unittest discover -s tests -p test_creator_mcp.py -v
```

On macOS or Linux the launcher uses `~/.local/state/PriyaYadavPublishing/venv/bin/python` when `LOCALAPPDATA` is unset. Create that environment with `python3 -m venv` and install the same requirements. Keep the state directory and credentials outside the checkout.

Start a fresh Codex session in the project and ask “Show Priya’s saved YouTube discovery report with its observation window.” Some CLI versions consult user configuration only for `mcp get`. Inspect the exact project registration or launch a CLI session with it from the checkout root:

```powershell
$server = Get-Content .codex/config.toml | Where-Object { $_ -match '^mcp_servers\.priya_creator\s*=' }
codex --config $server mcp get priya_creator --json
codex --config $server
```

## Live access

For an on-demand reading through the connected Buffer account, use the [Buffer channel guide](tools.md#connect-instagram-and-youtube-over-mcp). Buffer returned per-post metrics for both original uploads after the channels were linked. Studio and Reel Insights provide additional breakdowns, including Shorts feed traffic and the follower share of Reel views.

Load owner-authorized tokens into the launching client’s private environment. The project config forwards only the named settings and contains no token values.

- **YouTube** needs `PRIYA_YT_ANALYTICS_TOKEN` with `yt-analytics.readonly` and `youtube.readonly`. The reader checks the authenticated channel and the video’s owner before querying the report. A different configured `PRIYA_YOUTUBE_CHANNEL_ID` fails closed. [Google channel reports](https://developers.google.com/youtube/analytics/channel_reports) · [Channel identity check](https://developers.google.com/youtube/v3/docs/channels/list)
- **Instagram Login** needs `PRIYA_IG_INSIGHTS_TOKEN` and `PRIYA_IG_ACCOUNT_ID`, with `instagram_business_basic` and `instagram_business_manage_insights`. Omit `media_id` to look up the published Reel in up to five pages of 50 recent media records. For an older Reel, supply its Graph API media ID. The public shortcode and native web Insights identifier are separate identifiers. The existing Facebook Login path uses `PRIYA_IG_LOGIN=facebook` with that flow’s permissions. A different configured `PRIYA_IG_USERNAME` fails closed. [Instagram Insights](https://developers.facebook.com/docs/instagram-platform/insights/) · [Existing login and Graph version settings](analytics.md#fetch-from-an-authorized-account)

## Implementation and verification

Reviewed 10 December 2026. The server uses the official Python MCP SDK **2.3.0** (MIT, released 2 October 2026). It supplies initialization, tool schemas, read-only annotations, structured results and the stdio transport. Its wheel includes its MIT license. The two live tools reuse the project’s fixed-host HTTPS analytics readers; the local tools reuse its SQLite report reader. [SDK release](https://github.com/modelcontextprotocol/python-sdk/releases/tag/v2.3.0) · [SDK license](https://github.com/modelcontextprotocol/python-sdk/blob/v2.3.0/LICENSE) · [Pinned dependencies](../requirements-mcp.txt)

Google’s first-party MCP catalog and Meta’s first-party MCP catalog were checked for these organic creator metrics. The reviewed offerings did not document an equivalent read-only server for these two accounts. Google’s Python API Client 2.204.0 (Apache-2.0) and Meta’s Business SDK 27.0.1 (Facebook Platform license) would add SDKs for operations already covered by the existing readers. [Google MCP catalog](https://docs.cloud.google.com/mcp/supported-products) · [Meta MCP catalog](https://developers.facebook.com/documentation/mcp/) · [Google client](https://github.com/googleapis/google-api-python-client/tree/v2.204.0) · [Meta SDK](https://github.com/facebook/facebook-python-business-sdk/tree/27.0.1)

The configured launcher was exercised over stdio with both an independent protocol client and the official SDK client. Both platform reports returned the local episode receipt and private historical observations. The live tools returned `authorization_required` on this installation. Synthetic owner responses exercise authorized queries and identity-mismatch failures in the [test suite](../tests/test_creator_mcp.py). A live API reading for either account still requires its owner’s credentials.
