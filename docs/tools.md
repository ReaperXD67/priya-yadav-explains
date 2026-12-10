# Browser, skills and publishing connections

Reviewed on 10 December 2026.

## Research in Obscura

The project uses the standard Windows x64 release of Obscura 0.2.8. From the project root, Python 3.11 or newer can restore the browser on a new Windows machine. The installer checks the release archive SHA-256 and each extracted file. A second run verifies the installed copy. The unpacked engine stays under `tools/runtime/`.

```powershell
python tools/install_obscura.py
& '.\tools\runtime\obscura-0.2.8\obscura.exe' fetch 'https://example.com' --obey-robots --eval 'document.title'
```

The browser returned `Example Domain` during validation. Its CLI honored a robots restriction on the Instagram embed. The [project configuration](../.codex/config.toml) starts the same binary as a native MCP server through stdio when Codex opens the trusted project root. The [Obscura research skill](../.agents/skills/obscura-research/SKILL.md) describes public-source research and ordinary form navigation. Eleven enabled tools cover reading public pages, interacting with visible controls, reloading a page, and screenshots. Obscura uses session-specific control references. Take a fresh snapshot after each interaction. [Pinned upstream skill](https://github.com/h4ckf0r0day/obscura/blob/v0.2.8/skills/obscura/SKILL.md) · [Release and license](https://github.com/h4ckf0r0day/obscura/tree/v0.2.8)

The native MCP server reported version 0.2.8. All eleven configured tools were present in its tool list. A live check navigated to the example page, read its title, reloaded the same page, and read the title again.

## Editorial skills

Eleven Instagram skills are installed in this project. Open the repository in a fresh Codex chat to discover them. The upstream collection contains thirteen entries at commit `d03c56bb598be770c60b201f94237e5d1a4268a6`. Each installed instruction file has been adapted for Priya’s explainers. [Upstream repository and revision](https://github.com/Jakeschincariol/instagram-agent-skill/tree/d03c56bb598be770c60b201f94237e5d1a4268a6) · [MIT copyright and license](../.agents/skills/instagram-agent-skill-LICENSE.txt)

| Upstream entry | Project decision | Example task |
| --- | --- | --- |
| [ig-plan](../.agents/skills/ig-plan/SKILL.md) | Installed | Plan one recording slot and a companion carousel, with the question, source, timezone and outstanding fact check. |
| [ig-viral](../.agents/skills/ig-viral/SKILL.md) | Installed | Compare Reel views at 24 hours against each account's own 24-hour baseline. Retain the source and identify one editorial choice to test. |
| [ig-reel](../.agents/skills/ig-reel/SKILL.md) | Installed | Write a sourced opening and time a first read of the script. |
| [ig-human](../.agents/skills/ig-human/SKILL.md) | Installed as a spoken editing guide | Shorten a spoken line while keeping the proposal qualifier, legal meaning and original attribution. Automatic character removal can change Indic text, so editing is manual. |
| [ig-caption](../.agents/skills/ig-caption/SKILL.md) | Installed | Check the first line, legibility, topic hashtags and source context. Review Hindi hashtags manually. |
| [ig-carousel](../.agents/skills/ig-carousel/SKILL.md) | Installed | Storyboard the three seat figures with a slide-level source and alt text for every visual. |
| [ig-story](../.agents/skills/ig-story/SKILL.md) | Installed | Draft a viewer question, an answer frame and a link to the source. |
| [ig-repurpose](../.agents/skills/ig-repurpose/SKILL.md) | Installed | Find an independently understandable clip, its exact timecode and reusable credits. |
| [ig-profile](../.agents/skills/ig-profile/SKILL.md) | Installed | Review the proposed handle, bio, cover and future pinned introduction. |
| [ig-reply](../.agents/skills/ig-reply/SKILL.md) | Installed | Draft a public answer to a genuine question or correction under a channel episode. |
| [ig-audit](../.agents/skills/ig-audit/SKILL.md) | Installed | Review first-party retention, shares, saves and watch time at comparable post ages. |
| [ig-comment](https://github.com/Jakeschincariol/instagram-agent-skill/tree/d03c56bb598be770c60b201f94237e5d1a4268a6/skills/ig-comment) | Deferred | The upstream daily engagement round is aimed at placing comments on other accounts. Viewer questions are covered by `ig-reply`. |
| [ig-dm](https://github.com/Jakeschincariol/instagram-agent-skill/tree/d03c56bb598be770c60b201f94237e5d1a4268a6/skills/ig-dm) | Deferred | Sales pitches, keyword delivery and follow-up campaigns fall outside the channel's editorial work. |

The offline Python tools run directly from the project root.

```powershell
python -X utf8 .agents/skills/ig-reel/hookscore.py --hook "Why are there 543 elected Lok Sabha seats?" --json
'Why are there 543 elected Lok Sabha seats?' | python -X utf8 .agents/skills/ig-reel/beats.py - --target 6 --json
'India has 543 elected Lok Sabha seats. What determines those numbers? Save this explanation.' | python -X utf8 .agents/skills/ig-caption/caption.py - --keywords "Lok Sabha" --json
"account`tage_hours`tviews`tmedian`thook`nExample`t24`t900`t600`tWhat is a seat ceiling?" | python -X utf8 .agents/skills/ig-viral/swipe.py - --age-hours 24 --json
```

The sample caption passed the linter. The timing script estimated 2.91 seconds at 165 words per minute. The synthetic comparison produces a 1.5× ratio. The adapted `swipe.py` accepts exact counts, filters by observation age, and leaves a missing or zero median unranked. Its example counts are test data. The Reel and caption scripts and the two JSON reference files retain their upstream contents. English-language pattern matches have limited value for Hindi copy. Check the recorded timing and use the channel's own published results. [Instagram Professional Dashboard guidance](https://about.fb.com/news/2024/10/best-practices-education-hub-creators-instagram/)

## Connect Instagram and YouTube over MCP

Buffer's hosted service supports both platforms on its free plan. The [project MCP configuration](../.codex/config.toml) exposes account and channel lookup, post creation and editing, post status and metrics. Buffer OAuth applies to the entire connected Buffer account. Use the account that owns the Priya channels. [Buffer service](https://buffer.com/mcp) · [Tool definitions and access limits](https://developers.buffer.com/guides/integrations/mcp.html)

1. In Buffer, connect Priya's YouTube channel and professional Instagram account through the providers' sign-in screens.
2. Open this trusted project in Codex. Use the Buffer sign-in action or run `.\tools\codex-buffer.ps1 mcp login buffer` in PowerShell. The wrapper also works with `mcp get buffer --json` to inspect the connection settings. It supplies the project configuration directly to CLI versions that only consult user-level settings for the MCP management commands. OAuth credentials belong in the client's credential store. [Codex MCP setup](https://developers.openai.com/codex/mcp/)
3. Use `get_account` and `list_channels` to confirm the publishing destinations. Put the fetchable HTTPS video URL in Buffer's media-source field. The viewer-facing title, description and caption come from the checked episode manifest. Attach original publisher citations when relevant. For copy edited in Buffer, run `python scripts/publish.py check-copy draft.txt` on the final text. Supply the Instagram Reel type and feed-sharing preference and the YouTube category. Use one publishing route for a given episode.
4. Store the returned Buffer post IDs. Read `get_post` for both destinations. A queue or scheduling receipt records a future action. Check the sent status and the resulting platform links to establish publication.

### On-demand Buffer insights

On 10 December 2026, authenticated `get_account` verified Priya’s owner workspace and `list_channels` returned two connected, unlocked channels: Instagram **@priyayadavexplains** and YouTube **Priya Yadav**. Both original videos were published before the Buffer connection. Buffer returned each as `sent` with `via: network`, matching the platform post ID and saved text. The existing Free account returned per-post and per-channel metrics for that day. [Published episode receipts](../video/public-receipts.json)

- **Instagram Reel** — The per-post response included views, reach, saves, shares, reactions, comments, engagement rate, total time watched and average time watched. Its refresh timestamp was 14:12:22 UTC. Preserve the units in the returned metric descriptions when interpreting watch time.
- **YouTube Short** — The per-post response included views, reactions, comments and engagement rate. Its refresh timestamp was 14:15:58 UTC. [Native discovery and retention reports](analytics.md)

From the project root, start Codex with only Buffer’s five read tools enabled:

```powershell
.\tools\codex-buffer.ps1 read-only mcp get buffer --json
.\tools\codex-buffer.ps1 read-only
```

Ask for Priya’s current Buffer report. Verify the owner with `get_account`, then call `list_channels` for that organization. For each verified channel, use `list_posts` with its channel ID and status `sent`, then `get_post` with `includeMetrics=true`. Match the external post link to the public receipt before assigning metrics. Report the metric refresh time alongside the values. Query `get_aggregated_post_metrics` separately by channel and attach its date range. The aggregate can cover multiple posts. Buffer refreshes metrics daily and limits the start of a Free-plan aggregate to the last 31 days. Native-only metrics, such as Shorts-feed views and non-follower view share, remain available through the private observation workflow when recorded. [Buffer tool definitions and limits](https://developers.buffer.com/guides/integrations/mcp.html)

## What the linked Reel establishes

The public embed identifies @ai.with.hemant and describes a Claude workflow for planning one week of Instagram Reels. The caption directs viewers to the creator's bio for a guide. The public post metadata dates it to 6 December 2026. At inspection, the embed displayed 67,424 likes and 24,577 comments. Those counters measure reactions to the creator's post. They do not measure how other accounts performed after following the tutorial.

The caption identifies no MCP provider or YouTube upload tool. The public profile and embed did not expose a guide URL or transcript in the rendered text available for inspection. The demonstrations inside the video and the identity of the connector remain unverified. Buffer's own documentation separately establishes the two-platform publishing workflow above. [Original Instagram post](https://www.instagram.com/p/DgnEpP1KMKP/) · [Public captioned embed](https://www.instagram.com/p/DgnEpP1KMKP/embed/captioned/) · [Creator profile](https://www.instagram.com/ai.with.hemant/)

## Upstream decisions

| Component | Version and license | Decision |
| --- | --- | --- |
| [Obscura](https://github.com/h4ckf0r0day/obscura/releases/tag/v0.2.8) | v0.2.8, 30 Nov 2026. Apache-2.0. | Adopt the standard archive. A portable engine and two runtime DLLs suffice. No Node install or system PATH change required. |
| [Instagram agent skills](https://github.com/Jakeschincariol/instagram-agent-skill/tree/d03c56bb598be770c60b201f94237e5d1a4268a6) | d03c56b, 13 Sep 2026. MIT. Two commits on the inspected branch. | Eleven of thirteen entries adapted. The four command-line tools run locally with Python's standard library. |
| [Google API Python Client](https://github.com/googleapis/google-api-python-client/tree/d168b03d2c6786a788fd02aac66f6c54f3e5dec3) | d168b03, 8 Dec 2026. Apache-2.0. | Reference for YouTube's OAuth and media upload patterns. The official API supports video upload with metadata. [YouTube video upload](https://developers.google.com/youtube/data/reference/rest/v3/videos/insert) |
| [Meta Reels publishing samples](https://github.com/fbsamples/reels_publishing_apis/tree/7bf98f94e75d841ecc9612c0061881d1d713c6bd) | 7bf98f9, 17 Sep 2026. Custom license restricted to use with Facebook services and APIs. | Reference only. Consult current Meta documentation for the selected login type, permission names, and container lifecycle. [Content publishing](https://developers.facebook.com/documentation/instagram-platform/content-publishing) |
| [Self-hosted Instagram MCP](https://github.com/pratikgh0se/instagram-mcp/tree/8d76f6c924f0424e56923a2911183170a8d3144a) | 8d76f6c, 2 Nov 2026. MIT. Node 22.13+, MCP SDK and Zod. | Defer. It adds an Instagram-only server and developer credentials. The hosted Buffer connection covers both requested platforms. |
