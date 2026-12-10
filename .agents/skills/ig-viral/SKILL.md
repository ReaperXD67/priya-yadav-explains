---
name: ig-viral
description: Research Reel ideas using primary sources, accessible editorial examples and same-age view comparisons, with an offline TSV ranking helper.
---

# Research a Reel idea

Choose a question with an identifiable source. Read the accessible examples and record their public URL, the observation date, their format and how they explain the point. For news, use primary records to check the factual claim independently. Select one technique worth testing, such as showing a map before naming the route. Write a new script in Priya's voice.

For a quantitative comparison, collect exact Instagram view counts at the same post age. Use the median for comparable recent posts on the same account at that age. Keep the sample size and how the median was calculated in the research notes. A screenshot taken today rarely establishes a 24-hour count for an older post. A missing baseline leaves the ratio unknown.

`swipe.py` accepts a UTF-8 TSV with column names `account`, `age_hours`, `views`, `median` and `hook`. An optional `source` column keeps the public reference with the observation. Use whole views and a nonnegative numerical median. The script ranks one age window at a time. It prints the data used and preserves unranked rows.

```powershell
python -X utf8 .agents/skills/ig-viral/swipe.py captured.tsv --age-hours 24 --json
```

**Example.** In a hypothetical 24-hour sample, 900 views against the account's 600-view median is 1.5×. That result suggests an example to read. Its topic, news cycle and distribution may also explain the difference.
