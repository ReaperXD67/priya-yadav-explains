# Priya Yadav

**Priya Yadav** covers Indian civics and geopolitics. Her YouTube channel and Instagram Education creator profile share the handle **@priyayadavexplains**. [YouTube channel](https://www.youtube.com/@priyayadavexplains) · [Instagram profile](https://www.instagram.com/priyayadavexplains/)

![Priya Yadav’s channel banner](brand/priya-yadav-banner.jpg)

## First episode

**Lok Sabha delimitation | 543, 550 aur 850 mein farq kya hai?** Priya explains the difference between 543 elected seats, the pre-amendment ceiling of 550, and the proposed ceiling of 850. The 2:21 vertical cut includes Roman Hindi captions and a dated legislative update in the post copy. [Episode notes, sources and English metadata](video/README.md) · [Download the video](https://github.com/ReaperXD67/priya-yadav-explains/releases/download/delimitation-v1/delimitation.mp4) · [Get the master](https://github.com/ReaperXD67/priya-yadav-explains/releases/tag/delimitation-v1)

The first episode was published on both platforms on **10 December 2026**. The Short has Hindi audio and separate Hindi (Roman script) and English subtitle tracks. The Reel uses the vertical original and the prepared cover. [Watch on YouTube](https://www.youtube.com/shorts/weZwqWu7iwQ) · [Watch on Instagram](https://www.instagram.com/priyayadavexplains/reel/DgxKRQxhOLN/)

The companion article explains how the three seat counts are calculated and links to the bill texts, parliamentary reporting and state voting record. [Read Priya’s article](https://priya-yadav-explains.vercel.app/) · [Update the article](docs/article-hosting.md)

The published two-slide Instagram companion works through Tamil Nadu’s 39 seats to explain the PRS estimate of 824. Its caption directs readers to the original Reel. [View the carousel](https://www.instagram.com/priyayadavexplains/p/DgxQ7GeEhP_/) · [Campaign files, caption and alt text](campaign/delimitation/README.md)

## Use this checkout

The publishing workflow needs Python 3.11+ and FFmpeg’s `ffprobe`. The prepared Desktop copy already includes the upload video. From a fresh clone, use GitHub CLI to restore the episode, then validate it.

```powershell
gh release download delimitation-v1 --repo ReaperXD67/priya-yadav-explains --pattern delimitation.mp4 --dir video
python scripts/publish.py prepare video/post.json
```

- **Channel setup** — [Profile portrait](brand/priya-yadav-profile.jpg), [banner](brand/priya-yadav-banner.jpg), [Studio settings, bios and editorial references](docs/channel.md). Run `python scripts/channel_banner.py prepare` to check the artwork. With the intended channel connected, run `scripts/channel_banner.py apply` using the publisher’s Python environment. The command applies the banner with the existing upload authorization and reads the result from the channel. [YouTube banner API](https://developers.google.com/youtube/data/reference/rest/v3/channelBanners/insert)
- **Publish** — The publisher checks the destination account and keeps transfer sessions private. A fresh checkout recognizes the published Short and Reel by their source file hash. [Publishing guide](docs/publishing.md) · [Public receipts](video/public-receipts.json)
- **Work through an AI assistant** — The project has 15 skills for Instagram editing, YouTube titles and retention, subtitle checks and Obscura research. The release download URL belongs in the uploader's media-source field. Link viewers to primary sources or Priya's verified social channels. Check manual copy with `python scripts/publish.py check-copy draft.txt`. [Creator skills](docs/creator-skills.md) · [Instagram, Obscura and Buffer guide](docs/tools.md)
- **Measure the result** — Import Studio and Instagram exports for views, watch time, shares and saves. The private discovery log records which surfaces supplied views, which traffic was filtered as organic, and the exact observation window. Read it with `python scripts/discovery.py report`. [Native reports and discovery log](docs/analytics.md) · [First-week comparisons](docs/channel.md#read-the-first-results)
