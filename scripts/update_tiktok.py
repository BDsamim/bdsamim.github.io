"""Best-effort TikTok updater: merge newest @bdsamim video links into data/tiktok.txt.

TikTok has no public RSS/API without an approved app token, so this reads the
public profile page and extracts video ids. Any failure (login wall, block,
layout change) keeps the existing file untouched and exits 0.
"""
import pathlib, re, urllib.request

USER = "bdsamim"
OUT = pathlib.Path(__file__).resolve().parent.parent / "data" / "tiktok.txt"
ID_RE = re.compile(r"(?:/video/|\"id\"\s*:\s*\")(\d{18,20})")

def main():
    old_lines = OUT.read_text(encoding="utf-8").splitlines() if OUT.exists() else []
    old_ids = []
    for line in old_lines:
        m = re.search(r"/video/(\d+)", line)
        if m and not line.strip().startswith("#"):
            old_ids.append(m.group(1))
    try:
        req = urllib.request.Request(
            f"https://www.tiktok.com/@{USER}",
            headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36",
                     "Accept-Language": "en-US,en;q=0.9"})
        with urllib.request.urlopen(req, timeout=30) as r:
            html = r.read().decode("utf-8", "ignore")
    except Exception as e:
        print(f"warning: TikTok fetch failed ({e}); keeping existing links")
        return
    # ids on the profile page, in page order (newest first); snowflake ids also sort by time
    found = []
    for vid in ID_RE.findall(html):
        if vid not in found:
            found.append(vid)
    # sanity: only trust ids at least as new as the newest known one, cap additions
    if old_ids:
        floor = max(int(i) for i in old_ids)
        found = [i for i in found if int(i) >= floor]
    new = [i for i in sorted(found, key=int, reverse=True) if i not in old_ids][:10]
    if not new:
        print(f"TikTok: no new videos found ({len(found)} ids seen); keeping existing links")
        return
    header = [l for l in old_lines if l.strip().startswith("#")]
    body = [l for l in old_lines if l.strip() and not l.strip().startswith("#")]
    lines = header + [""] + [f"https://www.tiktok.com/@{USER}/video/{i} | politics" for i in new] + body + [""]
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"TikTok: added {len(new)} new videos {new}")

if __name__ == "__main__":
    main()
