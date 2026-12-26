"""Who waits longest when a fire company is sent: /fire-response/. HELD (B1411b; x-fire-page-current and x-fire-page-words, Dec 25 2026).
The federal file mostly leaves out calls an ambulance answered alone (../plan/cold65/fire-missing/READING.md): "medical calls" here never means all of them.
From ../records-co/PVD-RESPONSE.md. Corrected Dec 24 2026 from a cold read (../records-co/cold/FIRE-COLD.md), and Dec 26 2026 for where calls are placed
(../records-co/pvd_place.py; ../plan/cold65/fire-place-fix/README.md): CORRECTION below, with its short line in quiet.py.

  python3 fire_response.py count    (needs pandas and shapely, and records-co's incident rows, which are never committed)
      writes data/fire-response/: numbers.json, and the six files the page offers. Totals only: no incident, address or coordinate.
  build.py renders from those files on plain python3, so a build never needs the rows. Every number in the prose is pinned by an assert.

RELEASE stays False here. ../plan/cold65/fire-page-current/publish.sh turns it on, in a copy of its own, once Liam has said yes, and sets
READING to "with" or "without": the one paragraph that is Claude's reading and not a count. A look: FIRE_PREVIEW=with (or without) python3 build.py"""
import csv, datetime, json, os, pathlib, shutil, sys

HERE = pathlib.Path(__file__).resolve().parent
R, OWN = HERE.parent / "records-co" / "data", HERE / "data" / "fire-response"
RELEASE = True
READING = "without"      # "with" or "without"; publish.sh sets it
FIRST = DATE = "2026-12-25"      # the day it first goes up, and the page's own date; publish.sh sets both
CORRECTED = "2026-12-26"      # the day of the correction; ../plan/cold65/fire-place-fix/publish.sh sets it. quiet.py reads it
FILES = ["fire_response_wards.csv", "pvd_response_tracts.csv", "pvd_response_income.csv", "pvd_response_detail.json", "pvd_closure.csv", "pvd_closure_detail.json"]
CARD = ("fire-response/", "FIRE · NEW", "When a fire company is sent to a medical call, Ward 2 waits longest, and three institutions account for much of it",
        "In the federal fire reports, which mostly leave out calls an ambulance answered alone, 54 percent of Ward 2&#8217;s medical calls took more than eight minutes, against 18 percent citywide.")
# outside pages, each opened Dec 25 2026
CITY = "https://www.providenceri.gov/wp-content/uploads/2021/04/City-of-Providence-Dept-of-Public-Safety-Budget-Analysis-04.13.2021.pdf"
GUIDE = "https://www.usfa.fema.gov/nfirs/coding-help/dates-times/"
WIKI = "https://en.wikipedia.org/wiki/Providence_Fire_Department"
RHODY = "https://heyrhody.com/stories/fire-engine-trouble-on-the-east-side,22450"
THE_READING = ("The fair reading: since the 2017 closures, on the medical calls in this file, waits near the two closed houses have been longer than before, "
               "while the rest of the city&#8217;s, over the five later years together, got shorter. The calls that wait longest there, to the three institutions on "
               "Blackstone Boulevard, are ones the closed houses were closest to. That doesn&#8217;t show that the closures slowed response by a set number of minutes: "
               "the before years are thin, the file holds only part of the City&#8217;s calls, and changes in dispatch or reporting between the two eras "
               "can&#8217;t be separated from the closures here. And it says nothing about calls an ambulance answered alone.")
NOTE = ("Calls are those in the federal fire-incident file (NFIRS). Class ems is medical and rescue calls, 97 percent of them calls an engine or ladder truck was sent to, 2019-2025; "
        "calls an ambulance answered alone are mostly not in the file. Waits are minutes from the alarm to the first unit of any kind.")


def say(iso, up=False):
    d = datetime.date.fromisoformat(iso); m = ["Jan.", "Feb.", "March", "April", "May", "June", "July", "Aug.", "Sept.", "Oct.", "Nov.", "Dec."][d.month - 1]
    return (m.upper() if up else m) + f" {d.day}, {d.year}"


SHORT = "This page put many calls in the wrong ward. Its Ward 5 row counted 5,231 calls. The count is now 3,457, or 4,262 if one care home on its line with Ward 12 is counted there. Ward 2 is still slowest, at 54%."
CORRECTION = (f'<p class="correction"><b>Correction, {say(CORRECTED)}:</b> This page put many medical calls in the wrong ward, because a call whose house number was not on the tax roll was counted at the middle of its street. It is now counted at the nearest number on the street. '
              'The Ward 5 row&#8217;s count was wrong: 5,231 calls is now 3,457, or 4,262 if one care home on its line with Ward 12 is counted there. Its share over eight minutes, given as 25%, is 21% or 27%, so where it ranks isn&#8217;t settled. '
              'The page no longer calls Ward 10 one of the two fastest, or Ward 2 slowest on 2025&#8217;s ambulance-only calls. '
              'The gap after the 2017 closures widened by 1.2 minutes and 14 points, not 1.3 and 15. '
              'Still true: Ward 2 is slowest, at 54%, not 55%, and three institutions supply about half its calls.</p>')


def on(): return RELEASE or bool(os.environ.get("FIRE_PREVIEW"))


def MODEL():
    return '<span class="tag model">MODEL</span>'


def scope():
    """what the file holds: which units each medical call lists, the incident numbers, and the 2017 areas year by year. Totals only"""
    import pandas as pd
    sys.path.insert(0, str(R.parent)); import pvd_closure as C, pvd_response as PR
    o8 = lambda s: float((s > 8).mean()); num = lambda s: pd.to_numeric(s, errors="coerce").fillna(0)
    X = pd.read_csv(R / "pvd_response_rows.csv", dtype={"inc": str}); raw = []
    for y in PR.YEARS:
        r = C.pdr(y); r = r[(r.EXP_NO.fillna("0") == "0") & ~r.AID.isin(["3", "4"])]
        raw.append(pd.DataFrame(dict(year=y, inc=r.INC_NO, resp_min=r.rm.round(2), co=num(r.SUP_APP) > 0, amb=num(r.EMS_APP) > 0)))
    E = X[X.cls == "ems"].merge(pd.concat(raw), on=["year", "inc", "resp_min"], how="left", validate="1:1"); assert E.co.notna().all()
    S = E[E.co == True]; Z = E[(E.co == False) & (E.amb == True)]; z = Z[Z.year == 2025]; s25 = S[S.year == 2025]
    zw = z.groupby("ward").resp_min.apply(o8).sort_values(ascending=False); sw = s25.groupby("ward").resp_min.apply(o8)
    r = C.pdr("2019"); r = r[r.EXP_NO.fillna("0") == "0"]; no = {int(x) for x in r.INC_NO if x.isdigit()}; m = r[r.INC_TYPE.str.startswith("3", na=False)]
    out = dict(company=len(S), company_and_ambulance=int((S.amb == True).sum()), no_company=len(E) - len(S), company_city_over8=o8(S.resp_min), company_ward2_over8=o8(S[S.ward == 2].resp_min),
               ambulance_only_by_year={int(y): len(g) for y, g in Z.groupby("year")},
               y2025=dict(n=len(z), city=o8(z.resp_min), company_city=o8(s25.resp_min), ward2=float(zw[2]), ward2_n=int((z.ward == 2).sum()), first=int(zw.index[0]), next=float(zw.iloc[1]), wards_slower=int(sum(zw[w] > sw[w] for w in sw.index))),
               y2019=dict(top_number=max(no), numbers=len(no), medical=len(m), medical_no_company=int((num(m.SUP_APP) == 0).sum()), ambulance_responses=int(num(r.EMS_APP).sum())))
    roll = PR.PL.Roll(); rows = []
    for era, y, x in [("before", y, C.national(y)) for y in (2014, 2015)] + [("after", y, C.pdr(y)) for y in PR.YEARS]:
        for co, g in x.groupby(num(x.SUP_APP) > 0): rows += [dict(q, co=co) for q in C.place(g, era, y, roll)]
    Q = C.areas(pd.DataFrame(rows), roll, PR.ward_fn()); Q = Q[(Q.cls == "ems") & Q.closed.notna()].copy(); Q["area"] = Q.closed.astype(bool); T = Q[Q.co]
    def widen(m):
        v = T.groupby(["area", "era"]).resp_min.apply(m); return float((v[True, "after"] - v[True, "before"]) - (v[False, "after"] - v[False, "before"]))
    out["closure"] = dict(area_before_n=int(((Q.era == "before") & Q.area).sum()), before_n=int((Q.era == "before").sum()), before_company=int(((Q.era == "before") & Q.co).sum()), company_widening_mean=widen(lambda s: s.mean()), company_widening_over8=widen(o8),
                          by_year={("area" if a else "rest"): {int(y): dict(mean=float(g.resp_min.mean()), over8=o8(g.resp_min)) for y, g in G.groupby("year")} for a, G in Q.groupby("area")})
    return out


def count():
    import pandas as pd
    X = pd.read_csv(R / "pvd_response_rows.csv"); E = X[X.cls == "ems"]; F = X[X.cls == "fire"]
    o8 = lambda s: float((s > 8).mean())
    W = E.groupby("ward").agg(n=("resp_min", "size"), median=("resp_min", "median"), mean=("resp_min", "mean"), over8=("resp_min", o8), km=("station_km", "median")).reset_index()
    W["ward"] = W.ward.astype(int); W["km_all"] = W.ward.map(X.dropna(subset=["ward"]).groupby("ward").station_km.median().rename(int))
    A = pd.read_csv(R / "pvd_response_tracts.csv"); T = A[(A.cls == "ems") & (A.n >= 200) & A.median_income.notna()]  # as pvd_response.py
    raw = pd.read_csv(R / "nfirs_ri_incidents_2019.csv", dtype=str); raw = raw[raw.FDID == "02800"]
    D = json.load(open(R / "pvd_closure_detail.json")); G = json.load(open(R / "pvd_response_detail.json"))
    K = pd.read_csv(R / "pvd_closure.csv"); K = K[K.cls == "ems"]
    out = dict(n_all=len(X), n=len(E), med=E.resp_min.median(), p90=E.resp_min.quantile(.9), over8=o8(E.resp_min), f_n=len(F), f_med=F.resp_min.median(), f_p90=F.resp_min.quantile(.9),
               rho_ward=W["mean"].rank().corr(W.km_all.rank()),   # mean EMS wait vs median distance of all incidents [C]
               rho_tract_km=T["median"].rank().corr(T.station_km_median.rank()), rho_tract_inc=T["median"].rank().corr(T.median_income.rank()), exact=float((X.how == "exact").mean()),
               years={int(y): dict(city=o8(g.resp_min), ward2=o8(g[g.ward == 2].resp_min), first=int(g.dropna(subset=["ward"]).groupby("ward").resp_min.apply(o8).idxmax())) for y, g in E.groupby("year")},
               file2019=dict(incidents=len(raw), medical=int(raw.INC_TYPE.str.startswith("3", na=False).sum())),
               wards=json.loads(W.to_json(orient="records")), K={f"{r.area}|{r.era}": dict(mean=float(r["mean"]), over8=float(r.over8)) for _, r in K.iterrows()}, D=D, G=G, scope=scope())
    OWN.mkdir(parents=True, exist_ok=True)
    (OWN / "numbers.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    W.round(3).rename(columns=dict(n="medical_calls_in_file", median="median_wait_min", mean="mean_wait_min", over8="share_over_8_min", km="km_to_firehouse_medical", km_all="km_to_firehouse_all_incidents")).to_csv(OWN / FILES[0], index=False)
    A[A.n >= 10].to_csv(OWN / FILES[1], index=False)      # a row of one call would be that call
    for x in FILES[2:]:
        if x.endswith(".json"): (OWN / x).write_text(json.dumps(dict(note=NOTE, **json.load(open(R / x))), indent=1) + "\n")
        else: shutil.copyfile(R / x, OWN / x)
    print(f"count: {len(X):,} incidents, {len(E):,} medical; {len(A) - (A.n >= 10).sum()} tract rows of fewer than 10 incidents left out")


def render(page, e, SITE, DATELINE):
    reading = READING if RELEASE else os.environ["FIRE_PREVIEW"]
    if reading not in ("with", "without"): raise SystemExit("build stopped (fire_response.py): say whether Claude's paragraph is in: READING (or FIRE_PREVIEW) is with or without")
    f = json.load(open(OWN / "numbers.json")); W = {r["ward"]: r for r in f["wards"]}; K = f["K"]; D = f["D"]; G = f["G"]; Y = f["years"]; full = f["file2019"]; C = f["scope"]; C9, C25, CL = C["y2019"], C["y2025"], C["closure"]; AY, RY = CL["by_year"]["area"], CL["by_year"]["rest"]
    P = lambda x: f"{x:.0%}"
    N = lambda x: f"{x:,}"
    ca, rc = "closed houses' area", "rest of city"
    w2a, w2b = D["ward2"]["after"], D["ward2"]["before"]
    cn, inst, wo = G["counts"], G["institutions"], G["ward2_without"]
    S = lambda x: f"{x:+.2f}".replace("-", "&#8722;")

    H, M, LN = G["homes"], G["medical"], G["ward_line"]
    # pin the prose to the data (PVD-RESPONSE.md; rerun Dec 26 2026)
    assert (f["n_all"], f["n"], f["med"], f["p90"], round(f["over8"], 3)) == (136923, 91726, 6.0, 10.0, 0.177)
    assert (f["f_n"], f["f_med"], f["f_p90"]) == (2071, 5.0, 8.0)
    assert round(f["rho_ward"], 2) == 0.77 and round(f["rho_tract_km"], 2) == 0.69 and round(f["rho_tract_inc"], 2) == 0.29 and round(G["rho_ward_medical"], 2) == 0.79
    assert (G["rho_ward_range"], G["rho_tract_income_range"]) == ([0.30, 0.96], [-0.04, 0.56])
    assert (cn["both_times"], cn["unplaced"], G["placed"]) == (151435, 9129, f["n_all"])
    assert cn["both_times"] - cn["zero_min"] - cn["over_60"] - cn["unplaced"] == f["n_all"]
    assert (P(G["all_seven_years"]["city_over8"]), P(G["all_seven_years"]["ward2_over8"])) == ("18%", "55%")
    assert (inst["n"], inst["n_ward2"], inst["medians_by_institution"]) == (1940, 3781, [10, 10, 11])   # "about half" = 51.3%
    assert (wo["n"], wo["median"], P(wo["over8"])) == (1841, 7, "24%") and inst["over8"] > .8      # "those waited longest"
    assert (H["n_ward2"], P(H["ward2_over8"]), H["n_city"], P(H["city_over8"])) == (879, "28%", 43584, "17%")
    top = lambda k: max(W, key=lambda w: W[w][k]); rest = [W[w] for w in W if w != 2]
    assert top("over8") == top("median") == top("km") == 2 and all(y["first"] == 2 for y in Y.values())
    assert all(r["over8"] < .5 * W[2]["over8"] for r in rest)
    assert (P(Y["2019"]["ward2"]), P(Y["2019"]["city"]), P(Y["2025"]["ward2"]), P(Y["2025"]["city"])) == ("57%", "23%", "48%", "15%"), Y
    assert (full["incidents"], full["medical"], 22158 + 8631) == (25990, 15730, 30789)      # the federal file; the City's 2021 report, p. 55, ALS and BLS
    exp = {2: (3781, 9, "54%", 1.82), 5: (3457, 7, "21%", 1.11), 12: (6744, 6, "20%", 1.02), 4: (8187, 6, "20%", 0.91), 10: (5421, 6, "14%", 0.68), 11: (10007, 6, "13%", 0.70)}
    for w, (n, m, o, km) in exp.items():
        r = W[w]
        assert (r["n"], r["median"], P(r["over8"]), round(r["km"], 2)) == (n, m, o, km), (w, r)
    assert sum(r["n"] for r in W.values()) + M["no_ward"] == f["n"] and M["no_ward"] == M["no_ward_street"] == 4084      # all of them at a street's middle
    assert .09 < LN["near"] / f["n"] < .105 and LN["metres"] == 5 and LN["care_home_n"] == 805
    assert (LN["ward5_with"]["n"], LN["ward5_with"]["median"], P(LN["ward5_with"]["over8"]), P(LN["ward12_without"]["over8"]), LN["ward12_without"]["median"]) == (4262, 7, "27%", "16%", 6)
    assert P(M["unplaced_over8"]) == "22%"
    assert w2a["n"] == 3781 and w2b["n"] == 490
    assert (round(K[f"{ca}|before"]["mean"], 1), round(K[f"{ca}|after"]["mean"], 1), P(K[f"{ca}|before"]["over8"]), P(K[f"{ca}|after"]["over8"])) == (7.8, 8.4, "30%", "41%")
    assert (round(K[f"{rc}|before"]["mean"], 1), round(K[f"{rc}|after"]["mean"], 1), P(K[f"{rc}|before"]["over8"]), P(K[f"{rc}|after"]["over8"])) == (7.0, 6.4, "19%", "16%")
    assert (round(D["did_mean"], 1), [round(x, 1) for x in D["ci_mean"]], round(D["did_over8"] * 100), P(D["inst_share_before"]), P(D["inst_share_after"])) == (1.2, [0.6, 1.6], 14, "22%", "28%")
    assert (round(D["excl_inst_area_mean"]["before"], 1), round(D["excl_inst_area_mean"]["after"], 1), round(D["excl_inst_did_mean"], 1), round(D["excl_inst_did_over8"] * 100)) == (7.3, 7.4, 0.6, 7)
    assert (round(w2b["mean"], 1), round(w2a["mean"], 1), P(w2b["over8"]), P(w2a["over8"])) == (8.1, 9.2, "37%", "54%") and D["institutions_n"]["before"] == 180

    # what the file holds (x-fire-missing, x-fire-page-words): nearly all calls a fire company was sent to
    assert (C["company"], C["no_company"], P(C["company"] / f["n"]), P(C["company_city_over8"]), P(C["company_ward2_over8"])) == (89167, 2559, "97%", "17%", "54%") and C["company_and_ambulance"] / C["company"] > .95
    assert all(n < 20 for y, n in C["ambulance_only_by_year"].items() if y != "2025") and C["ambulance_only_by_year"]["2025"] == C25["n"] == 2512
    assert (P(C25["city"]), P(C25["company_city"]), P(C25["ward2"]), C25["ward2_n"], C25["wards_slower"]) == ("36%", "12%", "52%", 75, 15), C25      # Ward 10 is first here: no ward is called slowest
    assert (C9["top_number"], C9["medical"], C9["medical_no_company"]) == (45370, 15730, 16) and .4 < 1 - C9["numbers"] / C9["top_number"] < .45 and round(C9["ambulance_responses"] / 38126, 1) == .5, C9
    assert P(CL["before_company"] / CL["before_n"]) == "99%" and (round(CL["company_widening_mean"], 1), round(CL["company_widening_over8"] * 100)) == (1.2, 15), CL
    assert [P(AY["2019"]["over8"]), P(AY["2025"]["over8"]), P(RY["2019"]["over8"]), P(RY["2025"]["over8"]), round(RY["2019"]["mean"], 1), round(RY["2025"]["mean"], 1)] == ["48%", "36%", "21%", "14%", 7.1, 5.9]
    assert abs(AY["2025"]["mean"] - K[f"{ca}|before"]["mean"]) < .05      # "about what it was before"
    if reading == "with": raise SystemExit("build stopped (fire_response.py): THE_READING says waits near the closed houses have been longer than before; in 2025 the mean was not (Dec 26 2026). Rewrite it first")

    b = ['<main><div class="dateline">PROVIDENCE · ' + say(DATE, up=True) + '</div>']
    b.append('<h1>Who Waits Longest When a Fire Company Is Sent</h1>')
    b.append(f'<p class="deck">On the medical calls in the federal fire file, about {100 * W[2]["over8"]:.0f} percent in Ward 2 took more than 8 minutes to reach, against {100 * f["over8"]:.0f} percent citywide. At the ward&#8217;s houses and apartments it was {100 * H["ward2_over8"]:.0f} percent, against {100 * H["city_over8"]:.0f} percent at houses and apartments citywide. About half of Ward 2&#8217;s calls went to three institutions on Blackstone Boulevard, and those waited longest. Nearly all the calls in the file are ones Providence sent an engine or ladder truck to. Calls answered by an ambulance alone are mostly not in it.</p>')
    b.append('<p class="byline">By <a href="https://liamfreaney.com/" rel="author">Liam Freaney</a> · from the Providence Fire Department&#8217;s own incident reports in the federal fire-incident data</p>')
    b.append('<div class="big">'
             f'<div><b>{f["med"]:.0f} min</b><span>median wait, citywide, on medical calls nearly all of which a fire engine or ladder truck was sent to</span></div>'
             f'<div><b>{P(f["over8"])}</b><span>of those calls, citywide, waited more than 8 minutes</span></div>'
             f'<div><b>{P(W[2]["over8"])}</b><span>of those calls in Ward 2</span></div>'
             f'<div><b>{f["rho_ward"]:.2f}</b><span>rank correlation, across wards, of the wait on those calls and distance to a firehouse</span></div></div>')

    b.append('<h2>The record</h2>')
    b.append(f'<p>The Fire Department reports its incidents to the National Fire Incident Reporting System. For 2019, 2021, 2022, 2023 and 2025 that file has {N(cn["both_times"])} Providence incidents with both an alarm time and an arrival time. {N(f["n_all"])} of them could be timed and placed; {N(f["n"])} were medical or rescue calls. Of those, {P(C["company"] / f["n"])} are calls a fire company was sent to, meaning an engine or ladder truck and its crew, usually along with an ambulance. On this page, &#8220;medical calls&#8221; means the calls in this file, not every medical call in the city.</p>')
    b.append(f'<p>The clock starts at the alarm and stops when the first unit of any kind is on scene. That may be the engine, with the ambulance still on its way; these records don&#8217;t say which came first. <a href="{GUIDE}">Federal guidance</a> says the alarm is when units are dispatched or alerted, not when the public&#8217;s call comes in, so time on the phone with 911 isn&#8217;t counted. The file has no time for when a crew left its firehouse, so getting out the door and driving can&#8217;t be told apart. Times are in whole minutes: &#8220;more than eight&#8221; means nine or more. A <a href="{CITY}#page=59">2021 report for the City</a>, writing about structure fires, says the Fire Department told it that dispatchers may at times have logged a later unit&#8217;s arrival instead of the first, which would make a wait look longer.</p>')
    b.append(f'<p>The file is not every call. The same report <a href="{CITY}#page=55">counted</a> 45,350 calls for service in 2019, 30,789 of them for advanced or basic life support. The federal file has {N(full["incidents"])} Providence incidents for that year, {N(full["medical"])} of them medical or rescue. The file&#8217;s own incident numbers for 2019 run to {N(C9["top_number"])}, and about four in ten are absent, spread through the year and heavier overnight. All but {C9["medical_no_company"]} of its medical calls that year list an engine or ladder truck. Dispatch counted 38,126 ambulance runs, and the file accounts for about half. So the missing calls look to be mostly ones an ambulance answered alone, and the figures here are almost entirely for calls a fire company went to. They don&#8217;t say how long people in Providence wait for an ambulance.</p>')
    b.append(f'<p>In 2025, the one year with more than a handful of ambulance-only calls in the file, those {N(C25["n"])} calls were slower in every ward: {P(C25["city"])} took more than eight minutes citywide, against {P(C25["company_city"])} when a fire company was sent. Ward 2 was at {P(C25["ward2"])} of {C25["ward2_n"]} calls, too few to rank it. The file doesn&#8217;t say why those calls are in it, or whether they are typical.</p>')
    b.append(f'<p>Citywide, the median wait on the medical calls in the file is {f["med"]:.0f} minutes; one in ten waits {f["p90"]:.0f} or more, and {P(f["over8"])} wait more than eight. Leaving out the {N(C["no_company"])} that list no engine or ladder truck, nearly all from 2025, makes the city&#8217;s share {P(C["company_city_over8"])} and leaves Ward 2&#8217;s at {P(C["company_ward2_over8"])}. Fires: a median {f["f_med"]:.0f} minutes, one in ten {f["f_p90"]:.0f} or more ({N(f["f_n"])} fires).</p>')
    b.append(f'<p class="cite">National Fire Incident Reporting System, incident reports for Providence (FDID 02800), 2019&#8211;2025, and the City&#8217;s Public Safety budget analysis by PFM, April 13, 2021, pp. 40, 54, 55, 59 and 63. Which units were sent is from the counts of engines and ladder trucks, ambulances and other units on each report. 2020 is left out because December is missing, and 2024 because November is missing and April and December are thin; adding both back leaves the city at {P(G["all_seven_years"]["city_over8"])} and Ward 2 at {P(G["all_seven_years"]["ward2_over8"])}. Most of April 2022 and about half of January 2023 are also missing. Times are recorded to the minute; calls stamped as arriving in the minute of the alarm are left out, as are the few with a wait over an hour and {N(cn["unplaced"])} that can&#8217;t be placed, nearly all because the street is not on the tax roll; the medical calls among those ran slower ({P(M["unplaced_over8"])} over eight minutes). Mutual aid given to other towns dropped. Each incident is placed at its address on the 2025 roll ({P(f["exact"])}); if the number isn&#8217;t there, at the nearest number on the street, up to 60 house numbers away ({P(G["near"])}); and otherwise at the middle of the street, where it is given a ward or census tract only if nine in ten of the street&#8217;s parcels share it. Where the roll&#8217;s map point for an address is more than ten meters outside the city, it isn&#8217;t used. Eight minutes is a line chosen here, not a City or national standard.</p>')

    b.append('<h2>By ward</h2>')
    b.append('<p>These are the medical calls in the federal file, nearly all of them calls a fire company was sent to. The wait is to the first unit of any kind.</p>')
    b.append('<div class="tablewrap"><table><tr><th>Ward</th><th class="n">Medical calls in the file</th><th class="n">Median wait</th><th class="n">Over 8 min</th><th class="n">Nearest firehouse, median km</th></tr>')
    A5, B12 = LN["ward5_with"], LN["ward12_without"]; two = lambda a, b: a if a == b else f"{a} or<br>{b}"
    other = {5: A5, 12: B12}      # Wards 5 and 12 both ways: with the care home on their line in Ward 12, then in Ward 5
    for w, r in sorted(W.items()):
        o = other.get(w, r); bold = (lambda s: f"<b>{s}</b>") if w == 2 else (lambda s: s)
        cells = [two(N(r["n"]), N(o["n"])), two(f'{r["median"]:.0f} min', f'{o["median"]:.0f} min'), two(P(r["over8"]), P(o["over8"])), two(f'{r["km"]:.2f}', f'{o.get("km", r["km"]):.2f}')]
        b.append(f'<tr><td>{bold("2, slowest" if w == 2 else w)}</td>' + "".join(f'<td class="n">{bold(c)}</td>' for c in cells) + '</tr>')
    b.append(f'<tr><td><b>City</b></td><td class="n"><b>{N(f["n"])}</b></td><td class="n"><b>{f["med"]:.0f} min</b></td><td class="n"><b>{P(f["over8"])}</b></td><td class="n"></td></tr></table></div>')
    b.append(f'<p>Wards are listed by number, not by wait. Wards 5 and 12 are given both ways because one care home, with about {round(LN["care_home_n"], -2)} calls, stands on the line between them. The first figures count it in Ward 12, where the tax roll&#8217;s point for it falls; the second count it in Ward 5, where the City&#8217;s own list of parcels puts it.</p>')
    b.append('<p>Only Ward 2&#8217;s place is firm. It is slowest however the calls are placed, and in each of the five years. The other fourteen can&#8217;t be ranked: their order changes from year to year, and with how calls near a ward line are counted. About one call in ten is placed within five meters of a line.</p>')
    b.append(f'<p>The ward rows add up to {N(f["n"] - M["no_ward"])} calls. The other {N(M["no_ward"])} are in the City row only: they give a street that crosses ward lines and no house number that can be used.</p>')
    b.append(f'<p>Counting every medical call in the file, the long waits became fewer from 2019 to 2025, in Ward 2 and citywide: {P(Y["2019"]["ward2"])} of Ward 2&#8217;s calls were over eight minutes in 2019 and {P(Y["2025"]["ward2"])} in 2025, against {P(Y["2019"]["city"])} and {P(Y["2025"]["city"])} citywide. How much of the City&#8217;s calls the file holds also changed from year to year, so part of that may be a change in what was reported.</p>')
    rw, ri = G["rho_ward_range"], G["rho_tract_income_range"]
    b.append(f'<p>Across the 15 wards, the average wait on these calls and the distance to the nearest engine house rank together (rank correlation {f["rho_ward"]:.2f}, range {rw[0]:.2f} to {rw[1]:.2f}; across census tracts, median wait, {f["rho_tract_km"]:.2f}). Against tract income there is no clear relation ({S(f["rho_tract_inc"])}, range {S(ri[0])} to {S(ri[1])}). {MODEL()}</p>')
    b.append(f'<p>Ward 2 is slowest on these calls, and farthest from a firehouse. About {N(round(inst["n"], -1))} of its {N(inst["n_ward2"])} medical calls in the file went to three addresses on Blackstone Boulevard, which the fire reports most often code as a hospital and two 24-hour care homes. Those calls waited a median {min(inst["medians_by_institution"]):.0f} to {max(inst["medians_by_institution"]):.0f} minutes. The rest of Ward 2&#8217;s calls waited a median {wo["median"]:.0f}, with {P(wo["over8"])} over eight. At houses and apartments in the ward, {P(H["ward2_over8"])} of {N(H["n_ward2"])} calls took more than eight minutes, against {P(H["city_over8"])} citywide. The calls to the three addresses came at the same hours as the rest of the city&#8217;s and got advanced care at least as often, so they do not look like scheduled transfers. The record does not say why they took longer.</p>')
    b.append(f'<p class="cite">Wards: 2022 council wards, from the City&#8217;s map. The ward correlation takes distance over all incidents; over the medical calls alone, as in the table, it is {G["rho_ward_medical"]:.2f}. Houses and apartments are the reports&#8217; property-use codes 419 and 429, the three addresses left out. Tract income: Census Bureau ACS 2020&#8211;24 5-year median household income. Engine houses: the 12 active houses on Wikipedia&#8217;s <a href="{WIKI}">Providence Fire Department</a> page, the same 12 as in the City&#8217;s 2021 report (one house number on Atwells Avenue differs), placed by the Census geocoder or, for three, on the 2025 tax roll. Institution types from the property-use codes in the fire reports. Ranges: 95%, wards or tracts resampled. The files, in which class &#8220;ems&#8221; is the medical and rescue calls described above: <a href="data/fire_response_wards.csv">fire_response_wards.csv</a>, <a href="data/pvd_response_tracts.csv">pvd_response_tracts.csv</a> (rows of ten or more incidents), <a href="data/pvd_response_income.csv">pvd_response_income.csv</a>, <a href="data/pvd_response_detail.json">pvd_response_detail.json</a>.</p>')

    b.append('<h2>Before and after 2017</h2>')
    b.append(f'<p>On January 8, 2017 the City closed two East Side engine houses, on Rochambeau Avenue and Humboldt Avenue, under the new firefighters&#8217; contract. <a href="{RHODY}">Hey Rhody</a> reported that the two companies were picked because they made few of the city&#8217;s engine runs. The area those two houses were nearest to waited a mean {K[f"{ca}|before"]["mean"]:.1f} minutes on the medical calls in the federal file before ({P(K[f"{ca}|before"]["over8"])} over eight) and {K[f"{ca}|after"]["mean"]:.1f} after ({P(K[f"{ca}|after"]["over8"])}). The rest of the city went from {K[f"{rc}|before"]["mean"]:.1f} to {K[f"{rc}|after"]["mean"]:.1f} minutes, and from {P(K[f"{rc}|before"]["over8"])} to {P(K[f"{rc}|after"]["over8"])}.</p>')
    b.append(f'<p>The gap between that area and the rest of the city widened by {D["did_mean"]:.1f} minutes (range {D["ci_mean"][0]:.1f} to {D["ci_mean"][1]:.1f}, addresses resampled) and by {D["did_over8"] * 100:.0f} points on the share over eight minutes. {MODEL()} These records cannot say how much of that, if any, came from the closures. Ward 2 went from {w2b["mean"]:.1f} to {w2a["mean"]:.1f} minutes, and from {P(w2b["over8"])} to {P(w2a["over8"])} over eight; the file has only {N(w2b["n"])} of its calls from before.</p>')
    b.append(f'<p>Two things changed in the file. Taking the five later years together, the rest of Providence got faster and this area did not. And the three Blackstone Boulevard institutions went from {P(D["inst_share_before"])} to {P(D["inst_share_after"])} of the area&#8217;s medical calls. Without them the area went from {D["excl_inst_area_mean"]["before"]:.1f} to {D["excl_inst_area_mean"]["after"]:.1f} minutes, and the gap still widened by {D["excl_inst_did_mean"]:.1f} minutes and {D["excl_inst_did_over8"] * 100:.0f} points.</p>')
    b.append(f'<p>It was not one steady change. In 2019 the rest of the city was no faster than before the closures. After that, waits over eight minutes became fewer in both: from {P(AY["2019"]["over8"])} of this area&#8217;s calls in 2019 to {P(AY["2025"]["over8"])} in 2025, and from {P(RY["2019"]["over8"])} to {P(RY["2025"]["over8"])} in the rest of the city. In 2025 this area&#8217;s mean wait was {AY["2025"]["mean"]:.1f} minutes, about what it was before the closures; the rest of the city&#8217;s was {RY["2025"]["mean"]:.1f}, about a minute less than before.</p>')
    if reading == "with": b.append(f'<p>{THE_READING}</p>')
    b.append(f'<p class="cite">Before: Providence rows in the NFIRS national public release, 2014 and January&#8211;May 2015 (Providence filed nothing for 2016); after: the five years above. The area is every incident whose nearest engine house before 2017 was Rochambeau or Humboldt; it has {N(CL["area_before_n"])} medical calls from before, {D["institutions_n"]["before"]} of them at the three institutions. Of the medical calls in the before years, {P(CL["before_company"] / CL["before_n"])} list an engine or ladder truck; how many of the City&#8217;s calls that file leaves out isn&#8217;t known. Counting only calls that list one, before and after, the gap widens by {CL["company_widening_mean"]:.1f} minutes and {CL["company_widening_over8"] * 100:.0f} points. Closure date: <a href="{RHODY}">Hey Rhody</a>, Feb. 27, 2017. <a href="data/pvd_closure.csv">pvd_closure.csv</a>, <a href="data/pvd_closure_detail.json">pvd_closure_detail.json</a>.</p>')

    b.append('<h2>Not yet on the record</h2><ul class="open">'
             '<li>How long people wait when an ambulance is sent alone. Most of those calls are not in the federal file; the City&#8217;s own dispatch log would show them.</li>'
             '<li>The City&#8217;s dispatch times for the area each firehouse covers, 2015&#8211;18, which would fill the missing years and replace the distance-based area.</li>'
             '<li>Why calls to the three Blackstone Boulevard addresses take longer than others at a similar distance.</li></ul>')
    b.append(CORRECTION)
    b.append('</main>')
    body = "".join(b)
    out = SITE / "fire-response"; (out / "data").mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(page("Who waits longest when a fire company is sent — Providence, on the record",
        "How long the first unit took to reach the medical calls in the federal fire file, nearly all of them calls Providence sent an engine or ladder truck to, by ward. Calls answered by an ambulance alone are mostly not in the file.", "../", body, "fire-response/"))
    for x in FILES: shutil.copyfile(OWN / x, out / "data" / x)


if __name__ == "__main__":
    if sys.argv[1:] != ["count"]: sys.exit(__doc__)
    count()
