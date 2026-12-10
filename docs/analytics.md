# Read channel performance

The offline reader accepts YouTube Studio CSV exports and one Instagram Insights snapshot per Reel. It produces a Markdown table or JSON with the observation window, source-row counts and per-post metrics. Keep raw exports in a private folder. Run these examples from the checkout root. Replace dates, paths and IDs with the actual export values.

## YouTube Studio

Open the channel's **Insights** page in YouTube Studio on desktop (formerly **Analytics**), then choose **Advanced Mode**. Select Shorts, the date range and the metrics you want. Export the current view as CSV. If Studio downloads a ZIP, extract the table CSV for a **Content** or **Date** breakdown. For a Date report limited to one Short, select the Short in Studio before exporting. [YouTube Insights](https://support.google.com/youtube/answer/9002587) · [Advanced Mode and exporting](https://support.google.com/youtube/answer/9717005)

```powershell
python scripts/analytics.py youtube "$env:USERPROFILE\Downloads\Table data.csv" --start 2026-12-01 --end 2026-12-07
```

For a content table, both dates must match the period selected in Studio. You can add `--video-id VIDEO_ID` to filter rows by ID or label a date-only export for a previously selected video. Without that flag, a date-only table is labeled “Selected Studio view.” Daily rows outside the supplied interval are excluded. The report shows the first and last observed dates and the number of returned days. Missing days stay unobserved.

Recognized columns include **Content**, **Video title**, **Date**, **Views**, **Engaged views**, **Watch time (hours)**, **Average view duration**, **Average percentage viewed (%)**, **Stayed to watch (%)** and **Shares**. Keep available metrics. Total rows are removed. UTF-8, BOM-marked UTF-8/UTF-16, quoted CSV, and comma/tab/semicolon delimiters are supported. Common Hindi labels such as `कॉन्टेंट`, `तारीख` and `व्यू` are recognized. Rename an unsupported localized column to an English header above. Use ISO dates, period decimals, and full numbers. Duration accepts seconds or a clock value such as `0:34`.

Views and engaged views are separate platform metrics. Daily counts and watch hours sum over observed days. For Shorts, the reader weights daily average duration and percentage viewed by the day's engaged views when every required input is present. Rounded daily metrics can yield a slightly different average than Studio's full-window calculation. Stayed-to-watch requires its own native figure and appears for single-row reports. Shares per 1,000 engaged views uses the observed share count divided by engaged views, multiplied by 1,000. [YouTube content metric definitions](https://support.google.com/youtube/answer/12220281) · [YouTube Analytics API metrics](https://developers.google.com/youtube/analytics/metrics)

## Instagram Reel Insights

Use a per-post Meta Business Suite CSV with Reel rows and lifetime metrics, or transcribe the values shown under **View insights** on each Reel. Capture all rows on the same observation date. Record the observation time separately if comparing exact post ages. A publish date identifies when a Reel went live and does not specify the period during which its engagements occurred. Keep each dated snapshot in its own file. The normalized CSV header is:

```csv
media_id,as_of,views,reach,shares,saves,avg_watch_seconds
```

`media_id` can also be supplied under **Post ID**, **Media ID** or **Permalink**. Optional native labels include **Post type**, **Accounts reached**, **Saved**, **Shares** and **Average watch time (seconds)**. With a post-type column, the reader includes only Reel rows. Without one, select only Reels before importing. Blank values represent unavailable metrics.

```powershell
python scripts/analytics.py instagram "$env:USERPROFILE\Downloads\reels.csv" --as-of 2026-12-07
```

Shares and saves per 1,000 accounts reached measure actions relative to each Reel's observed reach. The same person can see several Reels, so the report keeps reach at post level. A zero denominator or missing metric produces a blank JSON value or dash in a displayed column. The reader never adds lifetime snapshots. Add `--format json --output PATH.json` to either command for a machine-readable file. [Meta media insights and periods](https://developers.facebook.com/documentation/instagram-platform/reference/instagram-media/insights)

## Fetch from an authorized account

The optional fetcher uses the [publishing Python environment](publishing.md#set-up-the-publisher). It checks the configured account and uses read-only HTTP calls. It creates a new private CSV outside the checkout. The example uses an existing private directory. Set the IDs to the owner's live channel, video and Reel.

```powershell
$private = Join-Path $env:LOCALAPPDATA 'PriyaYadavPublishing'
$python = Join-Path $private 'venv\Scripts\python.exe'
& $python scripts/analytics_fetch.py youtube VIDEO_ID --start 2026-12-01 --end 2026-12-07 --connect --output "$private\yt-week.csv"
& $python scripts/analytics_fetch.py instagram MEDIA_ID --output "$private\ig-snapshot.csv"
```

- **YouTube.** Enable both the YouTube Analytics API and Data API v3 in the owner's Google Cloud project. Configure `PRIYA_YOUTUBE_CHANNEL_ID` and the private desktop JSON in `PRIYA_YOUTUBE_CLIENT`. With `--connect`, open the one-time consent URL printed in the terminal in your chosen browser on this computer. Google asks for `yt-analytics.readonly` and `youtube.readonly` through browser consent. The access token stays in memory for this run. For an existing short-lived token with those scopes, load it privately in `PRIYA_YT_ANALYTICS_TOKEN` and omit `--connect`. The report queries the selected video by day. API days use Pacific time, and recent days can arrive late. [Channel reports](https://developers.google.com/youtube/analytics/channel_reports) · [Dimensions and time zones](https://developers.google.com/youtube/analytics/dimensions)
- **Instagram.** Set the verified professional `PRIYA_IG_ACCOUNT_ID`, `PRIYA_IG_USERNAME`, and a separately supplied owner token in `PRIYA_IG_INSIGHTS_TOKEN`. Instagram Login uses `instagram_business_basic` and `instagram_business_manage_insights`. For Facebook Login set `PRIYA_IG_LOGIN=facebook` and use the matching Page access token with `instagram_basic`, `instagram_manage_insights` and `pages_read_engagement`. Check Meta's role-specific requirements. The fetcher requests lifetime views, reach, shares and saves. The CSV records the UTC observation date in `as_of`. Use that date for analysis. [Meta permissions and supported media metrics](https://developers.facebook.com/documentation/instagram-platform/reference/instagram-media/insights)

For an editorial comparison, collect each post at the same age on its platform, for example 24 hours and seven days. Start with similar lengths. A low stayed-to-watch figure can suggest testing the opening sentence; a retention dip in native Studio can identify the section to inspect. A higher saves-per-reach rate can identify a Reel to revisit for its sources or explanatory graphics. Keep the denominators beside the rates and compare several posts before inferring a pattern.

## Implementation choices

Reviewed 10 December 2026. The CSV path uses Python's standard library, so a fresh checkout can read Studio exports without OAuth or a package install. [pandas](https://github.com/pandas-dev/pandas/tree/d1724c6569d882790fee4e1f692f2d18107b756b) was active that day and uses BSD-3-Clause; the two tables need only CSV parsing and grouped arithmetic. The read-only fetcher reuses the existing pinned HTTP and OAuth dependencies. [Google's Python API client](https://github.com/googleapis/google-api-python-client/tree/v2.204.0) released 2.204.0 in December 2026 under Apache-2.0; two fixed read endpoints do not require its discovery machinery. [Meta's Python Business SDK](https://github.com/meta/facebook-python-business-sdk/tree/896b2218b4df906f52c768e2282617e7ec571c10) was active on 9 December and uses its [custom Facebook Platform license](https://github.com/meta/facebook-python-business-sdk/blob/896b2218b4df906f52c768e2282617e7ec571c10/LICENSE). The reader follows the documented media-insights response directly.
