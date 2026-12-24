#!/usr/bin/env python3
"""corrections_page.py - /corrections/: every correction and update notice on the site, gathered from the built pages.

  build.py calls render() after every other page is written, and guard() last of all.
  python3 corrections_page.py [--site DIR]     the guard alone, on a built site; exit 1 if the list is short.

Nothing on the list is typed by hand. gather() reads every page under site/ and every data file a page draws its notices from,
and copies each dated notice in its own words: a paragraph that opens "Correction, Dec. 23, 2026:", an item under a dated heading
(Inside the Line, Rent in rings), a notice kept in a JSON file (the wildfire map), a dated "Update" inside a row (Downtown Ledger).
A notice with several errors in one paragraph stays one row. The same words on two pages are one row naming both pages.
"Update" and "Correction" are the page's own labels and are listed apart.

Not rows: the one-line summary over a folded or foot list (Housing, Off the Roll, Replays), a line that only points to the list
("Corrected December 23, 2026. What changed."), and a mark beside a corrected line ("Corrected Dec. 22, 2026: was 80%") where the
page carries a notice of that date. guard() checks each of those against the list instead.

guard() reads the written page back and reads the site again by another route (check_live.py's reader and a plain search of the
text). The build stops if a page or data file carries a dated correction the list does not have, if a count a page gives for its
own corrections is not the count listed for it, or if the number in the opening sentence is not the number of rows.
Tests: test_corrections_page.py. Branch corrections-page, Dec 24 2026."""
import argparse, collections, datetime, html, html.parser, json, pathlib, re, sys
import check_live as cl

SUFFIX = " — Providence, on the record"
MON = r"(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sept|Sep|Oct|Nov|Dec)[a-z]*\.?"
DATE = MON + r" (\d{1,2})(?:,? (20\d\d))?"
TIME = r"(?:, (evening|morning|\d{1,2}(?::\d\d)? ?[ap]m))?"
NOTICE = re.compile(r"(Corrections?|Corrected|Updated?),? " + DATE + TIME + r"\s*[.:]\s*(.*)$", re.S)
MULTI = re.compile(r"Corrected " + MON + r" ((?:\d{1,2}, )*\d{1,2} and \d{1,2}), (20\d\d) \((\d+) notices?\)")
READALL = re.compile(r"Read all (\w+) corrections? in full, ")
INFULL = re.compile(r"\bAll (\w+) corrections?, .{0,60}in full\.?$")
POINTS = re.compile(r"(?:See )?[Ww]hat changed\.?$")
HEADS = {"What this page said, and what it says now"}
INLINE = re.compile(r"\b(Corrected|Correction|Updated?),? " + DATE + TIME + r": ")
BOILER = {"Corrections", "Every correction to this page, in full, newest first."}
NUM = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split())}
# A notice that gives no year. The year is not guessed: it is looked up once and written here with where it came from.
# (pages under, the day as given, words of the notice)
YEARS = {("downtown-ledger/", "Sep 3", "the first pass reported Showcase"): (2026, "The notice gives no year; 2026 is from the Downtown Ledger’s own history (its change of Sept. 3, 2026, “cinema corrected”).")}
# Data files whose notices a script puts on the page itself. A notice in any other data file is listed under the file.
ON_PAGE = {"replays/wildfire/data.json"}
# Source-reference labels a row carries after its words (S12 R8 on the Downtown Ledger): not words of a notice.
NOT_WORDS = {"src"}
# Who found an error, said only where a notice says it. (pattern in the notice, someone outside this site?, the words for the opening sentence)
FOUND = [(re.compile(r"Found by Claude reading the stored results"), False, "says it was found by Claude reading stored results"),
         (re.compile(r"From a check of this page against its own records"), False, "says it came from a check of the page against its own records")]
SAYS_WHO = re.compile(r"(?i)\bfound by\b|\breaders?\b|pointed (?:this |it )?out|caught by|noticed by|flagged by|spotted by|told (?:me|us|this site)|wrote (?:in|to (?:me|us|say))\b|e-?mailed|thanks to|a check of this page")
NOT_WHO = [re.compile(r"told readers to read")]      # the word is there, but nobody is said to have found anything

flat = lambda s: re.sub(r"\s+", " ", s).strip()
norm = lambda s: flat(s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"').replace("\u00a0", " "))
def say(d): return f"{d:%b}. {d.day}, {d.year}".replace("May.", "May").replace("Sep.", "Sept.").replace("Jun.", "June").replace("Jul.", "July")
def url(rel): return "" if rel == "index.html" else rel[:-len("index.html")] if rel.endswith("/index.html") else rel
def stop(msg): raise SystemExit("corrections_page.py: " + msg)


def day(mon, d, y, page="", raw=""):
    """the date a notice gives; a notice with no year must be in YEARS"""
    note = ""
    if not y:
        hit = next((v for (pre, md, words), v in YEARS.items() if page.startswith(pre) and md == f"{mon[:3]} {int(d)}" and words in raw), None)
        if not hit: stop(f"/{page}: a notice gives no year and YEARS has none for it: {raw[:90]}")
        y, note = hit
    return datetime.datetime.strptime(f"{mon[:3]} {d} {y}", "%b %d %Y").date(), note


def clock(when):
    """minutes into the day, to put two notices of one day in order; a notice with no hour comes before those that give one"""
    if not when: return -1
    if when == "morning": return 8 * 60
    if when == "evening": return 18 * 60
    m = re.match(r"(\d{1,2})(?::(\d\d))? ?([ap])m", when)
    return (int(m[1]) % 12 + (12 if m[3] == "p" else 0)) * 60 + int(m[2] or 0)


class Blocks(html.parser.HTMLParser):
    """the visible text, block by block: (text, the block's tag, which corrections box it is in or 0)"""
    def __init__(self):
        super().__init__(convert_charrefs=True); self.stack, self.buf, self.out, self.skip, self.n = [], [], [], 0, 0
    def flush(self):
        t = flat("".join(self.buf)); self.buf = []
        if t:
            near = next((s[0] for s in reversed(self.stack) if s[0] in cl.BLOCK), "")
            self.out.append((t, near, next((s[1] for s in reversed(self.stack) if s[1]), 0)))
    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"): self.skip += 1; return
        if tag in cl.BLOCK:
            self.flush()
            if tag in ("p", "li") and self.stack and self.stack[-1][0] == tag: self.drop()
        if tag in cl.VOID: return
        a = dict(attrs); c = set((a.get("class") or "").split()); box = a.get("id") == "corrections" or bool(cl.CORR_BOX & c)
        if box: self.n += 1
        if c & NOT_WORDS: self.skip += 1
        self.stack.append((tag, self.n if box else 0, bool(c & NOT_WORDS)))
    def drop(self):
        s = self.stack.pop(); self.skip -= s[2]; return s
    def handle_endtag(self, tag):
        if tag in ("script", "style"): self.skip = max(0, self.skip - 1); return
        if tag in cl.BLOCK: self.flush()
        if any(s[0] == tag for s in self.stack):
            while self.drop()[0] != tag: pass
    def handle_data(self, d):
        if not self.skip: self.buf.append(d)


def row(kind, d, when, paras, page, pos, note="", via=""):
    return {"kind": "update" if kind.startswith("Update") else "correction", "date": d, "when": when or "", "paras": list(paras),
            "pages": [via or page], "pos": pos, "note": note, "via": bool(via)}


def read_page(page, text):
    """the notices one page carries: (rows, what the page says about its own list)"""
    p = Blocks(); p.feed(text); p.close(); p.flush()
    rows, says, loose, head, last = [], [], [], None, None
    for i, (t, tag, box) in enumerate(p.out):
        if t in BOILER and box: continue
        m = MULTI.match(t)
        if m: says.append(("notices", int(m[4]))); head = None; continue
        m = READALL.match(t)
        if m: says.append(("corrections", m[1])); continue
        m = NOTICE.match(t)
        if m:
            d, note = day(m[2], m[3], m[4], page, t); rest = m[6].strip(); nxt = p.out[i + 1][0] if i + 1 < len(p.out) else ""
            if POINTS.match(rest): head = last = None; continue                                      # a line that points to the list
            if tag == "summary" or rest in HEADS or (rest.endswith(":") and len(rest) < 60):       # a dated heading over a list of items
                head, last = (m[1], d, m[5], rest if rest.endswith(":") else "", box, note), None; continue
            k = INFULL.search(rest)
            if k or READALL.match(nxt):                                                              # the one-line summary over the full list
                if k: says.append(("corrections", k[1]))
                head = last = None; continue
            last = row(m[1], d, m[5], [rest], page, i, note); last["box"] = box; rows.append(last); head = None; continue
        if box:
            if head and box == head[4] and tag == "li":
                rows.append(row(head[0], head[1], head[2], [(head[3] + " " + t).strip()], page, i, head[5])); continue
            if last and box == last["box"] and tag == "p": last["paras"].append(t); continue        # a second paragraph of the same notice
            stop(f"/{page}: words in a corrections box that are not a dated notice or part of one: {t[:110]}")
        loose.append((i, t))
    have = {r["date"] for r in rows}
    for i, t in loose:                      # a dated note inside a row or a source line
        ms = list(INLINE.finditer(t))
        for j, m in enumerate(ms):
            d, note = day(m[2], m[3], m[4], page, t)
            if d in have: continue          # a mark beside a corrected line; the notice of that date is on this page
            rows.append(row(m[1], d, m[5], [t[m.start():ms[j + 1].start() if j + 1 < len(ms) else len(t)].strip()], page, i, note))      # with its own opening words
    return rows, says


def strings(x):
    if isinstance(x, str): yield x
    elif isinstance(x, dict):
        for v in x.values(): yield from strings(v)
    elif isinstance(x, list):
        for v in x: yield from strings(v)


def json_notices(site):
    """(file, owner page, word, date, hour, text) for every dated notice kept in a JSON file"""
    pages = {f.relative_to(site).as_posix() for f in site.rglob("*.html")}
    for f in sorted(site.rglob("*.json")):
        b = f.read_bytes()
        if not re.search(rb"Correct|Update", b): continue
        try: data = json.loads(b)
        except ValueError: continue
        rel = f.relative_to(site).as_posix()
        for s in strings(data):
            ms = list(INLINE.finditer(s)) if not NOTICE.match(s) else []
            if NOTICE.match(s): m = NOTICE.match(s); yield rel, cl.owner(rel, pages), m[1], m[2], m[3], m[4], m[5], m[6].strip(), s
            for j, m in enumerate(ms):
                yield rel, cl.owner(rel, pages), m[1], m[2], m[3], m[4], m[5], s[m.start():ms[j + 1].start() if j + 1 < len(ms) else len(s)].strip(), s


def title(text, page):
    m = re.search(r"(?is)<title[^>]*>(.*?)</title>", text)
    t = flat(html.unescape(m[1])) if m else ""
    return (t[:-len(SUFFIX)] if t.endswith(SUFFIX) else t) or "/" + page


def gather(site):
    """every notice on the site, newest first: (rows, {page: title}, {page: what it says about its own list})"""
    site = pathlib.Path(site); found, titles, says = [], {}, {}
    for f in sorted(site.rglob("*.html")):
        page = url(f.relative_to(site).as_posix())
        if page == "corrections/": continue
        text = f.read_text("utf-8", "replace"); titles[page] = title(text, page)
        rows, s = read_page(page, text); found += rows
        if s: says[page] = s
    seen = {(r["date"], norm(" ".join(r["paras"]))) for r in found}
    for n, (rel, page, word, mon, d, y, when, text, whole) in enumerate(json_notices(site)):
        dt, note = day(mon, d, y, page, whole)
        if (dt, norm(text)) in seen: continue                      # the page prints the same words
        seen.add((dt, norm(text)))
        found.append(row(word, dt, when, [text], page, 10 ** 6 + n, note, via="" if rel in ON_PAGE else rel))
        if rel not in ON_PAGE: titles[rel] = f"{titles.get(page, page)}, data file {rel.rsplit('/', 1)[-1]}"
    merged = {}
    for r in found:                                                 # the same words on two pages: one row, both pages
        k = (r["kind"], r["date"], r["when"], norm(" ".join(r["paras"])))
        if k in merged: merged[k]["pages"] += [p for p in r["pages"] if p not in merged[k]["pages"]]
        else: merged[k] = r
    rows = sorted(merged.values(), key=lambda r: (-r["date"].toordinal(), -clock(r["when"]), r["pages"][0], r["pos"]))
    return rows, titles, says


def who(rows):
    """the clause on who found the errors, from the notices' own words; stops if a notice says it in words FOUND does not know"""
    n = collections.Counter(); outside = 0
    for r in rows:
        t = " ".join(r["paras"]); known = [i for i, (pat, _, _) in enumerate(FOUND) if pat.search(t)]
        for i in known: n[i] += 1; outside += FOUND[i][1]
        for m in SAYS_WHO.finditer(t):
            if known or any(x.start() <= m.start() < x.end() for pat in NOT_WHO for x in pat.finditer(t)): continue
            stop(f"a notice may say who found an error, in words this file does not know ({m[0]!r}, /{r['pages'][0]}, {say(r['date'])}). "
                 "Read it, then add it to FOUND, or to NOT_WHO if nobody is named.")
    one = lambda k: "one" if k == 1 else str(k)
    parts = [f"{one(n[i])} {FOUND[i][2] if n[i] == 1 else FOUND[i][2].replace('says', 'say', 1)}" for i in sorted(n)]
    lead = [] if outside else ["none names a reader or anyone else outside this site as the one who found the error"]
    rest = len(rows) - sum(n.values())
    return ", ".join(lead + parts) + ((", and the other one does not say who found it" if rest == 1 else f", and the other {rest} do not say who found it") if parts and rest else "")


CSS = """<style>
.cxd{font:700 12px/16px var(--sans);letter-spacing:.06em;color:var(--record);margin:32px 0 6px}
.cx{border-top:1px solid var(--rule);padding:12px 0 2px}
.cx .cxp{font:500 14px/20px var(--sans);margin:0 0 4px}.cx .cxp span{color:var(--muted)}
.cx .cxt{font-size:16px;line-height:25px;margin:0 0 10px;overflow-wrap:anywhere}
.cx .cxn{font:400 12px/18px var(--mono);color:var(--muted);margin:-4px 0 10px}
#corrections h2 small{font:500 14px/20px var(--sans);color:var(--muted)}
</style>"""


def render(page, e, SITE, mark=lambda s: s):
    """writes site/corrections/index.html; mark() wraps wording that is Claude's until Liam has read it. Returns the rows."""
    rows, titles, says = gather(SITE)
    if not rows: stop("no correction notice found on any page; the reader is broken")
    cor = [r for r in rows if r["kind"] == "correction"]; upd = [r for r in rows if r["kind"] == "update"]
    pages = sorted({p for r in rows for p in r["pages"] if not r["via"]})
    first, lastd = min(r["date"] for r in rows), max(r["date"] for r in rows)
    link = lambda p: f'<a href="../{e(p)}">{e(titles.get(p, p))}</a>'
    def one(r):
        where = " · ".join(link(p) for p in r["pages"]) + (f' <span>· {e(r["when"])}</span>' if r["when"] else "")
        return (f'<div class="cx" data-kind="{r["kind"]}" data-date="{r["date"].isoformat()}" data-pages="{e(" ".join(r["pages"]))}"><p class="cxp">{where}</p>'
                + "".join(f'<p class="cxt">{e(t)}</p>' for t in r["paras"]) + (f'<p class="cxn">{e(r["note"])}</p>' if r["note"] else "") + "</div>")
    def block(rs):
        out, d = [], None
        for r in rs:
            if r["date"] != d: d = r["date"]; out.append(f'<h3 class="cxd">{say(d).upper()}</h3>')
            out.append(one(r))
        return "".join(out)
    per = collections.Counter((p, r["kind"]) for r in rows for p in r["pages"])
    order = sorted({p for p, _ in per}, key=lambda p: (-per[p, "correction"] - per[p, "update"], p))
    table = ('<div class="tablewrap"><table><tr><th>Page or file</th><th class="n">Corrections</th><th class="n">Updates</th></tr>'
             + "".join(f'<tr><td>{link(p)}</td><td class="n">{per[p, "correction"] or ""}</td><td class="n">{per[p, "update"] or ""}</td></tr>' for p in order) + "</table></div>")
    c = [f'<main>{CSS}<p class="dateline">PROVIDENCE · THROUGH {say(lastd).upper()}</p><h1>Corrections</h1>',
         '<p class="deck">' + mark("This page lists every correction and update notice published on this site, each in the words of the page that carries it, newest first.") + '</p><p>' + mark(
         f'It holds <span id="count">{len(cor)} corrections and {len(upd)} updates</span> from {len(pages)} pages, dated {say(first) if first.year != lastd.year else say(first)[:-6]} to {say(lastd)}: {who(rows)}.') + '</p>',
         '<p class="cite">' + mark("The site’s build makes this list by reading the pages, and stops if a page carries a dated correction that is not here. "
         "Notices are counted, not errors: one notice can correct several things, and it is kept whole. The same words on two pages are counted once. "
         "Some errors have a notice on more than one page, in different words; each of those is counted. "
         "“Correction” and “Update” are the labels the pages use.") + ' <a href="#by-page">Counts by page</a> · <a href="#updates">Updates</a></p>',
         f'<section class="corr" id="corrections"><h2>Corrections <small>{len(cor)}, newest first</small></h2>', block(cor),
         f'<h2 id="updates">Updates <small>{len(upd)}, newest first</small></h2>', block(upd),
         '<h2 id="by-page">By page</h2><p class="cite">A notice printed on two pages is counted on both here, so these add to more than the totals above.</p>', table,
         "</section></main>"]
    (SITE / "corrections").mkdir(exist_ok=True)
    (SITE / "corrections/index.html").write_text(page("Corrections" + SUFFIX,
        "Every correction and update notice published on Providence, on the record, in the words of the page that carries it.", "../", "".join(c), "corrections/"))
    return rows


# ---------------------------------------------------------------- the guard: the list, read back, against the site read another way
G_WORD = r"\b(Corrections?|Corrected|Updated?|Erratum|Errata|Clarification|Clarified|Editor[’']s [Nn]ote),? "
G_DATE = re.compile(G_WORD + DATE)
G_MENTION = re.compile(r"\bcorrected (?:again )?(?:on |through )?" + DATE + r"|\bthe " + DATE + r" correction\b")
G_LEAD = re.compile(G_WORD + DATE + TIME + r"\s*[.:]\s*(.*)$", re.S)


def listed(site):
    """what the written page holds: ([(kind, date, [pages], text)], (corrections, updates) as its opening sentence gives them)"""
    t = (pathlib.Path(site) / "corrections/index.html").read_text("utf-8")
    rows = []
    for m in re.finditer(r'(?s)<div class="cx" data-kind="(\w+)" data-date="([\d-]+)" data-pages="([^"]*)">(.*?)</div>', t):
        paras = [html.unescape(re.sub(r"<[^>]+>", "", x)) for x in re.findall(r'(?s)<p class="cxt">(.*?)</p>', m[4])]
        rows.append((m[1], datetime.date.fromisoformat(m[2]), html.unescape(m[3]).split(), norm(" ".join(paras))))
    k = re.search(r'<span id="count">(\d+) corrections and (\d+) updates</span>', t)
    return rows, (int(k[1]), int(k[2])) if k else None


def problems(site):
    """every way the list falls short of the site; empty when it holds everything"""
    site = pathlib.Path(site); rows, said = listed(site); bad = []
    got = (sum(r[0] == "correction" for r in rows), sum(r[0] == "update" for r in rows))
    if said != got: bad.append(f"/corrections/ says {said} corrections and updates and lists {got}")
    by, sect = collections.defaultdict(list), collections.defaultdict(set)
    for k, d, ps, t in rows:
        for p in ps: by[p].append((k, d, t)); sect[p.split("/")[0]].add(d)
    def has(dates, mon, d, y):
        if y: return datetime.datetime.strptime(f"{mon[:3]} {d} {y}", "%b %d %Y").date() in dates
        return any(f"{x:%b}" == mon[:3] and x.day == int(d) for x in dates)
    for f in sorted(site.rglob("*.html")):
        page = url(f.relative_to(site).as_posix())
        if page == "corrections/": continue
        mine = by.get(page, []); dates = {d for _, d, _ in mine}; texts = [t for _, _, t in mine]; ncor = sum(k == "correction" for k, _, _ in mine)
        p = cl.Lines(); p.feed(f.read_text("utf-8", "replace")); p.close(); p.flush()
        for i, (t, boxed, _, _) in enumerate(p.out):
            for m in G_DATE.finditer(t):
                if not has(dates, m[2], m[3], m[4]): bad.append(f"/{page} carries a dated correction the list does not have: {t[m.start():m.start() + 110]}")
            m = MULTI.search(t)
            if m:
                for d in re.findall(r"\d+", m[2]):
                    if not has(dates, m[1], d, m[3]): bad.append(f"/{page} names a correction date the list does not have: {m[1]} {d}, {m[3]}")
                if int(m[4]) != ncor: bad.append(f"/{page} says it has {m[4]} notices; the list has {ncor} for it")
            for m in G_MENTION.finditer(t):
                g = [x for x in m.groups() if x is not None]; mon, d, y = g[0], g[1], g[2] if len(g) > 2 else None
                if not (has(dates, mon, d, y) or has(sect[page.split("/")[0]], mon, d, y)):
                    bad.append(f"/{page} mentions a correction of a date the list does not have: {m[0]}")
            lead = G_LEAD.match(t)
            if not (lead or boxed) or (boxed and t in BOILER) or MULTI.match(t): continue
            k = READALL.match(t) or INFULL.search(t)
            if k:
                n = NUM.get(k[1].lower(), int(k[1]) if k[1].isdigit() else None)
                if n != ncor: bad.append(f"/{page} says it has {k[1]} corrections; the list has {ncor} for it")
                continue
            body = t
            if lead:
                body = lead[6].strip(); nxt = p.out[i + 1][0] if i + 1 < len(p.out) else ""
                if POINTS.match(body) or body in HEADS or (body.endswith(":") and len(body) < 60) or READALL.match(nxt): continue
            if not any(norm(body) in x for x in texts): bad.append(f"/{page} carries a notice the list does not have: {t[:120]}")
    every = [t for _, _, _, t in rows]
    for f in sorted(site.rglob("*.json")):
        b = f.read_bytes()
        if not re.search(rb"Correct|Errat|Clarif", b): continue
        try: data = json.loads(b)
        except ValueError: continue
        for s in strings(data):
            for m in G_DATE.finditer(s):
                if m[1].startswith("Update"): continue
                tail = norm(re.sub(r"^(?:, (?:evening|morning|\d{1,2}(?::\d\d)? ?[ap]m))?\s*[.:]?\s*", "", s[m.end():]))[:70]
                if not any(tail in x for x in every): bad.append(f"/{f.relative_to(site).as_posix()} keeps a dated correction the list does not have: {s[m.start():m.start() + 110]}")
    return bad


def guard(site):
    bad = problems(site)
    if bad: stop(f"the build stops: /corrections/ is short by {len(bad)}\n  " + "\n  ".join(bad[:40]) + ("\n  and more" if len(bad) > 40 else ""))
    rows, said = listed(site)
    print(f"corrections: {said[0]} corrections and {said[1]} updates listed; every dated notice on {len({p for r in rows for p in r[2]})} pages and files is there")


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--site", default=str(pathlib.Path(__file__).resolve().parent / "site"))
    guard(a.parse_args().site)
