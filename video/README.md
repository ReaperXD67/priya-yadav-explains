# Lok Sabha delimitation | 543, 550 aur 850 mein farq kya hai?

Priya Yadav’s first episode explains how delimitation connects Lok Sabha representation with women’s reservation. The opening identifies 850 as the proposed constitutional cap. The video dates its legislative status to 8 December 2026. Both post captions include the subsequent ratifications reported on 10 December.

**Published on YouTube and Instagram, 10 December 2026.** Both accounts use **@priyayadavexplains**. YouTube Studio lists Hindi audio, Education → Concept overview, public like counts and both manually uploaded subtitle tracks. Its publication checks reported no issues. Studio also confirmed the English title and description as published. Instagram confirmed sharing the original 9:16 video, and the Reel was verified in the profile grid. [Watch the Short](https://www.youtube.com/shorts/weZwqWu7iwQ) · [Watch the Reel](https://www.instagram.com/priyayadavexplains/reel/DgxKRQxhOLN/) · [Public receipts](public-receipts.json)

| File | Use |
| --- | --- |
| [delimitation.mp4](https://github.com/ReaperXD67/priya-yadav-explains/releases/download/delimitation-v1/delimitation.mp4) | Finished 9:16 upload for both platforms. Save it as `video/delimitation.mp4` in a fresh clone. |
| [cover.jpg](cover.jpg) | Frame at 59.2 seconds showing the proposed 550 → 850 ceiling and bill clause. Select it in the main YouTube mobile app. The Reel publisher uses 59,200 ms. The number, maximum-strength heading and bill citation remain visible in a centered 3:4 crop. |
| [post.json](post.json) | YouTube title and description, Instagram caption and cover time, and SHA-256 of the prepared media file |
| [English YouTube metadata](localizations.en.json) | Published localized title, “Lok Sabha delimitation \| Why do 543, 550 and 850 all matter?”, plus the English description, citations and credits |
| [Companion article](https://priya-yadav-explains.vercel.app/) | Priya’s reader-facing explanation with the bill texts, a seat-count diagram and the dated legislative status. |
| [Hindi subtitles in Roman script](delimitation.hi-Latn.srt) · [English subtitles](delimitation.en.srt) | Both timed tracks were uploaded manually and published on YouTube. The MP4 also carries Roman Hindi captions. |

## Editorial checks

- **543** is the number of elected seats. **550** is the pre-amendment ceiling. **850** is the ceiling proposed in clause 4. PRS estimates 824 seats when the 50% increase is applied separately to states and union territories and rounded up. [Bill text](https://egazette.gov.in/WriteReadData/2026/278320.pdf) · [PRS calculation and passage dates](https://prsindia.org/billtrack/the-constitution-132nd-amendment-bill-2026)
- The amendment cleared the Lok Sabha on 1 December and the Rajya Sabha on 3 December. All India Radio's 07:30 IST bulletin on 10 December recorded nine state ratifications, including Mizoram, Meghalaya and Arunachal Pradesh on 9 December. The post copy uses the dated events so that a new vote does not invalidate a running total. Check for later ratification, presidential assent or commencement if publishing on a later date. [All India Radio bulletin](https://newsonair.gov.in/wp-content/uploads/2026/12/kohima-4.pdf) · [Ratification procedure](https://newsonair.gov.in/rajya-sabha-secretariat-asks-state-legislatures-to-ratify-womens-reservation-bill-before-presidential-assent/)
- The 2023 amendment provided for women's reservation. The 2026 bill would bring it into effect after the first delimitation following commencement. 2029 is the government's stated implementation target. [Bill text](https://egazette.gov.in/WriteReadData/2026/278320.pdf) · [Government's stated target](https://ddnews.gov.in/en/lok-sabha-approves-with-two-third-majority-consideration-for-voting-on-constitution-amendment-bill/)

## Media and rights

The presenter and voice are from the supplied take. The drawings, composite set and diagrams are editorial graphics. Both posts credit NASA GIBS for the satellite maps. [GIBS acknowledgments](https://nasa-gibs.github.io/gibs-api-docs/)

The music is “Deep Techno Ambience” by Alejandro Magaña (A. M.), Mixkit item 134. The production copy matched the installed asset byte for byte. Fourteen sampled effects matched the corresponding library files, eleven licensed by Mixkit and three listed as Freesound CC0. The production also synthesizes effects. The Mixkit licenses permit distributing the finished web video. Raw music and effect files are excluded from this package. A rights-management or stock redistribution license is outside the scope of this release. YouTube blocks Shorts over one minute while an active Content ID claim exists. The claim check occurs on YouTube after upload. [Music and artist](https://mixkit.co/free-stock-music/techno/) · [Music license](https://mixkit.co/license/modal/musicFree/) · [Effects license](https://mixkit.co/license/modal/sfxFree/) · [YouTube Shorts policy](https://support.google.com/youtube/answer/15424877)

## Local validation

The distribution copy is 86,782,173 bytes, down from 257,101,222 bytes. It contains 4,238 frames at nominal 30 fps, 1080 × 1920 progressive H.264, 48 kHz stereo AAC and 141.29 seconds of media. The MP4 metadata precedes the media payload. FFmpeg decoded the entire file without errors and measured −14.1 LUFS integrated and −0.89 dBTP true peak. The first three flash frames were replaced with the following picture, and the proposed-cap label is visible throughout the 3.8-second hook. The cover comes directly from this export.

Both subtitle tracks have 47 timed cues with at most two lines per cue. Representative frames and the cover were inspected. YouTube's public player returned a playable result. Instagram accepted the Reel and its supplied cover. [Meta Reel specifications](https://github.com/fbsamples/reels_publishing_apis/blob/main/insta_reels_publishing_api_sample/README.md)

### Recheck the subtitles

Thirteen English cues were edited for reading speed. Peak speed fell from 26.98 to 20.11 characters per second. The number of English cues above 20 fell from ten to one. In the Roman Hindi track, the question at 0:12 stays visible for an extra 308 ms in the following pause. This reduced peak speed from 26.50 to 24.02 while preserving every transcribed word. Every cue in both languages starts at its original time.

Run the following PowerShell commands from the repository root with uv and Python 3.14. The optional QA environment uses pysubs2 1.9.1, a pure-Python MIT-licensed SRT parser released on 30 October 2026. The publishing environment runs independently. [PyPI release and wheel](https://pypi.org/project/pysubs2/1.9.1/) · [Pinned license](https://github.com/tkarabela/pysubs2/blob/6371ae8bc2f9fed19aeb51a8e09d920e8bb86ce5/LICENSE.txt)

```powershell
$subtitlePython = '.\tools\runtime\subtitle-qa\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $subtitlePython)) { uv venv --python 3.14 tools/runtime/subtitle-qa }
'pysubs2==1.9.1 --hash=sha256:4210ebedc54e8272e741fc5888a1721f74056bbd91b7aac7cc90b6559cd055b4' | uv pip install --python $subtitlePython --only-binary :all: --require-hashes --no-deps -r -

@'
from pathlib import Path
import pysubs2

for filename in ("delimitation.en.srt", "delimitation.hi-Latn.srt"):
    track = pysubs2.load(Path("video") / filename, encoding="utf-8")
    assert len(track) == 47
    previous_end = 0
    speeds = []
    for cue in track:
        lines = cue.plaintext.splitlines()
        assert 1 <= len(lines) <= 2 and max(map(len, lines)) <= 43
        assert previous_end <= cue.start < cue.end <= 141288
        previous_end = cue.end
        speeds.append(len(" ".join(lines)) * 1000 / cue.duration)
    print(filename, "peak", round(max(speeds), 2), "characters per second")
'@ | & $subtitlePython -
```
