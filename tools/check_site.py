#!/usr/bin/env python3
"""Site check for lumanta.co. Runs on every pull request (GitHub Actions "Site check") and locally:

    python3 tools/check_site.py                    check the site (exit 1 on any error)
    python3 tools/check_site.py --update-baseline  maintainers only: record the current structure as the new baseline

Errors (the check fails): a protected id or form disappeared, a protected file changed, a local file a page uses
is missing, broken JSON-LD, an indexable page without exactly one <h1>, a title, description or a correct canonical,
a sitemap URL without a page, an image over the size limit. Warnings: SEO lengths, images without alt or size,
CSS/JS changed without a ?v= bump (pull requests only). Standard library only, no installs needed.
"""
import hashlib, json, os, re, subprocess, sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASELINE = os.path.join(ROOT, "tools", "site-baseline.json")
SITE = "https://lumanta.co"
SKIP_PAGES = {"google26c41c8f333b9c16.html"}
VERIFY_FILE = re.compile(r"^google[0-9a-f]{16}\.html$")   # Google Search Console verification files (not pages)
# Files content editors never change. Their exact contents are recorded in the baseline.
PROTECTED = ["CNAME", ".nojekyll", "robots.txt", "google26c41c8f333b9c16.html", "83294c464466bd134804d9caf303ce32.txt",
             "assets/js/forms.js", "assets/js/particles.js", "assets/js/main.js", "assets/js/method.js", "assets/js/pages.js",
             "assets/js/cookies.js", "assets/data/lumanta-particles.bin"]
PROTECTED_DIRS = ["assets/js/vendor", "assets/fonts", "assets/css", "assets/video", ".github/workflows", "tools"]
IMG_LIMIT = 600 * 1024

errors, warnings = [], []
def err(m): errors.append(m)
def warn(m): warnings.append(m)
def rel(p): return os.path.relpath(p, ROOT).replace(os.sep, "/")
def sha(path):
    with open(path, "rb") as f: return hashlib.sha256(f.read()).hexdigest()

class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids, self.forms, self.h1, self.refs, self.imgs, self.jsonld, self.meta, self.links = [], [], 0, [], [], [], {}, {}
        self.title, self._in_title, self._in_ld, self._ld = "", False, False, ""
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id"): self.ids.append(a["id"])
        if tag == "form": self.forms.append(a.get("id", "?"))
        if tag == "h1": self.h1 += 1
        if tag == "title": self._in_title = True
        if tag == "meta":
            k = a.get("name") or a.get("property")
            if k: self.meta[k] = a.get("content", "")
        if tag == "link" and a.get("rel"): self.links.setdefault(a["rel"], []).append(a.get("href", ""))
        if tag == "img": self.imgs.append(a)
        if tag == "script" and a.get("type") == "application/ld+json": self._in_ld, self._ld = True, ""
        for k in ("src", "href", "poster", "data-src"):
            if a.get(k): self.refs.append(a[k])
        if a.get("srcset"): self.refs += [s.strip().split(" ")[0] for s in a["srcset"].split(",") if s.strip()]
    def handle_endtag(self, tag):
        if tag == "title": self._in_title = False
        if tag == "script" and self._in_ld: self._in_ld = False; self.jsonld.append(self._ld)
    def handle_data(self, d):
        if self._in_title: self.title += d
        if self._in_ld: self._ld += d

def pages():
    return sorted(f for f in os.listdir(ROOT) if f.endswith(".html") and f not in SKIP_PAGES and not VERIFY_FILE.match(f))

def parse(f):
    p = Page(); p.feed(open(os.path.join(ROOT, f), encoding="utf-8").read()); return p

def protected_files():
    out = [x for x in PROTECTED if os.path.exists(os.path.join(ROOT, x))]
    for d in PROTECTED_DIRS:
        for dp, _, fs in os.walk(os.path.join(ROOT, d)):
            out += [rel(os.path.join(dp, x)) for x in fs if x != "site-baseline.json" and "__pycache__" not in dp]
    return sorted(set(out))

def snapshot():
    snap = {"pages": {}, "files": {f: sha(os.path.join(ROOT, f)) for f in protected_files()}}
    for f in pages():
        p = parse(f); snap["pages"][f] = {"ids": sorted(set(p.ids)), "forms": sorted(p.forms)}
    return snap

def local_target(ref, page):
    ref = ref.split("#")[0].split("?")[0]
    if not ref or re.match(r"^(https?:|mailto:|tel:|data:|javascript:|//)", ref) or "'" in ref or "+" in ref: return None
    path = ref.lstrip("/") if ref.startswith("/") else os.path.normpath(os.path.join(os.path.dirname(page), ref))
    if path in ("", ".", "./"): return "index.html"
    full = os.path.join(ROOT, path)
    if os.path.isdir(full): return rel(os.path.join(full, "index.html"))
    if not os.path.splitext(path)[1] and os.path.exists(full + ".html"): return path + ".html"
    return path

def check():
    if not os.path.exists(BASELINE):
        err("tools/site-baseline.json is missing. A maintainer creates it with --update-baseline."); return
    base = json.load(open(BASELINE))
    now = snapshot()
    # protected structure
    for f, b in base["pages"].items():
        if f not in now["pages"]: err(f"{f}: page was deleted"); continue
        for i in sorted(set(b["ids"]) - set(now["pages"][f]["ids"])):
            err(f"{f}: id=\"{i}\" was removed or renamed (animations, links or forms depend on it)")
        for fm in sorted(set(b["forms"]) - set(now["pages"][f]["forms"])):
            err(f"{f}: form #{fm} was removed (it collects founding member or support messages)")
    for f, h in base["files"].items():
        if f not in now["files"]: err(f"{f}: protected file was deleted")
        elif now["files"][f] != h: err(f"{f}: protected file changed (needs a maintainer; see CLAUDE.md)")
    for f in sorted(set(now["files"]) - set(base["files"])):
        err(f"{f}: new file in a protected folder (needs a maintainer; see CLAUDE.md)")
    # every page
    sitemap = open(os.path.join(ROOT, "sitemap.xml"), encoding="utf-8").read()
    locs = re.findall(r"<loc>([^<]+)</loc>", sitemap)
    titles, descs = {}, {}
    for f in pages():
        p = parse(f)
        noindex = "noindex" in p.meta.get("robots", "")
        for r in p.refs:
            t = local_target(r, f)
            if t and not os.path.exists(os.path.join(ROOT, t)): err(f"{f}: links to {r}, which doesn't exist")
        for j in p.jsonld:
            try: json.loads(j)
            except Exception as e: err(f"{f}: JSON-LD is not valid JSON ({e})")
        for im in p.imgs:
            if "alt" not in im: warn(f"{f}: image {im.get('src')} has no alt text")
            if f != "index.html" and not (im.get("width") and im.get("height")): warn(f"{f}: image {im.get('src')} has no width/height")
        if noindex: continue
        slug = "" if f == "index.html" else f[:-5]
        want = f"{SITE}/{slug}"
        if p.h1 != 1: err(f"{f}: has {p.h1} <h1> headings (needs exactly 1)")
        t, d = p.title.strip(), p.meta.get("description", "").strip()
        if not t: err(f"{f}: missing <title>")
        elif len(t) > 60: warn(f"{f}: title is {len(t)} characters (keep it 60 or fewer)")
        if not d: err(f"{f}: missing meta description")
        elif not 70 <= len(d) <= 160: warn(f"{f}: meta description is {len(d)} characters (keep it 70 to 160)")
        if t in titles: err(f"{f}: same title as {titles[t]}")
        if d and d in descs: err(f"{f}: same description as {descs[d]}")
        titles[t], descs[d] = f, f
        canon = (p.links.get("canonical") or [""])[0]
        if canon.rstrip("/") != want.rstrip("/"): err(f"{f}: canonical is '{canon}', should be '{want}'")
        if want not in locs and want + "/" not in locs: warn(f"{f}: not listed in sitemap.xml")
    for u in locs:
        path = u.replace(SITE, "").strip("/")
        if not os.path.exists(os.path.join(ROOT, (path or "index") + ".html")): err(f"sitemap.xml lists {u}, which has no page")
    # images
    for dp, _, fs in os.walk(os.path.join(ROOT, "assets", "img")):
        for x in fs:
            fp = os.path.join(dp, x)
            if os.path.getsize(fp) > IMG_LIMIT: err(f"{rel(fp)} is {os.path.getsize(fp)//1024} KB (images must be under {IMG_LIMIT//1024} KB)")
    # cache busting on pull requests: changed CSS/JS must get a new ?v= on the pages that load it
    base_ref = os.environ.get("BASE_SHA")
    if base_ref:
        try:
            changed = subprocess.run(["git", "diff", "--name-only", base_ref, "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()
        except Exception: changed = []
        for c in changed:
            if not re.match(r"assets/(css|js)/.+\.(css|js)$", c): continue
            for f in pages():
                html = open(os.path.join(ROOT, f), encoding="utf-8").read()
                if c not in html: continue
                try: old = subprocess.run(["git", "show", f"{base_ref}:{f}"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
                except Exception: continue
                pat = re.escape(c) + r"\?v=([\w-]+)"
                if re.findall(pat, html) == re.findall(pat, old): warn(f"{f}: {c} changed but its ?v= wasn't bumped (visitors may see the old file)")

if __name__ == "__main__":
    if "--update-baseline" in sys.argv:
        json.dump(snapshot(), open(BASELINE, "w"), indent=1, sort_keys=True); print("Baseline updated:", rel(BASELINE)); sys.exit(0)
    check()
    for w in warnings: print("WARNING:", w)
    for e in errors: print("ERROR:", e)
    print(f"\n{len(errors)} error(s), {len(warnings)} warning(s)")
    sys.exit(1 if errors else 0)
