"""Quieter page tops (branch quieter, Dec 24 2026, from a stranger's read of the site: plan/cold65/stranger-read/READ.md).

One dated line near the top of a page says what was corrected and links to the foot. Every correction and update notice stands at the foot,
word for word, newest first. run() does this to the built pages, after they are written and before Home and /corrections/ read them.

TO CHANGE A LINE: edit SHORT below. It is the only place a short line is written. It is a pointer, not a second correction: /corrections/ does
not list or count it (corrections_page.POINTER), and the number of corrections it gives is counted from the page.

The build stops if a figure in a short line is not in that page's own notices, if a listed page has no notice, if a notice would be lost or
changed in the move, or if a notice is left above the foot. Not touched: Inside the Line; 311/desk (a gas emergency number, kept in view).

The wildfire map keeps its notices in its data file. APP says where; lift() writes them at the foot of the page's opening sheet, and the page's
own script then leaves them out of the list of latest findings (branch wf-map-scars, Dec 24 2026)."""
import collections, html, json, re
import corrections_fold, corrections_page as cp, fire_response

# page: (date on the line, the line, the thing it goes after)
BYLINE = r"<p class=\"?byline\"?[^>]*>.*?</p>"
LEDE = r"<p class=\"lede\"[^>]*>.*?</p>"
DECK = r"<p class=\"deck\"[^>]*>.*?</p>"
H1 = r"<h1[^>]*>.*?</h1>"
import city_answers, year_turn      # the days of the corrections of Dec 26
D24, D23, D22 = "Dec. 24, 2026", "Dec. 23, 2026", "Dec. 22, 2026"
WF_DAY = "Dec. 24, 2026"      # the wildfire map's: set by plan/cold65/wf-map-scars/publish.sh, with the notice itself
RED_DAY = "Dec. 24, 2026"     # Coming up's: set by plan/cold65/coming-up-red/publish.sh, on the line and on the notice (offroll.CORRECTION_RED)
HP_DAY = "Dec. 24, 2026"      # Housing's
LEDGER_DAY = "Dec. 26, 2026"      # the Downtown Ledger's: set by plan/cold65/ledger-streets-down/publish.sh, here and in the notice in ../downtown-ledger/data/downtown.json
SHORT = {
    "rent-stabilization/": (D24, "This page said 46 to 65 percent. The figure is 44 to 59 percent.", BYLINE),
    "rent-stabilization/lookup/": (D24, "This page now answers for apartments in commercial buildings and for condominiums.", r'<div id="out".*?</div>'),
    "rent-stabilization/rings/": (D24, "This page said the vetoed text would cover 17,659 to 26,030 homes. The figure is 20,860 to 30,796.", r"<p class=standing>.*?</p>"),
    "wards/": (year_turn.DAY, "This page gave wrong crash counts for every ward. Ward 14 was given 1,150 crashes and has 1,495. Before Dec. 24 it also said the vetoed rent ordinance would cover 46 to 65 percent of the city’s rental homes; the figure is 44 to 59 percent.", BYLINE),
    # housing: the line keeps the larger error, corrected on Dec. 23, and points to the later one. plan/cold65/housing-permits/publish.sh sets HP_DAY
    "housing/": (D23, "This page said Providence had permitted 69 percent of its housing goal to date. By the City’s own list it is ahead: 653 homes from January through September 2026, where the goal’s share is about 452. "
                 f"The table of City permits for 2010 through 2019 was corrected on {HP_DAY[:-6]}.", BYLINE),
    # off-the-roll's newest notices are Dec. 26 (what the City had answered on CharterCARE; one hospital called "already exempt"; no figure moved) and Dec. 24 (the owner table; one $0 parcel), boston's and terms' too (one lot of Providence College's); the lines state the larger errors, corrected on Dec. 23
    "off-the-roll/": (D23, "This page said private owners hold $7.18 billion of fully exempt property on the 2025 roll. The figure is $7.08 billion.", BYLINE),
    "off-the-roll/boston/": (D23, "This page said the six colleges and hospitals “paid” their fiscal 2025 total. Part of it was scheduled, not paid.", BYLINE),
    "off-the-roll/terms/": (D23, "This page gave Moses Brown School $45.7 million of exempt property. The figure is $140.4 million.", BYLINE),
    "cliffs/": (D23, "This page said four tax-stabilization agreements end in 2028. None of those four does.", BYLINE),
    "sewer/": (D23, "This page compared today’s $638 bill with a $626 target. The target is from 2014; in July 2026 dollars it is about $877.", BYLINE),
    "compared/": (D23, "This page gave the Bay Commission’s cost per household as $22,400. The figure is about $12,400 at most.", BYLINE),
    "fire-response/": (fire_response.say(fire_response.CORRECTED), fire_response.SHORT, BYLINE),      # written beside its notice, in fire_response.py
    "el-nino/": (D23, "This page said there was no fish survey from 1967 to 1977. Winter flounder were counted every year.", DECK),
    "coming-up/": (RED_DAY, "This page listed the downtown ban on right turns on red as confirmed for March 1. Mayor Smiley vetoed it on Dec. 23.", DECK),
    "replays/wildfire/": (WF_DAY, "This page left out 28 California wildfires of 2020, about 1.39 million acres. With them in, the 2024 federal map rates burn scars about 2.0 times too high, taking California as a whole, not 1.7.", r"<p>What the wildfire work found, .*?</p>"),
    "downtown-ledger/": (LEDGER_DAY, "The ledger’s 100 street pages were taken down. They reprinted online business listings that nobody had checked, including businesses marked closed.", LEDE),
    "downtown-ledger/ledger/mall-tax-cliff/": (D23, "This page gave the mall’s full tax bill as $26.8 million. The figure is $21.3 million.", H1),
    "downtown-ledger/ledger/hospital-lots/": (D23, "This page dated the hospital master plan’s approval to May 2026. It was July 15, 2025.", H1),
    "bike-crashes/": (D23, "This page’s data file gave the state’s report number for every crash, and the day and minute of crashes in which someone was killed or seriously hurt. The numbers are gone, and those crashes now show month and year only.", LEDE),
    "311/": (city_answers.DAY, city_answers.FRONT_SHORT, BYLINE),
    "311/vote/": (year_turn.DAY, "This page said the City had not answered two questions about the records closed with no usable location. It had, on Dec. 15 and Dec. 18. Its answers are here now.", BYLINE),
    "replays/manatees/": (D23, "This page said 76 percent of boat strikes were found near a speed zone and gave nothing to compare it to. For carcasses dead of any other cause it is 74 percent.", LEDE),
    "replays/rices-whale/": (D22, "This page gave the year’s average in the core area as 1,518 lethal-weighted ship km a day. The figure is 1,565.", LEDE),
    "replays/right-whale/": (D22, "This page said 4 of 5 right whale strikes fell in the lethal field’s top 5 percent of cells. It is 3 of 5, which is not a clear difference from chance.", H1),
}
FOOT_INTRO = '<section class="corr" id="corrections"><h2>Corrections</h2><p>Every correction to this page, in full, newest first.</p>'
# page: (its data file, the way to the list in it, what the foot stands before)
APP = {"replays/wildfire/": ("data.json", ("spread", "correction"), '<!--foot of the opening sheet-->')}
NOTICE = re.compile(r"<(p|div)\b[^>]*>(?:<p>)?(?:<b>)?(Corrections?|Update), .*?</\1>", re.S)
FOOT = re.compile(r'(<section class="corr" id="corrections"><h2>Corrections</h2><p>Every correction to this page, in full, newest first\.[^<]*</p>)(.*?)</section>', re.S)
plain = lambda s: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()
FIGURE = re.compile(r"\d[\d,.]*\d|\d")


def stop(page, msg): raise SystemExit(f"build stopped (quiet.py): /{page} {msg}")


def _date(n):
    d = cp.NOTICE.match(cp.flat(html.unescape(re.sub(r"<[^>]+>", "", n))))
    return cp.day(d[2], d[3], d[4])[0]


def read_line(cor, upd):
    """the link's words, in the form corrections_page.POINTER reads"""
    c = "the correction" if cor == 1 else "both corrections" if cor == 2 else f"all {corrections_fold.WORDS[cor] if cor < 11 else cor} corrections"
    return f"Read {'the update and ' if upd == 1 else 'the updates and ' if upd else ''}{c} in full."


def quiet(page, t):
    date, line, after = SHORT[page]
    t = re.sub(r'<p class="pointer".*?</p>', "", t, flags=re.S)      # a page kept from the live site (/311/) has its line already: it is written again below
    body = t.index("<body"); foot = FOOT.search(t)
    end = foot.start() if foot else len(t)
    top = [m for m in NOTICE.finditer(t, body, end)]
    if not top and not foot: stop(page, "has no notice to move; take it out of SHORT")
    moved = [m[0] for m in top]
    for m in reversed(top): t = t[:m.start()] + t[m.end():]
    # the foot: what is there already and what moves, newest first; two of one day keep the order they stood in
    foot = FOOT.search(t); old = [m[0] for m in NOTICE.finditer(foot[2])] if foot else []
    if foot and "".join(old) != foot[2]: stop(page, "has words among its corrections that are not a notice")
    notices = sorted(moved + old, key=lambda n: -_date(n).toordinal())
    if len({plain(n) for n in notices}) != len(notices): stop(page, "carries one notice twice")
    # "Update" is a notice that is not a correction, so the sentence over the list says so
    updates = sum(NOTICE.match(n)[2] == "Update" for n in notices)
    intro = foot[1] if foot else FOOT_INTRO
    new = intro + "".join(notices) + "</section>"
    if foot: t = t[:foot.start()] + new + t[foot.end():]
    else:
        i = t.rindex("</main>"); t = t[:i] + new + t[i:]
    for x in FIGURE.findall(line + " " + date):
        if x not in plain("".join(notices)): stop(page, f"has a short line with {x}, which is not in its notices")
    if not any(cp.say(_date(n)) == date for n in notices): stop(page, f"has a short line dated {date} and no notice of that day")
    cor = sum(r["kind"] == "correction" for r in cp.read_page(page, t)[0])
    a = re.compile(after, re.S).search(t, body)
    if not a or a.end() > t.index('id="corrections"'): stop(page, "has nothing for the short line to go after")
    say = html.escape(line, quote=False)
    link = f'<a href="#corrections">{read_line(cor, updates)}</a>'
    # inline style, so it reads the same on the folded pages, which have their own style sheets
    p = ('<p class="pointer" style="border-left:3px solid #b3261e;padding:0 0 0 10px;margin:14px 0 24px;max-width:44em;font:400 14px/21px \'Public Sans\',system-ui,sans-serif">'
         f'Correction, {date}: {say} {link}</p>')
    t = t[:a.end()] + p + t[a.end():]
    left = [m[0][:80] for m in NOTICE.finditer(t, body, t.index('id="corrections"')) if 'class="pointer"' not in m[0]]
    if left: stop(page, f"still has a notice above the foot: {left}")
    return t


def lift(page, t, data):
    """the page with the notices of its data file at its foot, in the form quiet() reads"""
    _, way, before = APP[page]
    for k in way: data = data[k]
    if t.count(before) != 1: stop(page, "has no place for its corrections")
    if not data or not all(isinstance(n, str) and NOTICE.fullmatch(f"<p>{n}</p>") for n in data): stop(page, "has something in its list of corrections that is not a notice")
    return t.replace(before, FOOT_INTRO + "".join(f"<p>{html.escape(n, quote=False)}</p>" for n in data) + "</section>")


def run(site):
    for page in SHORT:
        f = site / page / "index.html"; was = f.read_text()
        if page in APP: was = lift(page, was, json.loads((site / page / APP[page][0]).read_text()))
        now = quiet(page, was)
        a, b = (collections.Counter(plain(m[0]) for m in NOTICE.finditer(x) if 'class="pointer"' not in m[0]) for x in (was, now))
        if a != b: stop(page, "would lose or change a notice")
        f.write_text(now)
    print(f"quiet: {len(SHORT)} pages with one line at the top and every notice at the foot")
