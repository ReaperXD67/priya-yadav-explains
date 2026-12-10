# Priya Yadav

**Priya Yadav** covers Indian civics and geopolitics. Her YouTube channel and Instagram Education creator profile share the handle **@priyayadavexplains**. [YouTube channel](https://www.youtube.com/@priyayadavexplains) · [Instagram profile](https://www.instagram.com/priyayadavexplains/)

![Priya Yadav’s channel banner](brand/priya-yadav-banner.jpg)

## First episode

**Lok Sabha delimitation | 543, 550 aur 850 mein farq kya hai?** Priya explains the difference between 543 elected seats, the pre-amendment ceiling of 550, and the proposed ceiling of 850. The 2:21 vertical cut includes Roman Hindi captions and a dated legislative update in the post copy. [Episode notes, sources and English metadata](video/README.md) · [Download the video](https://github.com/ReaperXD67/priya-yadav-explains/releases/download/delimitation-v1/delimitation.mp4) · [Get the master](https://github.com/ReaperXD67/priya-yadav-explains/releases/tag/delimitation-v1)

The first episode was published on both platforms on **10 December 2026**. The Short has Hindi audio and separate Hindi (Roman script) and English subtitle tracks. The Reel uses the vertical original and the prepared cover. [Watch on YouTube](https://www.youtube.com/shorts/weZwqWu7iwQ) · [Watch on Instagram](https://www.instagram.com/priyayadavexplains/reel/DgxKRQxhOLN/)

Priya’s watch page plays the original Short and links to the Reel. Its companion article explains the three seat counts with the bill texts, parliamentary reporting and state voting record. [Watch the episode](https://priya-yadav-explains.vercel.app/watch/lok-sabha-delimitation/) · [Read the source article](https://priya-yadav-explains.vercel.app/) · [Update the site](docs/article-hosting.md)

The published two-slide Instagram companion works through Tamil Nadu’s 39 seats to explain the PRS estimate of 824. Its caption directs readers to the original Reel. [View the carousel](https://www.instagram.com/priyayadavexplains/p/DgxQ7GeEhP_/) · [Campaign files, caption and alt text](campaign/delimitation/README.md)

## Use this checkout

The publishing workflow needs Python 3.11+ and FFmpeg’s `ffprobe`. The prepared Desktop copy already includes the upload video. From a fresh clone, use GitHub CLI to restore the episode, then validate it.

```powershell
gh release download delimitation-v1 --repo ReaperXD67/priya-yadav-explains --pattern delimitation.mp4 --dir video
python scripts/publish.py prepare video/post.json
```

- **Channel setup** — [Profile portrait](brand/priya-yadav-profile.jpg), [banner](brand/priya-yadav-banner.jpg), [Studio settings, bios and editorial references](docs/channel.md). Run `python scripts/channel_banner.py prepare` to check the artwork. With the intended channel connected, run `scripts/channel_banner.py apply` using the publisher’s Python environment. The command applies the banner with the existing upload authorization and reads the result from the channel. [YouTube banner API](https://developers.google.com/youtube/data/reference/rest/v3/channelBanners/insert)
- **Publish** — The publisher checks the destination account and keeps transfer sessions private. A fresh checkout recognizes the published Short and Reel by their source file hash. [Publishing guide](docs/publishing.md) · [Public receipts](video/public-receipts.json)
- **Work through an AI assistant** — Open the checkout in Codex for 22 editorial and reporting skills covering Instagram, YouTube, Obscura research, source attribution, experiments and video search. Check viewer-facing copy with `python scripts/publish.py check-copy draft.txt`. [Creator skills and provenance](docs/creator-skills.md)
- **Read a private performance report** — Run `python scripts/channel_review.py` from the project root. It shows the observed time, reporting window, count and denominator where available. Add `--format json` for structured output. A fresh clone starts with an empty report. Native observations and credentials stay in the owner’s private state directory. [Native reports and imports](docs/analytics.md) · [First-week comparisons](docs/channel.md#read-the-first-results)
- **Read the connected accounts** — Start `.\tools\codex-buffer.ps1 read-only` in PowerShell to ask for Priya’s current YouTube and Instagram post metrics. Buffer identifies both original uploads and supplies the last refresh time. The local creator MCP also provides two saved-report tools and two live tools that use separately authorized Google and Meta APIs. Channel checks run on demand. [Buffer reporting guide](docs/tools.md#on-demand-buffer-insights) · [Local creator MCP setup](docs/creator-mcp.md)
