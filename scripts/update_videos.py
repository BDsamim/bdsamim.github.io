"""Fetch latest BDsamim YouTube videos and merge into data/videos.json.

Resilient: retries, channel feed + uploads-playlist feed fallback.
On any failure keeps existing data and exits 0 so other platforms still update.
"""
import json, pathlib, time, urllib.request, xml.etree.ElementTree as ET

CHANNEL_ID = "UCtvKboha0Eir0uK1ULgoVFw"
FEEDS = [
    f"https://www.youtube.com/feeds/videos.xml?channel_id={CHANNEL_ID}",
    # uploads playlist (UC -> UU) as fallback source
    "https://www.youtube.com/feeds/videos.xml?playlist_id=UU" + CHANNEL_ID[2:],
]
OUT = pathlib.Path(__file__).resolve().parent.parent / "data" / "videos.json"
NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015",
      "media": "http://search.yahoo.com/mrss/"}

def parse(raw):
    root = ET.fromstring(raw)
    items = []
    for e in root.findall("a:entry", NS):
        vid = e.findtext("yt:videoId", namespaces=NS)
        if not vid:
            continue
        link = e.find("a:link", NS)
        url = link.get("href") if link is not None else f"https://www.youtube.com/watch?v={vid}"
        desc = e.findtext("media:group/media:description", default="", namespaces=NS) or ""
        items.append({"id": vid,
                      "title": (e.findtext("a:title", default="", namespaces=NS) or "").strip(),
                      "published": e.findtext("a:published", default="", namespaces=NS),
                      "url": url, "isShort": "/shorts/" in url,
                      "thumb": f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg",
                      "description": desc[:600]})
    return items

def fetch():
    last = None
    for feed in FEEDS:
        for attempt in range(3):
            try:
                req = urllib.request.Request(feed, headers={"User-Agent": "Mozilla/5.0 (BDsamim site updater)"})
                with urllib.request.urlopen(req, timeout=30) as r:
                    items = parse(r.read())
                if items:
                    return items
                last = "empty feed"
            except Exception as e:
                last = e
            time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"all YouTube feeds failed: {last}")

def main():
    old = []
    if OUT.exists():
        try:
            old = json.loads(OUT.read_text(encoding="utf-8"))
        except Exception as e:
            print(f"warning: existing videos.json unreadable ({e})")
    try:
        fresh = fetch()
    except Exception as e:
        print(f"warning: {e}; keeping existing {len(old)} videos")
        return
    merged = {v["id"]: v for v in old if isinstance(v, dict) and v.get("id")}
    new = [v["id"] for v in fresh if v["id"] not in merged]
    for v in fresh:
        merged[v["id"]] = v
    videos = sorted(merged.values(), key=lambda v: v.get("published", ""), reverse=True)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(videos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{len(videos)} videos saved ({len(new)} new: {new})")

if __name__ == "__main__":
    main()
