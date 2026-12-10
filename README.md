# Priya Yadav

Hinglish explainers about Indian civics and geopolitics. This repository holds the channel artwork, episode research, platform-specific captions and publishing workflow.

![Priya Yadav’s channel banner](brand/priya-yadav-banner.jpg)

## First episode

**Lok Sabha ki 850 seats?** Priya explains the difference between the 543 elected seats, the pre-amendment ceiling of 550, and the proposed ceiling of 850. The 2:21 vertical cut includes Roman Hindi captions and a dated legislative update in the post copy. [Read the episode notes and sources](video/README.md) · [Download the video](https://github.com/ReaperXD67/priya-yadav-explains/releases/download/delimitation-v1/delimitation.mp4) · [Get the master](https://github.com/ReaperXD67/priya-yadav-explains/releases/tag/delimitation-v1)

## Use this checkout

The publishing workflow needs Python 3.11+ and FFmpeg’s `ffprobe`. The prepared Desktop copy already includes the upload video. From a fresh clone, use GitHub CLI to restore the episode, then validate it.

```powershell
gh release download delimitation-v1 --repo ReaperXD67/priya-yadav-explains --pattern delimitation.mp4 --dir video
python scripts/publish.py prepare video/post.json
```

- **Channel setup** — [Profile portrait](brand/priya-yadav-profile.jpg), [banner](brand/priya-yadav-banner.jpg), [Studio settings, bios and editorial references](docs/channel.md). Run `python scripts/channel_banner.py prepare` to check the artwork. With the intended channel connected, run `scripts/channel_banner.py apply` using the publisher’s Python environment. The command applies the banner with the existing upload authorization and reads the result from the channel. [YouTube banner API](https://developers.google.com/youtube/data/reference/rest/v3/channelBanners/insert)
- **Publish** — [Direct YouTube and Instagram setup](docs/publishing.md). The publisher checks the destination account, records receipts outside the checkout and can resume an interrupted transfer.
- **Work through an AI assistant** — [Obscura’s native MCP, its browser skill, four editorial skills and Buffer setup](docs/tools.md). Buffer requires the account owner to connect the channels. Give Buffer or the direct Instagram Login route the release download URL above when it asks for the video URL.
- **Measure the result** — [Import real YouTube Studio and Instagram metrics](docs/analytics.md), then use the [first-week comparisons](docs/channel.md#read-the-first-results). Add verified public social post URLs to the episode notes after publication.
