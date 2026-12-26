"""Housing section for providenceontherecord.org. Rendered from ../housing/data.
Called from build.py: housing.render(page, e, SITE, DATELINE).
Section name and slug ("Housing", /housing/) are placeholders pending Liam's call.
"""
import json, csv, shutil, pathlib, sys
import corrections_fold

H = pathlib.Path(__file__).parent.parent / "housing" / "data"
FILES = ["statewide.json", "two-counts-by-town.csv", "census-permits-ri.csv", "state-survey-permits.csv", "permits-new-housing-2009-2019.csv",
         "built-since-2010.csv", "built-summary.json", "pace-2030.csv", "pace-2030-merged.csv", "city-lists-nov-2026.json", "large-certificates-2026.csv", "large-since-2024.csv"]

sys.path.insert(0, str(H.parent)); import public_text      # ../housing/public_text.py: no private name or telephone number in the files copied below

# branch housing-order (Dec 24 2026): the answer first. The page is written in parts, kept in the order they were first written, and joined in this one.
ORDER = ["top", "pace", "counts", "finished", "howstate", "parcels", "low", "surveys", "apartments", "told", "asked", "goal", "census", "towns", "data"]

# The two charts are HTML, not a picture, so their text keeps its size on a phone. Every mark differs in shape as well as color.
CHART_CSS = """<style>
.fg{margin:0 0 24px;font:400 14px/20px var(--sans)}.fg h3{font:700 16px/22px var(--sans);margin:0 0 10px}
.fg figcaption p{font:400 14px/20px var(--sans);margin:10px 0 0}.fg figcaption p.cite{font:400 13px/20px var(--mono)}
.sh{position:relative;padding:0 0 26px}.sh .on{position:absolute;top:-4px;bottom:-4px;width:3px;margin-left:-1.5px;background:var(--ink);box-shadow:0 0 0 1.5px var(--paper);z-index:1}
.sh .cen .on{bottom:-20px}.sh .onl{position:absolute;bottom:0;transform:translateX(-50%);font:700 13px/18px var(--sans);white-space:nowrap}
.sh .rl{margin:0 0 7px}
.sh .br{position:relative;display:flex;align-items:center;gap:8px;height:26px;margin:0 0 16px}.sh .br i{flex:none;display:block;height:26px;box-sizing:border-box;border:1.5px solid var(--ink)}
.sh .br b{font:700 17px/26px var(--sans);position:relative;z-index:2;background:var(--paper);padding:0 2px}
.sh .city i{background:var(--harbor);border-color:var(--harbor)}.sh .cen i{background:repeating-linear-gradient(135deg,var(--paper) 0 5px,#a5a49f 5px 7px)}
table.tw{table-layout:fixed}table.tw th,table.tw td{padding:7px 0;vertical-align:middle;font-size:14px}table.tw th{vertical-align:bottom}
table.tw th.v,table.tw td.v{text-align:right;font-variant-numeric:tabular-nums}
.tw col.y{width:42px}.tw col.v{width:76px}
.pl{position:relative;height:18px;margin:0 12px}.pl i,.ky{box-sizing:border-box;display:block}.pl i{position:absolute;top:50%;transform:translate(-50%,-50%)}
.pl .ln{height:3px;background:#a5a49f;transform:translateY(-50%)}
.pl .c,.ky.c{width:15px;height:15px;border:2px solid var(--ink);border-radius:50%;background:var(--paper)}
.pl .s,.ky.s{width:9px;height:9px;border-radius:50%;background:var(--harbor)}
.pl .l,.ky.l{width:14px;height:14px;border:2px solid var(--record)}.pl .l{transform:translate(-50%,-50%) rotate(45deg)}.ky.l{transform:rotate(45deg);margin-bottom:3px}
.ky{margin:0 3px 6px auto}.pl span{position:absolute;bottom:0;transform:translateX(-50%);font-weight:400}
@media (max-width:560px){.sh .br{gap:6px}.sh .br b{font-size:15px;padding:0}.fg figcaption p.cite{font-size:12px;line-height:18px}.tw col.y{width:34px}.tw col.v{width:47px}table.tw th,table.tw td{font-size:12.5px}.pl{margin:0 10px}}
@media print{.sh i,.pl i,.ky{print-color-adjust:exact;-webkit-print-color-adjust:exact}}
</style>"""

def render(page, e, SITE, DATELINE):
    public_text.check(H)
    st = json.load(open(H / "statewide.json"))
    bs = json.load(open(H / "built-summary.json"))
    towns = {t["town"]: t for t in st["towns"]}
    pv = towns["Providence"]; pd = pv["doh_2024"]; c24 = pv["census"]["2024"]
    permits = list(csv.DictReader(open(H / "permits-new-housing-2009-2019.csv")))
    city = {}
    for p in permits:
        if p["year"]: city[p["year"]] = city.get(p["year"], 0) + int(p["counted_units"])
    built = bs["by_year"]
    C9 = json.load(open(H / "city-lists-nov-2026.json")); Y9 = C9["years"]      # ../housing/nov9/large.py, from the City's Nov. 9 lists; no hand-typed figure
    sw_c24 = sum(t["census"]["2024"]["total"] for t in st["towns"])
    sw_d = st["doh_2024_statewide"]
    imputed24 = sorted(t["town"] for t in st["towns"] if t["census"]["2024"]["months"] < 12)
    p25 = pv["doh_2025"]["permitted"]; co25 = pv["doh_2025"]["certificates_of_occupancy"]; c25 = pv["census"]["2025"]
    sw25 = st["doh_2025_statewide"]; sw_c25 = sum(t["census"]["2025"]["total"] for t in st["towns"])
    imputed25 = sorted(t["town"] for t in st["towns"] if t["census"]["2025"]["months"] < 12)
    inc25 = sw25["survey_incomplete"]
    N = lambda x: f"{x:,}"
    L = lambda xs: ", ".join(xs[:-1]) + " and " + xs[-1] if len(xs) > 1 else "".join(xs)

    P = {}
    def part(name): assert name in ORDER and name not in P, name; P[name] = []; return P[name]
    b = part("top")
    b.append(CHART_CSS)
    b[:0] = [f'<main><div class="dateline">PROVIDENCE · UPDATED DEC. 24, 2026</div>']
    NOTICES = [
        '<p class="cite" style="border-left:3px solid var(--record);padding-left:10px">Correction, Dec. 24, 2026: The &#8220;City permit records&#8221; column was wrong for every year from 2010 through 2019. It missed some new buildings, the largest 80 Smith St., 169 homes, and counted some garages, repeat permits and applications never issued. The largest changes: 2016 is 227, not 53; 2017 is 525, not 499; 2019 is 190, not 242. The City&#8217;s records run above its reports to the Census in every year but 2010 and 2019. The housing goal and the 2026 figures do not change.</p>',      # x-housing-permits-fix; plan/cold65/housing-permits/publish.sh sets its day
        '<p class="cite" style="border-left:3px solid var(--record);padding-left:10px">Correction, Dec. 24, 2026: This page said Providence&#8217;s goal is &#8220;about 602 a year, of which 301 are to be affordable.&#8221; That reads as 301 affordable homes a year. The State&#8217;s goal sheet gives 301 as the affordable goal for all five years: 301 of the 3,010 homes, about 60 a year.</p>',
        '<p class="cite" style="border-left:3px solid var(--record);padding-left:10px">Correction, Dec. 23, 2026: This page set the State&#8217;s and the Census Bureau&#8217;s counts for other towns side by side as if both counted the same homes. They do not. The State counts homes made by converting old buildings, and the Census leaves conversions out. The page gave Warwick&#8217;s gap for 2025, 297 homes, without saying that the Census lists 297 homes in large buildings there in February 2026. It treated the close or exact match between the two counts in Pawtucket and Middletown from 2018 through 2023, and in Providence in 2022, as agreement. All but one of those State figures, Pawtucket&#8217;s for 2019, carry no mark as reported by the city or town, which by their source&#8217;s own note means they come from the Census. It called the Census count for Providence low without saying that some of the difference is conversions. And it listed Pawtucket&#8217;s survey answers and permits as still awaited; the city sent its permits on Nov. 3, and the State sent the city&#8217;s answers on Oct. 16 and Nov. 18.</p>',
        '<p class="cite" style="border-left:3px solid var(--record);padding-left:10px">Correction, Dec. 23, 2026: This page said Providence had permitted 69% of its housing goal to date. That figure uses the City&#8217;s reports to the Census Bureau, which miss many new apartment buildings, and the State has said it will measure the goal with data it collects directly from cities and towns. A list the City sent on Nov. 9 shows permits for 653 added homes from January through September 2026, more than the goal&#8217;s share for those nine months, about 452. (This note first said 582, for a few hours on Dec. 23. The City&#8217;s list adds to 653.)</p>',
        '<p class="cite" style="border-left:3px solid var(--record);padding-left:10px">Correction, Dec. 23, 2026: This page said the City&#8217;s October release gives a number of homes only in the permit&#8217;s description; a second file in that release has a count of dwelling units for most building permits since 2021. It said the assessor&#8217;s parcel list was pulled early in 2025; the list carries sales into September 2026, and its values are the 2025 tax roll&#8217;s. It mentioned 169 Canal St. without the City&#8217;s Oct. 13 answer about the building, which is now included.</p>',
        '<p class="cite" style="border-left:3px solid var(--record);padding-left:10px">Correction, Dec. 23, 2026: This page listed every Providence housing permit since 2020, and every certificate of occupancy, as not yet on the record. The City released both in October, and the list below now says what is still missing. '
             'It cited the State&#8217;s 2024 apartment permits to Figure 2.1 of the State&#8217;s report; they are in Figure 2.3. It also listed 225 Waterman Ave. under a tax stabilization agreement. The City&#8217;s 2026 tax roll no longer does, and the City&#8217;s auditor gives 2025 as the agreement&#8217;s last year.</p>',
        '<p class="cite" style="border-left:3px solid var(--record);padding-left:10px">Correction, Oct. 2, 2026: The section &#8220;The gap is apartments,&#8221; first published earlier today, gave 1,053 homes in single-family houses for the State&#8217;s 2025 survey and a difference of 323 from the Census. The State&#8217;s table lists two towns, Narragansett and New Shoreham, with a building count and a total but no units. They are now counted as single-family houses, making the State figure 1,080 and the difference 350. The apartment figures did not change.</p>',
        '<p class="cite" style="border-left:3px solid var(--record);padding-left:10px">Correction, Oct. 1, 2026: An earlier version of this page was built on the State&#8217;s 2024 housing report and said the State estimates how many homes get built with a formula instead of counting them. The State&#8217;s 2025 report, published Apr. 15, 2026, counts certificates of occupancy reported by each city and town. This page now leads with the 2025 report; the 2024 figures remain below.</p>']
    share9 = round(pv["goal_2026_2030"] / 5 * .75)
    assert "%d added homes" % C9["permits_jan_sep_2026"] in NOTICES[3] and "about %d" % share9 in NOTICES[3]
    assert (pv["goal_2026_2030"], pv["goal_per_year"], pv["affordable_goal_2026_2030"]) == (3010, 602, 301), "housing.py: the Dec. 24 notice quotes the goal sheet"
    assert tuple(city[str(y)] for y in range(2016, 2020)) == (227, 525, 124, 190), "housing.py: the notice on City permit records gives other totals"
    assert [y for y in range(2010, 2020) if city[str(y)] <= pv["census"][str(y)]["total"]] == [2010, 2019], "housing.py: the same notice says the City's records are above the Census in every year but 2010 and 2019"
    # two big buildings whose permits give no number of homes, so the column leaves them out; the assessor has one
    ASSR = {r["address"]: int(r["units"]) for r in csv.DictReader(open(H / "built-since-2010.csv")) if r["address"] in ("78 Fountain St", "44 Hospital St")}
    assert all(int(p["counted_units"]) == 0 for p in permits if p["address"].startswith(("78 Fountain St", "44 Hospital St"))) and len(ASSR) == 2
    CORR_FOOT = corrections_fold.foot(NOTICES)
    pp = next(r for r in csv.DictReader(open(H / "pace-2030.csv")) if r["town"] == "Providence"); mm = int(pp["through_month"])      # B901c: 2026 pace (bps_pace.py)
    MON = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"][mm - 1]
    list_n = C9["permits_jan_sep_2026"]; list_share = list_n / (pv["goal_2026_2030"] / 5 * .75); cen_n = int(pp["ytd_2026"]); cen_share = float(pp["pace"])
    assert list_share > 1 > cen_share, "housing.py: the headline says ahead by the City's list and behind by the federal count; one of them has moved"
    b.append('<h1>Providence Is Ahead of the State&#8217;s Housing Goal by the City&#8217;s Own List, and Behind by the Federal Count</h1>')
    b.append(f'<p class="deck">By the City&#8217;s list, permits from January through September 2026 add {N(list_n)} homes, {list_share:.0%} of the goal&#8217;s share for those months; by the City&#8217;s reports to the Census Bureau, permits through {MON} 2026 reach {cen_share:.0%}. A permit is not a finished home.</p>')
    b.append('<p class="byline">By Liam Freaney · from the Census Bureau, the RI Executive Office of Housing and the City&#8217;s own records</p>')

    b = part("counts")
    b.append('<h2>The same city, two counts</h2>')
    b.append(f'<p>Providence permitted {N(p25["total"])} new homes in 2025, or {N(c25["total"])}, depending on which government count you read. The State has set Providence a goal of {N(pv["goal_2026_2030"])} new homes for 2026 through 2030. The State&#8217;s housing report and the Census Bureau disagree on how many the City permits now, by more than two to one.</p>')
    TW = [(y, pv["census"][str(y)]["total"], p25["total"] if y == 2025 else pd["permitted_total"] if y == 2024 else pv["state_survey"][str(y)]["net_of_adu"], Y9[str(y)]["permits"] if 2023 <= y <= 2025 else None) for y in range(2018, 2026)]
    TOP = 1200; at = lambda v: f"left:{v / TOP:.2%}"
    assert max(max(c, s_, l or 0) for _, c, s_, l in TW) <= TOP and [y for y, c, s_, _ in TW if c == s_] == [2022] and all(s_ >= c for _, c, s_, _ in TW)
    near = {y: abs(l - s_) for y, c, s_, l in TW if l}; assert 0 < TW[6][3] - TW[6][2] == near[2024] < 10 and 0 < TW[7][3] - TW[7][2] == near[2025] < 10 and TW[5][2] - TW[5][3] == near[2023] > 300
    b.append('<figure class="fg" aria-labelledby="fg2"><h3 id="fg2">Homes permitted in Providence each year, by each count</h3>'
             '<table class="tw"><colgroup><col class="y"><col><col class="v"><col class="v"><col class="v"></colgroup><tr><th>Year</th><th aria-hidden="true"><div class="pl">'
             + "".join(f'<span style="{at(v)}">{N(v)}</span>' for v in (0, 500, 1000)) + '</div></th>'
             '<th class="v"><i class="ky c"></i>Census</th><th class="v"><i class="ky s"></i>State</th><th class="v"><i class="ky l"></i>City&#8217;s list</th></tr>'
             + "".join(f'<tr><td>{y}</td><td aria-hidden="true"><div class="pl"><i class="ln" style="{at(c)};width:{(s_ - c) / TOP:.2%}"></i><i class="c" style="{at(c)}"></i><i class="s" style="{at(s_)}"></i>'
                       + (f'<i class="l" style="{at(l)}"></i>' if l else "") + f'</div></td><td class="v">{N(c)}</td><td class="v">{N(s_)}</td><td class="v">{N(l) if l else "–"}</td></tr>' for y, c, s_, l in TW)
             + f'</table><figcaption><p>Each row is a year. The open circle is the Census count, the dot is the State&#8217;s, and the line between them is the gap. The diamond is the City&#8217;s own list, which has three full years: {near[2024]} homes above the State&#8217;s figure in 2024, {near[2025]} above in 2025 and {near[2023]} below in 2023. The Census and the State match only in 2022, when the State&#8217;s figure appears to be the Census&#8217;s own.</p>'
             '<p class="cite">Census: Building Permits Survey, new buildings only. State: its housing reports for 2024 and 2025, HousingWorks RI&#8217;s fact books for earlier years. City: list sent Nov. 9, 2026, conversions included, I-195 District left out.</p></figcaption></figure>')
    b.append('<div class="big">'
             f'<div><b>{N(pv["goal_2026_2030"])}</b><span>homes the State expects Providence to permit, 2026&#8211;2030</span></div>'
             f'<div><b>{N(p25["total"])}</b><span>permitted in 2025, by the State&#8217;s survey of the City</span></div>'
             f'<div><b>{N(c25["total"])}</b><span>permitted in 2025, by the City&#8217;s reports to the Census</span></div>'
             f'<div><b>{N(co25["total"])}</b><span>certificates of occupancy in 2025, by the State&#8217;s survey of the City</span></div></div>')

    b = part("goal")
    b.append('<h2>The goal</h2>')
    b.append(f'<p>Under Housing 2030, the State&#8217;s housing plan, each city and town is expected to permit new homes equal to a share of its housing each year: 0.4 percent for towns without many jobs or much transit, 0.6 percent for towns with more jobs, and 0.8 percent for places with both. Providence is in the third group. Its goal is {N(pv["goal_2026_2030"])} homes from 2026 through 2030, about {N(pv["goal_per_year"])} a year; {N(pv["affordable_goal_2026_2030"])} of the {N(pv["goal_2026_2030"])} are to be affordable.</p>')
    b.append('<p class="cite">RI Department of Housing, Housing 2030 municipal growth categories and production goals (housing.ri.gov/media/3401). Providence&#8217;s goal is 0.8 percent of 75,257 homes, times five years.</p>')

    # B901c: 2026 pace, read from ../housing/data/pace-2030*.csv (bps_pace.py + pace_merged.py); no hand-typed figure
    pace = list(csv.DictReader(open(H / "pace-2030.csv"))); merged = {r["town"]: r for r in csv.DictReader(open(H / "pace-2030-merged.csv"))}
    s_ytd = sum(int(r["ytd_2026"]) for r in pace); s_goal = sum(float(r["goal_ytd"]) for r in pace)
    s_base = sum(float(merged[r["town"]]["base_annual"] or 0) for r in pace)
    pm = merged["Providence"]
    # x-housing-towns-fix: the City's Nov. 9 list by the work class in its own permit file (plan/cold65/housing-towns-fix/kinds.py); Census: ne2609y.txt, Providence, 12+212+66+10
    K9 = dict(new=528, other=125, census=300)
    assert K9["new"] + K9["other"] == C9["permits_jan_sep_2026"], "housing.py: the new/existing split no longer adds to the City's list"
    b = part("pace")
    b.append('<h2>Is Providence on pace?</h2>')
    W1 = 1.8; assert list_share < 1.5, "housing.py: chart 1 needs a longer scale"
    b.append(f'<figure class="fg" aria-labelledby="fg1"><h3 id="fg1">Share of the goal to date</h3>'
             f'<div class="sh" role="img" aria-label="Two bars against a line at 100 percent, the goal&#8217;s share for the same months. The City&#8217;s own list, January to September 2026: {N(list_n)} homes, {list_share:.0%}, past the line. The City&#8217;s reports to the Census, January to {MON} 2026: {N(cen_n)} homes, {cen_share:.0%}, short of the line.">'
             f'<div class="onl" style="left:{1 / W1:.2%}">100%, on pace</div>'
             f'<div class="rl"><span><b>The City&#8217;s own list.</b> {N(list_n)} homes added by permits, January&#8211;September 2026</span></div><div class="br city"><i style="width:{list_share / W1:.2%}"></i><div class="on" style="left:{1 / W1:.2%}"></div><b>{list_share:.0%}</b></div>'
             f'<div class="rl"><span><b>The City&#8217;s reports to the Census.</b> {N(cen_n)} new homes permitted, January&#8211;{MON} 2026, by a count that is low and leaves out conversions</span></div><div class="br cen"><i style="width:{cen_share / W1:.2%}"></i><div class="on" style="left:{1 / W1:.2%}"></div><b>{cen_share:.0%}</b></div></div>'
             f'<figcaption><p>Each bar is measured against the goal&#8217;s share for its own months: about {N(share9)} homes for nine, about {N(round(float(pp["goal_ytd"])))} for {mm if mm > 10 else "ten" if mm == 10 else mm}.</p>'
             f'<p class="cite">City of Providence, list of permits sent Nov. 9, 2026. Census Bureau Building Permits Survey, through {MON} 2026. Housing 2030 goals.</p></figcaption></figure>')
    gap9 = max(abs(Y9["2024"]["permits"] - pd["permitted_total"]), abs(Y9["2025"]["permits"] - p25["total"])); assert gap9 < 10 and K9["new"] > share9
    b.append(f'<p>The goal is written in permits. The Executive Office of Housing told this site on Oct. 5, 2026, that it will measure the goal with permit counts it collects from cities and towns. The City&#8217;s own list, sent to this site on Nov. 9, 2026, is not that count; in 2024 and 2025 the two were within {gap9} homes of each other. The list counts new buildings and homes made inside existing ones, as the State&#8217;s 2025 survey form does. New buildings alone add about {K9["new"]} homes, still more than the {N(share9)}. The list leaves out land in the I-195 District, where the State issues the permits. A permit is permission to build; some of these homes may never be built.</p>')
    b = part("low")
    b.append('<h2>Why the counts differ</h2>')
    b.append(f'<p>The Census count is low, and it covers less: it leaves out homes made inside existing buildings. By the City&#8217;s permit file, those are about {K9["other"]} of the {N(C9["permits_jan_sep_2026"])}. New buildings alone add about {K9["new"]} homes on the City&#8217;s list, against {K9["census"]} in the Census for the same nine months. In that time the Census shows two new buildings of five or more homes in Providence; the City&#8217;s permit file shows 13. I asked the City about its Census reports on Dec. 23, 2026, and will add the answer here.</p>')
    b = part("census")
    b.append(f'<p>These are the Census Bureau&#8217;s building permits through {MON} 2026. Providence reported {N(int(pp["ytd_2026"]))} new homes in that time, {float(pp["pace"]):.0%} of its goal to date by that count: the five-year goal&#8217;s share for {mm} months, about {N(round(float(pp["goal_ytd"])))} homes. '
             f'Statewide, the 39 cities and towns reported {N(s_ytd)}, {s_ytd / s_goal:.0%} of their combined goal to date and about {s_ytd / s_base:.1f} times their usual year, by the same Census count, which leaves out conversions everywhere and may be low elsewhere too. '
             f'Scaling a year&#8217;s total to {mm} months assumes permits arrive evenly through the year, so read the multiple as rough.</p>')
    b.append(f'<p class="cite">Census Bureau Building Permits Survey, year-to-date place files through {MON} 2026 (Northeast region); Housing 2030 goals as above. '
             'The usual year is the median of 2018&#8211;2025 revised annual Census totals scaled to the same number of months, with Census figures replaced or dropped where the State&#8217;s survey shows a town under-reported (code and table: providence-on-the-record housing data, pace-2030.csv and pace-2030-merged.csv).</p>')

    b = part("surveys")
    b.append('<h2>Two counts of new homes</h2>')
    b.append(f'<p>Two government surveys count the building permits each city issues for new homes. The Census Bureau&#8217;s Building Permits Survey takes what each city reports, month by month. The State&#8217;s Department of Housing, renamed the Executive Office of Housing in 2025, surveys each city once a year. Its form asks for homes &#8220;newly constructed or created via re-use of another kind of building (mill, school, etc.)&#8221; and accessory homes; the Census leaves out conversions. The State&#8217;s report says it uses that survey because it is &#8220;more accurate than the Census survey.&#8221; For Providence in 2025, the Census count is {N(c25["total"])} homes and the State count is {N(p25["total"])}. Measured against the goal&#8217;s yearly pace, which starts in 2026, the first is {c25["total"]/pv["goal_per_year"]:.0%} of it and the second {p25["total"]/pv["goal_per_year"]:.0%}. In 2024 the two counts were {N(c24["total"])} and {N(pd["permitted_total"])}.</p>')
    b.append(f'<p>The gap runs statewide. The Census count for all 39 cities and towns in 2025 is {N(sw_c25)} homes; the State&#8217;s is {N(sw25["permitted"]["total"])}. In {len(imputed25)} towns the Census figure is partly the Bureau&#8217;s own estimate, because the town did not report every month: {L(imputed25)}. The State&#8217;s 2025 report marks {len(inc25)} municipalities as not having completed its survey before publication, {L(inc25)}, and still prints permit and occupancy figures for each of them without saying where those came from. The Housing 2030 goals are written in permits, and no public document of the State&#8217;s found for this page says which count will measure them. The plan says cities and towns will send the State a report each year and that the State will follow their progress with those reports; it names no survey. The Executive Office of Housing told this site on Oct. 5, 2026, that it will use permit data collected directly from municipalities (below).</p>')
    rows = sorted(st["towns"], key=lambda t: -t["goal_per_year"])
    s25 = lambda t: t["doh_2025"]["permitted"]["total"]
    same = [t for t in rows if t["census"]["2025"]["total"] == s25(t)]
    gap = lambda t: abs(s25(t) - t["census"]["2025"]["total"])
    gaps = sorted(rows, key=lambda t: -gap(t))
    g1, g2 = gaps[0], gaps[1]
    W26 = 297; w5 = g2["doh_2025"]["permitted"]["u5"]      # ne2602c.txt, Warwick: 6 buildings, 297 homes
    assert g2["town"] == "Warwick" and w5 == W26 and not g2["census"]["2025"].get("u5")
    b = part("towns")
    b.append('<h2>Every city and town, 2025</h2>')
    b.append(f'<p>In {len(same)} of the 39 the two counts match exactly. The widest gaps are in {g1["town"]}, {N(gap(g1))} homes, and {g2["town"]}, {N(gap(g2))}. {g2["town"]}&#8217;s looks like a difference in timing: the State has {N(w5)} homes there in buildings of five or more in 2025, and the Census has none that year and {N(W26)} in February 2026.</p>')
    b.append('<div class="tablewrap"><table><tr><th>City or town</th><th class="n">Goal per year</th><th class="n">2025, Census</th><th class="n">2025, State</th></tr>')
    for t in rows:
        cc = t["census"]["2025"]; mark = "*" if cc["months"] < 12 else ""
        smark = "&#8224;" if not t["doh_2025"]["survey_complete"] else ""
        b.append(f'<tr><td>{e(t["town"])}</td><td class="n">{N(t["goal_per_year"])}</td><td class="n">{N(cc["total"])}{mark}</td><td class="n">{N(s25(t))}{smark}</td></tr>')
    b.append(f'<tr class="total"><td>Statewide</td><td class="n">{N(sum(t["goal_per_year"] for t in rows))}</td><td class="n">{N(sw_c25)}</td><td class="n">{N(sw25["permitted"]["total"])}</td></tr></table></div>')
    b.append('<p class="cite">Goal per year: the five-year goal divided by five. Census: Building Permits Survey, annual place file for 2025, new privately owned housing units authorized; * the town reported fewer than 12 months and the figure includes the Bureau&#8217;s estimate. State: RI Executive Office of Housing, 2025 Integrated Housing Report (Apr. 15, 2026), Figure 2.1; &#8224; marked in Figure 2.3 as not having completed the survey before publication. Every town and year since 2000: <a href="data/census-permits-ri.csv">census-permits-ri.csv</a>.</p>')

    ms = lambda c: c.get("u2", 0) + c.get("u34", 0) + c.get("u5", 0)
    S2 = sum(ms(t["doh_2025"]["permitted"]) for t in st["towns"]); C2 = sum(ms(t["census"]["2025"]) for t in st["towns"])
    S1 = sum(t["doh_2025"]["permitted"]["u1"] for t in st["towns"]); C1 = sum(t["census"]["2025"]["u1"] for t in st["towns"])
    zeros = sorted(t["town"] for t in st["towns"] if ms(t["doh_2025"]["permitted"]) >= 20 and ms(t["census"]["2025"]) == 0)
    pk = towns["Pawtucket"]; mt = towns["Middletown"]
    pk_max = max(abs(pk["state_survey"][str(y)]["net_of_adu"] - pk["census"][str(y)]["total"]) for y in range(2018, 2024))
    assert all(mt["state_survey"][str(y)]["net_of_adu"] == mt["census"][str(y)]["total"] for y in range(2018, 2024))
    mgap = sorted(st["towns"], key=lambda t: -(ms(t["doh_2025"]["permitted"]) - ms(t["census"]["2025"])))[:10]
    b = part("apartments")
    b.append('<h2>The gap is apartments</h2>')
    b.append(f'<p>Split by building size, most of the 2025 difference is in buildings of two or more homes. Across the 39 cities and towns the State&#8217;s survey has {N(S2)} homes permitted in such buildings and the Census count has {N(C2)}, a difference of {N(S2 - C2)}. For single-family houses the two are {N(S1)} and {N(C1)}, a difference of {N(S1 - C1)}. In {len(zeros)} towns the State reports 20 or more homes in multifamily buildings and the Census reports none: {L(zeros)}. In Bristol, the State&#8217;s 127 match the number planned inside the former Robin Rug mill, a conversion the Census would leave out. In Lincoln, 126 of the State&#8217;s {N(ms(towns["Lincoln"]["doh_2025"]["permitted"]))} appear to be Walker Lofts, also in a former mill.</p>')
    assert ms(towns["Bristol"]["doh_2025"]["permitted"]) == 127
    b.append(f'<p>In Pawtucket in 2024 the State recorded {N(pk["doh_2024"]["permitted_multi"])} homes in multifamily buildings and the Census recorded {N(ms(pk["census"]["2024"]))}; in 2025 the figures were {N(ms(pk["doh_2025"]["permitted"]))} and {N(ms(pk["census"]["2025"]))}. Of the {N(ms(pk["doh_2025"]["permitted"]))}, 137 are in one building on the city&#8217;s form. The Census lists one of 135 homes there in March 2026, probably the same one. In Middletown the two counts were {N(mt["doh_2024"]["permitted_total"] - mt["census"]["2024"]["total"])} homes apart in 2024.</p>')
    b.append(f'<p>In earlier years the two counts were much closer in both places: never more than {pk_max} homes apart in Pawtucket from 2018 through 2023, and equal every year in Middletown. That is not two counts agreeing. The State&#8217;s figures for those years come from HousingWorks RI, which by its own notes used the Census figure unless it marked a town &#8220;Municipally reported.&#8221; Pawtucket is marked only for 2019, and Middletown never.</p>')
    b.append('<p>The two surveys do not say how much of the gap is conversions, how much is timing and how much is homes one count missed. Pawtucket said on Nov. 3, 2026, that it keeps no copies of its reports to the Census or the State.</p>')
    b.append('<div class="tablewrap"><table><tr><th>City or town</th><th class="n">2024, State</th><th class="n">2024, Census</th><th class="n">2025, State</th><th class="n">2025, Census</th></tr>')
    for t in mgap:
        b.append(f'<tr><td>{e(t["town"])}</td><td class="n">{N(t["doh_2024"]["permitted_multi"])}</td><td class="n">{N(ms(t["census"]["2024"]))}</td><td class="n">{N(ms(t["doh_2025"]["permitted"]))}</td><td class="n">{N(ms(t["census"]["2025"]))}</td></tr>')
    b.append('</table></div>')
    b.append('<p class="cite">Homes permitted in buildings of two or more homes, the ten towns with the largest 2025 difference between the State and the Census. State 2025: RI Executive Office of Housing, 2025 Integrated Housing Report, Figure 2.1 (two-family, three-or-four-family and five-or-more columns). State 2024: RI Department of Housing, 2024 Integrated Housing Report, Figure 2.3, the multifamily column. Census: Building Permits Survey annual place files, 2024 and 2025, buildings of two or more homes. Narragansett (15) and New Shoreham (12) appear in the State&#8217;s table with a building count and a total but no units; they are counted here as single-family houses. Town survey forms for 2025: released by the State on Oct. 16, 2026. Bristol mill: <a href="https://web.archive.org/web/20250529220609/https://www.crmc.ri.gov/applicationnotices/2023-02-061.pdf">Coastal Resources Management Council notice 2023-02-061</a>. Walker Lofts: <a href="https://pbn.com/124-unit-housing-project-breaks-ground-in-lincoln/">Providence Business News</a>, Oct. 21, 2025, which gives 124 homes. What the Census leaves out: <a href="https://census.gov/construction/pdf/bps_classification_faqs.pdf">its guide for permit offices</a>. Every town: <a href="data/two-counts-by-town.csv">two-counts-by-town.csv</a>.</p>')

    b = part("howstate")
    b.append('<h2>How the State counts what got built</h2>')
    b.append(f'<p>A permit is not a home. For 2025 the State counts homes finished by asking each city and town how many certificates of occupancy it issued, the document that lets people move in. Providence reported {N(co25["total"])}: {N(co25["u1"])} single-family houses, {N(co25["u2"])} homes in two-family buildings, {N(co25["u34"])} in buildings of three or four, and {N(co25["u5"])} in buildings of five or more. Statewide the count is {N(sw25["certificates_of_occupancy"]["total"])}. The report says the State had not tracked this before, &#8220;so there is no historical data available for comparison.&#8221;</p>')
    b.append(f'<p>The 2024 report used a formula instead. For single-family houses it took the year before&#8217;s permits and multiplied by 0.66, the share of New England single-family permits that become houses within a year in a national Census survey. For apartments it counted certificates of occupancy, but only for developments with affordable units, and said the method &#8220;does not capture the full set of multifamily completions in the state.&#8221; For Providence in 2024 that gave {N(pd["completed_single_est"])} houses and {N(pd["completed_multi_cos"])} apartments, {N(pd["completed_total"])} in all; the {N(pd["completed_multi_cos"])} apartments were four affordable developments: Copley Chambers II and III (124), Joseph Caffey Apartments (39), Portland Homes (5) and one unit at 1192 Westminster St. The two years are not comparable.</p>')
    b.append('<p class="cite">RI Executive Office of Housing, 2025 Integrated Housing Report (Apr. 15, 2026), pp. 15&#8211;20, Figures 2.1, 2.3 and 2.4. RI Department of Housing, 2024 Integrated Housing Report (Apr. 15, 2025), pp. 5, 16 and 19&#8211;20, Figures 2.1 and 2.4.</p>')

    CY = C9["size_2025"]; LC, SC, LP = CY["list_certificates"], CY["state_certificates"], CY["list_permits"]
    a26, a25 = Y9["2026"], Y9["2025"]; big9 = C9["large"]; tx = C9["large_by_tax"]; kd = C9["large_by_kind"]
    fl9 = next(x for x in big9 if x["address"] == "220 Blackstone St"); td9 = next(x for x in big9 if "Tandem" in x["address"]); tot9 = sum(x["homes"] for x in big9)
    assert a26["certificates"] > max(Y9[y]["certificates"] for y in ("2023", "2024", "2025")) and a26["certificates"] > co25["total"]
    assert (LC["one"], LC["two"], LC["three_four"], LC["five_plus"]) and sum(LC.values()) == a25["certificates"] and sum(SC.values()) == co25["total"]
    b = part("finished")
    b.append('<h2 id="finished">Homes finished, year by year</h2>')
    b.append(f'<p>More homes in Providence got certificates of occupancy from January through Oct. 1, 2026, than in all of 2025. The City&#8217;s list has {N(a26["certificates"])}, against {N(a25["certificates"])} for 2025; the State&#8217;s count for 2025 is {N(co25["total"])}. The list begins in July 2022, so 2023, 2024 and 2025 are the only full years to compare, and 2026 is ahead of each. The City reported a similar rise in August 2026, by fiscal year: {C9["fy"]["2026"][1]} homes in the year that ended June 30, 2026, after {C9["fy"]["2025"][1]} the year before.</p>')
    b.append('<div class="tablewrap"><table><tr><th>Year</th><th class="n">Homes added by permits</th><th class="n">Homes with certificates</th><th class="n">In new buildings</th><th class="n">In existing buildings</th></tr>')
    for y, lab in (("2023", "2023"), ("2024", "2024"), ("2025", "2025"), ("2026", "2026, to Oct. 1")):
        v = Y9[y]; assert v["new"] + v["converted"] == v["certificates"]
        b.append(f'<tr><td>{lab}</td><td class="n">{N(v["permits"])}</td><td class="n">{N(v["certificates"])}</td><td class="n">{N(v["new"])}</td><td class="n">{N(v["converted"])}</td></tr>')
    b.append('</table></div>')
    b.append(f'<p class="cite">City of Providence, lists of permits and certificates of occupancy that added homes, July 2022 to Oct. 1, 2026, sent Nov. 9, 2026. The 657 homes permitted in 2026 include 4 on Oct. 1; January through September is 653. The certificate list includes four State-permitted buildings in the I-195 District; the permit list includes none. Certificates can be temporary: {C9["temporary_only_2026"]} of the 2026 homes had only a temporary one by early October. Dormitories are not on the list; three that got certificates in 2023 have {C9["missing"]["dormitory_suites_2023_not_counted"]} units in the City&#8217;s October release, enough to put 2023 ahead if they were counted. One date is changed here: the list gives 125 Clifford St., 249 homes, as Jan. 3, 2026, but places it between December 2022 and January 2023, and the State <a href="https://governor.ri.gov/press-releases/governor-mckee-cuts-ribbon-new-development-providence-innovation-and-design-district">announced the building&#8217;s ribbon cutting</a> on Nov. 2, 2022. The City&#8217;s FY2026 housing report adds 309 I-195 homes to the year that ended June 30, 2023, which matches this building and one of 60 homes, so it is counted under 2023 here. The City has not been asked about the date. Left as listed, 228 Broad St. has 2 homes in 2024; its permit has 80. With that and smaller errors fixed, and certificates found in the City&#8217;s October release added, the totals are {", ".join(N(Y9[y]["corrected"]) for y in ("2023", "2024", "2025"))} and {N(a26["corrected"])}. Fiscal years: <a href="https://www.providenceri.gov/wp-content/uploads/2026/08/FY2026-Housing-Report-c.pdf">FY2026 Housing Progress Report</a>, page 8, with I-195 buildings. Yearly figures: <a href="data/city-lists-nov-2026.json">city-lists-nov-2026.json</a>.</p>')
    b.append(f'<p>Most of the 2026 homes, {N(a26["new"])} of {N(a26["certificates"])}, are in new buildings. The other {N(a26["converted"])} were made in buildings that already stood, among them a church, a downtown office building and a former rabbinical college. The lead over 2025 depends on one project: The Flynn, {fl9["homes"]} affordable apartments at 220 Blackstone St. Without it, 2026 would be behind.</p>')
    b.append(f'<p>The {len(big9)} buildings with five or more homes hold {tot9} of them. By the 2026 tax roll, {tx["tax stabilization agreement"]} of those are on lots with tax stabilization agreements and {tx["full rate"]} on lots at the full rate. Of the full-rate homes, {fl9["homes"] + td9["homes"]} are in two buildings with affordable apartments, The Flynn and Tandem. The roll shows both as they stood on Dec. 31, 2025, before they had certificates, so their tax status may change.</p>')
    b.append('<div class="tablewrap"><table><tr><th>Address</th><th class="n">Homes</th><th>New or converted</th><th>Certificate, 2026</th><th>Taxed under, 2026 roll</th></tr>')
    MO = ["Jan.", "Feb.", "March", "April", "May", "June", "July", "Aug.", "Sept.", "Oct."]
    for x in big9:
        b.append(f'<tr><td>{e(x["address"])}</td><td class="n">{x["homes"]}</td><td>{"new" if x["kind"] == "new" else "converted"}</td><td>{MO[int(x["certificate"][5:7]) - 1]} {int(x["certificate"][8:])}{", temporary" if x["certificate_type"] == "temporary" else ""}</td><td>{e(x["tax_2026_roll"])}</td></tr>')
    b.append('</table></div>')
    b.append('<p class="cite">Buildings of five or more homes with certificates from January through Oct. 1, 2026. &#8220;Converted&#8221; includes floors added to an existing building. The City lists Tandem at 55 George M. Cohan Blvd. and 48 Murray St. is on the tax roll as 50 Murray St. That 220 Blackstone St. is affordable: <a href="https://www.rihousing.com/sfrf-development-the-flynn-providence/">RIHousing, The Flynn</a>. The table: <a href="data/large-certificates-2026.csv">large-certificates-2026.csv</a>.</p>')
    P25 = p25; assert (P25["u5"], C9["buildings_5plus_2025"]) == (LP["five_plus"], 19)
    b.append('<h3>The City&#8217;s lists and the State&#8217;s 2025 count</h3>')
    b.append(f'<p>The City&#8217;s permit list accounts for nearly all of the {N(P25["total"])} homes in the State&#8217;s count for 2025. It adds to {N(sum(LP.values()))}, and, like the State&#8217;s count, it has 19 projects of five or more homes, {LP["five_plus"]} homes in all. For certificates the list has {N(sum(LC.values()))} homes and the State {N(co25["total"])}. The gap is in buildings of five or more, where the State has {SC["five_plus"] - LC["five_plus"]} more homes, and the two sources do not explain it.</p>')
    b.append('<div class="tablewrap"><table><tr><th>Homes in the project</th><th class="n">Permits, City list</th><th class="n">Permits, State</th><th class="n">Certificates, City list</th><th class="n">Certificates, State</th></tr>')
    for k, u, lab in (("one", "u1", "One"), ("two", "u2", "Two"), ("three_four", "u34", "Three or four"), ("five_plus", "u5", "Five or more")):
        b.append(f'<tr><td>{lab}</td><td class="n">{LP[k]}</td><td class="n">{P25[u]}</td><td class="n">{LC[k]}</td><td class="n">{SC[k]}</td></tr>')
    b.append(f'<tr class="total"><td>All, 2025</td><td class="n">{sum(LP.values())}</td><td class="n">{P25["total"]}</td><td class="n">{sum(LC.values())}</td><td class="n">{co25["total"]}</td></tr></table></div>')
    b.append('<p class="cite">City lists as above, grouped by the homes each permit or certificate added. State: 2025 Integrated Housing Report, Figures 2.1 and 2.4, by the size of the building, so an apartment added to a two-family house can fall in a different row.</p>')

    BY = st["two_counts_by_year"]
    ss = pv["state_survey"]
    stv = lambda y: p25["total"] if y == 2025 else (pd["permitted_total"] if y == 2024 else ss[str(y)]["net_of_adu"]) if (y == 2024 or str(y) in ss) else None
    gap_all = sum(v["state"] - v["census"] for v in BY.values())
    gap_pv = sum(v["providence_state"] - v["providence_census"] for v in BY.values())
    pc7 = sum(v["providence_census"] for v in BY.values()); ps7 = sum(v["providence_state"] for v in BY.values())
    b = part("told")
    b.append('<h2>What Providence told the Census and the State</h2>')
    b.append(f'<p>Both surveys get their numbers from the City. From 2018 through 2025, Providence&#8217;s reports to the Census add to {N(pc7)} homes and the State&#8217;s figures for it add to {N(ps7)}. The two match only in 2022, when the State&#8217;s figure is not marked as reported by the City and appears to be the Census&#8217;s own. In 2018 the City reported 1 new home to the Census, and the State&#8217;s figure is {N(stv(2018))}; its own published permit records for that year add to {N(city["2018"])}, without a six-story apartment building at 78 Fountain St. whose permit gives no number of homes. In 2023 it reported 5 to the Census, with all 12 months filed, and the State&#8217;s figure, marked as reported by the City, is {N(stv(2023))}. In 2017, a year it reported 4 homes to the Census, its permit records include a 15-story, 202-apartment building at 169 Canal St. The City said on Oct. 13, 2026, that the building was an I-195 development and its certificate of occupancy was &#8220;not issued or reported at municipal level.&#8221; The City&#8217;s permit file does list a building permit for it, No. 77177, issued June 12, 2017.</p>')
    b.append('<div class="tablewrap"><table><tr><th>Year</th><th class="n">To the Census</th><th class="n">To the State</th><th class="n">City permit records</th><th class="n">Built, by the assessor</th></tr>')
    for y in range(2010, 2026):
        cy = pv["census"].get(str(y), {}).get("total"); sy = stv(y) if 2018 <= y <= 2025 else None
        b.append(f'<tr><td>{y}</td><td class="n">{N(cy) if cy is not None else "–"}</td><td class="n">{N(sy) if sy is not None else "–"}</td><td class="n">{N(city[str(y)]) if str(y) in city else "–"}</td><td class="n">{N(built[str(y)]["units"]) if str(y) in built else "–"}</td></tr>')
    b.append('</table></div>')
    b.append('<p class="cite">To the Census: Building Permits Survey, Providence, units authorized. To the State: HousingWorks RI Housing Fact Books 2019&#8211;2024 (each reports the year before; the State&#8217;s survey was run by HousingWorks RI until the Department of Housing took it over, and used the Census figure where a town is not marked &#8220;Municipally reported&#8221;; Providence is not marked for 2018, though its figure is not the Census&#8217;s, or for 2022), not counting accessory dwelling units, for 2024 the Department of Housing&#8217;s 2024 report, Figure 2.3, and for 2025 the Executive Office of Housing&#8217;s 2025 report, Figure 2.1. City permit records: Department of Inspections and Standards permits, 2009&#8211;2019 (data.providenceri.gov), building permits for new buildings with homes; homes counted from each permit&#8217;s class and description. Not counted: homes made inside existing buildings, renewals, foundation-only permits, applications with no permit issued by January 2020, and a second permit for the same building or project. '
             f'Two years are low because a big building&#8217;s permit gives no number of homes: 2016, 44 Hospital St., where the assessor lists {ASSR["44 Hospital St"]}, and 2018, 78 Fountain St., where the assessor lists {ASSR["78 Fountain St"]}. '
             'Every permit, with how its homes were counted: <a href="data/permits-new-housing-2009-2019.csv">permits-new-housing-2009-2019.csv</a>; names and telephone numbers in the descriptions are left out, marked [...]. Built: see above. The City stopped publishing permits after 2019.</p>')
    b.append(f'<p>More than half of the statewide difference between the two surveys since 2018 is Providence, though {BY["2025"]["providence_share_of_gap"]:.0%} in 2025. Over the eight years the State&#8217;s count runs {N(gap_all)} homes above the Census count for Rhode Island as a whole; {N(gap_pv)} of those, {gap_pv/gap_all:.0%}, are in Providence. That share is partly built in: before 2024, where a town&#8217;s State figure is the Census&#8217;s own, it can show no gap.</p>')
    b.append('<div class="tablewrap"><table><tr><th>Year</th><th class="n">Rhode Island, Census</th><th class="n">Rhode Island, State</th><th class="n">Towns where the two agree</th><th class="n">Providence&#8217;s share of the gap</th></tr>')
    for y, v in BY.items():
        sh = "–" if v["providence_share_of_gap"] is None else f'{v["providence_share_of_gap"]:.0%}'
        b.append(f'<tr><td>{y}</td><td class="n">{N(v["census"])}</td><td class="n">{N(v["state"])}</td><td class="n">{v["match"]} of 39</td><td class="n">{sh}</td></tr>')
    b.append(f'<tr class="total"><td>2018&#8211;2025</td><td class="n">{N(sum(v["census"] for v in BY.values()))}</td><td class="n">{N(sum(v["state"] for v in BY.values()))}</td><td class="n"></td><td class="n">{gap_pv/gap_all:.0%}</td></tr></table></div>')
    b.append('<p class="cite">Same sources, summed over all 39 cities and towns. A share above 100 percent means other towns&#8217; differences ran the other way. Before 2024 most of the agreeing towns are ones where the State&#8217;s figure is the Census&#8217;s own. Every town and year, both counts: <a href="data/statewide.json">statewide.json</a> and <a href="data/state-survey-permits.csv">state-survey-permits.csv</a>.</p>')

    b = part("parcels")
    b.append('<h2>What got built, parcel by parcel</h2>')
    R = bs["by_regime"]; tsa = R.get("tax stabilization agreement", {"parcels": 0, "units": 0})
    big = [x for x in bs["largest"] if x["kind"] != "student housing"]
    big_units = sum(x["units"] for x in big); big_tsa = sum(x["units"] for x in big if x["levy_code_2026"] == "TSA")
    b.append(f'<p>The Tax Assessor records the year each building went up and how many homes it holds. By that record, {N(bs["units"])} homes in Providence are in buildings put up from 2010 through 2023, on {N(bs["parcels"])} parcels. That includes {N(bs["student_units"])} the assessor records in student housing; it leaves out {len(bs["lodging_set_aside"])} hotel parcels. {N(tsa["units"])} of the homes, {tsa["units"]/bs["units"]:.0%}, sit on {tsa["parcels"]} parcels under tax stabilization agreements, by the 2026 tax roll. In the {len(big)} new buildings with 20 or more homes, not counting student housing, {N(big_tsa)} of {N(big_units)} homes, {big_tsa/big_units:.0%}, are on parcels with an agreement.</p>')
    b.append('<div class="tablewrap"><table><tr><th>Address</th><th class="n">Built</th><th class="n">Homes</th><th>Taxed under</th></tr>')
    # shown other than as the files print them: the auditor puts lot 29-554 on West Fountain Street, not downtown's Fountain Street
    SHOWN = {"466 Fountain St": "466 West Fountain St", "40 TOCKWOTTEN St": "40 Tockwotten St"}
    ENDED = {"225 Waterman Ave": "full rate; its agreement&#8217;s last year was 2025, by the City&#8217;s auditor"}
    left = {x["address"] for x in bs["largest"] if x["levy_code"] == "TSA" and x["levy_code_2026"] != "TSA"}
    assert left == set(ENDED), f"housing.py: agreements gone from the 2026 roll: {left}"
    for x in bs["largest"]:
        reg = "student housing, exempt" if x["kind"] == "student housing" else x["regime_2026"]
        b.append(f'<tr><td>{e(SHOWN.get(x["address"], x["address"]))}</td><td class="n">{x["year_built"]}</td><td class="n">{x["units"]}</td><td>{ENDED.get(x["address"]) or e(reg)}</td></tr>')
    b.append('</table></div>')
    b.append('<p class="cite">City of Providence assessor&#8217;s parcel extract, provided Sept. 10, 2026. Its values are the 2025 tax roll&#8217;s and its newest year built is 2023; joined by parcel to the City&#8217;s tax rolls. Tax status is as of the 2026 roll. The assessor&#8217;s office cautions that year built is the least reliable field it keeps. A building converted to apartments keeps its original year and does not appear here, and a parcel renumbered after its permit was issued may not match. Every parcel: <a href="data/built-since-2010.csv">built-since-2010.csv</a>. Owners who are private individuals are left out of this file. Tax agreements: <a href="../off-the-roll/">Off the Roll</a>.</p>')

    LG = list(csv.DictReader(open(H / "large-since-2024.csv"))); hs = lambda k: sum(int(x["homes"]) for x in LG if (x["levy_2026"] if x["levy_2026"] in ("8LAW", "TSA") else "full") == k)
    lt = hs("8LAW") + hs("TSA") + hs("full"); old8 = sum(x["units"] for x in big if x["levy_code_2026"] == "8LAW")
    b.append(f'<p>The assessor&#8217;s list stops at 2023. Since then the 8% affordable-housing law has covered more of the large new buildings and agreements fewer. From January 2024 through Oct. 1, 2026, {len(LG)} new buildings of 20 or more homes on City permits got a first certificate, {lt} homes in all. By the 2026 roll, {hs("8LAW")} of the homes, {hs("8LAW")/lt:.0%}, are under the 8% law, against {old8/big_units:.0%} in the buildings above, and {hs("TSA")}, {hs("TSA")/lt:.0%}, are under agreements, against {big_tsa/big_units:.0%}. The other {hs("full")} are at the full rate, {fl9["homes"]} of them at The Flynn. The table: <a href="data/large-since-2024.csv">large-since-2024.csv</a>.</p>')

    b = part("asked")
    b.append('<h2>Asked and answered</h2><ul class="open">'
             '<li>Which count the State will use to judge the Housing 2030 goals. The Executive Office of Housing, Oct. 5, 2026: &#8220;EOH will use housing permit data collected directly from municipalities to measure progress toward the 15,000-unit Housing 2030 goal.&#8221; That is an answer to this site; as of Dec. 23, 2026, the State has not been found to say it in a public document. The plan: <a href="https://housing.ri.gov/media/3406/download">Housing 2030</a>, December 2025, page 34.</li>'
             f'<li>Where the State&#8217;s 2025 figures come from for the {len(inc25)} towns that had not completed its survey. The Executive Office of Housing, Oct. 5, 2026: &#8220;Those five municipalities had responded to the permit and certificate of occupancy questions. While they had not completed the other portions of the broader data request by the time of publication, their permit and CO data were included in the statewide totals.&#8221;</li>'
             '<li>Why the State&#8217;s count runs above the Census count. The Executive Office of Housing, Oct. 5, 2026: the Census survey &#8220;does not capture conversions and relies on a sampling of municipal survey responses and then imputes data from those survey responses,&#8221; and &#8220;the difference between the figures reflects, in large part, the different methodologies used to collect the data.&#8221; Asked how much of the difference is conversions: &#8220;We do not have an estimate for how much might have come from conversions, so I recommend asking Providence for that number.&#8221;</li>'
             '<li>Why the City&#8217;s Census reports run below its answers to the State. The City of Providence (press secretary Carl Grondin), Oct. 8, 2026: the City&#8217;s Department of Inspections &amp; Standards prepares the Census reports, and the Census survey &#8220;tracks only new, ground-up structures, and does not capture when existing structures are modified (such as through adaptive reuse or attached ADUs). Much of Providence&#8217;s development activity involves adaptive reuse or expansion/modification of existing structures.&#8221; The City uses its e-permitting data for the State survey and says it has improved its permitting practices since the Smiley administration took office; &#8220;Historical data therefore undercounts unit production.&#8221; I-195 District parcels are permitted by the Rhode Island State Building Office, &#8220;requiring a manual adjustment to the Census and State surveys. That adjustment was not reflected in reporting prior to 2026.&#8221; On the goals: &#8220;Providence is tracking ahead of its goals and is on pace to exceed them a year ahead of schedule if development trends continue.&#8221; The City gave no count of conversions.</li>'
             '<li>Whether the I-195 District&#8217;s missing permits will be added to earlier years. The City, Oct. 13, 2026: &#8220;First state survey period was for 2025. Executive Office of Housing staff were alerted April 2026 (at time of survey) and will determine how to best capture on future surveys.&#8221; The State&#8217;s own 2024 report gives 622 homes permitted in Providence for 2024.</li>'
             '<li>Copies of the City&#8217;s reports to the Census and the State for earlier years. The City, closing a records request on Oct. 19, 2026 (26-2594): its Census answers &#8220;are not saved,&#8221; because the form is filled in from whatever the permit system shows that day. On the State&#8217;s surveys, it said it believes none were conducted in the years requested, and that if they were, it does not have its responses. The State figures on this page for those years are the ones HousingWorks RI and the State published.</li>'
             f'<li>Which permits and certificates added homes. The City sent both lists on Nov. 9, 2026, from July 2022 to Oct. 1, 2026, saying they were &#8220;prepared for other reporting purposes&#8221; and show permits and certificates &#8220;that created net new residential units.&#8221; They give an address and a number of homes for each. What they show is <a href="#finished">above</a>.</li></ul>')
    b.append('<h2>Not yet on the record</h2><ul class="open">'
             '<li>What Pawtucket reported to the Census for 2023 through 2025, and a list of its certificates of occupancy since 2018. The city said on Nov. 3, 2026, that it has no copies of the reports and no such list. It sent its permits, and the State released the city&#8217;s survey answers for 2024 and 2025.</li>'
             '<li>A parcel number for each Providence permit since 2020, and a full count of the homes each one added before July 2022. The City released its permits, December 2016 to October 2026, on Oct. 8, 2026 (records request 26-2319). They are listed by address, and the City&#8217;s field for homes added is mostly blank before 2024.</li>'
             f'<li>Certificates of occupancy for 2020 and 2021. The same release lists 983 the City issued from 2021 to October 2026, by address and date, but only three before 2022, against 200 or more a year since 2023. No yearly count of finished homes was found for the years before 2023.</li>'
             f'<li>Which buildings make up the {N(co25["total"])} homes with certificates that the City reported to the State for 2025. The City&#8217;s Nov. 9 list has {N(a25["certificates"])}.</li>'
             f'<li>How the State&#8217;s count for 2023 reached {N(stv(2023))}. The City&#8217;s list has permits for {N(Y9["2023"]["permits"])} homes that year, not counting the I-195 District.</li>'
             f'<li>Why the City&#8217;s Census reports for 2025 add to {N(c25["total"])}. The City&#8217;s Oct. 8, 2026, answer is above; I asked the City again on Dec. 23, 2026.</li></ul>')
    b = part("data")
    b.append('<h2>Data</h2><p>' + " · ".join(f'<a href="data/{f}">{f}</a>' for f in FILES) + '</p><p>The pace files use the Census count, which is low for Providence.</p>')
    b.append(CORR_FOOT.replace('newest first.</p>', 'newest first. The notices of Dec. 23 and earlier are as they were written, when they stood at the top of the page; where one says &#8220;below,&#8221; the passage is now above.</p>') + '</main>')
    assert list(P) and set(P) == set(ORDER), set(ORDER) ^ set(P)
    b = [x for name in ORDER for x in P[name]]

    (SITE / "housing/data").mkdir(parents=True, exist_ok=True)
    (SITE / "housing/index.html").write_text(page("Housing — Providence, on the record",
        "How many homes Providence permits and builds, by three government counts that disagree, and what the State's Housing 2030 goal asks.",
        "../", "".join(b), "housing/").replace("Corrections go at the top of the page they correct, dated.",      # here the notices stand at the foot; the words are branch site-five's
        "Every correction is dated and kept in full on the page it corrects, with a dated line near the top."))
    for f in FILES:
        shutil.copy(H / f, SITE / "housing/data" / f)
    public_text.check(SITE / "housing/data")
    return dict(goal=pv["goal_2026_2030"], doh=p25["total"], census=c25["total"])
