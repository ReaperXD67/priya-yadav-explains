# Creator skills for YouTube and Instagram

Open the checkout in Codex and name the skill in a request. The project includes 22 skills. This guide covers editorial and analytics workflows. The [tools guide](tools.md) describes the other Instagram skills and Obscura.

## Channel management and analysis

| Skill | Use it for |
| --- | --- |
| [channel-metrics](../.agents/skills/channel-metrics/SKILL.md) | Read a dated, per-post report with the source, window, denominator and data age for each measure. It also identifies which metrics require a current authorized API read. |
| [episode-experiments](../.agents/skills/episode-experiments/SKILL.md) | Choose one variable on future clips and specify an outcome, guardrail, comparison window and evidence threshold in advance. |
| [traffic-attribution](../.agents/skills/traffic-attribution/SKILL.md) | Read native discovery surfaces and assess which, if any, external referrals the available evidence identifies. |
| [watch-page-seo](../.agents/skills/watch-page-seo/SKILL.md) | Check whether readers and crawlers can reach the live watch page and its player, including from the article on a phone. |
| [video-structured-data](../.agents/skills/video-structured-data/SKILL.md) | Reconcile the visible video, public receipt, JSON-LD, thumbnail and video sitemap. |
| [editorial-topic-research](../.agents/skills/editorial-topic-research/SKILL.md) | Rank specific viewer questions by available primary evidence, observed interest, editorial value and production effort. |
| [community-distribution](../.agents/skills/community-distribution/SKILL.md) | Check a community’s rules, prepare a disclosed contribution and decide whether a link helps answer the reader’s question. |

From the checkout root, run `python scripts/channel_review.py --format json` for saved observations and `python -m unittest discover -s tests -p test_watch_page.py` for the search metadata checks. The [analytics guide](analytics.md) describes the native metric definitions. The [creator MCP](creator-mcp.md) provides the account-verified read tools.

These seven project skills adapt Corey Haines’s MIT-licensed `marketingskills` workflows for analytics, A/B testing, attribution, SEO audit, schema, content strategy and community marketing. The pinned archive dated 9 December 2026 was reviewed on 10 December. The seven source instruction files and original license matched the archive byte for byte. The adaptations reuse this project’s existing commands and add no runtime dependencies. Each skill links to its pinned source and the original license. [Upstream revision](https://github.com/coreyhaines31/marketingskills/tree/e3c5fbbd53ff1d45fd9e868025a78f23064383e3) · [MIT notice](../.agents/skills/marketingskills-LICENSE.txt)

Codex’s `skills/list` returned all seven new skills with repository scope and enabled status. All seven passed the official local skill validator and every local reference resolved. With two synthetic views and a displayed 100% non-follower share, the reader retained the denominator, left the unreported count unknown and found no prior comparison. The completed-24-hour filter correctly excluded that lifetime reading.

## Writing in Priya’s voice

Write new public titles, article headings, captions and share cards in clear, conversational English. A short Hindi phrase can introduce a question or example when it sounds like Priya. Keep the essential answer, numbers, qualifications and calls to action clear to an English reader. A line such as “Farq kya hai? One figure counts elected seats. The other sets a cap.” shows how the two can work together. Keep language labels in platform and subtitle settings.

## YouTube title and cover review

The project-local [yt-package skill](../.agents/skills/yt-package/SKILL.md) checks the title alongside the cover wording. Run it before exporting another cover or enter several title candidates in a UTF-8 file, one per line.

```powershell
python .agents/skills/yt-package/title.py --title "Lok Sabha delimitation | 543, 550 aur 850 mein farq kya hai?" --thumb "Prastaavit seema" --json
```

The checker reports length, repeated words, number use and a rough mobile prefix. The published original title names the topic first and asks what the three figures mean. A cover showing the proposed limit can supply the visual context. The output score is an editorial heuristic. Actual reach and retention come from [channel analytics](analytics.md). The skill can be invoked when opening this checkout in a fresh Codex turn.

## Title skill provenance

Installed with Codex's skill installer on 10 December 2026. The source is UtilLayer and Jake Schincariol's YouTube-specific project, release v1.2.0 (29 October 2026), pinned to `e0ac1e7476e71bed780a6e2ae19a929e40146c87`. The installed subtree contains the skill instructions, a Python standard-library CLI and the upstream MIT license. The original two files matched the downloaded revision byte-for-byte before adaptation. The CLI reads the supplied copy or a user-selected local text file and writes to standard output. It has no network, subprocess, credential or package-install code. [Pinned source](https://github.com/utillayer/youtube-agent-skill/tree/e0ac1e7476e71bed780a6e2ae19a929e40146c87/skills/yt-package) · [License](../.agents/skills/yt-package/LICENSE)

The local instructions use this checkout's editorial brief. The tokenizer preserves Devanagari vowel marks and ignores selected Hindi and Roman Hindi function words during title-cover overlap checks. A two-word Devanagari cover test detected the shared words and kept the word count at two.

## Other candidates checked

- **OpenAI's curated skills.** The reviewed catalog revision, updated 28 October 2026, includes [transcribe](https://github.com/openai/skills/tree/49f948faa9258a0c61caceaf225e179651397431/skills/.curated/transcribe), [speech](https://github.com/openai/skills/tree/49f948faa9258a0c61caceaf225e179651397431/skills/.curated/speech) and [Notion research documentation](https://github.com/openai/skills/tree/49f948faa9258a0c61caceaf225e179651397431/skills/.curated/notion-research-documentation), each with an Apache-2.0 license. The first two call a hosted audio API. This episode already has recorded narration and subtitles. The research skill requires an authorized Notion workspace; the channel's citations live with its episode in Git.
- **FFmpeg production skill.** The [MIT-licensed FFmpeg skill](https://github.com/kajisho5/ffmpeg-skill/tree/28c58b7081dd8444cbc8a95e179d2f269be503fe) was maintained on 10 December. It provides a much larger Python toolset for media preparation. This pipeline already verifies its encoded video with FFmpeg/ffprobe, and the current episode has a finished export. No additional media runtime was installed.
- **Retention and SEO skills.** UtilLayer's [retention](https://github.com/utillayer/youtube-agent-skill/tree/e0ac1e7476e71bed780a6e2ae19a929e40146c87/skills/yt-retention) and [SEO](https://github.com/utillayer/youtube-agent-skill/tree/e0ac1e7476e71bed780a6e2ae19a929e40146c87/skills/yt-seo) share the MIT release above. Retention requires a retention curve and a companion parser for transcript mapping. Its fixed 30-second thresholds have no channel-specific validation. The description checklist overlaps the existing source and copy review. The local retention reader below uses a fork with explicit axis handling and a configurable opening window. The SEO skill remains upstream.

## YouTube Shorts retention

[yt-retention](../.agents/skills/yt-retention/SKILL.md) reads an owner-supplied retention curve and maps its steepest observed declines to the words spoken during those intervals. The existing analytics reader covers aggregate views and watch time. A curve supplies the time position needed to inspect a specific edit.

The Codex skill installer added the [Ahmed Sakri fork](https://github.com/ahmedsakri/youtube-agent-pro/tree/45e8e2603d4bf8e17c1147ba870a4ea00eaecbc5/skills/yt-retention) at its 9 October 2026 commit. The [MIT notice](../.agents/skills/yt-retention/LICENSE) credits Ahmed Sakri and Jake Schincariol. The fork accepts replay values above 100%, takes explicit position units, and checks duplicate positions. The local adaptation uses the existing pysubs2 reader to match the actual sample interval, reports missing opening coverage and accepts sparse exports. Curve analysis is offline. Private exports belong outside the checkout.

A synthetic CSV used for validation contained a 30-percentage-point decline from 38% to 42% of this episode’s duration. The tool mapped it to 53.69–59.34 seconds and located the line about the proposed 550-to-850 seat cap. This verifies the mapping. It provides no observation about Priya’s viewers. A retention CSV from Studio or the YouTube Analytics API is required to draw a conclusion about this Short. [Official metric definitions](https://developers.google.com/youtube/analytics/metrics#audienceWatchRatio)

## YouTube and Instagram subtitle check

[vertical-subtitles](../.agents/skills/vertical-subtitles/SKILL.md) is a project-authored skill for checking timed captions and translations on both platforms. It runs the existing hash and media checks, then measures the supplied SRTs against the actual runtime. It reports the three fastest intervals per language so an editor can inspect the exact words and adjust a translation or a pause.

It uses the project’s isolated pysubs2 1.9.1 environment. That upstream release is MIT-licensed, pure Python and has no runtime dependencies. The local checker adds one reusable read-only command to the existing preparation workflow. On the first 141.288-second episode it found 47 cues per track, up to two lines of 43 characters, and peak rates of 24.02 characters per second in Roman Hindi and 20.11 in English. A deliberately out-of-range cue failed validation. [Installation and upstream license](../video/README.md#recheck-the-subtitles) · [YouTube subtitle upload](https://support.google.com/youtube/answer/2734796)
