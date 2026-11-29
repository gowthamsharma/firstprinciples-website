"""Weekly health check for firstprinciples.courses.

Run from the repo root after `python3 build_site.py`:
    python3 tools/site_check.py            # everything
    python3 tools/site_check.py --no-external

Checks
1. Internal links: every href/src in every built page points to a file that exists, and every #anchor exists on its page.
2. External links: every http(s) link is requested (HEAD, then GET); 4xx/5xx, DNS and TLS failures are listed.
   Sites that block automated requests (401/403/429 and similar) are listed as "verify by hand", not "broken".
3. Photo credits (photos.json): each Wikimedia Commons file still exists and its licence still matches.
Writes a Markdown report to stdout and exits 1 if anything is broken.
"""
import concurrent.futures as cf
import html
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://firstprinciples.courses"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36"
BOT_UA = "FirstPrinciplesSiteCheck/1.0 (+https://firstprinciples.courses)"
SKIP_EXT = ("fonts.googleapis.com", "fonts.gstatic.com", "cdn.jsdelivr.net", "static.cloudflareinsights.com", "www.clarity.ms",
            "accounts.google.com", "script.google.com", "schema.org", "www.w3.org")
SOFT = {401, 403, 405, 429, 999}


def pages():
    return sorted(ROOT.glob("*.html"))


def links(text):
    for m in re.finditer(r'(?:href|src)="([^"]+)"', text):
        yield html.unescape(m.group(1))


def ids(text):
    return set(re.findall(r'\bid="([^"]+)"', text)) | set(re.findall(r'\bname="([^"]+)"', text))


def internal():
    texts = {p.name: p.read_text(encoding="utf-8") for p in pages()}
    anchors = {n: ids(t) for n, t in texts.items()}
    bad, ext = [], {}
    for name, t in texts.items():
        for u in links(t):
            if u.startswith(("mailto:", "tel:", "javascript:", "data:")) or u == "#" or "{" in u:
                continue
            if u.startswith(("http://", "https://", "//")):
                if u.startswith(SITE):
                    u = u[len(SITE):].lstrip("/") or "index.html"
                else:
                    ext.setdefault(u if not u.startswith("//") else "https:" + u, set()).add(name)
                    continue
            path, _, frag = u.partition("#")
            path = urllib.parse.unquote(path.split("?")[0])
            target = name if not path else path.lstrip("./")
            if target and not (ROOT / target).exists():
                bad.append((name, u, "file missing"))
            elif frag and target.endswith(".html") and frag not in anchors.get(target, set()):
                bad.append((name, u, "anchor missing"))
    return bad, ext


def fetch(u):
    for method in ("HEAD", "GET"):
        try:
            req = urllib.request.Request(u, method=method, headers={"User-Agent": UA, "Accept": "*/*"})
            with urllib.request.urlopen(req, timeout=20) as r:
                return r.status
        except urllib.error.HTTPError as e:
            if method == "HEAD":
                continue
            return e.code
        except Exception as e:
            if method == "HEAD":
                continue
            return f"error: {type(e).__name__}: {str(e)[:80]}"
    return "error"


def external(ext):
    todo = [u for u in ext if not any(s in u for s in SKIP_EXT)]
    broken, unverified = [], []
    with cf.ThreadPoolExecutor(12) as pool:
        for u, st in zip(todo, pool.map(fetch, todo)):
            if isinstance(st, int) and st < 400:
                continue
            row = (u, st, sorted(ext[u])[:4])
            soft = (isinstance(st, int) and st in SOFT) or (isinstance(st, str) and ("Tunnel" in st or "403" in st))
            (unverified if soft else broken).append(row)
    return broken, unverified, len(todo)


def credits():
    """One batched Commons API call for every photo (the API rate-limits one-by-one requests)."""
    photos = json.loads((ROOT / "photos.json").read_text(encoding="utf-8"))
    titles = {}
    for key, ph in photos.items():
        page = ph.get("page", "")
        if "commons.wikimedia.org" in page:
            titles[urllib.parse.unquote(page.rsplit("/wiki/", 1)[-1]).replace("_", " ")] = key
    out, found = [], {}
    names = list(titles)
    for i in range(0, len(names), 40):
        api = ("https://commons.wikimedia.org/w/api.php?action=query&prop=imageinfo&iiprop=extmetadata&format=json&formatversion=2&titles="
               + urllib.parse.quote("|".join(names[i:i + 40])))
        data = None
        for wait in (0, 20, 60):
            time.sleep(wait)
            try:
                req = urllib.request.Request(api, headers={"User-Agent": BOT_UA, "Api-User-Agent": BOT_UA})
                data = json.load(urllib.request.urlopen(req, timeout=30))
                break
            except Exception as e:
                err = e
        if data is None:
            return [("all photos", f"could not check ({type(err).__name__}: {err}); check photo-credits.html by hand")]
        norm_map = {n["to"]: n["from"] for n in data["query"].get("normalized", [])}
        for pg in data["query"]["pages"]:
            found[norm_map.get(pg["title"], pg["title"])] = pg
    norm = lambda s: re.sub(r"[\s-]+", " ", s.lower()).strip()
    for t, key in titles.items():
        pg = found.get(t)
        if pg is None:
            out.append((key, "not returned by Commons; check by hand"))
        elif pg.get("missing") or "imageinfo" not in pg:
            out.append((key, "file no longer on Wikimedia Commons"))
        else:
            lic = re.sub(r"<[^>]+>", "", pg["imageinfo"][0]["extmetadata"].get("LicenseShortName", {}).get("value", "")).strip()
            if lic and norm(lic) != norm(photos[key].get("lic", "")):
                out.append((key, f"licence on Commons is now '{lic}', the site says '{photos[key].get('lic')}'"))
    return out


def main():
    bad, ext = internal()
    print(f"# Site check\n\nPages: {len(pages())}\n")
    print(f"## Internal links: {len(bad)} problem(s)")
    for r in bad:
        print(f"- {r[0]}: `{r[1]}` ({r[2]})")
    broken = []
    if "--no-external" not in sys.argv:
        broken, unverified, n = external(ext)
        print(f"\n## External links: {n} checked, {len(broken)} broken, {len(unverified)} to verify by hand")
        for u, st, where in broken:
            print(f"- BROKEN {st}: {u} (on {', '.join(where)})")
        for u, st, where in unverified:
            print(f"- verify by hand ({st}): {u} (on {', '.join(where)})")
    cr = credits()
    print(f"\n## Photo credits: {len(cr)} problem(s)")
    for k, msg in cr:
        print(f"- {k}: {msg}")
    sys.exit(1 if bad or broken or cr else 0)


if __name__ == "__main__":
    main()
