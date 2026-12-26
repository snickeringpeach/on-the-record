"""311 section for providenceontherecord.org: what PVD311 publishes, what its form asks, and who files.
Rendered from ../pvd311/data. Called from build.py: front_door.render(page, e, SITE, DATELINE).
Section name and slug: "311", /311/ (Liam, Oct 1). Aggregates only: no case-level
addresses are republished, though the City shows them on its own site."""
import json, pathlib, collections, re, statistics as st
import city_answers

# Works from the repo root and from drafts/311-front (the held copy): the repo root is the folder holding build.py.
ROOT = next(q for q in pathlib.Path(__file__).resolve().parents if (q / "build.py").exists())
P = ROOT.parent / "pvd311" / "data"
AP = ["Jan.", "Feb.", "March", "April", "May", "June", "July", "Aug.", "Sept.", "Oct.", "Nov.", "Dec."]
LITTER = ["Trash on Streets and Public Property", "Trash on Private Property or Sidewalk", "Illegal Dumping",
          "Overflowing Dumpster", "Maintenance Issue in a City Park", "Street Sweeping Issue or Concern"]
ELSEWHERE = ("call ", "directly", "(401)", "401-", "(855)", "should be reported")

def latest(globpat):
    fs = sorted(P.glob(globpat)); return fs[-1] if fs else None

def apday(iso):
    y, m, d = (int(x) for x in iso[:10].split("-")); return f"{AP[m - 1]} {d}, {y}"

def tidy(t):
    """The front page's order and dates, for the page as built and for the live copy hold_live.py keeps; the same twice as once.
    The four figures come before the links; the vote link says what it counts and why its total differs; dates in words are AP."""
    t = re.sub(r'(?s)((?:<p><a href="(?:vote|desk|teams)/">.*?</p>)+)(<div class="big">.*?</div></div>)', r"\2\1", t, count=1)
    old = "by type, ward and month, and what became of each.</p>"
    new = ("by type, ward and month, and what became of each. The title treats each report as a vote, an argument I made in ecoRI News on Dec. 7. The export runs from March 10, 2025, to Nov. 12, 2026, "
           "so its total is larger than the one above, which covers this calendar year.</p>")
    if t.count(old) + t.count(new[:120]) != 1: raise SystemExit("build stopped (front_door.py): the vote link on /311/ is not as expected")
    t = t.replace(old, new)
    t = re.sub(r"(>[^<]*)", lambda m: re.sub(r"\b20\d\d-\d\d-\d\d\b", lambda d: apday(d[0]), m[1]), t) if "<script" not in t[t.index("<main>"):t.index("</main>")] else t
    return dated(t)

def counted(t):
    """the day the page's counts were read, off the page: ("Dec. 22", "2026")"""
    m = re.findall(r"the six largest channels, read ([A-Z][a-z]+\.? \d{1,2}), (20\d\d)", t)
    if len(m) != 1: raise SystemExit("build stopped (front_door.py): /311/ does not give the one day its counts were read")
    return m[0]

def dated(t):
    """No "this year" on the page: the City's count restarts each January, and the page can stand for weeks after. The year and its last day are the page's own."""
    d, y = counted(t); q = "&#8217;"
    for old, new in ((city_answers.OLD_2499, city_answers.REQ_2499), (city_answers.OLD_2577, city_answers.REQ_2577), (f"cases this year in the City{q}s six largest channels", f"cases in {y}, through {d}, in the City{q}s six largest channels"), ("How cases came in, this year", f"How cases came in, {y} through {d}"),
                     ("which covers this calendar year", f"which covers {y} through {d}"), (f"Through Nov. 12, 3,337 of this year{q}s Web cases", f"Through Nov. 12, 2026, 3,337 of that year{q}s Web cases"),
                     (f"against the year{q}s pace", f"against a {y} pace"), ("in ecoRI News on Dec. 7. ", "in ecoRI News on Dec. 7, 2026. "),
                     ("The City says its system creates a record when someone begins a report online, finished or not.", "The City says its system creates a record when someone begins a report online, finished or not, and that these are unfinished submissions.")):
        if t.count(old) + t.count(new) != 1: raise SystemExit(f"build stopped (front_door.py): /311/ has neither {old!r} nor {new!r} once")
        t = t.replace(old, new)
    return noticed(t)

def noticed(t):
    """The correction on this page, under the byline, once; quiet.py moves it to the foot. Left alone where the page kept from the live site has it."""
    if "did not say that it had answered" in t: return t
    out, n = re.subn(r'<p class="byline">.*?</p>', lambda m: m[0] + city_answers.FRONT, t, count=1)
    if n != 1: raise SystemExit("build stopped (front_door.py): /311/ has no byline for its correction to follow")
    return out

def render(page, e, SITE, DATELINE, preview=False):
    C = (lambda s: f'<span class="cmark">{s}</span>') if preview else (lambda s: s)   # Claude's wording, marked on the preview
    N = lambda x: f"{x:,}"
    types = json.load(open(latest("case-types-*.json")))
    snapf = latest("public/*.json"); snap = json.load(open(snapf))
    an = json.load(open(latest("analytics/*.json")))
    bos = json.load(open(P / "boston" / "tracts-new-system.json"))
    asof = snapf.stem
    tdesc = {t["name"]: t["description"] for t in types}
    elsewhere = [t["name"] for t in types if any(w in t["description"].lower() for w in ELSEWHERE)]
    catch = next((t["name"] for t in types if t["name"].lower().startswith("i do not know")), None)
    origins = [(o["label"] or "(blank)", o["count"]) for o in an["origins_ytd"]]
    otot = sum(c for _, c in origins); od = dict(origins)
    status = collections.Counter(r["statuscode"] for r in snap)
    ctypes = collections.Counter((r["cop_casetype"] or "").strip() for r in snap)
    dates = sorted(r["createdon"] for r in snap)
    import datetime
    doy = datetime.date.fromisoformat(asof).timetuple().tm_yday - 1

    b = [f'<main><div class="dateline">PROVIDENCE · UPDATED {apday(asof).upper()}</div>',
         '<h1>Providence&#8217;s 311, on the Record</h1>',
         '<p class="deck">What the City&#8217;s service-request system publishes, what its form asks of a resident, and who files. Counted from the City&#8217;s own site.</p>',
         '<p class="byline">By Liam Freaney · from 311.providenceri.gov, Boston&#8217;s open 311 data and the Census Bureau</p>',
         '<p><a href="vote/">Providence&#8217;s 311 vote, counted</a>: the 32,559 reports in the City&#8217;s case export, by type, ward and month, and what became of each.</p>',
         '<div class="big">'
         f'<div><b>{N(otot)}</b><span>cases this year in the City&#8217;s six largest channels</span></div>'
         f'<div><b>{N(od.get("Web", 0))}</b><span>logged as &#8220;Web&#8221;; the site&#8217;s New Request button leads to a sign-in</span></div>'
         f'<div><b>{N(od.get("Guest Support", 0))}</b><span>logged as &#8220;Guest Support,&#8221; the form without an account</span></div>'
         f'<div><b>{len(types)}</b><span>case types, in one alphabetical list</span></div></div>']

    if (ROOT / "desk311.py").exists() or preview:   # the desk page (/311/desk/) is held until Liam's yes; the link follows it
        b.insert(b.index(next(x for x in b if x.startswith('<p><a href="vote/">'))) + 1,
                 '<p>' + C('<a href="desk/">Write to Providence&#8217;s 311 in a sentence</a>: say what&#8217;s wrong; the page shows which City team handles reports like it and what became of them, and writes the email to PVD311.') + '</p>')

    if (ROOT / "teams311.py").exists() or preview:   # /311/teams/ is held until Liam's yes; the link follows it
        b.insert(b.index(next(x for x in b if x.startswith('<p><a href="vote/">'))) + 1,
                 '<p>' + C('<a href="teams/">Who answers 311, and what the City budgets for them</a>: the seven departments that took the most reports in fiscal 2026, beside their budgets and payments to vendors.') + '</p>')

    b.append('<h2>The front door</h2>')
    b.append('<p>The &#8220;New Request&#8221; button on PVD311&#8217;s home page leads to a sign-in screen. A resident without an account can report through &#8220;Guest Support,&#8221; which is in the site&#8217;s menu but not among the buttons on its home page. The guest form takes no photo attachments.</p>')
    b.append('<div class="tablewrap"><table><tr><th>How cases came in, this year</th><th class="n">Cases</th><th class="n">Share</th></tr>')
    for lab, c in origins:
        b.append(f'<tr><td>{e(lab)}</td><td class="n">{N(c)}</td><td class="n">{c/otot:.0%}</td></tr>')
    b.append('</table></div><p class="cite">Source: PVD311 &#8220;Top Service Requests&#8221; page (/analytics), calendar year to date, the six largest channels, read '
             + e(an.get("_asof", asof)) + '. Through Nov. 12, 3,337 of this year&#8217;s Web cases had been closed as cancelled or merged with no usable location. The City says its system creates a record when someone begins a report online, finished or not.</p>')

    b.append('<h2>The menu</h2>')
    b.append(f'<p>To file, a resident picks one of {len(types)} case types from a single alphabetical list, from &#8220;{e(types[0]["name"])}&#8221; to &#8220;{e(types[-1]["name"])}.&#8221; '
             f'{len(elsewhere)} of the descriptions tell the resident to call someone else, such as the police non-emergency line, Rhode Island Energy or Providence Water. '
             + (f'One type is a catch-all, listed as &#8220;{e(catch)}&#8221; ' if catch else '') + '</p>')
    b.append('<p>Litter is split by who owns the ground:</p><div class="tablewrap"><table><tr><th>Case type</th><th>The City&#8217;s description</th></tr>')
    for t in LITTER:
        if t in tdesc: b.append(f'<tr><td>{e(t)}</td><td>{e(tdesc[t])}</td></tr>')
    b.append('</table></div><p class="cite">Source: the case-type list on the PVD311 guest form. Full list: <a href="data/case-types.json">case-types.json</a>.</p>')

    b.append('<h2>The last seven days</h2>')
    b.append(f'<p>PVD311 shows a rolling seven-day list of cases on its &#8220;Public Requests&#8221; page. On {e(asof)} it showed {N(len(snap))} cases, created {e(dates[0][:10])} to {e(dates[-1][:10])}. '
             f'That is about {len(snap)/7:.0f} a day, against the year&#8217;s pace of about {otot/doy:.0f} a day, so the public list appears to be a subset. ' + C('The City&#8217;s PVD311 user guide, released to me under APRA request 26-2497, says why: the list shows the past seven days&#8217; cases whose filers left &#8220;Keep this request private&#8221; unmarked.') + '</p>')
    b.append('<div class="tablewrap"><table><tr><th>Status</th><th class="n">Cases</th></tr>')
    for s_, c in status.most_common():
        b.append(f'<tr><td>{e(s_ or "")}</td><td class="n">{N(c)}</td></tr>')
    b.append('</table></div><div class="tablewrap"><table><tr><th>Most frequent case types, last seven days</th><th class="n">Cases</th></tr>')
    for t, c in ctypes.most_common(10):
        b.append(f'<tr><td>{e(t)}</td><td class="n">{N(c)}</td></tr>')
    b.append('</table></div><p class="cite">Source: PVD311 &#8220;Public Requests,&#8221; snapshotted daily. Counts only; the City&#8217;s list also shows street addresses, which this page does not republish.</p>')

    rr = sorted([r for r in bos if r["median_income"]], key=lambda r: r["median_income"]); n = len(rr)
    b.append('<h2>Who files: what Boston&#8217;s data shows</h2>')
    b.append(f'<p>Boston publishes every 311 case with its location and how it came in. Placing its resident-filed cases from August 2025 to September 2026 in census tracts ({n} tracts with at least 500 residents) and grouping the tracts by median household income:</p>')
    b.append('<div class="tablewrap"><table><tr><th>Tract median income</th><th class="n">Cases per 1,000 residents</th><th class="n">Litter cases per 1,000</th><th class="n">Median share by phone</th></tr>')
    labels = ["Lowest fifth", "Second", "Middle", "Fourth", "Highest fifth"]
    for q in range(5):
        g = rr[q * n // 5:(q + 1) * n // 5]; pop = sum(r["pop"] for r in g)
        b.append(f'<tr><td>{labels[q]} (${g[0]["median_income"]/1000:,.0f}K&#8211;${g[-1]["median_income"]/1000:,.0f}K)</td>'
                 f'<td class="n">{1000*sum(r["cases"] for r in g)/pop:.0f}</td><td class="n">{1000*sum(r["litter"] for r in g)/pop:.1f}</td>'
                 f'<td class="n">{st.median(r["phone_share"] for r in g):.0%}</td></tr>')
    b.append('</table></div><p class="cite">Source: Analyze Boston, 311 Service Requests (new system); 2020 census tracts (TIGERweb); American Community Survey 5-year estimates, 2020&#8211;2024. Litter = Litter &amp; Debris, Illegal Dumping or Disposal, Overflowing Trash, Park Litter &amp; Debris. Rates count residents only, so tracts with many visitors and commuters run high.</p>')
    b.append('<p><a href="boston/">Where Boston files 311</a>: the full 2025 file by census tract, income and type of case. The table above counts only Boston&#8217;s newer system, which has been taking over from the old one in stages, so its rates are lower.</p>')
    b.append('<p>A count of reports per resident measures reporting, not need. '
             + C('Providence&#8217;s version, from the City&#8217;s own case export, is on the vote page, under <a href="vote/#how">How it came in</a>.') + '</p>')

    # Statuses as of Dec. 8, 2026, from the City's NextRequest notices (26-2499, 26-2576 and 26-2577 are public on its portal;
    # 26-2497 and 26-2498 are not). The quotation is the City's message on 26-2497, Nov. 13.
    # Boston labels every case on time or overdue against a target date (its open data, refreshed nightly into ../pvd311/data/boston).
    import csv, gzip
    bn = bt = bo = 0; b0 = b1 = None
    for r in csv.DictReader(gzip.open(P / "boston" / "new-system.csv.gz", "rt")):
        bn += 1; bt += bool(r["target"].strip()); bo += r["on_time"].strip() == "ONTIME"
        o = r["opened"][:10]; b0 = o if b0 is None or o < b0 else b0; b1 = o if b1 is None or o > b1 else b1
    b.append('<p>' + C(f'Boston&#8217;s data also gives {"every" if bt == bn else "nearly every" if bt / bn > .99 else f"{bt / bn:.0%} of"} case a target date and labels it on time or overdue. '
             f'Of the {N(bn)} cases opened from {apday(b0)}, to {apday(b1)}, it labels {bo / bn:.0%} on time. Providence&#8217;s export has no on-time label. '
             # Follow-Up On: 6,809 of the 32,719 cases opened Mar 10, 2025 - Nov 12, 2026 (20.8%), from the 26-2498 xlsx, Dec 8, 2026; gaps from opening vary widely
             'It has no target date either: the nearest thing, a &#8220;Follow-Up On&#8221; date, is filled for one report in five, and the City&#8217;s user guide doesn&#8217;t say what it marks.') + '</p>')
    b.append('<p class="cite">Source: Analyze Boston, 311 Service Requests (new system), fields target_close_date and on_time; the PVD311 case export (APRA request 26-2498), its Follow-Up On column; the PVD311 user guide (APRA request 26-2497).</p>')

    b.append('<h2>Records requested</h2><ul class="open">'
             '<li>26-2497: PVD311 configuration and design records (filed Sept. 26, 2026). '
             + C('Released Nov. 13: the list of active case types, a case export and the PVD311 user guide. With them, the City wrote that its Mayor&#8217;s Center for City Services')
             + ' &#8220;does not currently maintain formal service-level agreements (SLAs), established resolution-time targets, or a standardized KPI reporting framework for PVD311.&#8221;</li>'
             '<li>26-2498: PVD311 case data, including requests started and never submitted (filed Sept. 26, 2026). '
             + C('Released Nov. 14, and counted on <a href="vote/">the vote page</a>. The export doesn&#8217;t mark which were never submitted.') + '</li>'
             '<li><a href="https://providenceri.nextrequest.com/requests/26-2499">26-2499</a>: PVD311 procurement and contracts (filed Sept. 26, 2026). '
             + C(city_answers.REQ_2499) + '</li>'
             '<li><a href="https://providenceri.nextrequest.com/requests/26-2576">26-2576</a>: the PVD311 site&#8217;s web analytics, including forms started and submitted (filed Oct. 1, 2026). '
             + C('Released Nov. 6: page views and active users for each page of the site, by month from April 2025, and no count of forms started or submitted. For the rest, the City wrote that it') + ' &#8220;has no responsive records.&#8221;</li>'
             '<li><a href="https://providenceri.nextrequest.com/requests/26-2577">26-2577</a>: 3-1-1 call-center counts, including calls abandoned (filed Oct. 1, 2026). '
             + C(city_answers.REQ_2577) + '</li></ul>')
    b.append('<h2>Data</h2><p><a href="data/case-types.json">case-types.json</a> · <a href="data/origins-ytd.json">origins-ytd.json</a> · '
             '<a href="data/boston-tracts.json">boston-tracts.json</a>. Method and code: published with the reporting.</p></main>')

    out = SITE / "311"; (out / "data").mkdir(parents=True, exist_ok=True)
    json.dump(types, open(out / "data/case-types.json", "w"), indent=1)
    json.dump(an, open(out / "data/origins-ytd.json", "w"), indent=1)
    json.dump(bos, open(out / "data/boston-tracts.json", "w"))
    body = tidy("".join(b))
    (out / "index.html").write_text(page("Providence’s 311, on the record — Providence, on the record",
        "What PVD311 publishes, what its form asks, and who files.", "../", body, "311/"))
    return dict(total=otot, web=od.get("Web", 0), guest=od.get("Guest Support", 0), types=len(types), day=counted(body))
