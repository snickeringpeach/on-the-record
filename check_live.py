#!/usr/bin/env python3
"""check_live.py - before a deploy: what is about to go out, against the site as served now.

  python3 check_live.py [page ...] [--lose page ...]     pages as in the address: /  311/  inside-the-line/state/  downtown-ledger/*

Reads what is staged under site/ (git add site first), or a folder with --site DIR. Every page is fetched from the live site. Refuses, exit 1, if
  - a page, or a file that belongs to it, would change, appear or go away and the page is not named; or
  - a page would lose a correction line, or a box saying it is not a warning or to call 911, or the box's border or color,
    even if the page is named. --lose names a page where that is meant.
  - a page cannot be fetched: no answer is not a yes; or
  - a figure this site has corrected stands anywhere outside a corrections list (old_values.py holds the list).
Does not count as a change: the visit-counter script, and the dates in sitemap.xml. A file other than a page is compared with origin/main.
./deploy runs this: PAGES="311/ inside-the-line/" LOSE="" ./deploy "message". Tests: test_check_live.py. Not read: text
that only a script writes on the page (a change there still has to be named). Dec 23 2026."""
import argparse, collections, concurrent.futures, difflib, hashlib, html, html.parser, pathlib, re, subprocess, sys, tempfile, time, urllib.error, urllib.request
HERE = pathlib.Path(__file__).resolve().parent
BASE = "https://providenceontherecord.org/"
COUNTER = '<script defer src="/_vercel/insights/script.js"></script>'
VOID = set("area base br col embed hr img input link meta source track wbr".split())
BLOCK = set("p div li ul ol details summary section main header footer aside article h1 h2 h3 h4 h5 h6 table tr td th figure figcaption nav body dl dt dd blockquote".split())
CORR = re.compile(r"(Correction|Corrected)\b[ ,:.]*(\w+\.? \d|$)")
CORR_BOX = {"corr", "correction", "corrections"}
WARN = re.compile(r"not a (?:\w+ )?warning|not a forecast|call 911|llame al 911", re.I)


class Lines(html.parser.HTMLParser):
    """the visible text, block by block: (text, inside a corrections box, classes and styles of the block)"""
    def __init__(self):
        super().__init__(convert_charrefs=True); self.stack, self.buf, self.out, self.skip = [], [], [], 0
    def flush(self):
        t = re.sub(r"\s+", " ", "".join(self.buf)).strip(); self.buf = []
        if t:
            near = next((s for s in reversed(self.stack) if s[0] in BLOCK), ("", "", "", False))
            self.out.append((t, any(s[3] for s in self.stack), near[1], near[2]))
    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"): self.skip += 1; return
        if tag in BLOCK:
            self.flush()
            if tag in ("p", "li") and self.stack and self.stack[-1][0] == tag: self.stack.pop()      # an unclosed <p> or <li>
        if tag in VOID: return
        a = dict(attrs); cls = a.get("class") or ""
        self.stack.append((tag, cls, a.get("style") or "", a.get("id") == "corrections" or bool(CORR_BOX & set(cls.split()))))
    def handle_endtag(self, tag):
        if tag in ("script", "style"): self.skip = max(0, self.skip - 1); return
        if tag in BLOCK: self.flush()
        if any(s[0] == tag for s in self.stack):
            while self.stack.pop()[0] != tag: pass
    def handle_data(self, d):
        if not self.skip: self.buf.append(d)


def keep(page):
    """the lines a page may not lose: Counter of (kind, text)"""
    p = Lines(); p.feed(page); p.close(); p.flush()
    css = " ".join(re.findall(r"(?is)<style[^>]*>(.*?)</style>", page))
    until = re.search(r'data-until="([^"]+)"', page)
    old = until and __import__("datetime").datetime.fromisoformat(until[1]).timestamp() < time.time()
    out = collections.Counter()
    for t, boxed, cls, style in p.out:
        if boxed or CORR.match(t): out[("correction", t)] += 1
        if WARN.search(t):
            if old and "gd-alert" in cls.split(): continue       # a dated notice past its own end
            out[("warning", t)] += 1
            look = [f"{k}:{v}".replace(" ", "").lower() for k, v in re.findall(r"(border[\w-]*|background|color)\s*:\s*([^;}]+)", style)]
            for c in cls.split():
                for body in re.findall(r"\." + re.escape(c) + r"\s*\{([^}]*)\}", css):
                    look += [f"{k}:{v}".replace(" ", "").lower() for k, v in re.findall(r"(border[\w-]*|background|color)\s*:\s*([^;}]+)", body)]
            for x in look: out[("warning box style", f"{x}  on  {t[:60]}")] += 1
    return out


norm = lambda b: b.replace(COUNTER.encode(), b"")
sitemap = lambda b: re.sub(rb"<lastmod>[^<]*</lastmod>", b"", b)
def url(p): return "" if p == "index.html" else p[:-len("index.html")] if p.endswith("/index.html") else p[:-5] + "/"
def owner(f, pages):
    """the page a file belongs to: itself, or the nearest page above it"""
    if f in pages: return url(f)
    for d in pathlib.PurePosixPath(f).parents:
        q = "index.html" if str(d) == "." else f"{d}/index.html"
        if q in pages: return url(q)
    return ""
def named(u, names): return any(u == n or (n.endswith("*") and u.startswith(n[:-1])) for n in names)


def git(*a, **k): return subprocess.run(["git", "-C", str(HERE), *a], capture_output=True, check=True, **k).stdout
def blob(b): return hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()


def live_file(f):
    last = None
    for wait in (0, 2, 6):
        time.sleep(wait)
        try:
            r = urllib.request.Request(f"{BASE}{url(f)}?v={int(time.time())}", headers={"User-Agent": "check_live/1", "Cache-Control": "no-cache"})
            with urllib.request.urlopen(r, timeout=25) as x: return x.read()
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            last = e
        except Exception as e: last = e
    return last


def compare(fresh, live, names=(), lose=()):
    """fresh, live: {path under site/: bytes}. Returns (problems, notes)"""
    pages = {f for f in set(fresh) | set(live) if f.endswith(".html")}
    bad, notes, changed = [], [], collections.defaultdict(list)
    for f in sorted(set(fresh) | set(live)):
        a, b = live.get(f), fresh.get(f)
        if isinstance(a, Exception): bad.append(f"/{url(f)}  could not be fetched ({a})"); continue
        if a is not None and b is not None:
            if f == "sitemap.xml" and sitemap(a) != sitemap(b):
                loc = lambda x: set(re.findall(rb"<loc>([^<]*)</loc>", x)); new = {(BASE + url(p)).encode() for p in pages if (p in fresh) != (p in live)}
                if loc(a) ^ loc(b) <= new: continue           # those pages are named below in their own right
            elif f == "sitemap.xml" or a == b or (f in pages and norm(a) == norm(b)): continue
        changed[owner(f, pages)].append((f, "new" if a is None else "gone" if b is None else "changed"))
        if f in pages and a is not None:
            lost = keep(a.decode("utf-8", "replace")) - keep((b or b"").decode("utf-8", "replace"))
            for (kind, t), n in lost.items():
                line = f"/{url(f)}  loses a {kind}: {t[:200]}"
                (notes if named(url(f), lose) else bad).append(line)
    for u, fs in sorted(changed.items()):
        what = ", ".join(f"{f} {w}" for f, w in fs[:4]) + (f" and {len(fs) - 4} more" if len(fs) > 4 else "")
        (notes if named(u, names) or named(u, lose) else bad).append(f"/{u}  not named: {what}" if not (named(u, names) or named(u, lose)) else f"/{u}  {what}")
    return bad, notes


def show(f, a, b, n=6):
    """the first few changes of a page, live and fresh"""
    s = lambda x: re.split(r"(?<=>)|\n", norm(x).decode("utf-8", "replace")); a, b = s(a), s(b); out = []
    for t, i, j, k, l in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if len(a) * len(b) < 4e7 else []:
        if t != "equal": out.append(f"      live: {''.join(a[i:j])[:160]!r}\n      new:  {''.join(b[k:l])[:160]!r}")
    return "\n".join(out[:n]) + (f"\n      and {len(out) - n} more" if len(out) > n else "")


def main():
    p = argparse.ArgumentParser(); p.add_argument("pages", nargs="*"); p.add_argument("--lose", nargs="*", default=[]); p.add_argument("--site")
    a = p.parse_args(); clean = lambda v: [x.strip().removeprefix(BASE).lstrip("/") for x in v]
    clean2 = lambda v: [x if not x or x.endswith(("/", "*")) else x + "/" for x in clean(v)]
    with tempfile.TemporaryDirectory() as tmp:
        if not a.site: git("checkout-index", "-a", f"--prefix={tmp}/")      # what is staged, which is what would be committed
        root = pathlib.Path(a.site) if a.site else pathlib.Path(tmp) / "site"
        fresh = {f.relative_to(root).as_posix(): f.read_bytes() for f in root.rglob("*") if f.is_file() and f.name != ".DS_Store"}
    if "index.html" not in fresh: sys.exit("check_live: no built site there")
    tree = {}
    for row in git("ls-tree", "-r", "-z", "origin/main", "site").decode().split("\0"):
        if row: meta, f = row.split("\t", 1); tree[f[5:]] = meta.split()[2]
    live = {}
    for f, sha in tree.items():
        if not f.endswith(".html"): live[f] = fresh[f] if f in fresh and blob(fresh[f]) == sha else git("cat-file", "blob", sha)
    html_ = sorted({f for f in set(tree) | set(fresh) if f.endswith(".html")})
    with concurrent.futures.ThreadPoolExecutor(6) as ex:
        for f, b in zip(html_, ex.map(live_file, html_)):
            if b is None and f in tree: b = RuntimeError("404, though origin/main has it")
            if b is not None: live[f] = b
    behind = [f for f in html_ if isinstance(live.get(f), bytes) and blob(live[f]) != tree.get(f)]
    if behind: print(f"note: {len(behind)} page(s) are not served as origin/main has them, first /{url(behind[0])}: another push may still be going up")
    bad, notes = compare(fresh, live, clean2(a.pages), clean2(a.lose))
    import old_values      # a corrected figure that comes back stops the deploy, named page or not
    bad += [f"/{url(f) if f.endswith('.html') else f}  an old value is back: {old!r}, now {new}  ...{t}..." for f, _, _, old, t, new in old_values.check(fresh)]
    for x in notes: print("  named: " + x)
    if not bad: print(f"check_live: {len(html_)} pages against the live site; nothing lost, nothing unnamed"); return
    print(f"check_live: REFUSED, {len(bad)} reason(s)")
    for x in bad[:60]: print("  " + x)
    if len(bad) > 60: print(f"  and {len(bad) - 60} more")
    for f in [f for f in html_ if f in fresh and isinstance(live.get(f), bytes) and norm(live[f]) != norm(fresh[f]) and not named(url(f), clean2(a.pages))][:8]:
        print(f"    /{url(f)}\n{show(f, live[f], fresh[f])}")
    un = " ".join(x.split("  ")[0] for x in bad if "  not named" in x)
    print("If live is right, fix the source the page is built from." + (f' If the new page is right, name it: PAGES="{un}" ./deploy' if un else ""))
    sys.exit(1)


if __name__ == "__main__": main()
