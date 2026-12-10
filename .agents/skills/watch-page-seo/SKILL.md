---
name: watch-page-seo
description: Audit Priya’s published article and watch page for public accessibility, internal discovery, crawler instructions and mobile player visibility. Use when a video link or search result is missing.
---

# Audit the public watch path

Follow the reader’s path from the [article](https://priya-yadav-explains.vercel.app/) to **Watch the video**, then resolve the [watch page](https://priya-yadav-explains.vercel.app/watch/lok-sabha-delimitation/). Use the installed Obscura build from the checkout root for the live title.

```powershell
& '.\tools\runtime\obscura-0.2.8\obscura.exe' fetch 'https://priya-yadav-explains.vercel.app/watch/lok-sabha-delimitation/' --obey-robots --eval 'document.title'
```

Check the canonical resolves to this page signed out and that the article and sitemap both link to it. Inspect [robots.txt](https://priya-yadav-explains.vercel.app/robots.txt) and the [sitemap](https://priya-yadav-explains.vercel.app/sitemap.xml). At a narrow phone width, verify a visible player in the first viewport, a descriptive frame title, working fallback links to both platforms, and access to the primary sources. Inspect the player without generating test plays.

Run the [watch-page regressions](../../../tests/test_watch_page.py) before a release. For Google indexing evidence use an authorized Search Console video indexing or URL Inspection report. A public HTTP 200, a passing local test and IndexNow acknowledgment establish different technical facts. Label each with the URL, date, observed outcome and the next specific fix if one is needed. [Publishing and verification](../../../docs/article-hosting.md) · [Google’s video guidance](https://developers.google.com/search/docs/appearance/video)

Adapted from Corey Haines’s seo-audit workflow. [Pinned upstream](https://github.com/coreyhaines31/marketingskills/tree/e3c5fbbd53ff1d45fd9e868025a78f23064383e3/skills/seo-audit) · [MIT license](../marketingskills-LICENSE.txt)
