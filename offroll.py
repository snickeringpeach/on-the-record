"""What Off the Roll, its two subpages and Coming up share: the corrections of Dec 23 2026 (x-otr-fix-money), the mall's one figure,
the published owner file, and check(), which stops the build if any of the corrected errors comes back.

Needs ../untaxed from Dec 23 2026 or later (tsa.py that counts each building once and names no unit owner; no-agreement.json).
With an older ../untaxed the build stops here, before site/ is touched. That is the point: the older files carry private names.
"""
import csv, json, pathlib
HERE = pathlib.Path(__file__).parent
U = HERE.parent / "untaxed" / "data"
DATELINE = "PROVIDENCE · UPDATED DEC. 23, 2026"
OPEN = '<p class="cite" style="border-left:3px solid var(--record);padding-left:10px">Correction, Dec. 23, 2026: '
UNITS = "UNIT OWNERS AT 225 WEYBOSSET ST (NOT NAMED)"
GOLOCAL = "https://www.golocalprov.com/news/providence-and-np-poised-to-lose-11-million-in-back-taxes-due-to-chartercare-deal"
MOA = "https://www.brown.edu/sites/default/files/2023_MOA_amended.pdf"
MOU = "https://www.brown.edu/sites/default/files/2023_MOU_proposed.pdf"

# The two rolls, one label each on every page (x-otr-roll-2026). The years are the Council's levy ordinances': values of Dec 31, first quarter
# due the next July, and the City's fiscal year starts July 1. The figures are ../untaxed/offroll_2026.py's, in data/offroll-2026/.
IQM = "https://ProvidenceRI.IQM2.com/Citizens/Detail_Meeting.aspx?ID="
YEAR = ('<p class="cite">The years: the <b>2026 roll</b> holds property values as of Dec. 31, 2025, and bills fiscal 2027. The <b>2025 roll</b> holds values as of Dec. 31, 2024, and bills '
        f'fiscal 2026. The City Council&#8217;s tax ordinances say so (<a href="{IQM}15693">June 18, 2026</a>, and <a href="{IQM}15507">July 14, 2025</a>). Providence&#8217;s fiscal year starts July 1. '
        'Billed is what the roll charges, not what was paid.</p>')
U26 = U / "offroll-2026"
FILES26 = ["roll-2026.json", "institutions-2026.csv", "agreements-2026.csv", "no-agreement-2026.json", "owners-2026.csv"]


def load26():
    """The 2026 figures with 2025 beside them, and the institutions on each roll."""
    if not (U26 / "roll-2026.json").exists(): stop(f"{U26} is not there: ../untaxed needs its branch roll-2026, or run python3 offroll_2026.py there")
    s = json.load(open(U26 / "roll-2026.json"))
    s["inst"] = {y: [r for r in csv.DictReader(open(U26 / "institutions-2026.csv")) if r["roll"] == y] for y in ("2026", "2025")}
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
    'through 2034, and still total $46 million.</p>')
CORRECTION_BOSTON = (OPEN + 'This page said RISD was billed no property tax. The roll bills it $102,124 on eight taxable parcels, '
    'listed under a second spelling of its name.</p>')
CORRECTION_TERMS = (OPEN + 'This page gave Moses Brown School $45.7 million of exempt property. That left out $94.7 million the roll lists under other '
    'spellings of its name; the total is $140.4 million. Three other owners were short for the same reason, by $2.8 million in all. The seven owners hold '
    '$329.1 million, not $231.6 million. The page also gave tax agreements $33.9 million at the full rate on the 2025 roll, which counted two buildings '
    'twice; it is $32.6 million. It gave Providence Place&#8217;s payment as about $1.0 million; City receipts show $1,163,325 for fiscal 2025.</p>')
CORRECTION_COMING = (OPEN + 'This page listed Board of Licenses meetings on Dec. 24 and Dec. 31; the City has cancelled both. It listed a second CharterCARE '
    'back-tax payment about Jan. 1; no source found gives that date. It said its dates for Providence Station and the bus hub came from the agencies&#8217; '
    'own schedules; they were this site&#8217;s estimates. It said Brown University Health had no payment scheduled for 2026; its second $750,000 is for '
    f'fiscal 2026. And it gave Brown&#8217;s fiscal 2028 payments as $9,493,343; they are $10,493,343, counting <a href="{MOA}">the $5 million due July 1, 2027</a>.</p>')

ZERO = ('<p>On the 2026 roll, 36 of the 95 agreement parcels are billed $0. For 34 of them the agreement covers several lots and the bill is on another one: '
        'the 16 units at 225 Weybosset St., whose building is billed $148,898; six lots in the 33 Bassett St. agreement; five at 49 Westfield St.; three at 745 Branch Ave.; two at 1-5 Avenue of the Arts; '
        '35 Holden St.; and 45 Parade St. The other two are 350 Eddy St., which has no bill at all on this roll (see above). Two parcels the roll does bill, 355 Blackstone Blvd. '
        '($343,256) and 201 Washington St. ($10,000; it was 60 Adrian Hall Way on the 2025 roll), are not among the agreements in the auditor&#8217;s reports. On the 2025 roll, 68 of the 137 were billed $0, each with its bill on another lot.</p>'
        '<p class="cite">2026 roll, set against the lots each agreement lists in the auditor&#8217;s fiscal 2025 and 2026 reports. Nine of the 95 are tied to their agreement by a note or by owner, because the heading does not list their lots.</p>')
ZERO_IS = {"225 Weybosset Street": 16, "33 Bassett Street": 6, "49 Westfield LLC": 5, "745 Branch Avenue": 3, "1-5 Avenue of the Arts": 2, "25 Holden Street": 1, "35 Parade Street": 1, "350 Eddy Street": 2}

OPEN_CHARTERCARE = ('<li>Whether Roger Williams Medical Center&#8217;s new nonprofit owner, Centurion, has agreed to a payment in lieu of taxes, and why the City now lists the hospital as exempt. For back taxes, '
        f'<a href="{GOLOCAL}">a published account</a> says CharterCARE will make 17 payments of $218,937 over four years beginning Oct. 1, 2026, about '
        '$3.7 million of the $10.29 million owed for 2024 and 2025. Whether any has been paid has not been reported.</li>'
        '<li>Whether 350 Eddy St. was billed for fiscal 2027. The roll shows nothing; the ordinance sets $434,064.</li>')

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


def inst_rows(path):
    """records' owner file as published: the mall's payment from the City's receipts, RISD's taxable parcels (a second spelling the
    file misses), and no name on a row for a unit at 225 Weybosset held by someone who may be a private person."""
    rows = list(csv.DictReader(open(path)))
    mall = next(r for r in rows if r["owner_uid"] == "pvd:providence-place")
    mall["agreement_cash"], mall["agreement_fiscal_year"] = str(MALL["FY2025"]), "FY2025"
    risd = next(r for r in rows if r["owner_uid"] == "pvd:risd")
    if risd["taxed_parcels"] == "0":
        risd["taxed_parcels"], risd["taxed_value"], risd["tax_billed"] = "8", "3497400", "102124.08"
    for r in rows:
        # an owner with nothing but one agreement parcel, no bill and no company word: a unit owner, not an organization
        if r["exempt_parcels"] == r["taxed_parcels"] == "0" and r["agreement_parcels"] == "1" and r["stabilization_agreements"] == "0" and not _org(r["name"]):
            r["owner_uid"], r["name"] = "pvd:c:withheld", "UNIT OWNER AT 225 WEYBOSSET ST (NOT NAMED)"
    if sum(r["owner_uid"] == "pvd:c:withheld" for r in rows) > 1: stop("inst_rows() is withholding more than the one unit owner it should; look at them")
    return rows


def _org(name):
    w = name.upper().replace(",", " ").replace(".", "").split()
    return bool({"LLC", "LP", "LLP", "INC", "CORP", "CORPORATION", "UNIVERSITY", "PARTNERS", "BAC"} & set(w))


def write_inst(path, out):
    rows = inst_rows(path)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)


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
        eddy=((s["eddy_350"]["billed_2026"], s["eddy_350"]["billed_2025"], s["eddy_350"]["ordinance_payment"]), (0, 434064, 434064)),
        chartercare=((s["chartercare"]["parcels"], round(s["chartercare"]["exempt_2026"]), round(s["chartercare"]["billed_2025"]), s["chartercare"]["billed_2026"]), (30, 95_924_600, 2_418_027, 0)),
        left=(s["agreements"]["billed_2026_after_leaving"], dict(chartercare=690_355, ended=1_610_019, revoked=16_094)), neither=(s["agreements"]["in_neither_report"], ["201 Washington St", "355 Blackstone Bl"]),
        eight=(tuple(s["eight_law"].values()), (639, 12_449_539, 13_383_397, 8, 340_239, 0)), corporation=(s["building_corporation_exempt"], 38_499_700),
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
    todo = [f for f in otr.rglob("*") if f.is_file() and ("2026" in f.name or f.name == "index.html") and "_bos_" not in f.name]
    bad = [str(f.relative_to(site)) for f in todo if published_names.hits(_plain(f))]
    if bad: stop(f"a name that may be a private owner's is in {bad}")
    print(f"offroll: {len(todo)} pages and 2026 files searched for the private owners on both rolls, none found")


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
    old = {"off-the-roll/index.html": ["34 parcels held by 14", "levied on everyone else", "a quarter from Oct. 1", "RISD&#8217;s parcels carry no", "$19.0M", "about $1 million a year"],
           "off-the-roll/terms/index.html": ["$33.9 million", "$231.6M", "about $1 million a year", "other 65"],
           "cliffs/index.html": ["$24.9 million", "pays $500,000 a year"],
           "coming-up/index.html": ["ID=16186", "ID=16187", "second back-tax installment", "own schedule, not a date", "about $1 million a year"]}
    for p, texts in old.items():
        t = (site / p).read_text().split("</p>", 1)[1]          # the correction itself may quote what was wrong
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
