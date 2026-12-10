# Publishing Priya’s companion article

The [public article](https://priya-yadav-explains.vercel.app/) is a static site in the Vercel project `priya-yadav-explains`. Its HTML, photograph and social preview live in [site/](../site/). The production deployment uses a direct file upload. A Git push alone does not publish edits.

1. Edit the article and cited sources in [index.html](../site/index.html). Preview it from the project root with `python -m http.server 8000 --bind 127.0.0.1 --directory site`, then open `http://127.0.0.1:8000/`.
2. Use the authenticated Vercel connector for the existing project to create a **production** deployment. Upload only the reviewed public files inside `site/` with paths relative to that directory. The article needs no build, environment variables or integrations.
3. Open the public article signed out. Confirm the canonical tag, Open Graph URL and share button point to the branded article address. Open the linked preview and sources. Check the [crawl rules](https://priya-yadav-explains.vercel.app/robots.txt) and [sitemap](https://priya-yadav-explains.vercel.app/sitemap.xml) whenever a public URL changes.

On 10 December 2026 the revised English-first article and its 1200 × 630 English share card went live at the same address. An anonymous check confirmed the heading “The Lok Sabha has 543 seats. Why do 550 and 850 matter?”, the `en-IN` document language, and the canonical URL. All six published files returned HTTP 200 and matched the source bytes.

IndexNow returned **HTTP 202** on first publication while key validation was pending, then **HTTP 200** for a single submission of the revised article. The latter confirms receipt of the update. Search indexing and placement remain unverified. The hex-named text file in `site/` is the public ownership check. Submit another update after a substantive change. [IndexNow protocol and response codes](https://www.indexnow.org/documentation)
