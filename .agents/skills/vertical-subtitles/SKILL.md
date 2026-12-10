---
name: vertical-subtitles
description: Review timing, line length and reading speed of Roman Hindi, English or other SRT sidecars against a prepared YouTube Short and Instagram Reel.
---

# Check vertical-video captions

Use the real episode manifest and the SRTs made for that export. The checker hashes and probes the selected video through the existing publisher. It reads the caption files and reports the fastest intervals, their text, the longest line and maximum lines per cue. It exits with an error for missing cues, overlaps, invalid times, empty text or cues past the video.

From the repository root, use the project-local [subtitle QA environment](../../../video/README.md#recheck-the-subtitles).

~~~powershell
$qa = '.\tools\runtime\subtitle-qa\Scripts\python.exe'
& $qa .agents/skills/vertical-subtitles/check.py video/post.json video/delimitation.hi-Latn.srt video/delimitation.en.srt
~~~

Review the fastest cues while the video plays. Keep legal qualifications, quoted wording, dates and units. A transcription can hold slightly longer in a real pause. A translation can use a shorter equivalent. Check every changed cue against the neighbouring speech. Treat reading speed as an editorial measurement, allowing for differences between scripts and individual readers.

On YouTube, add each SRT as its own timed track in Studio. On Instagram, preview the rendered captions with sound muted and the Reel interface visible. Where captions already appear in the video, check readability before enabling any automatic captions. [YouTube timed captions](https://support.google.com/youtube/answer/2734796) · [Meta Reels publishing](https://github.com/fbsamples/reels_publishing_apis/tree/7bf98f94e75d841ecc9612c0061881d1d713c6bd/insta_reels_publishing_api_sample)
