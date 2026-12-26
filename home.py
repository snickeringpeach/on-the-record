"""The home page (branch site-five, Dec 24 2026, from the design audit of Dec 23): a short lead set, each with a drawing made from numbers
on its own page and a line saying where the record came from; then every other page in one dated index.

TO CHANGE WHAT LEADS: edit LEADS below. It is the only list. The first address is drawn large; the rest follow in a grid. An address taken out
of LEADS drops into the index by itself. Three since branch site-one (Dec 24 2026).

Headlines and decks are the ones build.py already holds (the `items` list there); nothing here rewrites them. The FROM lines and the drawings'
labels are Claude's wording, from facts on the pages; on a preview build (SITE_FIVE_PREVIEW=1) they are marked. Every figure a drawing uses is
looked for on the page it leads to, and the build stops if it is not there. Tide heights are feet above the gauge's zero (MLLW), never NAVD88.
Dates in the index: FIRST holds the day each page first went up on this site, from git; the updated date is read from the page, the later of
its dateline and its newest dated notice. A page with neither stops the build."""
import datetime, html, pathlib, re
import corrections_page

LEADS = ["rent-stabilization/", "inside-the-line/", "311/"]

CSS = """
.wrap:has(main.home){max-width:1080px}
main.home h1{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap;margin:0}
main.home .deck{font-size:19px;line-height:27px;margin:26px 0 6px;max-width:44em}
main.home .made{font:400 14px/20px var(--sans);color:var(--muted);margin:0 0 26px}
.lead{display:grid;grid-template-columns:7fr 5fr;gap:40px;border-top:3px solid var(--ink);padding:24px 0 30px;align-items:start}
.lead h2{font:600 34px/40px var(--serif);border:0;margin:0 0 10px;padding:0}
.lead h2 a,.four h3 a,.idx .l a{color:var(--ink);text-decoration:none}
.lead h2 a:hover,.four h3 a:hover,.idx .l a:hover{text-decoration:underline}
.four{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:34px 48px;border-top:1px solid var(--ink);padding:26px 0 10px}
.four h3{font:600 21px/27px var(--serif);margin:0 0 12px}
.four .fig{margin:0 0 12px}
.fig .t{font-weight:700;margin:0 0 2px}
.four p,.lead p{margin:0 0 8px}
main.home .from{font:400 13px/19px var(--sans);color:var(--muted);margin:8px 0 0}
main.home .from b{color:var(--ink);font-weight:700}
.fig{margin:0;font:400 13px/18px var(--sans);color:var(--ink)}
.fig .bar{display:flex;height:30px;border:1px solid var(--ink);margin:4px 0 8px;background:var(--raised)}
.fig .bar i{display:block;height:100%}
.fig .h{background:var(--harbor)}.fig .l{background:#cdb972}.fig .w{background:var(--raised)}
.fig .bar i+i{border-left:1px solid var(--ink)}
.fig .k{display:flex;gap:8px;align-items:baseline;margin:3px 0}
.fig .k i{flex:none;display:inline-block;width:12px;height:12px;border:1px solid var(--ink);position:relative;top:1px}
.fig .row{margin:0 0 10px}.fig .row .bar{margin:3px 0 0}
.fig .axis{display:flex;justify-content:space-between;color:var(--muted);margin:-4px 0 6px}
.fig .track{position:relative;height:30px;border:1px solid var(--ink);background:var(--raised);margin:4px 0 8px}
.fig .track i{position:absolute;top:0;bottom:0}
.fig .track .tick{width:0;border-left:2px dashed var(--ink);top:-5px;bottom:-5px}
.fig .cap{color:var(--muted);margin:6px 0 0}
.fig svg{display:block;width:100%;max-width:420px;height:auto}
.fig svg text{font-family:var(--sans);font-size:13px;fill:var(--ink)}
.fig svg text.wt{fill:var(--harbor)}.fig svg text.mu{fill:var(--muted)}
.idx{border-top:3px solid var(--ink);margin-top:30px;padding-top:18px}
.idx h2{border:0;padding:0;margin:0 0 2px;font:600 22px/28px var(--serif)}
.idx .note{font:400 13px/19px var(--sans);color:var(--muted);margin:0 0 12px}
.idx .cols{columns:2;column-gap:48px}
.idx .l{padding:9px 0;border-top:1px solid var(--rule);font:400 17px/24px var(--serif);break-inside:avoid}
.idx .l span{display:block;font:400 13px/19px var(--sans);color:var(--muted)}
main.home .ask{font:500 16px/24px var(--sans);margin:10px 0}
@media (max-width:760px){.lead,.four{grid-template-columns:1fr;gap:22px}.lead{padding:20px 0 24px}.lead h2{font-size:26px;line-height:32px}.idx .cols{columns:1}}
"""

N = lambda x: f"{x:,}"
MONTHS = {"JAN": "Jan.", "FEB": "Feb.", "MARCH": "March", "MAR": "March", "APRIL": "April", "APR": "April", "MAY": "May", "JUNE": "June", "JUN": "June",
          "JULY": "July", "JUL": "July", "AUG": "Aug.", "SEPT": "Sept.", "SEP": "Sept.", "OCT": "Oct.", "NOV": "Nov.", "DEC": "Dec."}
ORDER = ["Jan.", "Feb.", "March", "April", "May", "June", "July", "Aug.", "Sept.", "Oct.", "Nov.", "Dec."]


def stop(msg): raise SystemExit("build stopped (home.py): " + msg)


def text_of(site, href):
    f = site / href / "index.html"
    if not f.exists(): stop(f"{href} is on the home page and site/{href}index.html was not built")
    t = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", f.read_text())
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)))


def on_page(site, href, *figures):
    """a drawing may only use a figure that stands on the page it leads to"""
    t = text_of(site, href)
    for x in figures:
        if str(x) not in t: stop(f"the home page's drawing for {href} uses {x!r}, which is not on that page now. Change the drawing in home.py, or the page.")


def page_date(site, href):
    """the date in the page's own dateline, as (text, sort key), or ('', None) where the page carries none"""
    f = site / href / "index.html"
    if href.startswith("http") or not f.exists(): return "", None
    m = re.search(r'class="?dateline"?[^>]*>(.*?)</', f.read_text(), re.S)
    d = m and re.search(r"\b([A-Z]{3,5})\.? (\d{1,2}), (\d{4})\b", html.unescape(m[1]).upper())
    if not d or d[1] not in MONTHS: return "", None
    mon = MONTHS[d[1]]
    return f"{mon} {int(d[2])}, {d[3]}", (int(d[3]), ORDER.index(mon), int(d[2]))


# the day each page first went up on this site (git log of its file under site/; checked Dec 24 2026)
FIRST = {"rent-stabilization/": "2026-10-06", "rent-stabilization/rings/": "2026-12-08", "housing/": "2026-10-01", "off-the-roll/": "2026-09-30", "buses/": "2026-12-23",
         "cliffs/": "2026-10-08", "el-nino/": "2026-10-17", "sewer/": "2026-10-08", "wards/": "2026-10-06", "compared/": "2026-10-17", "311/": "2026-10-01",
         "inside-the-line/": "2026-09-30", "coming-up/": "2026-10-01", "downtown-ledger/": "2026-09-30", "bike-crashes/": "2026-10-06", "replays/": "2026-12-07",
         "shutoffs/": "2026-12-24"}


def updated(site, href):
    """the later of the date in the page's dateline and its newest dated correction or update"""
    f = site / href / "index.html"; ds = []
    _, k = page_date(site, href)
    if k: ds.append(datetime.date(k[0], k[1] + 1, k[2]))
    ds += [r["date"] for r in corrections_page.read_page(href, f.read_text())[0]]
    if not ds: stop(f"{href} gives no date in its dateline or in a notice")
    return max(ds)


def dates(site, href):
    """("First published Oct. 1 · updated Dec. 24, 2026", sort key); an outside link has neither"""
    if href.startswith("http"): return "", None
    if href not in FIRST: stop(f"{href} has no first date: add it to FIRST, from git")
    a, b = datetime.date.fromisoformat(FIRST[href]), updated(site, href)
    if b < a: stop(f"{href} gives an updated date, {b}, before it was first published, {a}")
    say = lambda d: f"{ORDER[d.month - 1]} {d.day}"
    when = f"First published {say(a)}, {a.year}" if a == b else f"First published {say(a)}{'' if a.year == b.year else f', {a.year}'} · updated {say(b)}, {b.year}"
    return when, (b.year, b.month - 1, b.day)


def key(cls, label): return f'<div class="k"><i class="{cls}"></i><span>{label}</span></div>'


def stack(parts, total, label):
    """one bar split in parts: [(value, class, label)]"""
    bar = "".join(f'<i class="{c}" style="width:{100 * v / total:.2f}%"></i>' for v, c, _ in parts)
    return f'<div class="fig"><div class="t">{label}</div><div class="bar" aria-hidden="true">{bar}</div>' + "".join(key(c, l) for _, c, l in parts) + "</div>"


def fig_buses(site, z):
    on_page(site, "buses/", "26,800", "19,000", "7,800")
    return stack([(19000, "h", "About 19,000 homes were left with no weekend bus at all"), (7800, "l", "About 7,800 kept a Saturday bus and lost Sunday")],
                 26800, "About 26,800 homes lost a weekend bus in September 2025")


def fig_rent(site, z):
    lo, hi = z["RZ"]["low"], z["RZ"]["high"]
    on_page(site, "rent-stabilization/", f"{lo}–{hi}%", "About Half", "fewer than 44 percent")
    return (f'<div class="fig"><div class="t">Share of Providence&#8217;s rental homes the vetoed ordinance would cover</div>'
            f'<div class="track" aria-hidden="true"><i class="h" style="left:{lo}%;width:{hi - lo}%"></i><i class="tick" style="left:44%"></i></div>'
            '<div class="axis" aria-hidden="true"><span>0</span><span>100 percent of rental homes</span></div>'
            + key("h", f"{lo} to {hi} percent: this count.")
            + '<div class="k"><i style="border:0;border-left:2px dashed var(--ink);width:0;margin:0 5px"></i><span>Fewer than 44 percent: what the City&#8217;s finance chief told the Council, reported Feb. 20, 2026. That figure counts buildings.</span></div></div>')


def fig_line(site, z):
    marks = [("17.51", "The 1938 hurricane, 17.51", -5), ("16.50", "Hurricane Carol, 1954, 16.50", 15), ("9.99", "Hurricane Bob, 1991, 9.99", -5), ("7.68", "The river gates close at about 7.68", 15)]
    on_page(site, "inside-the-line/", *[m[0] for m in marks], "MLLW")
    y = lambda ft: 250 - float(ft) * 12          # 0 to 20 feet on 240 px
    s = ['<div class="fig"><div class="t">Water at the Providence gauge, in feet</div><svg viewBox="0 0 360 262" role="img" aria-label="Water heights at the Providence gauge, in feet above the gauge&#8217;s zero: '
         + "; ".join(m[1] for m in marks) + '"><rect x="28" y="10" width="26" height="240" fill="var(--raised)" stroke="var(--ink)"/>']
    for ft in (0, 5, 10, 15, 20):
        s.append(f'<path d="M22 {y(ft):.1f}H28" stroke="var(--ink)"/><text class="mu" x="18" y="{y(ft) + 4:.1f}" text-anchor="end">{ft}</text>')
    for ft, label, dy in marks:
        dash = ' stroke-dasharray="5 4"' if ft == "7.68" else ""
        s.append(f'<path d="M28 {y(ft):.1f}H352" stroke="var(--harbor)" stroke-width="1.5"{dash}/><text class="wt" x="64" y="{y(ft) + dy:.1f}">{label}</text>')
    s.append('</svg><div class="cap">Feet above low water at the Providence gauge (MLLW), the scale the Weather Service uses for its tide forecast there. '
             'The gauge was not recording during Carol; 16.5 feet is the Coastal Resources Management Council&#8217;s figure.</div></div>')
    return "".join(s)


def fig_housing(site, z):
    a, b = z["HZ"]["doh"], z["HZ"]["census"]
    on_page(site, "housing/", N(a), N(b))
    row = lambda v, c, l: f'<div class="row"><div>{l}</div><div class="bar" aria-hidden="true" style="width:{100 * v / max(a, b):.1f}%"><i class="{c}" style="width:100%"></i></div></div>'
    return ('<div class="fig"><div class="t">New homes permitted in Providence in 2025</div>'
            + row(a, "h", f"The State&#8217;s count, {N(a)}") + row(b, "l", f"The Census Bureau&#8217;s count, {N(b)}") + "</div>")


def fig_311(site, z):
    f = z["FZ"]; other = f["total"] - f["web"] - f["guest"]
    on_page(site, "311/", N(f["total"]), N(f["web"]), N(f["guest"]))
    return stack([(f["web"], "h", f'{N(f["web"])} logged as &#8220;Web&#8221;'), (f["guest"], "l", f'{N(f["guest"])} as &#8220;Guest Support,&#8221; the form without an account'),
                  (other, "w", f"{N(other)} through the other four channels")], f["total"], f'The {N(f["total"])} cases in the City&#8217;s six largest channels in {f["day"][1]}, through {f["day"][0]}')


# what stands under each lead: the drawing, and where the record came from. A request number is given only where the page itself gives it.
def LEAD(site, z):
    return {
        "buses/": (fig_buses, "RIPTA&#8217;s timetable files and the 2020 Census. The page compares the timetable in force the day before Sept. 27, 2025, with the one that replaced it."),
        "rent-stabilization/": (fig_rent, "the 2025 property tax roll, the Assessor&#8217;s parcel database, HUD&#8217;s files and the State&#8217;s count of subsidized homes. The City&#8217;s worksheet behind its 44 percent is from records request 26-2542."),
        "inside-the-line/": (fig_line, "NOAA&#8217;s Providence gauge, and the Army Corps of Engineers&#8217; Fox Point operation summaries for 2010&#8211;2025, released under the Freedom of Information Act in October 2026. "
                                       "This page is not a warning or a forecast."),
        "housing/": (fig_housing, "the Census Bureau, the RI Executive Office of Housing and the City&#8217;s own records. The City released its permits, December 2016 to October 2026, on Oct. 8, 2026 (records request 26-2319)."),
        "311/": (fig_311, f'the City&#8217;s 311 site. The City&#8217;s case export, {N(z["VZ"]["cases"])} reports filed from March 10, 2025, to Nov. 12, 2026, was released on Nov. 14, 2026 (APRA request 26-2498); it is counted on <a href="311/vote/">the vote page</a>.'),
    }


def render(items, site, z, preview=False):
    """items: build.py's list of (address, kicker, headline, deck). z: the numbers build.py already holds (HZ, RZ, FZ, VZ)."""
    C = (lambda s: f'<span class="cmark" title="Claude&#8217;s wording, not yet Liam&#8217;s">{s}</span>') if preview else (lambda s: s)
    by = {href: (title, deck) for href, _, title, deck in items}
    lead = LEAD(site, z)
    for href in LEADS:
        if href not in by: stop(f"LEADS names {href}, which is not in build.py's items")
        if href not in lead: stop(f"LEADS names {href}, and home.py has no drawing or source line for it yet: add one to LEAD()")
    on_page(site, "311/vote/", N(z["VZ"]["cases"]), "26-2498")
    on_page(site, "311/vote/", "March 10, 2025, to Nov. 12, 2026")
    on_page(site, "311/", "26-2498", "Released Nov. 14")
    on_page(site, "rent-stabilization/", "26-2542")
    on_page(site, "housing/", "26-2319", "Oct. 8, 2026")
    on_page(site, "inside-the-line/", "released under the Freedom of Information Act, October 2026", "not a warning or a forecast")
    h = ['<main class="home"><h1>Providence, on the record</h1>'
         '<p class="deck">Reporting and public records on the City of Providence: what it owns, what it taxes, what it builds and who pays.</p>'
         '<p class="made">' + C('By Liam Freaney. Built with Claude, an AI system made by Anthropic. <a href="about/#how">How this is made</a>.') + '</p>']
    for i, href in enumerate(LEADS):
        title, deck = by[href]; fig, src = lead[href]
        text = f'<a href="{href}">{title}</a>'
        ask = '<p class="ask">' + C('<a href="rent-stabilization/lookup/">Would my building be covered? Look up an address.</a>') + '</p>' if href == "rent-stabilization/" else ""
        frm = ask + '<p class="from"><b>From</b> ' + C(src) + '</p>'
        if i == 0:
            h.append(f'<section class="lead"><div><h2>{text}</h2><p>{deck}</p>{frm}</div>{fig(site, z)}</section><section class="four">')
        else:
            h.append(f'<article><h3>{text}</h3>{fig(site, z)}<p>{deck}</p>{frm}</article>')
    h.append('</section>')
    rest = []
    for n, (href, _, title, deck) in enumerate(items):
        if href in LEADS: continue
        when, k = dates(site, href)
        rest.append((k or (0, 0, 0), -n, href, title, when))
    rest.sort(reverse=True)
    h.append('<section class="idx"><h2>Everything else</h2><p class="note">' + C('Most recently updated first.') + '</p><div class="cols">')
    for _, _, href, title, when in rest:
        h.append(f'<div class="l"><a href="{href}">{title}</a><span>{when}</span></div>')
    h.append('</div></section></main>')
    return "".join(h)
