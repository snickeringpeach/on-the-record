"""Where Boston files 311: /311/boston/. Resident-filed cases opened in 2025, by census tract and median household income.

    python3 boston311.py count     reads ../pvd311 (Boston's 2025 file, 2020 tracts, ACS 2020-2024), writes 311-boston.json beside this file
    python3 boston311.py preview   writes out/preview.html (self-contained)
Called from build.py: boston311.render(page, e, SITE, DATELINE). Counts by tract only; no addresses.
Draft: Claude (claude-opus-5-6), Dec 23 2026, for Liam's review."""
import collections, csv, gzip, html, json, math, pathlib, sys
import year_turn

HERE = pathlib.Path(__file__).resolve().parent
ROOT = next(q for q in HERE.joinpath("x").parents if (q / "build.py").exists())
PVD = ROOT.parent / "pvd311"
DATA = (HERE / "data" if HERE == ROOT else HERE) / "311-boston.json"

TYPES = [
    ("Parking enforcement", ["Parking Enforcement"]),
    ("Potholes", ["Request for Pothole Repair"]),
    ("Sidewalk repair", ["Sidewalk Repair (Make Safe)"]),
    ("Streetlight outages", ["Street Light Outages"]),
    ("Rodents", ["Rodent Activity"]),
    ("Litter and dumping", ["Requests for Street Cleaning", "Illegal Dumping", "Empty Litter Basket"]),
    ("Conditions inside a home", ["Unsatisfactory Living Conditions", "Pest Infestation - Residential", "Heat - Excessive  Insufficient",
        "Maintenance Complaint - Residential", "Mice Infestation - Residential", "Chronic Dampness/Mold", "Bed Bugs", "Squalid Living Conditions",
        "Unsatisfactory Utilities - Electrical  Plumbing", "No Utilities Residential - Water", "No Utilities Residential - Electricity",
        "No Utilities Residential - Gas", "Lead", "Carbon Monoxide", "Rental Unit Delivery Conditions"]),
]
OF = {c: n for n, cs in TYPES for c in cs}


def count():
    sys.path.insert(0, str(PVD)); import geo
    T = collections.defaultdict(collections.Counter); M = collections.Counter(); cache = {}
    def tract(r):
        try: k = (float(r["lon"]), float(r["lat"]))
        except ValueError: return None
        if k not in cache: cache[k] = geo.locate(*k, "tracts_suffolk")
        return cache[k]
    for r in csv.DictReader(gzip.open(PVD / "data/boston/legacy-2025.csv.gz", "rt")):
        assert r["opened"][:4] == "2025"
        M["all"] += 1
        if r["resident_initiated"] != "1": continue
        M["resident"] += 1
        t = tract(r)
        if not t: continue
        M["placed"] += 1
        c = T[t[5:]]; c["cases"] += 1; c["phone"] += r["channel"] == "Constituent Call"
        if r["category"] in OF: c[OF[r["category"]]] += 1
    for r in csv.DictReader(gzip.open(PVD / "data/boston/new-system.csv.gz", "rt")):
        if r["opened"][:4] == "2025":
            M["new"] += 1; t = tract(r)
            if t: T[t[5:]]["new"] += 1
    shapes = {f["properties"]["GEOID"][5:]: f["geometry"] for f in json.load(open(PVD / "data/geo/tracts-bg-2020.json"))["tracts_suffolk"]}
    rows = []
    for t, c in T.items():
        a = geo.acs("25025" + t)
        if not a or a["pop"] < 500: continue
        M["tracts_500"] += 1
        if not a["median_income"]: continue
        rows.append(dict(tract=t, residents=int(a["pop"]), median_income=int(a["median_income"]),
                         renter_households=round(a["households"] * (a["renter_share"] or 0)), cases=c["cases"], phone=c["phone"], new_system=c["new"],
                         types={n: c[n] for n, _ in TYPES}))
    rows.sort(key=lambda r: (r["median_income"], r["tract"])); n = len(rows)
    for q in range(5):
        for r in rows[q * n // 5:(q + 1) * n // 5]: r["income_fifth"] = q + 1
    json.dump(dict(meta=dict(M), tracts=rows, paths=paths({r["tract"]: shapes[r["tract"]] for r in rows})), open(DATA, "w"))
    print(dict(M), n, "tracts,", sum(r["cases"] for r in rows), "cases ->", DATA)


def paths(shapes, W=360, tol=0.45):
    """Tract outlines as SVG paths, one shared projection."""
    k = math.cos(math.radians(42.32)); rings = {}
    for t, g in shapes.items():
        rings[t] = [p[0] for p in ([g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"])]
    xs = [x * k for rr in rings.values() for r in rr for x, _ in r]; ys = [y for rr in rings.values() for r in rr for _, y in r]
    s = (W - 4) / (max(xs) - min(xs)); H = math.ceil((max(ys) - min(ys)) * s) + 4
    def dp(p):
        if len(p) < 3: return p
        (ax, ay), (bx, by) = p[0], p[-1]; L = math.hypot(bx - ax, by - ay); m = i = 0
        for j, (x, y) in enumerate(p[1:-1], 1):
            d = abs((bx - ax) * (ay - y) - (ax - x) * (by - ay)) / L if L else math.hypot(x - ax, y - ay)
            if d > m: m, i = d, j
        return [p[0], p[-1]] if m < tol else dp(p[:i + 1])[:-1] + dp(p[i:])
    out = {}
    for t, rr in rings.items():
        d = ""
        for r in rr:
            p = dp([((x * k - min(xs)) * s + 2, (max(ys) - y) * s + 2) for x, y in r])
            if len(p) > 3: d += "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in p[:-1]) + "Z"
        out[t] = d
    return dict(w=W, h=H, d=out)


RAMP = ["#dde8ee", "#b3ccd9", "#80a7bc", "#4b7c97", "#1f4e6b"]
CSS = """<style>
.bmaps{display:grid;grid-template-columns:1fr 1fr;gap:8px 20px;margin:0 0 6px}
.bmaps figure{margin:0}.bmaps figcaption{font:700 14px/19px var(--sans);margin:0 0 4px}
.bmaps svg{display:block;width:100%;height:auto}.bmaps path{stroke:var(--paper);stroke-width:.6}
.bkey{display:flex;flex-wrap:wrap;gap:2px 10px;font:400 12px/17px var(--sans);color:var(--muted);margin:4px 0 0}
.bkey i{display:inline-block;width:11px;height:11px;margin-right:4px;vertical-align:-1px}.bkey span{white-space:nowrap}
.bbar{display:grid;grid-template-columns:9.2rem 1fr 2.6rem;gap:10px;align-items:center;padding:4px 0;font:400 14px/19px var(--sans)}
.bbar b{display:block;height:18px;background:var(--harbor)}.bbar span:last-child{text-align:right;font:400 13px/19px var(--mono)}
.bbar small{display:block;color:var(--muted);font-size:12px;line-height:16px}
@media (max-width:560px){.bmaps{grid-template-columns:1fr}.bmaps figure{max-width:330px}.bbar{grid-template-columns:7.6rem 1fr 2.4rem}}
</style>"""


def figures():
    D = json.load(open(DATA)); R = D["tracts"]; F = {}
    for q in range(1, 6):
        g = [r for r in R if r["income_fifth"] == q]; p = sum(r["residents"] for r in g); c = sum(r["cases"] for r in g)
        F[q] = dict(n=len(g), lo=g[0]["median_income"], hi=g[-1]["median_income"], residents=p, cases=c, rate=1000 * c / p,
                    both=1000 * (c + sum(r["new_system"] for r in g)) / p, phone=sum(r["phone"] for r in g) / c,
                    types={n: 1000 * sum(r["types"][n] for r in g) / p for n, _ in TYPES},
                    home_renter=1000 * sum(r["types"]["Conditions inside a home"] for r in g) / sum(r["renter_households"] for r in g))
    top = {r["tract"] for r in sorted(R, key=lambda r: -r["cases"] / r["residents"])[:10]}
    S = [r for r in R if r["tract"] not in top]; n = len(S)
    trim = [1000 * sum(r["cases"] for r in g) / sum(r["residents"] for r in g) for g in (S[:n // 5], S[4 * n // 5:])]
    return D, F, trim


def body(e):
    D, F, trim = figures(); M, R, P = D["meta"], D["tracts"], D["paths"]; N = lambda x: f"{x:,}"
    A, Z = F[1], F[5]; K = lambda v: f"${v / 1000:,.0f}K"; HOME = "Conditions inside a home"
    assert Z["rate"] > 1.9 * A["rate"] and A["types"][HOME] > 1.9 * Z["types"][HOME] and A["home_renter"] > Z["home_renter"]
    lab = ["Poorest fifth", "Second", "Middle", "Fourth", "Richest fifth"]
    span = lambda f: f'{K(f["lo"])}&#8211;{"$250K+" if f["hi"] >= 250000 else K(f["hi"])}'
    rs = sorted(R, key=lambda r: r["cases"] / r["residents"]); n = len(rs); cls = {}; key = []
    for q in range(5):
        g = rs[q * n // 5:(q + 1) * n // 5]
        for r in g: cls[r["tract"]] = q
        key.append((round(1000 * g[0]["cases"] / g[0]["residents"]), round(1000 * g[-1]["cases"] / g[-1]["residents"])))
    def fig(title, alt, color, keys):
        ps = "".join(f'<path fill="{RAMP[color(r)]}" d="{P["d"][r["tract"]]}"><title>Tract {int(r["tract"][:4])}{"." + r["tract"][4:] if r["tract"][4:] != "00" else ""}: '
                     f'{1000 * r["cases"] / r["residents"]:.0f} cases per 1,000 residents; median income {"$250,000 or more" if r["median_income"] >= 250000 else "$" + N(r["median_income"])}</title></path>' for r in R)
        return (f'<figure><figcaption>{title}</figcaption><svg viewBox="0 0 {P["w"]} {P["h"]}" role="img" aria-label="{alt}">{ps}</svg>'
                '<div class="bkey">' + "".join(f'<span><i style="background:{RAMP[i]}"></i>{k}</span>' for i, k in enumerate(keys)) + "</div></figure>")
    b = [CSS, '<main><div class="dateline">BOSTON &#183; ' + year_turn.UPDATED + "</div>", "<h1>Where Boston Files 311</h1>",
         f'<p class="deck">Boston&#8217;s richest census tracts had about twice as many resident-filed 311 cases per person in 2025 as its poorest. Complaints about conditions inside a home ran the other way.</p>',
         '<p class="byline">By Liam Freaney &#183; from Analyze Boston&#8217;s 311 Service Requests and the Census Bureau</p>',
         '<div class="big">'
         f'<div><b>{A["rate"]:.0f}</b><span>cases per 1,000 residents in the poorest fifth of tracts</span></div>'
         f'<div><b>{Z["rate"]:.0f}</b><span>in the richest fifth</span></div>'
         f'<div><b>{A["types"][HOME]:.1f}</b><span>complaints per 1,000 about conditions inside a home, poorest fifth</span></div>'
         f'<div><b>{Z["types"][HOME]:.1f}</b><span>in the richest fifth</span></div></div>',
         f'<p>Boston&#8217;s 2025 file has {N(M["all"])} cases. City workers logged {(M["all"] - M["resident"]) / M["all"]:.0%} of them. This page counts the other {N(M["resident"])}, which residents filed by app, phone or web, '
         f'and places them in {len(R)} census tracts grouped by median household income.</p>',
         "<h2>Income and filing, tract by tract</h2>",
         '<div class="bmaps">' + fig("Median household income", "Map of Boston census tracts shaded by median household income", lambda r: r["income_fifth"] - 1, [span(F[q]) for q in range(1, 6)])
         + fig("311 cases per 1,000 residents, 2025", "Map of Boston census tracts shaded by 311 cases per 1,000 residents", lambda r: cls[r["tract"]], [f"{a}&#8211;{z}" for a, z in key]) + "</div>",
         '<p class="cite">Each shade holds a fifth of the tracts. Hover over or long-press a tract for its numbers. Tracts with under 500 residents, or with no published median income, are left out.</p>',
         "<h2>The gap</h2><p><b>Resident-filed cases per 1,000 residents, by tract income</b></p>"]
    for q in range(1, 6):
        b.append(f'<div class="bbar"><span>{lab[q - 1]}<small>{span(F[q])}</small></span><span><b style="width:{100 * F[q]["rate"] / Z["rate"]:.1f}%"></b></span><span>{F[q]["rate"]:.0f}</span></div>')
    b.append(f'<p style="margin-top:16px">Cases in the poorest fifth were likelier to come by phone: {A["phone"]:.0%}, against {Z["phone"]:.0%} in the richest.</p>')
    b.append("<h2>What each end reports</h2>"
             '<div class="tablewrap"><table><tr><th>Cases per 1,000 residents</th><th class="n">Poorest fifth</th><th class="n">Richest fifth</th><th class="n">Richest &#247; poorest</th></tr>')
    for t, _ in sorted(TYPES, key=lambda t: -Z["types"][t[0]] / A["types"][t[0]]):
        a, z = A["types"][t], Z["types"][t]; b.append(f'<tr><td>{t}</td><td class="n">{a:.1f}</td><td class="n">{z:.1f}</td><td class="n">{z / a:.1f}&#215;</td></tr>')
    b.append(f'<tr class="total"><td>All cases</td><td class="n">{A["rate"]:.1f}</td><td class="n">{Z["rate"]:.1f}</td><td class="n">{Z["rate"] / A["rate"]:.1f}&#215;</td></tr></table></div>')
    b.append(f'<p>Complaints about conditions inside a home cover heat, pests, mold, utilities and maintenance. Renters are more common in poorer tracts, but that doesn&#8217;t account for all of the difference: per 1,000 renter households, the poorest fifth had {A["home_renter"]:.0f} and the richest {Z["home_renter"]:.0f}.</p>')
    b.append("<h2>What this doesn&#8217;t show</h2><ul>"
             "<li><b>Need.</b> A case is a report. These counts can&#8217;t say whether a tract with few reports has few problems or residents who don&#8217;t report them.</li>"
             f'<li><b>Who the filer was.</b> Cases are placed where the problem was, not where the filer lives. Visitors and commuters file too, which raises the rate downtown and in the Back Bay. Without the ten highest-rate tracts, and with the fifths cut again, the gap narrows to {trim[0]:.0f} against {trim[1]:.0f}.</li>'
             f'<li><b>Every 2025 case.</b> Boston began moving 311 to a new system in August 2025. The new system&#8217;s file has {N(M["new"])} cases from that year, not counted above. Adding them gives {A["both"]:.0f} and {Z["both"]:.0f}.</li>'
             '<li><b>Bulk-item and mattress pickups.</b> Boston&#8217;s 2024 file has about 24,200 requests for them from residents. Its 2025 file has none.</li></ul>')
    b.append("<h2>Method and data</h2>"
             f'<p>Cases were matched to 2020 census tracts by their published coordinates; {N(M["placed"])} of {N(M["resident"])} fell in a Suffolk County tract, and {N(sum(r["cases"] for r in R))} in the {len(R)} tracts used. &#8220;Resident-filed&#8221; means the source is Citizens Connect App, Constituent Call or Self Service. '
             "Tracts are ranked by median household income and cut into fifths by number of tracts. Each rate is a fifth&#8217;s cases divided by its residents.</p>"
             '<p class="cite">Sources: Analyze Boston, <a href="https://data.boston.gov/dataset/311-service-requests">311 Service Requests</a>, 2025 file and new-system file; Census Bureau, 2020 tracts (TIGERweb) and American Community Survey 5-year estimates, 2020&#8211;2024. '
             "Conditions inside a home combines these City case types: " + e("; ".join(" ".join(c.split()) for c in dict(TYPES)[HOME])) + ". Litter and dumping combines Requests for Street Cleaning, Illegal Dumping and Empty Litter Basket.</p>"
             '<p><a href="data/boston-311-2025-by-tract.json">boston-311-2025-by-tract.json</a> &#183; <a href="../">Providence&#8217;s 311, on the record</a></p></main>')
    return "".join(b)


TITLE = "Where Boston files 311 \u2014 Providence, on the record"
DESC = "Boston\u2019s 2025 resident-filed 311 cases by census tract and income: how much is reported, and what."


def render(page, e, SITE, DATELINE):
    out = SITE / "311/boston"; (out / "data").mkdir(parents=True, exist_ok=True)
    D = json.load(open(DATA)); json.dump(dict(meta=D["meta"], tracts=D["tracts"]), open(out / "data/boston-311-2025-by-tract.json", "w"), indent=0)
    (out / "index.html").write_text(page(TITLE, DESC, "../../", body(e), "311/boston/"))


if __name__ == "__main__":
    if sys.argv[1:] == ["count"]: count()
    elif sys.argv[1:] == ["preview"]:
        s = (ROOT / "site/311/teams/index.html").read_text(); css = (ROOT / "site/style.css").read_text()
        h = s[:s.index("</header>") + 9]; h = h[h.index("<body"):]; f = s[s.index("<footer"):]
        o = HERE / "out"; o.mkdir(exist_ok=True)
        (o / "preview.html").write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{TITLE}</title><style>{css}</style></head>'
                                         + h.replace('href="../../', 'href="https://providenceontherecord.org/') + body(html.escape) + f)
        D, F, trim = figures(); print(json.dumps(F, indent=0)[:4000], trim)
