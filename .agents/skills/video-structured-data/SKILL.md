---
name: video-structured-data
description: Validate the visible episode, VideoObject JSON-LD, video sitemap, thumbnail and YouTube identity on Priya’s watch page. Use when maintaining episode search metadata.
---

# Verify the video’s search metadata

Run the page-specific checks from the checkout root.

```powershell
python -m unittest discover -s tests -p test_watch_page.py
```

Compare the [watch page](../../../site/watch/lok-sabha-delimitation/index.html) and [video sitemap](../../../site/sitemap.xml) against the [published receipts](../../../video/public-receipts.json). Verify the embedded video ID, actual player URL, canonical watch page, title, thumbnail, duration and publication timestamp. Take publication time from the platform’s public metadata and verify thumbnail accessibility and dimensions. The date of a site deployment is a separate event.

In production, confirm that the player is present in the initial HTML and that metadata represents the visible video. Where a property lacks evidence, omit that property until it can be verified. Do not invent engagement counts, ratings, timestamps or subtitles. Save the checked URLs and specific validation results. Use the [Google Rich Results Test](https://search.google.com/test/rich-results) for platform validation and Search Console for observed indexing. [Google VideoObject documentation](https://developers.google.com/search/docs/appearance/structured-data/video)

Adapted from Corey Haines’s schema workflow. [Pinned upstream](https://github.com/coreyhaines31/marketingskills/tree/e3c5fbbd53ff1d45fd9e868025a78f23064383e3/skills/schema) · [MIT license](../marketingskills-LICENSE.txt)
