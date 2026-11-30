# BDsamim website

- `index.html` — the whole site (Bangla / English).
- `assets/photo.jpg` — put your photo here (portrait, about 800×1000).
- `data/videos.json` — filled automatically every hour from the YouTube channel.
- `data/links.json` — optional: Facebook / Instagram / TikTok links, category or day number per video.
- Edit your social links and email in the `CONFIG` block at the top of the script in `index.html`.

Auto-update: `.github/workflows/update-videos.yml` runs `scripts/update_videos.py` every hour.
Tip: put the day number in the title, e.g. "Day 94 | ..." or "দিন ৯৪ | ...", so the 365 counter updates by itself.

## SEO files

- `sitemap.xml` lists the site's four public HTML pages.
- `robots.txt` allows public crawling and points search engines to the sitemap.
- Each page has a canonical URL, search description, Open Graph and Twitter preview metadata.
- The home page includes Organization, WebSite and WebPage structured data for the BDsamim brand.
- Keep the canonical domain as `https://bdsamim.github.io/` unless the site is moved to a custom domain.
- After publishing, add `https://bdsamim.github.io/sitemap.xml` in Google Search Console.
- Search ranking and indexing are controlled by search engines and are not guaranteed.


## Dark Premium redesign

The site now uses `assets/premium.css` for the shared Dark Premium visual system. The homepage keeps the bilingual interface, YouTube video feed loader, 365-day progress display, SEO metadata, and social links. Platform pages share the same visual theme.
