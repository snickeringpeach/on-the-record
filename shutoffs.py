"""Shutoffs in Rhode Island, from Rhode Island Energy's monthly reports. HELD on branch shutoffs-page-2 (x-shutoffs-page, then x-shutoffs-fix, Dec 24 2026).
The numbers were read on the page images in ../plan/cold65/shutoffs-cold/READ.md; the order, the winter rule, the phone numbers and the news story
were read directly, listed in ../plan/cold65/shutoffs-fix/NEXT.md. Counts are shutoffs on residential accounts, never households. Electric and gas
are never added. No cause is given in the site's own voice. Called from build.py: shutoffs.render(page, SITE)."""

TITLE = "Electric shutoffs in Rhode Island nearly doubled — Providence, on the record"
DESC = "Rhode Island Energy reported 21,448 residential electric shutoffs for nonpayment from May through October 2026, up from 11,011 in the same months of 2025, which followed nine months with none."
DATE = "DEC. 24, 2026"      # publish.sh changes this to the day it runs

# monthly cells, May to October (docket 4770, row 24)
E25, E26 = (1662, 1294, 807, 1765, 3003, 2480), (2210, 3458, 3283, 4151, 4089, 4257)
G25, G26 = (547, 804, 535, 1142, 1373, 1249), (544, 1511, 1542, 1192, 1417, 679)
# year: electric, gas, what a reader has to know about that year
YEARS = [(2020, 0, 0, "COVID: shutoffs halted by state order"), (2021, 6833, 2401, "None in May or June"), (2022, 8004, 4790, ""), (2023, 9018, 5861, ""),
         (2024, 5415, 4082, "May to July only; none from August"), (2025, sum(E25), sum(G25), ""), (2026, sum(E26), sum(G26), "")]
BACK = {"e25": 8407, "e26": 14687, "g25": 2798, "g26": 1859}      # row 26, restored within 7 days
# the sentences below rest on these; the build stops if a new figure breaks one
assert (sum(E25), sum(E26), sum(G25), sum(G26)) == (11011, 21448, 5650, 6885)
assert [round(100 * a / b) for a, b in ((BACK["e26"], sum(E26)), (BACK["g26"], sum(G26)), (BACK["e25"], sum(E25)), (BACK["g25"], sum(G25)))] == [68, 27, 76, 50]
# August to October alone, months with shutoffs in both years and none of the restart's first three
LATE = [sum(m[3:]) for m in (E25, E26, G25, G26)]
assert LATE == [7248, 12497, 3764, 3288] and round(100 * (LATE[1] / LATE[0] - 1)) == 72
RATE = 100 * sum(E26) / 452383      # the company's average residential customers in 2024, EIA-112; ../plan/cold65/shutoffs-states and shutoffs-lowincome
assert round(RATE, 1) == 4.7
assert 1.9 < sum(E26) / sum(E25) < 2, "no longer nearly doubled"

# ---- FRONT CARD, in build.py's items since Dec 24 2026 (Liam's yes).
CARD = ("shutoffs/", "ENERGY · NEW", "Electric shutoffs in Rhode Island nearly doubled",
        "Rhode Island Energy reported 21,448 from May through October 2026, up from 11,011 a year earlier, right after nine months with none. What the filings leave out, and whom to call.")

DOCS = "https://ripuc.ri.gov/sites/g/files/xkgbur841/files/"
NOV26 = DOCS + "2026-12/4770-Low-Income%20Monthly%20Report%20-%20November%202026%20-%20PUC%2012-17-2026.pdf"
ORDER = DOCS + "2025-10/RI%20Energy%20Docket%20No.%2025-21-GE%20Ord25525%20Ext%26COVID-19%20PP%209-30-25.pdf"
OLD = "https://ripuc.ri.gov/eventsactions/docket/4770-Low-Income%20Monthly%20Report%20"
# each report carries 13 months; together they cover March 2020 on
REPORTS = [("Oct. and Nov. 2025", DOCS + "2026-01/4770%20-%20Low-Income%20Monthly%20Report%20-%20Oct%20and%20Nov%202025%20-%20PUC%2012-30-2025.pdf"),
           ("Feb. 2025", DOCS + "2025-04/4770-Low-Income%20Monthly%20Report%20December%202024%20through%20February%202025-%20PUC%203-27-25.pdf"),
           ("Dec. 2023", DOCS + "2024-01/4770-RIE-LIMonthly-Dec2023.pdf"),
           ("April 2023", DOCS + "2023-06/4770-LI%20Monthly%20Report%20April%202023-PUC%205-26-23.pdf"),
           ("Nov. 2021", OLD + "Nov.%202021%20(PUC%2012-21-21).pdf"), ("March 2021", OLD + "(Mar.%202021)%20(PUC%204-26-2021).pdf")]
EIA = "https://www.eia.gov/analysis/requests/residential/utility/"
RULE = "https://rules.sos.ri.gov/regulations/Part/810-10-00-1"
OSM = "https://www.oceanstatemedia.org/economy/2026-07-27/power-to-the-people-electricity-cut-offs-spike-in-rhode-island"

ELEC, GAS = "var(--harbor)", "#c2500a"      # the two colors of the bus map

def chart():
    top = max(e for _, e, _, _ in YEARS)
    bar = lambda n, c: (f'<div style="display:flex;align-items:center;gap:6px;height:18px"><span style="flex:none;width:calc((100% - 56px)*{n/top:.4f});height:12px;background:{c}"></span>'
                        f'<span style="font:500 13px/18px var(--sans)">{n:,}</span></div>')
    key = lambda c, t: f'<span style="white-space:nowrap;margin-right:16px"><span style="display:inline-block;width:12px;height:12px;background:{c};vertical-align:-1px"></span> {t}</span>'
    rows = "".join('<div style="display:grid;grid-template-columns:44px minmax(0,1fr);gap:0 8px;padding:7px 0;border-top:1px solid var(--rule)">'
                   f'<div style="font:700 14px/18px var(--sans)">{y}</div><div>{bar(e, ELEC)}{bar(g, GAS)}'
                   + (f'<div style="font:500 13px/18px var(--sans);color:var(--muted)">{note}</div>' if note else "") + '</div></div>' for y, e, g, note in YEARS)
    return ('<figure style="margin:24px 0"><figcaption style="font:600 16px/22px var(--sans);margin:0 0 6px">Residential shutoffs for nonpayment, May through October</figcaption>'
            f'<div style="font:500 13px/20px var(--sans);margin:0 0 8px">{key(ELEC, "Electric")}{key(GAS, "Gas")}</div>{rows}</figure>')

def main():
    b = [f'<main><div class="dateline">RHODE ISLAND · {DATE}</div>',
         '<h1>Electric Shutoffs in Rhode Island Nearly Doubled</h1>',
         '<p class="byline">By Liam Freaney · from Rhode Island Energy&#8217;s monthly reports to the state</p>',
         '<p>Rhode Island Energy shut off residential electric service for nonpayment 21,448 times from May through October 2026, up from 11,011 in the same months of 2025. Gas shutoffs rose from 5,650 to 6,885.</p>',
         f'<p>That is about {RATE:.1f} electric shutoffs for every 100 residential customers. In the same six months of 2024, the latest <a href="{EIA}">federal figures</a> I found, the national rate was 4.9 and the middle state&#8217;s was 3.4.</p>',
         f'<p>2025 is an unusual year to compare with. The company&#8217;s reports show no shutoffs from August 2024 through April 2025, so May 2025 was a restart. From August through October alone, electric shutoffs rose 72 percent, from {LATE[0]:,} to {LATE[1]:,}. Gas shutoffs fell in those three months, from {LATE[2]:,} to {LATE[3]:,}.</p>',
         '<p>These are shutoffs, not households, and one account can be counted more than once. On accounts listed as low-income, electric shutoffs went from 554 to 2,645. But 2025 is a weak base for that comparison: from July through September the reports show only 31 of them, against 5,544 on all other accounts. In the same six months of 2023 there were 1,662. In 2026 there were about 8.6 shutoffs for every 100 low-income accounts, against 4.4 for every 100 others.</p>',
         chart(),
         '<p>2026 is also far above 2023, the last full season before that gap, when there were 9,018 electric shutoffs.</p>',
         '<h2>How many came back on</h2>',
         '<p>About 68 percent of the 2026 electric shutoffs were restored within seven days, and 27 percent of the gas shutoffs. In 2025 it was 76 and 50 percent. The reports don&#8217;t count service restored later.</p>',
         '<h2>What the filings don&#8217;t say</h2>',
         f'<p>The monthly reports don&#8217;t say why shutoffs rose, or why there were none for those nine months. In a <a href="{ORDER}">September 2025 order</a>, state regulators listed reasons the company gave for customers&#8217; growing unpaid bills. One was a &#8220;suspension of collections&#8221; during the changeover from National Grid&#8217;s systems to its own. The order gives no dates for it.</p>',
         '<p>The reports also don&#8217;t say why unpaid bills have fallen since. Electric accounts at least 30 days behind owed $114.9 million at the end of October 2026, down from $142.7 million a year earlier.</p>',
         f'<p><a href="{OSM}">Ocean State Media</a> reported the rise in July 2026. A company official gave it two reasons: the winter ban had ended, and so had pandemic-era protections. Under those, a customer could keep service by paying 10 percent of the balance and the rest over time. The September 2025 order ended that requirement on Dec. 31, 2025.</p>',
         '<h2>What you can do now</h2>',
         f'<p>From Nov. 1 through May 1, <a href="{RULE}">state rules</a> bar gas and electric shutoffs for nonpayment if you get unemployment benefits or federal heating aid (LIHEAP), if anyone at home is disabled or seriously ill, if every adult at home is 62 or older, or if you have a child under 2 and a financial hardship. The company needs proof.</p>',
         '<p>Anyone else can still be shut off in winter if more than $500 is overdue and that service is the main heat, or more than $200 if it isn&#8217;t.</p>',
         '<p>Call Rhode Island Energy at <a href="tel:+18557431101">855-743-1101</a>, weekdays 8 to 7 or Saturdays 9 to 5. Ask for a payment plan, and say if any of those protections fits you. If you&#8217;re protected and were shut off by mistake, the company has to restore service immediately.</p>',
         '<p>If you can&#8217;t reach an agreement, call the state Division of Public Utilities and Carriers at <a href="tel:+14017809700">401-780-9700</a> and ask for a review, before the date on your shutoff notice if you have one. Your service can&#8217;t be shut off while the review is pending.</p>',
         f'<p class="cite">Sources: Rhode Island Energy, Low-Income Monthly Reports, Public Utilities Commission docket 4770: <a href="{NOV26}">Nov. 2026</a>, {", ".join(f'<a href="{u}">{t}</a>' for t, u in REPORTS)}. Each covers 13 months. I haven&#8217;t read the reports for 2017 to 2019. '
         f'Commission <a href="{ORDER}">Order 25525</a>. Termination rules, <a href="{RULE}">810-RICR-10-00-1</a>, which also give the Division&#8217;s number. Company number: its <a href="https://rienergy.com/site/contact-us">contact page</a>. National and state rates: U.S. Energy Information Administration, <a href="{EIA}">Form EIA-112</a>, 2024; Rhode Island&#8217;s 2026 rate uses the company&#8217;s 2024 customer count.</p></main>']
    return "".join(b)

def render(page, SITE):
    (SITE / "shutoffs").mkdir(exist_ok=True)
    (SITE / "shutoffs" / "index.html").write_text(page(TITLE, DESC, "../", main(), "shutoffs/"))
