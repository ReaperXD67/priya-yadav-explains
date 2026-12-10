---
name: channel-metrics
description: Read Priya Yadav’s Short and Reel performance with post identity, native windows, numerators, denominators and observation age. Use for a channel health check or an update on reach.
---

# Read the channel’s metrics

From the checkout root, read the most recent saved measurements.

```powershell
python scripts/channel_review.py --format json
```

Use the observed time and platform receipt in each result to describe its freshness. For a current API reading use the authorized `youtube_live_metrics` or `instagram_live_metrics` tool from the [creator MCP](../../../docs/creator-mcp.md). An authorization request or a missing field leaves the current value unknown. For an owner export, use the [CSV reader](../../../docs/analytics.md).

Report one row per platform and measure. Include post, native metric name, window, count, denominator, traffic filter and observation time. A view, engaged view and unique account reached each answer a different question. Give the denominator alongside any percentage. If it is unavailable, label the percentage as platform-reported. With two total views, one additional view can shift a share by tens of percentage points.

End with one decision the available evidence supports, or name the next missing measurement. Keep raw exports, screenshots containing private account details, and observation rows in private storage.

Adapted from Corey Haines’s analytics workflow. [Pinned upstream](https://github.com/coreyhaines31/marketingskills/tree/e3c5fbbd53ff1d45fd9e868025a78f23064383e3/skills/analytics) · [MIT license](../marketingskills-LICENSE.txt)
