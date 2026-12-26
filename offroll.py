"""What Off the Roll, its two subpages and Coming up share: the corrections of Dec 23 2026 (x-otr-fix-money), the mall's one figure,
the published owner file, and check(), which stops the build if any of the corrected errors comes back.

Needs ../untaxed from Dec 23 2026 or later (tsa.py that counts each building once and names no unit owner; no-agreement.json).
With an older ../untaxed the build stops here, before site/ is touched. That is the point: the older files carry private names.
"""
import csv, json, pathlib
import owner_table
HERE = pathlib.Path(__file__).parent
U = HERE.parent / "untaxed" / "data"
# The day Off the Roll and its two subpages moved to the 2026 roll. One line: PUBLISH.sh sets it, here and on the three pages, to the day they go up.
MOVED = "2026-12-23"
import datetime as _dt
_d = _dt.date.fromisoformat(MOVED)
MOVED_TEXT = f"{_d:%b}. {_d.day}, {_d.year}".replace("May.", "May")
DATELINE = f"PROVIDENCE · UPDATED {MOVED_TEXT.upper()}"
OPEN = '<p class="cite" style="border-left:3px solid var(--record);padding-left:10px">Correction, Dec. 23, 2026: '
OPEN_MOVED = OPEN.replace("Dec. 23, 2026", f'<time datetime="{MOVED}">{MOVED_TEXT}</time>')      # the corrections that go up with the move
assert MOVED_TEXT in OPEN_MOVED and "<time" in OPEN_MOVED
def _no_corrections(t):
    """A page without its correction notes, which may quote what was wrong."""
    import re
    return re.sub(re.escape(OPEN.split("Correction, ")[0]) + "Correction, .*?</p>", "", t, flags=re.S)
LAW8 = "http://webserver.rilegislature.gov/Statutes/TITLE44/44-5/44-5-13.11.htm"
_UP = '<p class="cite" style="border-left:3px solid var(--ink);padding-left:10px">'
_MOVE = f'Update, <time datetime="{MOVED}">{MOVED_TEXT}</time>: This page moved today from the City&#8217;s 2025 tax roll to its 2026 roll. The 2025 figures are kept beside the new ones. '


def update(sub=False):
    """The plain notice at the top. A move to a new roll is an update; what was wrong is a correction, below it."""
    if sub: return _UP + _MOVE + ('Payments are set against the roll that bills the same fiscal year: fiscal 2026 payments against the 2025 roll. The 2026 roll bills fiscal 2027 and is shown with what is scheduled for that year. '
                                  'This page used to set fiscal 2025 payments against the 2025 roll; that result is in the notes.</p>')
    return _UP + _MOVE + 'Payments from colleges, hospitals and the mall are now set against the roll that bills the same fiscal year.</p>'


def correction_sort(s, g):
    """The published split of the fully exempt property sorted owners by words in their names; the hand-checked list gives another."""
    m = lambda x: f"${x/1e9:.2f} billion"
    d, was, now = s["fully_exempt"]["sides"], s["model"]["2025_as_published"]["regimes"][3], s["model"]["2025"]["regimes"][3]
    assert round(g["private"] / 1e7) != round(d["private"]["exempt_2025"] / 1e7)
    return (OPEN_MOVED + f'On the 2025 roll this page counted {m(g["private"])} of fully exempt property as private, because it sorted owners by words in their names. Sorted by a hand-checked list, the same roll has '
            f'{m(d["private"]["exempt_2025"])} private, {m(d["public"]["exempt_2025"])} public and {m(d["neither"]["exempt_2025"])} on neither side. '
            f'For the same reason the model&#8217;s row for churches, charities and private schools was −${was["homestead_saves"]:,} for the homeowner and −${was["rental2_5_saves"]:,} for the rental; it is −${now["homestead_saves"]:,} and −${now["rental2_5_saves"]:,}.</p>')


def noted(s, g, inc):
    """The two 2025 files that still hold figures corrected on Dec 23 2026: every figure as first published, under a note with the corrected ones."""
    d, now = s["fully_exempt"]["sides"], s["model"]["2025"]["regimes"][3]
    was = next(r for r in inc["regimes"] if r["regime"].startswith("Churches"))
    if (was["homestead_saves"], was["rental2_5_saves"]) != (389, 944) or not now["regime"].startswith("Churches"): stop("the churches row moved; read offroll.noted()")
    say = "Corrected Dec. 23, 2026. "
    return {"exempt-groups.json": {"note": say + "This file is as first published and sorts owners by words in their names. A hand-checked list sorts the same roll as under corrected; by type, see fully_exempt in roll-2026.json.",
                                   "corrected": {k: round(d[k]["exempt_2025"]) for k in ("private", "public", "neither")}, **g},
            "incidence.json": {"note": say + "The row for churches, charities, private schools, cemeteries and libraries is as first published and sorts owners by words in their names. Sorted by a hand-checked list, it is as under corrected.",
                               "corrected": now, **inc}}


def brown_scheduled():
    r = {x["fy"]: x["brown"] + x["brown_moa"] for x in json.load(open(U / "college-schedule.json"))["rows"]}
    if (round(r[2025], -5), round(r[2026], -5)) != (11_200_000, 11_300_000): stop("Brown's schedule moved")
    return f"${r[2025]:,} for fiscal 2025 and ${r[2026]:,} for fiscal 2026"


def worked_out(rows):
    """Of the agreements in the table marked worked out: which have their years printed in the signed agreement, by ../untaxed/ordinance-years."""
    by = {"A Loft": "191 Dorrance", "80 Smith Street Admin": "80 Smith"}
    src = {by.get(r["agreement"], r["agreement"].replace(" Street", "")): r for r in csv.DictReader(open(U.parent / "ordinance-years" / "ordinance-terms.csv")) if r["basis"] == "WORKED OUT"}
    signed, bills = [], []
    for r in rows:
        if "worked out" not in r["last_tax_year_by_ordinance"]: continue
        n = r["agreement"].split(" (")[0].replace(" Street", ""); t = src[n]
        if not r["last_tax_year_by_ordinance"].startswith(t["last_tax_year"]): stop(f"{n}: {r['last_tax_year_by_ordinance']} here, {t['last_tax_year']} in ordinance-terms.csv")
        (signed if t["file"].startswith("signed agreements") else bills).append(n)
    if len(signed) < 2 or len(bills) < 2: stop(f"worked out: {signed}, {bills}")
    L = lambda x: ", ".join(x[:-1]) + " and " + x[-1]
    return f"For {L(signed)} streets, the agreement signed under the ordinance prints the years. For {L(bills)} streets, they were matched to the City&#8217;s bills."


CORRECTION_PAID = (OPEN_MOVED + 'This page said the six colleges and hospitals &#8220;paid&#8221; their fiscal 2025 total. Part of it was the payments scheduled for RISD, Providence College and Johnson &amp; Wales, '
                   'and $350,000 was Care New England&#8217;s payment of 2024, the last one found. It now says &#8220;paid or were scheduled to pay.&#8221;</p>')


def full_last(rows):
    """The agreements in the table whose schedule is already at full tax in its last year, from the ordinance table."""
    n = [r["agreement"].split(" (")[0] for r in rows if r["full_tax_in_last_year"] == "yes"]
    if sorted(n) != ["125 Clifford Street", "180 Friendship Street", "191 Dorrance Street", "225 Dyer Street", "80 Smith Street"]: stop(f"agreements at full tax in their last year: {n}")
    return "At " + ", ".join(x.replace(" Street", "") for x in n[:-1]) + " and " + n[-1].replace(" Street", "") + " streets the ordinance&#8217;s schedule reaches full tax in that last year."


UNITS = "UNIT OWNERS AT 225 WEYBOSSET ST (NOT NAMED)"
GOLOCAL = "https://www.golocalprov.com/news/providence-and-np-poised-to-lose-11-million-in-back-taxes-due-to-chartercare-deal"
MOA = "https://www.brown.edu/sites/default/files/2023_MOA_amended.pdf"
MOU = "https://www.brown.edu/sites/default/files/2023_MOU_proposed.pdf"

# The two rolls, one label each on every page (x-otr-roll-2026). The years are the Council's levy ordinances': values of Dec 31, first quarter
# due the next July, and the City's fiscal year starts July 1. The figures are ../untaxed/offroll_2026.py's, in data/offroll-2026/.
IQM = "https://ProvidenceRI.IQM2.com/Citizens/Detail_Meeting.aspx?ID="
YEAR = ('<p class="cite">The years: the <b>2026 roll</b> holds property values as of Dec. 31, 2025, and bills fiscal 2027. The <b>2025 roll</b> holds values as of Dec. 31, 2024, and bills '
        f'fiscal 2026. The City Council&#8217;s tax ordinances say so (<a href="{IQM}15693">June 18, 2026</a>, and <a href="{IQM}15507">July 14, 2025</a>). Providence&#8217;s fiscal year starts July 1. '
        'Billed is what the roll charges, not what was paid. The roll is real estate only. The Council&#8217;s order for the same year, for real estate and businesses&#8217; equipment together, is $419.0 million to $435.7 million.</p>')
U26 = U / "offroll-2026"
FILES26 = ["roll-2026.json", "institutions-2026.csv", "agreements-2026.csv", "no-agreement-2026.json", "owners-2026.csv"]


def named(t):
    """roll-2026.json's text with the one row name changed: the City has reported a payment of back taxes, none in lieu of taxes"""
    if t.count(NO_PAYMENT_WAS) + t.count(NO_PAYMENT_NOW) != 1: stop("roll-2026.json does not name the Roger Williams row once as expected")
    return t.replace(NO_PAYMENT_WAS, NO_PAYMENT_NOW)


def load26():
    """The 2026 figures with 2025 beside them, and the institutions on each roll."""
    if not (U26 / "roll-2026.json").exists(): stop(f"{U26} is not there: ../untaxed needs its branch roll-2026, or run python3 offroll_2026.py there")
    s = json.loads(named((U26 / "roll-2026.json").read_text()))
    rows = college(list(csv.DictReader(open(U26 / "institutions-2026.csv"))))
    if "payments" not in rows[0]: stop("../untaxed's institutions-2026.csv is the one with a single pairing of years; it needs its branch roll-2026-final")
    # matched: fiscal 2026 payments on the roll that bills fiscal 2026, the pages' figure. 2026 and 2025: the two pairings kept for the notes
    s["inst"] = {k: [r for r in rows if (r["roll"], r["payments"].split(":")[0]) == w]
                 for k, w in (("matched", ("2025", "fiscal 2026")), ("2026", ("2026", "fiscal 2026")), ("2025", ("2025", "fiscal 2025")))}
    if {len(v) for v in s["inst"].values()} != {7}: stop("institutions-2026.csv does not hold seven institutions in each of three pairings")
    s["agr"] = list(csv.DictReader(open(U26 / "agreements-2026.csv")))
    return s


# The mall: one figure, everywhere. City receipts, records request 26-2544 (../untaxed/data/providence-place-payments.csv).
MALL = {"FY2025": 1_163_325, "FY2026": 1_182_562}
MALL_TEXT = "about $1.2 million a year"
MALL_CITE = ("Providence Place, $1,163,325 for fiscal 2025 and $1,182,562 for fiscal 2026, by the City&#8217;s receipts (records request 26-2544). "
             "Each year is two payments: $500,000, and a second that was $682,562 in June 2026")

CORRECTION = (OPEN +
    'This page said 34 parcels under tax agreements were billed nothing, that the City&#8217;s Internal Auditor listed no bills for CharterCARE, and that two '
    'owners were missing from the auditor&#8217;s report. The bills are on other lots in the same agreements, and both owners&#8217; lots are in the report. '
    'It put the tax abated under agreements at $19.0 million; the 2025 roll lists two buildings twice, and counted once it is $17.8 million. '
    '350 Eddy St.&#8217;s share is $1.9 million, not $3.0 million. It said $352.7 million was levied on everyone else; that is the whole levy. '
    'It said all 20,140 owner-occupied homes had an exemption; 4,363 do, and the rest are taxed at a lower rate. Its $3,154 median bill is for single-family homes and condos, not all of them. '
    'It gave Providence Place&#8217;s payment as about $1 million; City receipts show $1,163,325 for fiscal 2025. '
    'It said CharterCARE&#8217;s back taxes were being paid; no report found says any payment has been made. '
    'It said Brown University Health had no payment scheduled for 2026; its second $750,000 is for fiscal 2026. '
    f'It put every payment under Brown&#8217;s own 10-year agreement one fiscal year early; <a href="{MOA}">by their due dates</a> they run from fiscal 2025 '
    'through 2034, and still total $46 million. Its fiscal 2025 table of who kept the terms misread four answers: First Source is 21 met and 44 could not tell, not 20 and 45, and apprenticeship is 66 could not tell, not 65 and one not met.</p>')
# x-offroll-zeros-fix, Dec 24 2026: all 68 tested in ../plan/cold65/offroll-zeros-fix/ (zeros68.csv). The two amounts are the ordinance's, Exhibit B-1 of the 2022 amendment.
UNIT_B, HOSPITAL = 898_482.06, 2_418_027.21
CORRECTION_ZERO = (OPEN.replace("Dec. 23", "Dec. 24") + 'This page said that each of the 68 agreement parcels billed $0 on the 2025 roll had its bill on another lot. '
    'For one of them, 50 Convent St., unit B, that is not shown. The 2022 amendment to CharterCARE&#8217;s agreement sets $898,482 for the unit for 2025, and the one bill on the roll for that agreement, '
    '$2,418,027 at 825 Chalkstone Ave., equals the amount set for the hospital company alone. The Dec. 23 correction said the same of 34 parcels, this one among them. '
    'The roll does not show whether the unit was billed separately.</p>')
AFTER_TABLE = ('<p class="cite">The 2025 column is the full rate less what the roll billed. CharterCARE&#8217;s line counts 50 Convent St., unit B, as billed $0; '
    'the agreement also sets $898,482 for that unit for 2025, which is not on the roll.</p>')
_B_NOTE = ("Changed Dec. 24, 2026; see that day's correction on Off the Roll. The 2022 amendment to the CharterCARE agreement sets $898,482.06 for 50 Convent St., unit B, for 2025. No row of the 2025 roll carries it, and the agreement's one bill, "
           "$2,418,027.24 at 825 Chalkstone Ave., equals the amount set for the hospital company alone. The roll does not show whether the unit was billed separately.")


def unit_b(tsa, s):
    """The two data files that said all 68 were billed on another lot, with the one that is not shown to be. Stops if ../untaxed no longer reads as it did."""
    row = [d for d in tsa["ledger"] if d["main_address"] == "50 Convent St"]
    if [(d["parcels"], d["billed"], d["abated"]) for d in row] != [(1, 0, 690_355)]: stop("50 Convent St., unit B, is not the $0 row it was; read CORRECTION_ZERO")
    if abs(s["chartercare"]["billed_2025"] - HOSPITAL) > 0.04: stop("the bill at 825 Chalkstone Ave. is not the hospital company's amount; read CORRECTION_ZERO")
    led = json.load(open(U / "tsa-ledger.json")); z = led["zero_billed"]
    z["every_one_in_an_agreement_billed_on_another_lot"] = False; z["note"] = _B_NOTE
    r = next(d for d in led["ledger"] if d["main_address"] == "50 Convent St")
    r["note"] = "billed is the roll's; abated is the full rate less that, and does not count the $898,482.06 the agreement sets for 2025. See zero_billed."
    r26 = json.load(open(U26 / "roll-2026.json")); z = r26["agreements"]["2025"]["zero_billed"]
    if z["billed_on_another_lot"] != 68: stop("roll-2026.json's 2025 zero_billed moved; read offroll.unit_b()")
    z["billed_on_another_lot"] = 67; z["note"] = _B_NOTE
    return {"tsa-ledger.json": json.dumps(led, indent=2), "roll-2026.json": named(json.dumps(r26, indent=1) + "\n")}


CORRECTION_BOSTON = (OPEN + 'This page said RISD was billed no property tax. The roll bills it $102,124 on eight taxable parcels, '
    'listed under a second spelling of its name.</p>')
CORRECTION_TERMS = (OPEN + 'This page gave Moses Brown School $45.7 million of exempt property. That left out $94.7 million the roll lists under other '
    'spellings of its name; the total is $140.4 million. Three other owners were short for the same reason, by $2.8 million in all. The seven owners hold '
    '$329.1 million, not $231.6 million. The page also gave tax agreements $33.9 million at the full rate on the 2025 roll, which counted two buildings '
    'twice; it is $32.6 million. It gave Providence Place&#8217;s payment as about $1.0 million; City receipts show $1,163,325 for fiscal 2025.</p>')
import quiet
CORRECTION_RED = (OPEN.replace("Dec. 23, 2026", quiet.RED_DAY) + 'This page listed the downtown ban on right turns on red as confirmed for March 1 and said it goes citywide in January 2028. '
    'Mayor Smiley announced a veto on Dec. 23, so it starts only if the Council overrides him. Going citywide would take another Council vote.</p>')
CORRECTION_COMING = (OPEN + 'This page listed Board of Licenses meetings on Dec. 24 and Dec. 31; the City has cancelled both. It listed a second CharterCARE '
    'back-tax payment about Jan. 1; no source found gives that date. It said its dates for Providence Station and the bus hub came from the agencies&#8217; '
    'own schedules; they were this site&#8217;s estimates. It said Brown University Health had no payment scheduled for 2026; its second $750,000 is for '
    f'fiscal 2026. And it gave Brown&#8217;s fiscal 2028 payments as $9,493,343; they are $10,493,343, counting <a href="{MOA}">the $5 million due July 1, 2027</a>.</p>')

ZERO = ('<p>On the 2026 roll, 36 of the 95 agreement parcels are billed $0. For 34 of them the agreement covers several lots and the bill is on another one: '
        'the 16 units at 225 Weybosset St., whose building is billed $148,898; six lots in the 33 Bassett St. agreement; five at 49 Westfield St.; three at 745 Branch Ave.; two at 1-5 Avenue of the Arts; '
        '35 Holden St.; and 45 Parade St. The other two are 350 Eddy St., which has no bill at all on this roll (see above). Two parcels the roll does bill, 355 Blackstone Blvd. '
        '($343,256) and 201 Washington St. ($10,000; it was 60 Adrian Hall Way on the 2025 roll), are not among the agreements in the auditor&#8217;s reports. On the 2025 roll, 68 of the 137 were billed $0. In every case the agreement&#8217;s one bill is on another lot, '
        'but for 50 Convent St., unit B, that bill leaves the unit&#8217;s amount out: the 2022 amendment to CharterCARE&#8217;s agreement sets $898,482 for the unit for 2025, and the bill, $2,418,027 at 825 Chalkstone Ave., '
        'equals the amount set for the hospital company alone. The roll does not show whether the unit was billed separately.</p>'
        '<p class="cite">2026 roll, set against the lots each agreement lists in the auditor&#8217;s fiscal 2025 and 2026 reports. Nine of the 95 are tied to their agreement by a note or by owner, because the heading does not list their lots. '
        f'2025 roll: for 64 of the other 67 parcels, the ordinance&#8217;s amount or its own words put the parcel under that one bill. For two at 1-5 Avenue of the Arts and one at 725R Branch Ave., what ties them is the auditor&#8217;s fiscal 2026 report, which sets the bill against the lots&#8217; combined value. '
        f'The 2022 amendment: City Council journal, Dec. 15, 2022, Exhibit B-1.</p>')
ZERO_IS = {"225 Weybosset Street": 16, "33 Bassett Street": 6, "49 Westfield LLC": 5, "745 Branch Avenue": 3, "1-5 Avenue of the Arts": 2, "25 Holden Street": 1, "35 Parade Street": 1, "350 Eddy Street": 2}

import city_answers
NO_PAYMENT_WAS, NO_PAYMENT_NOW = "(full rate; no payment found)", "(full rate; no payment in lieu of taxes reported)"      # the model's row name, from ../untaxed
OPEN_CHARTERCARE = (city_answers.open_items(GOLOCAL) +
        '<li>How the $434,064 the ordinance sets for 350 Eddy St. for 2026 is being billed. The 2026 roll shows no bill for the building.</li>')

# Coming up, further out: Downtown Ledger projects whose year is this site's estimate, not an agency's. id -> items (None: covered by another)
FAR = {
    "station-renovation": ("2027-03-31", "Early 2027", "Providence Station&#39;s restrooms finished",
        "Amtrak expects the restrooms early in 2027 and gives no completion date for the renovation. RIDOT's page still says 2026.", "L",
        "https://turnto10.com/news/local/30m-providence-train-station-renovation-continues-through-thanksgiving-travel-rush-november-24-2026"),
    "ripta-hub": ("2030-12-31", "About 2030", "RIPTA's new transit center, and Kennedy Plaza after the buses leave",
        "This site's estimate, from RIPTA's own steps for design and construction. RIPTA has published no opening date.", "E",
        "https://rhodeislandcurrent.com/2026/08/20/ripta-board-votes-to-move-ahead-on-new-providence-bus-hub/"),
    "kennedy-plaza": None,
}
FAR["station-renovation"] = tuple(x.replace("&#39;", "'") for x in FAR["station-renovation"])


def stop(msg): raise SystemExit("build stopped (offroll.py): " + msg)


def others():
    f = U / "no-agreement.json"
    if not f.exists(): stop(f"{f} is not there; ../untaxed is older than the Dec 23 2026 corrections. Run python3 no_agreement.py there.")
    return json.load(open(f))["owners"]


def inst_rows():
    """The 2025 owner table, v0.4 (owner_table.py; until Dec 24 2026 it was ../records' v0.3, patched here), with the mall's payment from the City's receipts."""
    rows = owner_table.rows()
    mall = next(r for r in rows if r["owner_uid"] == "pvd:providence-place")
    mall["agreement_cash"], mall["agreement_fiscal_year"] = str(MALL["FY2025"]), "FY2025"
    return rows


def _org(name):
    w = name.upper().replace(",", " ").replace(".", "").split()
    return bool({"LLC", "LP", "LLP", "INC", "CORP", "CORPORATION", "UNIVERSITY", "PARTNERS", "BAC"} & set(w))


def write_inst(out):
    rows = inst_rows()
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)


# x-owner-table-fix, Dec 24 2026. The 2025 roll splits Providence College's name between the first- and last-name columns on one lot, 135 Sandringham Ave.; ../untaxed reads it last name first, and its two institution files miss it.
PC_WAS, PC_NOW = (62, 575_472_600), (63, 575_863_000)


def college(rows, rate=0.0292):
    """Providence College's rows on the 2025 roll, with that lot. Changes nothing once ../untaxed counts it; stops if it reads neither way."""
    for r in rows:
        if r["institution"] != "Providence College" or r.get("roll", "2025") != "2025": continue
        got = (int(r["parcels"]), int(r["exempt_value"]))
        if got == PC_NOW: continue
        if got != PC_WAS: stop(f"Providence College on the 2025 roll is {got}; read offroll.college()")
        full = PC_NOW[1] * rate; paid = float(r.get("paid") or r.get("pilot_paid")); share = "share_paid"; state = "state_share_modeled" if "state_share_modeled" in r else "state_pilot_modeled"
        r["parcels"], r["exempt_value"], r["full_rate_tax"] = str(PC_NOW[0]), str(PC_NOW[1]), str(round(full))
        r[share] = f"{paid / full:.1%}" if "%" in r[share] else str(round(paid / full, 4))
        r[state] = str(round(full * 0.27)); r["unpaid_after_state"] = str(round(full - paid - full * 0.27))
    return rows


def write_college(name, out):
    """institutions.csv or institutions-2026.csv with that lot counted; every other line as ../untaxed has it."""
    src = (U if name == "institutions.csv" else U26) / name
    text = open(src, newline="").read(); end = "\r\n" if "\r\n" in text else "\n"
    rows = college(list(csv.DictReader(open(src, newline=""))))
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys(), lineterminator=end); w.writeheader(); w.writerows(rows)


CORRECTION_OWNERS = (OPEN.replace("Dec. 23", "Dec. 24") + 'The table of owners on the 2025 roll, offered under Data, was wrong in places. It left out 72 exempt or agreement parcels, worth $510.7 million. '
    'It gave Moses Brown School $1.4 million of exempt property; the roll holds $94.7 million. It gave the State $1.85 billion and the City $954.0 million. The figures are $808.9 million and $808.2 million, mostly because separate agencies now stand in their own names. '
    'The City&#8217;s includes 12 lots, nearly all of them public schools, that the roll lists as &#8220;City of Providence/Children&#8217;s Friend.&#8221; Eight of the 66 tax agreements in the auditor&#8217;s report were on no row, and one was on the wrong row. '
    'This page also gave Providence College&#8217;s exempt property on the 2025 roll as $575.5 million. It is $575.9 million: one lot had been left out. No total on this page changes.</p>')
CORRECTION_COLLEGE = (OPEN.replace("Dec. 23", "Dec. 24") + 'This page gave Providence College&#8217;s exempt property on the 2025 roll as $575.5 million. It is $575.9 million: one lot, on which the roll splits the college&#8217;s name between its first-name and last-name columns, had been left out. No total on this page changes.</p>')


def check(roll, tsa, inst, inc):
    """The errors corrected on Dec 23 2026, each as a test on the data the pages are built from."""
    if "counted_once" not in tsa: stop("../untaxed/data/tsa-ledger.json is the older one: it names private owners and counts two buildings twice. "
                                       "Bring in untaxed's fix-money branch, or run python3 tsa.py there.")
    if (tsa["parcels"], tsa["owners"], round(tsa["abated"], -5), round(tsa["full_rate"], -5)) != (137, 80, 17_800_000, 32_600_000):
        stop(f"the agreement totals moved: {tsa['parcels']} parcels, {tsa['full_rate']} at full rate, {tsa['abated']} abated. Read them, then the correction.")
    units = [d for d in tsa["ledger"] if any("225 WEYBOSSET" in a.upper() and "UNIT" in a.upper() for a in d["addresses"])]
    if [d["owner"] for d in units] != [UNITS]: stop("tsa-ledger.json names owners of units at 225 Weybosset St.")
    z = tsa["zero_billed"]
    if (z["parcels"], z["in_neither_report"]) != (68, ["355 Blackstone Bl", "60 Adrian Hall Way"]) or not z["every_one_in_an_agreement_billed_on_another_lot"]:
        stop("the $0 parcels are not as the page describes them (ZERO)")
    if roll["by_regime"]["homestead exemption"].get("parcels_with_exemption") != 4363: stop("homes with an exemption: not 4,363")
    mall = next(r for r in inst if r["institution"] == "Providence Place")
    if float(mall["pilot_paid"]) != MALL["FY2025"]: stop(f"the mall's payment is {mall['pilot_paid']} in ../untaxed, {MALL['FY2025']} here")
    f = U / "providence-place-payments.csv"
    if f.exists():
        paid = {r["date"]: float(r["amount"]) for r in csv.DictReader(open(f))}
        got = (paid["2024-09-04"] + paid["2025-07-30"], paid["2025-08-29"] + paid["2026-06-25"])
        if tuple(round(x) for x in got) != tuple(MALL.values()): stop(f"the mall's receipts add to {got}")
    if any("~$1M" in r["regime"] for r in inc["regimes"]): stop("incidence.json still nets the mall's payment at about $1M")
    if sum(o["exempt_value"] for o in others()) != 329_121_200: stop("the owners with no agreement no longer add to $329.1M")


def check26(s, live):
    """What the 2026 text says in words, each as a test on ../untaxed's figures."""
    a, z = s["agreements"]["2026"], s["agreements"]["2026"]["zero_billed"]
    want = dict(parcels=(a["parcels"], 95), owners=(a["owners"], 67), zero=((z["parcels"], z["billed_on_another_lot"], z["agreements_with_no_bill"]), (36, 34, ["350 Eddy Street"])),
        eddy=((s["eddy_350"]["billed_2026"], s["eddy_350"]["billed_2025"], s["eddy_350"]["ordinance_payment"], s["eddy_350"]["owners_2026"]), (0, 434064, 434064, ["CV SOUTH STREET"])),
        chartercare=((s["chartercare"]["parcels"], round(s["chartercare"]["exempt_2026"]), round(s["chartercare"]["billed_2025"]), s["chartercare"]["billed_2026"]), (30, 95_924_600, 2_418_027, 0)),
        left=(s["agreements"]["billed_2026_after_leaving"], dict(chartercare=690_355, ended=1_610_019, revoked=16_094)), neither=(s["agreements"]["in_neither_report"], ["201 Washington St", "355 Blackstone Bl"]),
        eight=(tuple(s["eight_law"].values()), (639, 12_449_539, 13_383_397, 8, 340_239, 0, 532_836, 513, 76, 620)),
        risd=([s["risd_holdings"][y] for y in ("2025", "2026")], [dict(parcels=3, billed=252_574)] * 2),
        scheduled=(s["scheduled_fiscal_2027"], {"Brown University": 10_385_631, "RISD": 636_725, "Providence College": 769_376, "Johnson & Wales": 636_725}),
        pairs=([(k, r["roll_bills"], r["paid_year"]) for k in ("matched", "2026", "2025") for r in s["inst"][k][:1]], [("matched", "fiscal 2026", "FY2026"), ("2026", "fiscal 2027", "FY2026"), ("2025", "fiscal 2026", "FY2025")]), corporation=(s["building_corporation_exempt"], 38_499_700),
        years=([s["rolls"][y]["bills"] for y in ("2026", "2025")], ["fiscal 2027", "fiscal 2026"]),
        rate=(s["rate_per_1000"]["C01"], live["full_rate"]["commercial_per_1000"]), total=(round(s["totals"]["2025"]["exempt"]), round(live["totals"]["exempt"])),
        mall=([float(r["paid"]) for y in ("2025", "2026") for r in s["inst"][y] if r["institution"] == "Providence Place"], list(MALL.values())))
    lots = {}
    for r in csv.DictReader(open(U / "ledger-2026" / "tsa-2026.csv")):
        if float(r["billed"]) == 0: lots[r["agreement"]] = lots.get(r["agreement"], 0) + int(r["parcels"])
    want["zero, by agreement"] = (lots, ZERO_IS)
    for k, (got, w) in want.items():
        if got != w: stop(f"the 2026 pages' words and ../untaxed disagree on {k}: {got}, the page says {w}")


def names_check(site):
    """No owner the ledger withholds is named in any Providence page or 2026 file (../untaxed/published_names.py). Boston's own files are Boston's."""
    import sys
    if not list((U / "roll").glob("2026_Property_Tax_Roll_*.csv")): stop("the 2026 roll is not in ../untaxed/data/roll, so the pages cannot be searched for private owners' names")
    sys.path.insert(0, str(U.parent))
    try: import published_names
    finally: sys.path.pop(0)
    otr = site / "off-the-roll"
    todo = [f for f in otr.rglob("*") if f.is_file() and ("2026" in f.name or f.name == "index.html" or f.name.startswith("institutions_pvd")) and "_bos_" not in f.name]
    bad = [str(f.relative_to(site)) for f in todo if published_names.hits(_plain(f))]
    if bad: stop(f"a name that may be a private owner's is in {bad}")
    print(f"offroll: {len(todo)} pages, 2026 files and owner tables searched for the private owners on both rolls, none found")


# Names the pages print that are no owner withheld on the roll, though a withheld entry holds the same two words: the author, a hospital, and
# companies and institutions in the auditor's report and Boston's recap. Whole phrases, read by eye Dec 23 2026.
OURS = ("Liam Freaney", "Roger Williams", "Massachusetts Eye & Ear", "Massachusetts Eye", "Blue Cross", "Blue Shield", "Narragansett Electric")


def _plain(f):
    import html, re
    t = f.read_text(errors="ignore")
    if f.suffix == ".html":
        t = t[t.index("<main>"):t.index("</main>")]        # the masthead and byline name the site's author
        t = html.unescape(re.sub(r"<[^>]+>", "\n", t))
    for ours in OURS: t = re.sub(re.escape(ours), " 0 ", t, flags=re.I)
    return t


def check_site(site):
    """After the pages are written: none of the corrected statements is back, and no withheld owner's name is in a published file."""
    otr = site / "off-the-roll"
    for p in ("index.html", "boston/index.html", "terms/index.html"):       # x-otr-roll-2026-list, Dec 23 2026: the cold read's list stays done
        t = (otr / p).read_text(); body = t[t.index("<main>"):]
        if body.index("moved today from the City&#8217;s 2025 tax roll to its 2026 roll") > body.index("Correction, "): stop(f"off-the-roll/{p}: the notice of the move is not first")
        for x in ("mistake in the roll", "colleges and hospitals paid the City", "what the six paid the City", "agreements they paid $"):
            if x in _no_corrections(body): stop(f"off-the-roll/{p} says again: {x}")
    old = {"off-the-roll/index.html": ["34 parcels held by 14", "levied on everyone else", "a quarter from Oct. 1", "RISD&#8217;s parcels carry no", "$19.0M", "about $1 million a year"],
           "off-the-roll/terms/index.html": ["$33.9 million", "$231.6M", "about $1 million a year", "other 65"],
           "cliffs/index.html": ["$24.9 million", "pays $500,000 a year"],
           "coming-up/index.html": ["ID=16186", "ID=16187", "second back-tax installment", "own schedule, not a date", "about $1 million a year"]}
    for p, texts in old.items():
        t = _no_corrections((site / p).read_text())          # a correction itself may quote what was wrong
        for s in texts:
            if s in t: stop(f"{p} says again: {s}")
    names_check(site)
    roll = U / "roll" / "2025_Property_Tax_Roll_20260910.csv"
    if not roll.exists(): print("offroll: the roll is not here, so the published files were not searched for unit owners' names"); return
    names = set()
    for r in csv.DictReader(open(roll)):
        if r["TAX_MAP"].startswith("024-0417-") and r["TAX_MAP"] != "024-0417-0000":
            a, b, c = (r[k].replace("NULL", "").strip().upper() for k in ("OWNER_LAST_NAME", "OWNER_FIRST_NAME", "OWNER_COMPANY"))
            for s in (c, f"{a} {b}".strip(), f"{b} {a}".strip()):
                if len(s) > 5 and not _org(s): names.add(s)
    if not names: stop("no unit owners found on the roll to search for")
    hits = [str(f.relative_to(site)) for f in otr.rglob("*") if f.is_file() and any(s in f.read_text(errors="ignore").upper() for s in names)]
    if hits: stop(f"a private owner's name is in {hits}")
    print(f"offroll: {len(names)} spellings of unit owners' names searched for in off-the-roll/, none found")
