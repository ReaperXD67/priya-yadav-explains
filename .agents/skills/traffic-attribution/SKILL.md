---
name: traffic-attribution
description: Identify which measured surfaces delivered discovery to Priya’s existing videos and distinguish recorded referrals from incremental reach. Use for feed, search, article or campaign attribution.
---

# Trace an episode’s discovery

Identify the exact post from the [public receipts](../../../video/public-receipts.json). Read the available source evidence.

```powershell
python scripts/discovery.py report
```

For each source record platform, metric, period, traffic scope, source count, total and unit when shown. YouTube’s Shorts feed, search and external traffic are separate native surfaces. Instagram’s Reels tab or Explore provides a surface only when the insights name it. A non-follower may arrive through several surfaces. Retain overlapping categories independently.

A source row labeled “External” alone cannot identify Priya’s article or a community. Only attribute a visit or view to a specific referrer when the platform or authorized site analytics names that referrer for the relevant period. A public link, a successful indexing submission, and a click each document different events. Keep unknown traffic unattributed. Platforms may count the same person independently.

Report what the source shows, which referrals remain unidentified and what alternative explanations apply. A before-and-after change can motivate a new measurement. Estimating additional reach caused by distribution requires a defensible counterfactual. [Discovery metric definitions and windows](../../../docs/analytics.md)

Adapted from Corey Haines’s attribution workflow. [Pinned upstream](https://github.com/coreyhaines31/marketingskills/tree/e3c5fbbd53ff1d45fd9e868025a78f23064383e3/skills/attribution) · [MIT license](../marketingskills-LICENSE.txt)
