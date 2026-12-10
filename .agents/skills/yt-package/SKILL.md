---
name: yt-package
description: Review the YouTube title and cover for a Priya Yadav explainer, checking the subject, visual wording and mobile readability before publishing.
---

# YouTube title and cover

Read the relevant episode notes, title, opening shot and proposed cover. Check what the primary sources actually establish. When a proposal, date or estimate matters, keep that qualification visible. Use the channel voice in `docs/channel.md`.

From the checkout root, run the local comparison with the proposed copy:

```powershell
python .agents/skills/yt-package/title.py --title "VIDEO TITLE" --thumb "COVER WORDS" --json
```

For multiple titles, replace `--title "VIDEO TITLE"` with the path to a UTF-8 file containing one candidate per line. Compare the title's opening words with the image, flag avoidable repetition, and read the pair at phone size. For Shorts, consider the actual opening frame separately from the cover seen on channel and discovery surfaces. Keep useful shared topic words when the pairing still gives the viewer new information.

The checker handles Roman Hindi and Devanagari. Its character cutoffs and scores are editorial prompts. Check the visible result on the intended surface. Leave out numbers that the story does not need. Use the channel's measured results for any performance claim.

Apply the [voice guide](../../../docs/creator-skills.md#writing-in-priyas-voice) to new titles and covers. Lead with the subject in English. Keep any Hindi phrase short enough that the topic and qualifier are still clear at a glance.

Provide the proposed title, cover wording and one reason they fit the episode. See [review and provenance](../../../docs/creator-skills.md).
