---
name: yt-retention
description: Map an exported YouTube Shorts retention curve to the actual caption and scene at each observed drop. Use when the creator provides a chart or CSV for an episode.
---

# Review a Short's retention curve

Use first-party, per-video data and the duration of the exact upload. Studio's aggregate metrics belong in the [existing analytics workflow](../../../docs/analytics.md). A view count or average percentage viewed cannot identify which second lost viewers.

Use two numeric CSV columns, position then audience retention. Supported position units are seconds, percent of duration, or fractional duration. The reader recognizes explicit column headers including elapsedVideoTimeRatio and audienceWatchRatio. Use --axis for unlabeled positions. Label fractional retention values with audienceWatchRatio. Values above 100% can reflect repeat watching.

From the repository root, run with the subtitle QA interpreter from [video setup](../../../video/README.md#recheck-the-subtitles). Supply a private export path and the actual episode runtime. Set the opening window to match the episode's opening shot or question.

~~~powershell
$qa = '.\tools\runtime\subtitle-qa\Scripts\python.exe'
& $qa .agents/skills/yt-retention/retention.py "$env:LOCALAPPDATA\PriyaYadavPublishing\retention.csv" --duration 141.288 --hook-seconds 3.8 --transcript video/delimitation.hi-Latn.srt --json
~~~

Read the interval bounds, percentage-point change and exact overlapping words. Look at the video at both ends of the interval before relating the change to an edit. Distinguish an observed decline from possible explanations. If the opening has fewer than two samples, the opening change is unknown. Report one interval worth inspecting and one change to try on a future comparable episode. State when an export or recording date is missing.

[YouTube audience retention](https://support.google.com/youtube/answer/9314415) · [YouTube retention metrics](https://developers.google.com/youtube/analytics/metrics#audienceWatchRatio)
