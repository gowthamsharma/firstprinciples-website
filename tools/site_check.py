"""Weekly health check for firstprinciples.courses.

Run from the repo root after `python3 build_site.py`:
    python3 tools/site_check.py            # everything
    python3 tools/site_check.py --no-external

Checks
1. Internal links: every href/src in every built page points to a file that exists, and every #anchor exists on its page.
2. External links: every http(s) link is requested (HEAD, then GET); 4xx/5xx, DNS and TLS failures are listed.
   Sites that block automated requests (401/403/429 and similar) are listed as "verify by hand", not "broken".
3. Share previews: every page's og:image file exists (all pictures are our own; there are no third-party photographs).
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


def previews():
    """Every page's share preview (og:image) must exist; all pictures on the site are our own."""
    out = []
    for p in pages():
        m = re.search(r'property="og:image" content="https://firstprinciples.courses/([^"]+)"', p.read_text(encoding="utf-8"))
        if m and not (ROOT / m.group(1)).exists():
            out.append((p.name, f"share preview {m.group(1)} is missing"))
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
    cr = previews()
    print(f"\n## Share previews: {len(cr)} problem(s)")
    for k, msg in cr:
        print(f"- {k}: {msg}")
    sys.exit(1 if bad or broken or cr else 0)


if __name__ == "__main__":
    main()
