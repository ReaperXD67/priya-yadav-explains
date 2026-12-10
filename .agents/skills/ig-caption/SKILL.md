---
name: ig-caption
description: Draft and lint an Instagram Reel caption against the episode's verified claims.
---

# Caption an episode

Read the episode's transcript, sources and language choice. Write a first line that a reader can understand without sound. Include the context missing from the clip and one relevant viewer question if it improves the post. Choose a few subject-specific labels.

Run the local `caption.py` on a UTF-8 caption with `--json` and optional comma-separated `--keywords`. The default 125-character preview approximates a device-dependent fold. Its hashtag and call-to-action patterns primarily recognize English. Review Hindi copy directly. Use lint warnings as editorial prompts. Keep source attribution even when a linter flags it.

Return the exact caption separately from the lint findings. Cite the original publisher for a factual claim. Run `python scripts/publish.py check-copy draft.txt` before pasting a manual caption into a platform. Record the platform post ID only after publication has been verified.
