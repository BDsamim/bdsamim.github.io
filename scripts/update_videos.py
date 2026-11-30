"""Fetch the latest videos from the BDsamim YouTube channel feed and merge them into data/videos.json.

Runs automatically from GitHub Actions (see .github/workflows/update-videos.yml).
Old videos are kept: the feed only lists the newest ~15, so we merge instead of replace.
"""
import json
import pathlib
import urllib.request
import xml.etree.ElementTree as ET

CHANNEL_ID = "UCtvKboha0Eir0uK1ULgoVFw"
FEED = f"https://www.youtube.com/feeds/videos.xml?channel_id={CHANNEL_ID}"
OUT = pathlib.Path(__file__).resolve().parent.parent / "data" / "videos.json"

NS = {
    "a": "http://www.w3.org/2005/Atom",
    "yt": "http://www.youtube.com/xml/schemas/2015",
    "media": "http://search.yahoo.com/mrss/",
}


def fetch():
    req = urllib.request.Request(FEED, headers={"User-Agent": "Mozilla/5.0 (BDsamim site updater)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        root = ET.fromstring(r.read())
    items = []
    for e in root.findall("a:entry", NS):
        vid = e.findtext("yt:videoId", namespaces=NS)
        link = e.find("a:link", NS)
        url = link.get("href") if link is not None else f"https://www.youtube.com/watch?v={vid}"
        desc = e.findtext("media:group/media:description", default="", namespaces=NS) or ""
        items.append({
            "id": vid,
            "title": e.findtext("a:title", default="", namespaces=NS).strip(),
            "published": e.findtext("a:published", default="", namespaces=NS),
            "url": url,
            "isShort": "/shorts/" in url,
            "thumb": f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg",
            "description": desc[:600],
        })
    return items


def main():
    old = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else []
    merged = {v["id"]: v for v in old}
    for v in fetch():
        merged[v["id"]] = v  # newest data wins (title edits etc.)
    videos = sorted(merged.values(), key=lambda v: v["published"], reverse=True)
    OUT.write_text(json.dumps(videos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{len(videos)} videos saved")


if __name__ == "__main__":
    main()
