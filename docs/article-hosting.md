# Publishing Priya’s article and watch page

The [companion article](https://priya-yadav-explains.vercel.app/) explains the seat calculations and links to primary sources. Its [watch page](https://priya-yadav-explains.vercel.app/watch/lok-sabha-delimitation/) plays the original YouTube Short on request and also links to the Instagram Reel. Both pages live in [site/](../site/) and deploy to the existing Vercel project `priya-yadav-explains` using a direct file upload.

## Preview and deploy

1. Edit the [article](../site/index.html), [watch page](../site/watch/lok-sabha-delimitation/index.html) or [video sitemap](../site/sitemap.xml). Verify episode links against the [published receipts](../video/public-receipts.json). YouTube’s [oEmbed response](https://www.youtube.com/oembed?url=https%3A%2F%2Fwww.youtube.com%2Fwatch%3Fv%3DweZwqWu7iwQ&format=json) supplies the thumbnail. Its public watch-page metadata supplies the upload timestamp and 141-second duration.
2. From the project root run `python -m unittest discover -s tests -p test_watch_page.py`, then `python -m http.server 8000 --bind 127.0.0.1 --directory site`. In a browser, follow **Watch the video** from `http://127.0.0.1:8000/`. Check the player, direct platform links and the return link to the sources at a phone width.
3. Use the authenticated Vercel connector for the existing project to create a production deployment containing the reviewed files inside `site/` at their relative paths. The pages need no build or environment variables. Git pushes update the repository. The direct deployment updates the public site.
4. Open both canonical URLs signed out. Check the player, share preview, [crawl rules](https://priya-yadav-explains.vercel.app/robots.txt) and [video sitemap](https://priya-yadav-explains.vercel.app/sitemap.xml). After a substantive update, submit the changed canonical URLs in a single IndexNow request. The hex-named text file in `site/` is the public ownership check. [IndexNow protocol](https://www.indexnow.org/documentation)

## Production verification

On 10 December 2026 all seven public files returned HTTP 200 and matched the reviewed source bytes. Obscura confirmed that the watch page loads the original Short in an iframe. YouTube reported that the video can be embedded. Layout checks at 320, 390, 768 and 1440 pixels found the player in the first viewport and no horizontal overflow.

IndexNow returned HTTP 200 for the article and watch URL in the same submission. Indexing, search placement and additional views have yet to be measured. Google describes the conditions for appearing in video results and how to review indexed videos in Search Console. [Google video search guidance](https://developers.google.com/search/docs/appearance/video)
