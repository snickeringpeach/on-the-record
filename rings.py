"""Rent stabilization in rings, on providenceontherecord.org at /rent-stabilization/rings/.

Source: ../rent-coverage/rings/site/index.html, built there by build_site.sh (RINGS.md has the method; the same page
went to reviewers privately in November). This module copies it in, puts it under the site's masthead, dates and
bylines it, says where the ordinance stands, labels the modeled figures MODEL, and publishes the code and data beside
it. The figures that rest on the count of covered homes are ranges, on the whole count since
Dec 24 2026 (../rent-coverage/whole_count.py and rings/low_end.py). Every edit is an exact-match replacement that must hit exactly once: if the source page changes, the build stops
here instead of shipping a half-edited page. Called from build.py after the folds.
Published Dec 8 2026 on Liam's word ("publish rent stabilization on providence on the record").
"""
import json, pathlib, shutil

RC = pathlib.Path(__file__).parent.parent / "rent-coverage"
SRC = RC / "rings" / "site" / "index.html"
CODE = [RC / "rings" / n for n in ("rings.py", "tax_side.py", "dark.py", "fetch_backtest.py", "fetch_acs_hist.py", "backtest.py", "low_end.py")] \
    + [RC / "exemption_distribution.py", RC / "owner_at_home.py"]
DATA = [RC / "rings" / "data" / n for n in ("backtest.json", "tax_series.json", "dark.json", "exemption_curve.json", "low_end.json", "acs_censusreporter.json")]
DATE = "DEC. 24, 2026"
URL = "https://providenceontherecord.org/rent-stabilization/rings/"
TITLE = "Rent stabilization in rings — Providence, on the record"
DESC = ("Three versions of Providence rent stabilization, from a full registry to the ordinance as written: who is in, "
        "who is out, who is in the dark, what each costs to run, and who pays. None is in force.")
M = '<span class="tag model">MODEL</span>'        # in the page's HTML
MJ = "<span class='tag model'>MODEL</span>"       # inside the page's double-quoted JS strings
COUNCIL = "https://council.providenceri.gov/housinghub/rentalmarketregulation/"
OSM = "https://www.oceanstatemedia.org/housing/rent-control-falls-one-vote-short-of-passing-in-providence"
GLOBE = "https://www.bostonglobe.com/2026/11/03/metro/ri-general-election-results-providence-mayor-david-morales/"
A = lambda f, label=None: f'<a href="data/{f}">{label or f}</a>'

HEADX = (f'<title>{TITLE}</title>\n<meta name="author" content="Liam Freaney">\n<link rel="canonical" href="{URL}">\n'
         '<link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png">'
         '<link rel="apple-touch-icon" href="/apple-touch-icon.png">\n'
         '<meta property="og:site_name" content="Providence, on the record"><meta property="og:type" content="article">'
         f'<meta property="og:title" content="Rent stabilization in rings"><meta property="og:description" content="{DESC}">'
         f'<meta property="og:url" content="{URL}"><meta property="og:image" content="https://providenceontherecord.org/icon-512.png"><meta name="twitter:card" content="summary">')

STYLE = """<style>
body.potr-rr{--bg:var(--potr-paper);--ink:var(--potr-ink);--mute:var(--potr-muted);--rule:var(--potr-rule)}
.potr-rr .dateline{font:700 12px/16px var(--potr-sans);letter-spacing:.06em;color:var(--potr-record);margin:0 0 10px}
.potr-rr .byline{font:500 14px/20px var(--potr-sans);color:var(--potr-muted);margin:16px 0 0}
.potr-rr .standing{font:15px/1.55 var(--potr-sans);max-width:76ch;margin:18px 0 0;padding:12px 14px;background:#fff;border-left:3px solid var(--potr-record)}
.potr-rr .tag{display:inline-block;font:700 11px/16px var(--potr-sans);letter-spacing:.06em;padding:2px 6px;border-radius:2px;vertical-align:2px;white-space:nowrap}
.potr-rr .tag.model{background:#e1ebf1;color:var(--potr-harbor)}
.potr-rr h2 .tag,.potr-rr h3 .tag{vertical-align:5px;margin-left:4px}
.potr-rr .method{font:14px/1.6 var(--potr-sans);color:var(--potr-muted)}
.potr-rr .correction{font:15px/1.55 var(--potr-sans);max-width:76ch;margin:14px 0 0;padding:10px 14px;border-left:3px solid var(--potr-record)}.potr-rr .correction p,.potr-rr .correction ul{margin:0}.potr-rr .correction ul{padding-left:1.2em}.potr-rr .correction li{margin:5px 0 0}
@media (max-width:560px){.potr-rr svg.rings text{font-size:19px}.potr-rr .map text{font-size:17px}.potr-rr .tag,.potr-rr small,.potr-rr .wt .h{font-size:12px}
.potr-rr .picker button,.potr-rr .tbtn,.potr-rr .dl .rst{min-height:40px}}
</style>"""

# Corrections go at the top, dated (site rule). The source page (rent-coverage/rings/site/index.html) carries the corrected text.
CORRECTION = ('<div class=correction><p><b>Correction, Dec. 24, 2026.</b> The count of covered homes behind this page was too low, and the mistake was this site&#8217;s. It left out apartments in buildings the City taxes as commercial property or under tax agreements, and about 1,100 condominiums. '
              'With them, the vetoed text would cover 20,860 to 30,796 homes, not 17,659 to 26,030. <a href="../">The count</a> was redone first, and every figure here that rests on it has now been redone. '
              'Ring 1 would hold 23,325 to 32,538 homes, not 19,699 to 27,736, and its registry would cost $3.0 to $11.2 million a year, not $2.6 to $9.5 million. '
              'About 4,100 to 6,000 households a year would move into covered homes, not 3,500 to 5,100, and after three years 10,000 to 14,800 homes would be on rents nobody could check, not 8,500 to 12,500.</p>'
              '<p style="margin-top:6px">The old count also left out many subsidized homes, which the text exempts. With them counted, the covered share would be 44 to 59% of rental homes, not 46 to 65%. '
              'Parcels on residential tax codes with covered homes pay 20.7 to 31.2% of the levy, not 20.3 to 30.4%, and a 6&#8211;7% drop in their value would shift about $3.5&#8211;5.4M a year onto other taxpayers, not $3.5&#8211;5.3M. '
              'Buildings that mix shops and apartments, or are under tax agreements, pay another 4.5 to 5.9% of the levy. The records do not say how much of that is for apartments, so it is given separately. The backtest of the cap does not depend on the count and has not changed.</p></div>'
              '<div class=correction><p><b>Correction, Dec. 23, 2026.</b> This page gave one number for the homes the vetoed text would cover, 26,030. That is the most it could cover, and the mistake was this site&#8217;s. '
              'The text exempts a building of up to four homes when the owner lives there, whatever tax rate the City bills. <a href="../">The count</a> used the tax rate. In 5,033 buildings the City does not tax as owner-occupied, the owner&#8217;s bill goes to the building, and the records do not say who lives there. '
              'If all of those owners do, the text would cover 17,659. So every figure here that rests on the count is now a range: Ring 1 would hold 19,699 to 27,736 homes and cost $2.6 to $9.5 million a year, not $3.6 to $9.5 million; 3,500 to 5,100 households a year would move into covered homes, not 5,100; '
              'and 20 to 30% of the levy sits on covered parcels, not 30%. The backtest of the cap does not move.</p>'
              '<p style="margin-top:6px">The count also misread the federal list of assisted housing (this page first said 26,165 homes, and 27,871 in Ring 1). And Ring 3 said a 6&#8211;7% drop in values would shift $6.5&#8211;7.5M a year onto other taxpayers; it is about $3.5&#8211;5.3M.</p></div>'
              '<div class=correction><p><b>Correction, Dec. 21, 2026.</b> This page first said Northeast consumer prices rose 33% by 2026, beside '
              'the flat 4%&#8217;s +54% from 2015 to 2026. The 33% is the change from 2014 to 2025. From 2015 to 2026, through November, it is 38% '
              '(<a href="https://data.bls.gov/timeseries/CUUR0100SA0">Bureau of Labor Statistics</a>).</p></div>'
              '<div class=correction><p><b>Corrections, Dec. 8, 2026.</b> This page first said:</p><ul>'
              '<li>about 26% of Montgomery County&#8217;s stabilized units were registered 15 months after its portal opened. The '
              'county&#8217;s 17,032 registered units include exempt units, which must also register '
              '(<a href="https://montgomerycountymd.gov/dhca/rental-housing-portal/rental-housing-portal.html">county portal</a>), '
              'so 26% is the most it could be.</li>'
              '<li>the flat 4% would have let a sitting tenant&#8217;s rent rise about as fast as the median did, setting what it '
              'allows by 2026 (+54%) against the median through 2024 (+52%). Year for year, through 2024, the flat 4% allows +42%; '
              'the median rose +52%.</li>'
              '<li>Ring 1&#8217;s registry would cost $2.7 to $9.6 million a year, pricing the low end at Mountain View&#8217;s '
              '2022&#8211;23 fee, $96 a unit, beside Oakland&#8217;s and Berkeley&#8217;s 2025&#8211;26 fees. At Mountain '
              'View&#8217;s 2025&#8211;26 fee, $130 (<a href="https://www.mountainview.gov/our-city/departments/housing/rent-stabilization/resources-and-information/frequently-asked-questions-faqs">city FAQ</a>), it is $3.6 to $9.6 million.</li>'
              '<li>every 1% drop in covered parcels&#8217; assessed value would shift about $1.1 million onto other taxpayers at a '
              'fixed levy. That is what comes off covered parcels&#8217; bills; they pay their share of the higher rate that makes '
              'it up, so if every rate rises alike, about $750,000 lands on everyone else.</li>'
              '<li>Berkeley&#8217;s 1995 standard let net operating income keep 0.65 of inflation. It kept all of it (CPI less '
              'shelter); 0.65 was an alternative <a href="https://berkeleyca.gov/sites/default/files/2022-01/Historical_1995%20Berkeley%20Rent%20Increase%20Standards%20Report.pdf">a report to its Rent Board</a> weighed that year.</li>'
              '</ul></div>')

BYLINE = ('<p class=byline>By Liam Freaney · from the 2025 property tax roll, the Assessor&#8217;s parcel database, the Census Bureau, '
          'the Bureau of Labor Statistics, Zillow and the ordinance&#8217;s text · a companion to <a href="../">the coverage count</a></p>')
STANDING = ('<p class=standing><b>None of the three is in force.</b> The City Council passed the ordinance on April 16, 2026. Mayor Brett Smiley vetoed it '
            'the next day, and on May 15 the Council fell one vote short of overriding him. David Morales, elected mayor on Nov. 3, 2026, '
            'for a term that begins Jan. 4, 2027, has said he will sign rent stabilization within his first 100 days and have it in place by fall 2027 '
            'or early 2028; council leaders are expected to bring it back in January 2027. Ring 3 below is the vetoed text as written. A new '
            f'text may differ. (<a href="{COUNCIL}">City Council</a>; <a href="{OSM}">Ocean State Media</a>; <a href="{GLOBE}">Boston Globe, Nov. 3, 2026</a>)</p>')
METHOD = ('<p class=method>Built from public records and other sources named on the page. '
          f'{M} marks a number from a model. Corrections are dated and kept on the page they correct; <a href="/corrections/">read them all</a>. Code and data for this page: '
          + ", ".join(A(p.name) for p in CODE + DATA) + '.</p>')

EDITS = [
    # head, masthead, light theme only (the site has no dark ground)
    ("<html lang=en>", '<html lang=en data-theme="light">'),
    ("<title>Rent Stabilization Rings</title>", HEADX),
    # header: dateline, byline, where the ordinance stands
    ("<h1>Rent stabilization in rings</h1>", f"<div class=dateline>PROVIDENCE · {DATE}</div>\n<h1>Rent stabilization in rings</h1>"),
    ("everyone on the tax roll.</p>\n</header>", f"everyone on the tax roll.</p>\n{BYLINE}\n{STANDING}\n{CORRECTION}\n</header>"),
    ("who is in, who is out, who is in the dark, what each costs to run, and who pays.\">", "who is in, who is out, who is in the dark, what each costs to run, and who pays. None is in force.\">"),
    # modeled figures
    ("<p><span class=c>A sketch of the time Ring 1 takes.", f"<p>{M} <span class=c>A sketch of the time Ring 1 takes."),
    ("about 48% of covered units would be on rents nobody could check.", f"about 48% of covered units would be on rents nobody could check. {M}"),
    ("<p class=note>Sensitivity, not an estimate. Sources: 2025 tax roll;",
     f"<p class=note>{M} Sensitivity, not an estimate. Sources: 2025 tax roll ({A('tax_side.py')});"),
    ("<h3>Backtest: what each rule would have allowed, 2015–2027</h3>", f"<h3>Backtest: what each rule would have allowed, 2015–2027 {M}</h3>"),
    ("<h2>The dials</h2>", f"<h2>The dials {M}</h2>"),
    ('plus a one-time registry build.",', f'plus a one-time registry build. {MJ}",'),
    ('Where they are: the ward map below.",', f'Where they are: the ward map below. {MJ}",'),
    ('St. Paul ran five staff for $635,527 in 2022.",', f'St. Paul budgeted $635,527 for five staff in 2022. {MJ}",'),
    ('"+C("That\'s an upper bound if enforcement is weak.")}', f'"+C("That\'s an upper bound if enforcement is weak.")+" {MJ}"}}'),
    ('See the timeline below.",', f'See the timeline below. {MJ}",'),
    ('could shortcut most of it."),', f'could shortcut most of it.")+" {MJ}",'),
    # code and data: published beside the page instead of a path on Liam's machine
    ("<p class=note>2025 tax roll joined to the Assessor's CAMA export; ordinance text as written. Wards are 2022 boundaries.</p>",
     "<p class=note>2025 tax roll joined to the Assessor's CAMA export; ordinance text as written. Wards are 2022 boundaries. "
     f"Code: {A('rings.py')}, {A('exemption_distribution.py')}; {A('low_end.py')}, {A('low_end.json')}; the count: <a href=\"../data/whole_count.py\">whole_count.py</a>, <a href=\"../data/whole_count.json\">whole_count.json</a>; every parcel: <a href=\"../data/coverage-by-parcel.csv\">coverage-by-parcel.csv</a>.</p>"),
    ("Code: <code>rent-coverage/rings/dark.py</code>.", f"Code and data: {A('dark.py')}, {A('dark.json')}."),
    ("Code: <code>rent-coverage/rings/backtest.py</code>.",
     f"Code and data: {A('fetch_backtest.py')}, {A('fetch_acs_hist.py')}, {A('backtest.py')}, {A('backtest.json')}, {A('tax_series.json')}."),
    # where the text stands, and whose count
    ("The ordinance as written covers between ", "The vetoed ordinance, as written, would cover between "),
    ("Providence's ordinance uses a flat 4%", "Providence's vetoed ordinance would use a flat 4%"),
    ("the fund the ordinance already creates", "the fund the vetoed ordinance would create"),
    ("into the existing fund (13-86)", "into the fund that text would create (13-86)"),
    ("The ordinance creates a fund (13-86) but writes no fee", "The vetoed ordinance would create a fund (13-86) but writes no fee"),
    ("the ordinance as written gives notice only", "the vetoed ordinance would give notice only"),
    ("The council's text, which failed and returns in January.", "The council's text: passed in April 2026, vetoed, and expected back in January 2027."),
    ("Just cause for ending a tenancy, flagged for a legal read on state preemption.",
     "Just cause for ending a tenancy, subject to a legal read on whether state law allows it."),
    ('C("Flagged: landlord-tenant law is state law (34-18), whether Providence can add just cause under home rule is untested, '
     'and the council\'s drafters steered around it.")',
     'C("Untested: landlord-tenant law is state law (34-18), whether Providence can add just cause under home rule has not been decided, '
     'and the Council\'s text leaves it out (13-77).")'),
    ("Providence Rent Stabilization Ordinance, council text as written (Apr 2026); it failed.",
     "Providence Rent Stabilization Ordinance, Chapter 13, Article IV, the Council&#8217;s final text (April 2026), as written: "
     f'<a href="{COUNCIL}">passed April 16, vetoed April 17, override failed May 15</a>. '
     f'The override vote: <a href="{OSM}">Ocean State Media</a>. David Morales&#8217;s timeline: <a href="{GLOBE}">Boston Globe, Nov. 3, 2026</a>. '
     'The coverage count: <a href="../">Rent stabilization</a>.'),
    # Dec 26 2026 (branch year-turn): wording that stays true after Jan. 1 and Jan. 4, 2027; and the ward table on the main page
    ("The text as written seats the board by Jan 1, 2027 (13-82); a January passage resets that.", "The text as written would have seated the board by Jan. 1, 2027 (13-82); a new passage resets that."),
    ("Hangs on the January vote</span>The text as written seats the board by Jan 1, 2027 (13-82); a January passage would reset that date.", "Hangs on a new vote</span>The text as written would have seated the board by Jan. 1, 2027 (13-82); a new passage would reset that date."),
    ("left to a board that doesn't have to exist until 2027.", "left to a board the text did not require before 2027."),
    ("the CFO's estimate is under 44% covered;", "the City's estimate, reported Feb. 20, 2026, was under 44%;"),
    ("rose <b>+38%</b> from 2015 to 2026 so far.", "rose <b>+38%</b> from 2015 to 2026, through November."),
    ("CPI, 2015 to 2026 so far: +38%.", "CPI, 2015 to 2026, through November: +38%."),
    ("for the first year under a January passage.", "for the first year if it passed in January 2027."),
    ("The State's count of subsidized homes is not broken down by ward, so the bars leave out the homes known only from it:", "The bars leave out most of the State's subsidized homes; the <a href='../#by-ward'>ward table on the main page</a> counts them:"),
    ("</p>\n</footer>", f"</p>\n{METHOD}\n</footer>"),
]


def check(t):
    """The typed figures, on the page and in its Dec. 24 correction, against the arithmetic (low_end.json, whole_count.json); a moved count stops the build."""
    d = json.loads((RC / "rings" / "data" / "low_end.json").read_text()); T = json.loads((RC / "whole_count.json").read_text()); h, l = d["high"], d["low"]
    H, L, ho, lo = h["residential_codes"], l["residential_codes"], h["commercial_and_agreements"], l["commercial_and_agreements"]
    n = lambda x: f"{x:,.0f}"; k = lambda x: f"{round(x, -2):,.0f}"; m = lambda x: f"{x / 1e6:.1f}"; p = lambda x: f"{100 * x:.1f}"; tk = lambda x: f"{round(x, -4):,.0f}"
    assert [h["units"], l["units"], h["rental_homes"], l["rental_homes"]] == [T["top"]["covered"], T["bottom"]["covered"], T["top"]["rental_homes"], T["bottom"]["rental_homes"]], "rings.py: low_end.json is older than whole_count.json"
    want = [f"already lists up to {n(h['units'])} covered units, on {n(h['parcels'])} parcels ({n(l['units'])} on {n(l['parcels'])},", f"about {k(l['movers_per_year'])} to {k(h['movers_per_year'])} households a year would move",
            f"<b>{k(l['movers_per_year'])} to {k(h['movers_per_year'])} households a year</b>", f"{k(l['dark_3yr'])} to {k(h['dark_3yr'])} within three years", f"~{k(l['movers_per_year'])}–{k(h['movers_per_year'])} a year",
            f"between {n(l['units'])} and {n(h['units'])} rental units, {l['share']:.0f} to {h['share']:.0f}% of them", f"{n(h['units'])} of {n(h['rental_homes'])} rental units", f"{n(l['units'])} of {n(l['rental_homes'])}.",
            f"In {n(T['may']['buildings'])} buildings", f"Another {n(T['unsettled'])} units", f"{n(ho['units'])} at the top, {n(lo['units'])} at the bottom", f"Of the {n(h['rental_homes'] - h['units'])} units that would be out", f"RIHousing counts {n(T['state']['rental'])}",
            f"{n(l['ring1_units'])}–{n(h['ring1_units'])}</span>", f"${m(l['ring1_cost'][0])}–{m(h['ring1_cost'][1])}M</span>", f"plus {n(h['ring1_added'])} to {n(l['ring1_added'])} units", f"{n(h['ring1_added'])} units lose the exemption, so about {k(h['ring1_units'])}",
            f"{n(l['ring1_added'])} units lose it and about {k(l['ring1_units'])}", f"{p(L['levy_share'])} to {p(H['levy_share'])}% of the levy", f"${m(L['onto_6_7'][0])}–{m(H['onto_6_7'][1])}M a year shifts",
            f"carry ${H['assessed']/1e9:.2f}B in assessed value and ${m(H['taxes'])}M in taxes, which is {p(H['levy_share'])}%", f"${L['assessed']/1e9:.2f}B, ${m(L['taxes'])}M and {p(L['levy_share'])}%", f"${m(L['off_1pct'])}M to ${m(H['off_1pct'])}M off",
            f"${tk(L['onto_1pct'])} to ${tk(H['onto_1pct'])} lands", f"{n(lo['parcels'])} to {n(ho['parcels'])} parcels taxed as commercial", f"${m(lo['taxes'])}M to ${m(ho['taxes'])}M, another {p(lo['levy_share'])} to {p(ho['levy_share'])}% of the levy",
            f"COVERED={h['units']}, LOW={l['units']},", "const W=" + json.dumps([[int(w), *v] for w, v in sorted(d["wards"].items(), key=lambda x: int(x[0]))], separators=(",", ":"))]
    for w in want: assert w in t, f"rings.py: the page does not say {w!r}"
    fix = [f"would cover {n(l['units'])} to {n(h['units'])} homes", f"hold {n(l['ring1_units'])} to {n(h['ring1_units'])} homes", f"cost ${m(l['ring1_cost'][0])} to ${m(h['ring1_cost'][1])} million", f"About {k(l['movers_per_year'])} to {k(h['movers_per_year'])} households",
           f"three years {k(l['dark_3yr'])} to {k(h['dark_3yr'])} homes", f"share would be {l['share']:.0f} to {h['share']:.0f}%", f"pay {p(L['levy_share'])} to {p(H['levy_share'])}% of the levy", f"about ${m(L['onto_6_7'][0])}&#8211;{m(H['onto_6_7'][1])}M a year", f"another {p(lo['levy_share'])} to {p(ho['levy_share'])}% of the levy"]
    for w in fix: assert w in CORRECTION, f"rings.py: the Dec. 24 correction does not say {w!r}"


def render(SITE, mast, fonts):
    t = SRC.read_text(); check(t)
    for old, new in EDITS:
        if old == new:
            continue
        n = t.count(old)
        assert n == 1, f"rings.py: expected one match, found {n}: {old[:70]!r}"
        t = t.replace(old, new)
    import rent_night                     # held additions (Dec 8 night build); off until RELEASE, see rent_night.py
    if rent_night.on():
        for old, new in rent_night.rings_edits():
            assert t.count(old) == 1, f"rent_night: expected one match: {old[:70]!r}"
            t = t.replace(old, new)
        anchor = "<section>\n<h2>From the other end: values and taxes</h2>"
        assert t.count(anchor) == 1, "rent_night: values-and-taxes anchor moved"
        t = t.replace(anchor, rent_night.code_section() + anchor)
        anchor2 = "<section>\n<h2>Who is out before any ring is drawn</h2>"
        assert t.count(anchor2) == 1, "rent_night: who-is-out anchor moved"
        t = t.replace(anchor2, rent_night.registry_section() + anchor2)
    assert t.count("<body>") == 1 and t.count("</head>") == 1
    blocking = 'display=swap" rel="stylesheet">'      # the page's own font tag: late, like the site's
    assert t.count(blocking) == 1, "rings.py: the page's font tag moved"
    t = t.replace(blocking, 'display=swap" rel="stylesheet" media=print onload="this.media=\'all\'">')
    t = t.replace("</head>", fonts + STYLE + "</head>", 1)
    t = t.replace("<body>", '<body class="potr-rr">' + mast("rent-stabilization"), 1)
    for bad in ("Liam's", "rent-coverage/", "Flagged", "it failed", "Claude"):
        assert bad not in t, f"rings.py: {bad!r} left on the public page"
    dst = SITE / "rent-stabilization" / "rings"
    (dst / "data").mkdir(parents=True, exist_ok=True)
    (dst / "index.html").write_text(t)
    for p in CODE + DATA:
        shutil.copy(p, dst / "data" / p.name)
    if rent_night.on():
        rent_night.rings_files(dst)
    print(f"rings: /rent-stabilization/rings/ ({len(t):,} bytes, {len(EDITS)} edits, {len(CODE) + len(DATA)} code and data files)")
