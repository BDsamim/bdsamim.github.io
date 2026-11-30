# BDsamim website

- `index.html` — the whole site (Bangla / English).
- `assets/photo.jpg` — put your photo here (portrait, about 800×1000).
- `data/videos.json` — filled automatically every hour from the YouTube channel.
- `data/links.json` — optional: Facebook / Instagram / TikTok links, category or day number per video.
- Edit your social links and email in the `CONFIG` block at the top of the script in `index.html`.

Auto-update: `.github/workflows/update-videos.yml` runs `scripts/update_videos.py` every hour.
Tip: put the day number in the title, e.g. "Day 94 | ..." or "দিন ৯৪ | ...", so the 365 counter updates by itself.
