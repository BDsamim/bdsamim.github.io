"""Fetch the latest Facebook Page videos/reels and Instagram posts and merge them into
data/facebook.json and data/instagram.json.

Needs a Page access token in the META_TOKEN environment variable (a GitHub secret).
Runs from GitHub Actions; if the token is missing or broken it prints a warning and exits
without failing, so the YouTube update keeps working.
"""
import json
import os
import pathlib
import sys
import urllib.parse
import urllib.error
import urllib.request

API = "https://graph.facebook.com/v27.0/"
DATA = pathlib.Path(__file__).resolve().parent.parent / "data"
TOKEN = os.environ.get("META_TOKEN", "").strip().strip('"').strip("'").strip()


def get(path, **params):
    params["access_token"] = TOKEN
    url = API + path + "?" + urllib.parse.urlencode(params)
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:  # show Facebook's own error message (never the token)
        try:
            msg = json.loads(e.read()).get("error", {}).get("message", "")
        except Exception:
            msg = ""
        raise RuntimeError(f"HTTP {e.code}: {msg}") from None


def safe_list(path, **params):
    try:
        return get(path, **params).get("data", [])
    except Exception as e:  # one endpoint failing should not stop the rest
        print(f"warning: {path} failed: {e}")
        return []


def fb_url(link):
    return link if link.startswith("http") else "https://www.facebook.com" + link


def facebook(page_id):
    items = {}
    for v in safe_list(f"{page_id}/videos", fields="id,title,description,created_time,permalink_url", limit=50):
        items[v["id"]] = {
            "id": v["id"],
            "title": (v.get("title") or v.get("description") or "").strip()[:200],
            "caption": (v.get("description") or "")[:600],
            "url": fb_url(v.get("permalink_url", f"/watch/?v={v['id']}")),
            "published": v.get("created_time", ""),
        }
    for v in safe_list(f"{page_id}/video_reels", fields="id,description,created_time,permalink_url", limit=50):
        items.setdefault(v["id"], {
            "id": v["id"],
            "title": (v.get("description") or "").strip()[:200],
            "caption": (v.get("description") or "")[:600],
            "url": fb_url(v.get("permalink_url", f"/reel/{v['id']}")),
            "published": v.get("created_time", ""),
        })
    return list(items.values())


def instagram(ig_id):
    out = []
    for m in safe_list(f"{ig_id}/media", fields="id,caption,media_type,media_product_type,permalink,timestamp", limit=50):
        if m.get("media_type") != "VIDEO":  # videos and reels only
            continue
        cap = m.get("caption") or ""
        out.append({
            "id": m["id"],
            "title": cap.strip().split("\n")[0][:200],
            "caption": cap[:600],
            "url": m.get("permalink", ""),
            "published": m.get("timestamp", ""),
        })
    return out


def merge(name, fresh):
    path = DATA / name
    old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
    merged = {v["id"]: v for v in old}
    for v in fresh:
        merged[v["id"]] = v
    rows = sorted(merged.values(), key=lambda v: v["published"], reverse=True)
    path.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{name}: {len(rows)} items ({len(fresh)} fetched)")


def main():
    global TOKEN
    if not TOKEN:
        print("META_TOKEN not set — skipping Facebook/Instagram")
        return
    try:
        me = get("me", fields="id,name")
    except Exception as e:
        print(f"warning: token check failed ({e}); skipping")
        return
    try:
        me = get("me", fields="id,name,instagram_business_account")
        print("Token type: Page token")
    except Exception:
        # A user token was saved instead of a page token: find the page through it.
        print("Token type: user token - looking up the page")
        try:
            pages = get("me/accounts", fields="name,id,access_token,instagram_business_account").get("data", [])
        except Exception as e:
            print(f"warning: could not list pages ({e}); skipping")
            return
        if not pages:
            print("warning: no pages found for this token; skipping")
            return
        page = next((p for p in pages if p.get("name", "").lower() == "bdsamim"), pages[0])
        TOKEN = page["access_token"]
        me = page
    print("Page:", me.get("name"))
    merge("facebook.json", facebook(me["id"]))
    ig = (me.get("instagram_business_account") or {}).get("id")
    if ig:
        merge("instagram.json", instagram(ig))
    else:
        print("No Instagram account linked to the Page — skipping Instagram")


if __name__ == "__main__":
    main()
    sys.exit(0)
