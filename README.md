# Priya Yadav

**Priya Yadav** covers Indian civics and geopolitics in Hinglish. Her YouTube channel is live at **@priyayadavexplains**. Its profile includes the channel description and an **Episode sources** link. The Home tab is enabled with YouTube’s built-in Shorts section. [YouTube channel](https://www.youtube.com/@priyayadavexplains)

![Priya Yadav’s channel banner](brand/priya-yadav-banner.jpg)

## First episode

**543 seats aur 850 ka prastaav | Lok Sabha delimitation.** Priya explains the difference between the 543 elected seats, the pre-amendment ceiling of 550, and the proposed ceiling of 850. The 2:21 vertical cut includes Roman Hindi captions and a dated legislative update in the post copy. [Read the episode notes and sources](video/README.md) · [Download the video](https://github.com/ReaperXD67/priya-yadav-explains/releases/download/delimitation-v1/delimitation.mp4) · [Get the master](https://github.com/ReaperXD67/priya-yadav-explains/releases/tag/delimitation-v1)

The Short went public on **10 December 2026** with Hindi audio and separate Hindi (Roman script) and English subtitle tracks. The Instagram account and first Reel are pending. [Watch the YouTube Short](https://www.youtube.com/shorts/weZwqWu7iwQ)

## Use this checkout

The publishing workflow needs Python 3.11+ and FFmpeg’s `ffprobe`. The prepared Desktop copy already includes the upload video. From a fresh clone, use GitHub CLI to restore the episode, then validate it.

```powershell
gh release download delimitation-v1 --repo ReaperXD67/priya-yadav-explains --pattern delimitation.mp4 --dir video
python scripts/publish.py prepare video/post.json
```

- **Channel setup** — [Profile portrait](brand/priya-yadav-profile.jpg), [banner](brand/priya-yadav-banner.jpg), [Studio settings, bios and editorial references](docs/channel.md). Run `python scripts/channel_banner.py prepare` to check the artwork. With the intended channel connected, run `scripts/channel_banner.py apply` using the publisher’s Python environment. The command applies the banner with the existing upload authorization and reads the result from the channel. [YouTube banner API](https://developers.google.com/youtube/data/reference/rest/v3/channelBanners/insert)
- **Publish** — The publisher checks the destination account and keeps transfer sessions private. A fresh checkout recognizes this episode's published YouTube ID by its file hash. [Publishing guide](docs/publishing.md) · [Public receipt](video/public-receipts.json)
- **Work through an AI assistant** — Use the [YouTube title and cover review](docs/creator-skills.md) before upload. The [Instagram, Obscura and Buffer guide](docs/tools.md) covers eleven Instagram editorial skills, the browser skill and both MCP connections. Once the channels are connected, use the episode download URL for workflows that ask for a hosted video.
- **Measure the result** — [Import real YouTube Studio and Instagram metrics](docs/analytics.md), then use the [first-week comparisons](docs/channel.md#read-the-first-results). Add verified public social post URLs to the episode notes after publication.
