"""Rent stabilization in rings, on providenceontherecord.org at /rent-stabilization/rings/.

Source: ../rent-coverage/rings/site/index.html, built there by build_site.sh (RINGS.md has the method; the same page
went to reviewers privately in November). This module copies it in, puts it under the site's masthead, dates and
bylines it, says where the ordinance stands, labels the modeled figures MODEL, and publishes the code and data beside
it. Every edit is an exact-match replacement that must hit exactly once: if the source page changes, the build stops
here instead of shipping a half-edited page. Called from build.py after the folds.
Published Dec 8 2026 on Liam's word ("publish rent stabilization on providence on the record").
"""
import pathlib, shutil

RC = pathlib.Path(__file__).parent.parent / "rent-coverage"
SRC = RC / "rings" / "site" / "index.html"
CODE = [RC / "rings" / n for n in ("rings.py", "tax_side.py", "dark.py", "fetch_backtest.py", "fetch_acs_hist.py", "backtest.py")] \
    + [RC / "exemption_distribution.py"]
DATA = [RC / "rings" / "data" / n for n in ("backtest.json", "tax_series.json", "dark.json", "exemption_curve.json", "acs_censusreporter.json")]
DATE = "DEC. 8, 2026"
URL = "https://providenceontherecord.org/rent-stabilization/rings/"
TITLE = "Rent stabilization in rings — Providence, on the record"
DESC = ("Three versions of Providence rent stabilization, from a full registry to the ordinance as written: who is in, "
        "who is out, who is in the dark, what each costs to run, and who pays.")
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
         f'<meta property="og:url" content="{URL}"><meta name="twitter:card" content="summary">')

STYLE = """<style>
body.potr-rr{--bg:var(--potr-paper);--ink:var(--potr-ink);--mute:var(--potr-muted);--rule:var(--potr-rule)}
.potr-rr .dateline{font:700 12px/16px var(--potr-sans);letter-spacing:.06em;color:var(--potr-record);margin:0 0 10px}
.potr-rr .byline{font:500 14px/20px var(--potr-sans);color:var(--potr-muted);margin:16px 0 0}
.potr-rr .standing{font:15px/1.55 var(--potr-sans);max-width:76ch;margin:18px 0 0;padding:12px 14px;background:#fff;border-left:3px solid var(--potr-record)}
.potr-rr .tag{display:inline-block;font:700 11px/16px var(--potr-sans);letter-spacing:.06em;padding:2px 6px;border-radius:2px;vertical-align:2px;white-space:nowrap}
.potr-rr .tag.model{background:#e1ebf1;color:var(--potr-harbor)}
.potr-rr h2 .tag,.potr-rr h3 .tag{vertical-align:5px;margin-left:4px}
.potr-rr .method{font:14px/1.6 var(--potr-sans);color:var(--potr-muted)}
</style>"""

BYLINE = ('<p class=byline>By Liam Freaney · from the 2025 property tax roll, the Assessor&#8217;s parcel database, the Census Bureau, '
          'the Bureau of Labor Statistics, Zillow and the ordinance&#8217;s text · a companion to <a href="../">the coverage count</a></p>')
STANDING = ('<p class=standing><b>Where it stands.</b> The City Council passed the ordinance on April 16, 2026. Mayor Brett Smiley vetoed it '
            'the next day, and on May 15 the Council fell one vote short of overriding him. David Morales, elected mayor in November and '
            'taking office in January, has said he will sign rent stabilization within his first 100 days and have it in place by fall 2027 '
            'or early 2028; council leaders are expected to bring it back in January. Ring 3 below is the vetoed text as written. The January '
            f'text may differ. (<a href="{COUNCIL}">City Council</a>; <a href="{OSM}">Ocean State Media</a>; <a href="{GLOBE}">Boston Globe, Nov. 3</a>)</p>')
METHOD = ('<p class=method>Every figure on this site comes from a public record, named where it is used. Where a number is a model rather '
          f'than a record, it is labeled {M}. Corrections go at the top of the page they correct, dated. Code and data for this page: '
          + ", ".join(A(p.name) for p in CODE + DATA) + '.</p>')

EDITS = [
    # head, masthead, light theme only (the site has no dark ground)
    ("<html lang=en>", '<html lang=en data-theme="light">'),
    ("<title>Rent Stabilization Rings</title>", HEADX),
    # header: dateline, byline, where the ordinance stands
    ("<h1>Rent stabilization in rings</h1>", f"<div class=dateline>PROVIDENCE · {DATE}</div>\n<h1>Rent stabilization in rings</h1>"),
    ("everyone on the tax roll.</p>\n</header>", f"everyone on the tax roll.</p>\n{BYLINE}\n{STANDING}\n</header>"),
    # modeled figures
    ("<p><span class=c>A sketch of the time Ring 1 takes.", f"<p>{M} <span class=c>A sketch of the time Ring 1 takes."),
    ("about 48% of covered units are on rents nobody can check.", f"about 48% of covered units are on rents nobody can check. {M}"),
    ("<p class=note>Sensitivity, not an estimate. Sources: 2025 tax roll;",
     f"<p class=note>{M} Sensitivity, not an estimate. Sources: 2025 tax roll ({A('tax_side.py')});"),
    ("<h3>Backtest: what each rule would have allowed, 2015–2027</h3>", f"<h3>Backtest: what each rule would have allowed, 2015–2027 {M}</h3>"),
    ("<h2>The dials</h2>", f"<h2>The dials {M}</h2>"),
    ('plus a one-time registry build.",', f'plus a one-time registry build. {MJ}",'),
    # Ring 1's cost was priced on the 26,165 covered as written, before the p90 line brought in 1,706 more (Nov 4);
    # the dials' Reset to Ring 1 prices 27,871. Same per-unit fees, Ring 1's own count:
    ("<span class=big>$2.5–9.0M</span>a year, at", "<span class=big>$2.7–9.6M</span>a year for its 27,871 units, at"),
    ('Where they are: the ward map below.",', f'Where they are: the ward map below. {MJ}",'),
    ('St. Paul ran five staff for $635,527 in 2022.",', f'St. Paul budgeted $635,527 for five staff in 2022. {MJ}",'),
    ('"+C("That\'s an upper bound if enforcement is weak.")}', f'"+C("That\'s an upper bound if enforcement is weak.")+" {MJ}"}}'),
    ('See the timeline below.",', f'See the timeline below. {MJ}",'),
    ('could shortcut most of it."),', f'could shortcut most of it.")+" {MJ}",'),
    # code and data: published beside the page instead of a path on Liam's machine
    ("<p class=note>2025 tax roll joined to the Assessor's CAMA export; ordinance text as written. Wards are 2022 boundaries.</p>",
     "<p class=note>2025 tax roll joined to the Assessor's CAMA export; ordinance text as written. Wards are 2022 boundaries. "
     f"Code: {A('rings.py')}, {A('exemption_distribution.py')}; every parcel: <a href=\"../data/coverage-by-parcel.csv\">coverage-by-parcel.csv</a>.</p>"),
    ("Code: <code>rent-coverage/rings/dark.py</code>.", f"Code and data: {A('dark.py')}, {A('dark.json')}."),
    ("Code: <code>rent-coverage/rings/backtest.py</code>.",
     f"Code and data: {A('fetch_backtest.py')}, {A('fetch_acs_hist.py')}, {A('backtest.py')}, {A('backtest.json')}, {A('tax_series.json')}."),
    # where the text stands, and whose count
    ("The council's text, which failed and returns in January.", "The council's text: passed in April, vetoed, and expected back in January."),
    ("the CFO's estimate is under 44% covered, Liam's count is 60–65%.",
     "the CFO's estimate is under 44% covered; <a href='../'>this site's count</a> is 60–65%."),
    ("Just cause for ending a tenancy, flagged for a legal read on state preemption.",
     "Just cause for ending a tenancy, subject to a legal read on whether state law allows it."),
    ('C("Flagged: landlord-tenant law is state law (34-18), whether Providence can add just cause under home rule is untested, '
     'and the council\'s drafters steered around it.")',
     'C("Untested: landlord-tenant law is state law (34-18), whether Providence can add just cause under home rule has not been decided, '
     'and the Council\'s text leaves it out (13-77).")'),
    ("Providence Rent Stabilization Ordinance, council text as written (Apr 2026); it failed.",
     "Providence Rent Stabilization Ordinance, Chapter 13, Article IV, the Council&#8217;s final text (April 2026), as written: "
     f'<a href="{COUNCIL}">passed April 16, vetoed April 17, override failed May 15</a>. '
     f'The override vote: <a href="{OSM}">Ocean State Media</a>. The mayor-elect&#8217;s timeline: <a href="{GLOBE}">Boston Globe, Nov. 3, 2026</a>. '
     'The coverage count: <a href="../">Rent stabilization</a>.'),
    ("</p>\n</footer>", f"</p>\n{METHOD}\n</footer>"),
]


def render(SITE, mast, fonts):
    t = SRC.read_text()
    for old, new in EDITS:
        if old == new:
            continue
        n = t.count(old)
        assert n == 1, f"rings.py: expected one match, found {n}: {old[:70]!r}"
        t = t.replace(old, new)
    assert t.count("<body>") == 1 and t.count("</head>") == 1
    t = t.replace("</head>", fonts + STYLE + "</head>", 1)
    t = t.replace("<body>", '<body class="potr-rr">' + mast("rent-stabilization"), 1)
    for bad in ("Liam's", "rent-coverage/", "Flagged", "it failed", "Claude"):
        assert bad not in t, f"rings.py: {bad!r} left on the public page"
    dst = SITE / "rent-stabilization" / "rings"
    (dst / "data").mkdir(parents=True, exist_ok=True)
    (dst / "index.html").write_text(t)
    for p in CODE + DATA:
        shutil.copy(p, dst / "data" / p.name)
    print(f"rings: /rent-stabilization/rings/ ({len(t):,} bytes, {len(EDITS)} edits, {len(CODE) + len(DATA)} code and data files)")
