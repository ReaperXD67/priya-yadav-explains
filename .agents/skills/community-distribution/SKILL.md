---
name: community-distribution
description: Evaluate relevant public discussions and draft a disclosed, useful source-first contribution about an existing Priya Yadav episode. Use when considering Reddit, an article or another publication.
---

# Share an episode where it answers a question

Choose a specific current discussion, publication request or community with a clear editorial fit. Check its current posting, disclosure and self-promotion rules, pinned instructions, and any identity or moderator-approval requirements. Save the rule URL, date and the reader’s actual question. If the venue disallows the contribution, record the reason and move on.

Draft a self-contained answer that adds a useful fact or worked example, cites the primary document and dates any claim that may change. When sharing Priya’s own work, identify the affiliation truthfully. Use the [watch page](https://priya-yadav-explains.vercel.app/watch/lok-sabha-delimitation/) or [source article](https://priya-yadav-explains.vercel.app/) only where the community permits the link and it helps the reader. Use an authorized account and the scope already requested for the specific distribution. Review a private UTF-8 draft with the project’s copy checker before sending.

```powershell
$draft = Read-Host 'Path to the private UTF-8 draft'
python scripts/publish.py check-copy $draft
```

Verify the final post or submission URL and retain its date. One useful contribution can stand on its own. Avoid duplicate submissions, manufactured engagement and requests for votes. For Reddit, consult the [spam guidance](https://support.reddithelp.com/hc/en-us/articles/360043504051-Spam) plus the individual community’s rules. To assess outcomes, use the [traffic attribution skill](../traffic-attribution/SKILL.md).

Adapted from Corey Haines’s community-marketing workflow. [Pinned upstream](https://github.com/coreyhaines31/marketingskills/tree/e3c5fbbd53ff1d45fd9e868025a78f23064383e3/skills/community-marketing) · [MIT license](../marketingskills-LICENSE.txt)
