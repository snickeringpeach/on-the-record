#!/usr/bin/env python3
"""corrections_page.py - /corrections/: every correction and update notice on the site, gathered from the built pages.

  build.py calls render() after every other page is written, and guard() last of all.
  python3 corrections_page.py [--site DIR]     the guard alone, on a built site; exit 1 if the list is short.

Nothing on the list is typed by hand. gather() reads every page under site/ and every data file a page draws its notices from,
and copies each dated notice in its own words: a paragraph that opens "Correction, Dec. 23, 2026:", an item under a dated heading
(Inside the Line, Rent in rings), a notice kept in a JSON file (the wildfire map), a dated "Update" inside a row (Downtown Ledger).
A notice with several errors in one paragraph stays one row. The same words on two pages are one row naming both pages.
"Update" and "Correction" are the page's own labels and are listed apart. Each row links straight to its notice (href()).

Not rows: the one-line summary over a folded or foot list (Housing, Off the Roll, Replays), a line that only points to the list
("Corrected December 23, 2026. What changed."), and a mark beside a corrected line ("Corrected Dec. 22, 2026: was 80%") where the
page carries a notice of that date. guard() checks each of those against the list instead.

guard() reads the written page back and reads the site again by another route (check_live.py's reader and a plain search of the
text). The build stops if a page or data file carries a dated correction the list does not have, if a count a page gives for its
own corrections is not the count listed for it, if a short top line is listed as a correction, or if its count, day or link is wrong.
Tests: test_corrections_page.py. Branch corrections-page, Dec 24 2026."""
import argparse, collections, datetime, html, html.parser, json, pathlib, re, sys, urllib.parse
import check_live as cl

SUFFIX = " — Providence, on the record"
MON = r"(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sept|Sep|Oct|Nov|Dec)[a-z]*\.?"
DATE = MON + r" (\d{1,2})(?:,? (20\d\d))?"
TIME = r"(?:, (evening|morning|\d{1,2}(?::\d\d)? ?[ap]m))?"
NOTICE = re.compile(r"(Corrections?|Corrected|Updated?),? " + DATE + TIME + r"\s*[.:]\s*(.*)$", re.S)
MULTI = re.compile(r"Corrected " + MON + r" ((?:\d{1,2}, )*\d{1,2} and \d{1,2}), (20\d\d) \((\d+) notices?\)")
READALL = re.compile(r"Read (?:all )?(\w+) corrections? in full, ")
INFULL = re.compile(r"\bAll (\w+) corrections?, .{0,60}in full\.?$")
# quiet.py's one line near the top of a corrected page: a pointer to the foot, never a row; guard() checks its count, its day and its link
POINTER = re.compile(r"\bRead (?:the updates? and )?(?:all (\w+) corrections|(both) corrections|(the) correction) in full\.$")
POINTS = re.compile(r"(?:See )?[Ww]hat changed\.?$")
HEADS = {"What this page said, and what it says now"}
INLINE = re.compile(r"\b(Corrected|Correction|Updated?),? " + DATE + TIME + r": ")
# words over a list, not a notice; Housing adds a sentence on how its older notices are kept
# a correction told inside a row, in brackets: "(x-spread-nightmoist; this row first said 'night arrivals later', corrected Dec 10)"
ASIDE = re.compile(r"(?<=\()[^()]*\bfirst said\b[^()]*, corrected " + DATE + r"(?=\))")
BOILER = re.compile(r"Corrections$|Every correction to this page, in full, newest first\.(?: The notices of [^.]*\. .*| The notices of .*)?$", re.S)
NUM = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split())} | {"both": 2, "the": 1}
# A notice that gives no year. The year is not guessed: it is looked up once and written here with where it came from.
# (pages under, the day as given, words of the notice)
YEARS = {("downtown-ledger/", "Sep 3", "the first pass reported Showcase"): (2026, "The notice gives no year; 2026 is from the Downtown Ledger’s own history (its change of Sept. 3, 2026, “cinema corrected”)."),
         ("replays/wildfire/", "Dec 10", "this row first said"): (2026, "The row gives no year; the wildfire work began on Nov. 18, 2026.")}
# Data files whose notices a script puts on the page itself. A notice in any other data file is listed under the file.
# (file: the id of the box the script fills, for the link.)
ON_PAGE = {"replays/wildfire/data.json": "latest"}
# Source-reference labels a row carries after its words (S12 R8 on the Downtown Ledger): not words of a notice.
NOT_WORDS = {"src"}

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


def row(kind, d, when, paras, page, pos, note="", via="", at=""):
    """at: the words the notice opens with on its page, for a link straight to it"""
    return {"at": {via or page: at}, "kind": "update" if kind.startswith("Update") else "correction", "date": d, "when": when or "", "paras": list(paras),
            "pages": [via or page], "pos": pos, "note": note, "via": bool(via)}


def read_page(page, text):
    """the notices one page carries: (rows, what the page says about its own list)"""
    p = Blocks(); p.feed(text); p.close(); p.flush()
    rows, says, loose, head, last = [], [], [], None, None
    for i, (t, tag, box) in enumerate(p.out):
        if BOILER.match(t) and box: continue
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
            if POINTER.search(rest) and not box: says.append(("pointer", rest)); head = last = None; continue
            k = INFULL.search(rest)
            if k or READALL.match(nxt):                                                              # the one-line summary over the full list
                if k: says.append(("corrections", k[1]))
                head = last = None; continue
            last = row(m[1], d, m[5], [rest], page, i, note, at=t); last["box"] = box; rows.append(last); head = None; continue
        if box:
            if head and box == head[4] and tag == "li":
                rows.append(row(head[0], head[1], head[2], [(head[3] + " " + t).strip()], page, i, head[5], at=t)); continue
            if last and box == last["box"] and tag == "p": last["paras"].append(t); continue        # a second paragraph of the same notice
            stop(f"/{page}: words in a corrections box that are not a dated notice or part of one: {t[:110]}")
        loose.append((i, t))
    have = {r["date"] for r in rows}
    for i, t in loose:                      # a dated note inside a row or a source line
        ms = list(INLINE.finditer(t))
        for j, m in enumerate(ms):
            d, note = day(m[2], m[3], m[4], page, t)
            if d in have: continue          # a mark beside a corrected line; the notice of that date is on this page
            rows.append(row(m[1], d, m[5], [t[m.start():ms[j + 1].start() if j + 1 < len(ms) else len(t)].strip()], page, i, note, at=t[m.start():]))      # with its own opening words
        for m in ASIDE.finditer(t):
            d, note = day(m[1], m[2], m[3], page, t); rows.append(row("Correction", d, None, [m[0]], page, i, note, at=m[0]))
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
        found.append(row(word, dt, when, [text], page, 10 ** 6 + n, note, via="" if rel in ON_PAGE else rel, at=whole if rel in ON_PAGE else ""))
        if rel not in ON_PAGE: titles[rel] = f"{titles.get(page, page)}, data file {rel.rsplit('/', 1)[-1]}"
    merged = {}
    for r in found:                                                 # the same words on two pages: one row, both pages
        k = (r["kind"], r["date"], r["when"], norm(" ".join(r["paras"])))
        if k in merged: merged[k]["at"] = {**r["at"], **merged[k]["at"]}; merged[k]["pages"] += [p for p in r["pages"] if p not in merged[k]["pages"]]
        else: merged[k] = r
    rows = sorted(merged.values(), key=lambda r: (-r["date"].toordinal(), -clock(r["when"]), r["pages"][0], r["pos"]))
    return rows, titles, says


def href(site, page, at):
    """the page's address with a text fragment, which opens it at the notice (Chrome, Safari and Firefox read it; an older browser goes to the
    page's corrections section, or its top). The words are the fewest, six or more, whose first place on the page is this notice."""
    f = pathlib.Path(site) / page
    f = f / "index.html" if f.is_dir() else f
    if not at or f.suffix != ".html": return page
    raw = f.read_text("utf-8", "replace"); p = Blocks(); p.feed(raw); p.close(); p.flush()
    blocks = [flat(b[0]) for b in p.out]; w = flat(at).split(" "); base = page + ("#corrections" if re.search(r"""\bid=["']?corrections["' >]""", raw) else "#")
    own = next((i for i, b in enumerate(blocks) if flat(at) in b), None)
    if own is None:                                               # a script writes the notice (the wildfire map)
        box = next((v for k, v in ON_PAGE.items() if k.startswith(page)), "")
        if not box or f'id="{box}"' not in raw: stop(f"/{page}: nothing on the page to link this notice to: {at[:90]}")
        return page + "#" + box
    for n in range(min(6, len(w)), len(w) + 1):
        s = " ".join(w[:n])
        if next(i for i, b in enumerate(blocks) if s in b) == own: break
    else: stop(f"/{page}: no words open this notice and nothing before it: {at[:90]}")
    return base + ":~:text=" + urllib.parse.quote(s, safe="").replace("-", "%2D")


CSS = """<style>
.cxd{font:700 12px/16px var(--sans);letter-spacing:.06em;color:var(--record);margin:32px 0 6px}
.cx{border-top:1px solid var(--rule);padding:12px 0 2px}
.cx .cxp{font:500 14px/20px var(--sans);margin:0 0 4px}.cx .cxp span{color:var(--muted)}
.cx .cxt{font-size:16px;line-height:25px;margin:0 0 10px;overflow-wrap:anywhere}
.cx .cxn{font:400 12px/18px var(--mono);color:var(--muted);margin:-4px 0 10px}
.cxm{font:400 14px/28px var(--sans);margin:0 0 6px}.cxm a{margin-right:8px;white-space:nowrap}.cxm b{margin-right:6px}
</style>"""


def render(page, e, SITE, mark=lambda s: s):
    """writes site/corrections/index.html; mark() wraps wording that is Claude's until Liam has read it. Returns the rows."""
    rows, titles, says = gather(SITE)
    if not rows: stop("no correction notice found on any page; the reader is broken")
    cor = [r for r in rows if r["kind"] == "correction"]; upd = [r for r in rows if r["kind"] == "update"]
    lastd = max(r["date"] for r in rows)
    link = lambda p, at="": f'<a href="../{e(href(SITE, p, at))}">{e(titles.get(p, p))}</a>'
    def one(r):
        where = " · ".join(link(p, r["at"].get(p, "")) for p in r["pages"]) + (f' <span>· {e(r["when"])}</span>' if r["when"] else "")
        return (f'<div class="cx" data-kind="{r["kind"]}" data-date="{r["date"].isoformat()}" data-pages="{e(" ".join(r["pages"]))}"><p class="cxp">{where}</p>'
                + "".join(f'<p class="cxt">{e(t)}</p>' for t in r["paras"]) + (f'<p class="cxn">{e(r["note"])}</p>' if r["note"] else "") + "</div>")
    def block(rs, ids=False):
        out, d = [], None
        for r in rs:
            if r["date"] != d: d = r["date"]; out.append(f'<h3 class="cxd"{f" id={chr(34)}d{d.isoformat()}{chr(34)}" if ids else ""}>{say(d).upper()}</h3>')
            out.append(one(r))
        return "".join(out)
    days = collections.Counter(r["date"] for r in cor); months = {}
    for d in sorted(days, reverse=True): months.setdefault((d.year, d.month), []).append(d)
    jump = "".join(f'<p class="cxm"><b>{ds[0]:%B}{"" if len({y for y, _ in months}) == 1 else f" {ds[0].year}"}</b> '
                   + " ".join(f'<a href="#d{d.isoformat()}">{f"{d:%b}".replace("Sep", "Sept")}&nbsp;{d.day}</a>' for d in ds) + "</p>" for ds in months.values())
    c = [f'<main>{CSS}<p class="dateline">PROVIDENCE · THROUGH {say(lastd).upper()}</p><h1>Corrections</h1>',
         '<p class="deck">' + mark('Every correction on this site, newest first, in the words of the page it corrects.') + '</p>',
         jump, '<p class="cxm"><a href="#updates">Updates</a></p>' if upd else "",
         f'<section class="corr" id="corrections" data-corrections="{len(cor)}" data-updates="{len(upd)}"><h2>Corrections</h2>', block(cor, True),
         ('<h2 id="updates">Updates</h2>' + block(upd)) if upd else "",
         "</section></main>"]
    (SITE / "corrections").mkdir(exist_ok=True)
    (SITE / "corrections/index.html").write_text(page("Corrections" + SUFFIX,
        "Every correction on Providence, on the record, newest first, in the words of the page it corrects.", "../", "".join(c), "corrections/"))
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
    k = re.search(r'id="corrections" data-corrections="(\d+)" data-updates="(\d+)"', t)
    return rows, (int(k[1]), int(k[2])) if k else None


def problems(site):
    """every way the list falls short of the site; empty when it holds everything"""
    site = pathlib.Path(site); rows, said = listed(site); bad = []
    pointed = {}; got = (sum(r[0] == "correction" for r in rows), sum(r[0] == "update" for r in rows))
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
        raw = f.read_text("utf-8", "replace"); p = cl.Lines(); p.feed(raw); p.close(); p.flush()
        for i, (t, boxed, _, _) in enumerate(p.out):
            for m in G_DATE.finditer(t):
                if not has(dates, m[2], m[3], m[4]): bad.append(f"/{page} carries a dated correction the list does not have: {t[m.start():m.start() + 110]}")
            m = MULTI.search(t)
            if m:
                for d in re.findall(r"\d+", m[2]):
                    if not has(dates, m[1], d, m[3]): bad.append(f"/{page} names a correction date the list does not have: {m[1]} {d}, {m[3]}")
                inrow = sum(bool(re.search(r"\bfirst said\b[^.()]*, corrected " + DATE + "$", x)) for x in texts)      # told inside a row, not a notice
                if int(m[4]) != ncor - inrow: bad.append(f"/{page} says it has {m[4]} notices; the list has {ncor - inrow} for it")
            for m in re.finditer(r"\bfirst said\b[^.()]*, corrected " + DATE, t):
                if not any(norm(m[0]) in x for x in texts): bad.append(f"/{page} carries a correction inside a row that the list does not have: {m[0][:110]}")
            for m in G_MENTION.finditer(t):
                g = [x for x in m.groups() if x is not None]; mon, d, y = g[0], g[1], g[2] if len(g) > 2 else None
                if not (has(dates, mon, d, y) or has(sect[page.split("/")[0]], mon, d, y)):
                    bad.append(f"/{page} mentions a correction of a date the list does not have: {m[0]}")
            lead = G_LEAD.match(t); k = POINTER.search(t)
            if lead and k and not boxed:
                pointed.setdefault(page, []).append(t); w = k[1] or k[2] or k[3]; n = NUM.get(w, int(w) if w.isdigit() else None)
                if n != ncor: bad.append(f"/{page} points to {w} corrections; the list has {ncor} for it")
                if not has({d for kd, d, _ in mine if kd == "correction"}, lead[2], lead[3], lead[4]): bad.append(f"/{page} has a short line of a day with no correction: {t[:90]}")
                if not re.search(r"""\bid=["']?corrections["' >]""", raw) or 'href="#corrections"' not in raw: bad.append(f"/{page} has a short line that leads nowhere")
                if any(norm(lead[6].strip()) in x for x in texts): bad.append(f"/{page} has its short line listed as a correction")
                continue
            if not (lead or boxed) or (boxed and BOILER.match(t)) or MULTI.match(t): continue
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
    bad += [f"/{p} has {len(v)} short lines pointing to its corrections; one is the most" for p, v in pointed.items() if len(v) > 1]
    bad += [f"/corrections/ lists a short line that only points to a correction: {t[:90]}" for _, _, _, t in rows if POINTER.search(t)]
    whole = {}
    for h in re.findall(r'<p class="cxp">(.*?)</p>', (site / "corrections/index.html").read_text("utf-8")):
        for u in re.findall(r'href="\.\./([^"]*)"', h):
            u = html.unescape(u); pg, _, frag = u.partition("#"); f = site / pg; f = f / "index.html" if f.is_dir() or not pg else f
            if not f.is_file(): bad.append(f"/corrections/ links to a page that is not there: {u}"); continue
            if ":~:text=" in frag:
                if pg not in whole: q = cl.Lines(); q.feed(f.read_text("utf-8", "replace")); q.close(); q.flush(); whole[pg] = [flat(x[0]) for x in q.out]
                if not any(urllib.parse.unquote(frag.split(":~:text=")[1]) in x for x in whole[pg]): bad.append(f"/corrections/ links to words /{pg} does not have: {u}")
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
