---
name: obscura-research
description: Use the project's standard Obscura browser to read public primary sources and interact with ordinary user-authorized forms.
---

# Obscura research

Open Codex at the project root. If the executable is missing on Windows x64, run `python tools/install_obscura.py`. The trusted project's MCP configuration starts the verified browser through stdio.

1. Open a public primary source with `browser_navigate`. Use `browser_snapshot` for visible controls, `browser_markdown` for article text and `browser_links` for source links.
2. For an authorized form, use references from the latest snapshot. Perform one interaction, take a fresh snapshot and check the result. The reference generation changes between snapshots. Confirm that an announced page transition produced usable controls before moving on.
3. If the page asks to reload, use `browser_reload` in the same session. When a page calls for a human checkpoint, let the owner complete it through the provider's interface. Keep credentials, verification links and private form values out of research notes, screenshots for sharing and Git.
4. For a source citation, record the canonical public link, publisher, publication or revision date when stated, and the precise claim the source supports. Mark any inaccessible content as unverified.

Sources and installed version are recorded in [the tool guide](../../../docs/tools.md).
