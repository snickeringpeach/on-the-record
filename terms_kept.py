"""Off the Roll, "Who kept the terms": the Internal Auditor's answers on conditions, fiscal 2026 beside fiscal 2025.
Every number is read from ../untaxed/terms-2026/tallies.json (built by build_compare.py there; how it was read: READ-LOG.md). (x-tsa-2026-terms; read cold by x-tsa-2026-terms-cold; published on Liam's yes, Dec 23 2026.)"""
import json, shutil, pathlib
import city_answers
HERE = pathlib.Path(__file__).parent
SRC = HERE.parent / "untaxed" / "terms-2026"
ROWS = [("annual_report", "Annual report filed with the City Clerk"), ("parks_fee", "Parks fee paid"), ("monitoring_fee", "Monitoring fee paid"),
        ("first_source", "First Source hiring agreement"), ("mbe_wbe", "Minority- and women-owned business participation"), ("apprenticeship", "Apprenticeship requirement")]
COLS = ["met", "not_met", "could_not_tell", "not_required"]


def render(src=SRC, saved="$89.3M", saved_n=55):
    t = json.load(open(src / "tallies.json")); a, b, n = t["fy2025"], t["fy2026"], t["n"]
    for y in (a, b):
        for k, _ in ROWS:                       # the page has no column for these: stop if one ever appears
            if y[k]["blank"] or y[k]["other"] or y[k]["unreadable"]: raise SystemExit(f"terms_kept: {k} has an answer with no column on the page")
    mv = t["moves"]; both_no = mv["annual_report"].get("not_met -> not_met", []); now = mv["annual_report"].get("not_met -> met", [])
    # the sentences below are written for exactly this result; a new count must stop the build, not change a sentence's meaning
    if not (b["annual_report"]["not_met"] == len(both_no) == 20 and now == ["11 Point Street"] and mv["first_source"].get("could_not_tell -> not_met") == ["180 GMC Blvd"]
            and mv["apprenticeship"].get("could_not_tell -> not_met") == ["180 GMC Blvd"] and "180 GMC Blvd" in both_no and a["apprenticeship"]["could_not_tell"] == n["fy2025"]
            and b["first_source"]["not_met"] == b["apprenticeship"]["not_met"] == 1):
        raise SystemExit("terms_kept: the tallies changed; rewrite the paragraph")
    o = ['<h3 style="font:600 20px/26px var(--serif);margin:28px 0 8px">Who kept the terms</h3>']
    o.append(f'<p>Each agreement comes with conditions: an annual report, fees, hiring rules. The Internal Auditor checks each agreement against them. For {b["annual_report"]["not_met"]} of the {n["fy2026"]} agreements in fiscal 2026, '
             f'the auditor reports that the owner did not file the required annual report. The same {len(both_no)} were marked not filed in fiscal 2025. One marked not filed then, 11 Point Street, is marked filed now. '
             + city_answers.REPORTS +
             f'The auditor could not say whether {b["first_source"]["could_not_tell"]} agreements had met the First Source hiring rule, or whether {b["mbe_wbe"]["could_not_tell"]} had met the rule on minority- and women-owned businesses. '
             f'In fiscal 2025 the auditor could not say whether any agreement had met the apprenticeship rule. In fiscal 2026 the answer is yes for {b["apprenticeship"]["met"]}. Each yes says apprenticeship was or is being monitored. '
             f'None says how many hours apprentices worked; the rule is 10 percent. The agreement at 180 George M. Cohan Boulevard is the only one marked no on First Source and the only one marked no on apprenticeship. '
             'The auditor recommends stronger language for collecting fees, with penalties or automatic repeal for owners who disregard what they owe. '
             f'The fiscal 2025 report put the owners&#8217; savings to date at {saved} across the {saved_n} agreements where it gave a figure.</p>')
    o.append('<div class="tablewrap"><table><tr><th>Condition</th><th>Fiscal year</th><th class="n">Met</th><th class="n">Not met</th><th class="n">Could not tell</th><th class="n">Not required</th></tr>')
    for k, lab in ROWS:
        for i, (y, d) in enumerate((("2026", b), ("2025", a))):
            o.append("<tr>" + (f'<td rowspan="2">{lab}</td>' if i == 0 else "") + f"<td>{y}</td>" + "".join(f'<td class="n">{d[k][c]}</td>' for c in COLS) + "</tr>")
    o.append(f'</table></div><p class="cite">City of Providence, Office of the Internal Auditor, Report on Tax Stabilization Agreements, fiscal 2025 ({n["fy2025"]} agreements) and '
             f'<a href="https://providenceri.iqm2.com/Citizens/Detail_LegiFile.aspx?ID=55548">fiscal 2026</a> ({n["fy2026"]}), Exhibit 1, one entry per agreement. The City posted the fiscal 2026 report twice on that page; these answers were read from the copy titled FY2026 TSA COMPLIANCE. The answers are the auditor&#8217;s. '
             'The fiscal 2026 report&#8217;s summary table says 66 agreements, but its rows add to 65, and 65 entries are for that year. Four more agreements, not yet on the fiscal 2026 tax levy, are left out. '
             f'{n["both"]} agreements are in both reports. Correction: for fiscal 2025 this table had shown First Source as 20 met and 45 could not tell, and apprenticeship as 1 not met and 65 could not tell. '
             'Our program had misread four answers. The report says 21 and 44, and 0 and 66. No answer to these six questions is blank in either report. '
             'Every agreement, both years: <a href="data/who-kept-the-terms.csv">who-kept-the-terms.csv</a>.</p>')
    return "\n".join(o)


def copy_data(dest):
    shutil.copy(SRC / "compare.csv", pathlib.Path(dest) / "who-kept-the-terms.csv")
