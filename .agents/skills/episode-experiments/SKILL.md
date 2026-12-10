---
name: episode-experiments
description: Design a one-variable editorial comparison for future Shorts or Reels and interpret small or uneven cohorts. Use when testing an opening, title or explanatory format.
---

# Test an editorial choice

Write down the question, unit of comparison, change, expected direction, primary measure, guardrail and observation window before seeing results. Example question: do future clips that open with the numerical puzzle hold viewers of a short civics explanation? Use YouTube’s stayed-to-watch metric for the opening and average percentage viewed as a guardrail. Use the platform’s actual denominator and report it when available.

```powershell
python scripts/discovery.py report --window first-24h
```

That command reads existing discovery rows, which describe source surfaces and audience mix. Read the primary outcome and guardrail from the relevant Studio or Insights card or a verified export. Match the same platform and post age, then describe differences in topic, runtime, release conditions and traffic scope.

Call a comparison randomized only when a platform or experiment actually allocated viewers randomly and exposes the outcome for both arms. Organic comparisons across clips are observational. Record the number of comparable episodes and the underlying counts. Set the observation period and, for a controlled test, the minimum useful effect and planned sample size in advance. With a single eligible episode, record a baseline and defer the comparison. Preserve the existing published Short and Reel as their own baseline. [Measurement guidance](../../../docs/analytics.md)

Adapted from Corey Haines’s ab-testing workflow. [Pinned upstream](https://github.com/coreyhaines31/marketingskills/tree/e3c5fbbd53ff1d45fd9e868025a78f23064383e3/skills/ab-testing) · [MIT license](../marketingskills-LICENSE.txt)
