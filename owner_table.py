"""Off the Roll's 2025 owner table, v0.4: every fully exempt parcel and every parcel under a tax agreement, each on one row. x-owner-table-fix, Dec 24 2026.

It replaces ../records/products/off-the-roll/pvd/v0.3, which this site published until then. What was wrong there, and where:
- records/adapters/pvd/owners.py gave every spelling its own row. Only the seven paying institutions and four governments were joined.
- The same file read an owner written in the roll's first- and last-name columns as a person unless it held a word like INC, and an owner left blank as
  nobody. products/off_the_roll.py then dropped them: 72 parcels, among them Moses Brown's campus ("Moses Brown School Incorprated").
- Its four governments were sorted by words in the name, so Providence's own Public Buildings Authority was inside the State's row.
- records/adapters/pvd/normalize.py gave each agreement in the auditor's report to whoever held most parcels on its lots. An agreement on one unit of
  a condominium went to an owner of three other units, and CharterCARE's, 126 Adelaide Ave.'s and 18 Eighth St.'s to nobody.

Now: names are joined only by hand (../untaxed/data/owner-spellings.csv, then data/owner-joins-2025.csv here, each row with its reason); a parcel with no
owner on the 2025 roll takes the owner the 2026 roll gives the same parcel, and the row counts it; an agreement goes to the owner of its billed lot.
Who may be named is ../untaxed/published_names.py's rule, as in owners-2026.csv; everyone else is counted on one row. rows() stops the build if the rows
do not add to the roll. CHECKS and every changed row: ../plan/cold65/owner-table-fix/.
"""
import collections, csv, functools, hashlib, json, pathlib, sys
HERE = pathlib.Path(__file__).parent
UNT = HERE.parent / "untaxed"
AGREEMENTS = HERE.parent / "records/core/pvd/2025/agreements_stabilization.csv"        # the auditor's fiscal 2025 report, one row an agreement
VERSION, NAME = "v0.4", "institutions_pvd_2025_v0.4.csv"
WITHHELD, NO_ROW = "pvd:withheld", "pvd:agreements-no-named-owner"
COLS = ["owner_uid", "name", "owner_type", "exempt_parcels", "exempt_value", "agreement_parcels", "agreement_value", "taxed_parcels", "taxed_value", "tax_billed",
        "agreement_fiscal_year", "agreement_value_basis", "agreement_requested", "agreement_cash", "agreement_credit", "agreement_pct_met",
        "stabilization_agreements", "stabilization_billed", "stabilization_abated", "named_from_2026_roll_parcels", "named_from_2026_roll_value"]
# The hand-checked list's owners that are one institution on every page
PAGE = {"Brown University": ("pvd:brown", "Brown University", "university"), "Rhode Island School of Design": ("pvd:risd", "RISD", "university"),
        "Providence College": ("pvd:pc", "Providence College", "university"), "Johnson & Wales University": ("pvd:jwu", "Johnson & Wales", "university"),
        "Rhode Island Hospital": ("pvd:buh", "Brown University Health", "hospital"), "Miriam Hospital": ("pvd:buh", "Brown University Health", "hospital"),
        "Women and Infants Hospital": ("pvd:cne", "Care New England", "hospital"), "Butler Hospital": ("pvd:cne", "Care New England", "hospital"),
        "Providence Place Group LP": ("pvd:providence-place", "Providence Place", "business_entity")}
BASE = {"State of Rhode Island": "pvd:gov-state", "City of Providence": "pvd:gov-city", "Providence Housing Authority": "pvd:gov-pha", "United States of America": "pvd:gov-us"}
RAIL = {"Amtrak", "Penn Central Transportation", "Penn Central Transportation Trustees"}
CLASS = {"Church": "religious", "Charitable": "nonprofit", "School": "nonprofit", "Hospital": "nonprofit", "Library": "nonprofit", "Cemetary": "nonprofit"}
# Agreements whose lots the fiscal 2025 report does not print in a form the roll has: the lot from the fiscal 2026 report (../untaxed/data/tsa-terms-fy2026.csv)
LOT = {"Prospect CharterCare": "082-0283-0000", "126 Adelaide Avenue": "052-0351-0000", "18 Eighth Street": "091-0671-0000", "100-500 Exchange Street": "019-0102-BCBS"}
# ... and two with no one owner to give them to
NOBODY = {"32 Custom House Street": "eleven condominium units under different owners", "220 Blackstone Street": "its three lots are not on the 2025 roll"}
# The City's school lots under two names. The 2025 roll lists 12 lots as "City of Providence/Children's Friend", and ../untaxed's list keeps that name apart. Liam's decision,
# Dec 24 2026: they are public schools and count as the City's. The assessor's file (../untaxed/data/roll/cama-2026-09-10.csv) gives "Providence Schools" as second owner of
# all 12; the roll classes 11 as School and 110 Sackett St. (060-0184), open land, as Municipal. If the roll ever has other lots under the name, the build stops.
# The 2026 table (owners-2026.csv) has them there too: roll_changes.owners26(), Dec 25 2026.
CITY_SCHOOLS = "City of Providence / Children's Friend"
CITY_SCHOOL_LOTS = {"028-0827-0000", "035-0543-0000", "036-0181-0000", "042-0079-0000", "058-0458-0000", "060-0184-0000", "063-0354-0000", "071-0296-0000",
                    "082-0092-0000", "097-0344-0000", "107-0501-0000", "129-0001-0000"}
CITY_SCHOOLS_VALUE = 156_652_900
TOTALS = dict(exempt=(2488, 10_583_895_743), agreement=(137, 1_160_868_400), agreements=(66, 15_921_545))


def stop(m): raise SystemExit("build stopped (owner_table.py): " + m)
def _amt(s):
    try: return float((s or "").replace("$", "").replace(",", "").strip())
    except ValueError: return 0.0


def _untaxed():
    sys.path.insert(0, str(UNT))
    try: import owner_names, published_names, vintage
    finally: sys.path.pop(0)
    return owner_names, published_names, vintage


def names_for(owner_names, may_print):
    """label(spellings in the order to try) -> (owner, may be named). The hand-checked lists first; then the first spelling an organization would use."""
    known = {k: r["owner"] for k, r in owner_names.table().items()}
    joins = list(csv.DictReader(open(HERE / "data/owner-joins-2025.csv")))
    for r in joins:
        k = r["spelling"]
        if owner_names.norm(k) != k or not r["reason"]: stop(f"owner-joins-2025.csv: {k}")
        if known.setdefault(k, r["owner"]) != r["owner"]: stop(f"owner-joins-2025.csv and owner-spellings.csv disagree on {k}")
    def label(spellings):
        for s in spellings:
            if owner_names.norm(s) in known: return known[owner_names.norm(s)], True
        for s in spellings:
            if may_print(s): return s, True
        return "", False
    return label


def spellings(r):
    """How the 2025 roll writes a parcel's owner: the company, or the name columns first name first, then last name first. Empty if it gives none."""
    g = lambda k: " ".join((r[k] or "").replace("NULL", "").upper().split())
    if g("OWNER_COMPANY"): return [g("OWNER_COMPANY")]
    f, l = g("OWNER_FIRST_NAME"), g("OWNER_LAST_NAME")
    return [f"{f} {l}".strip(), f"{l} {f}".strip()] if f or l else []


def uid(label): return BASE.get(label) or "pvd:c:" + hashlib.sha1(label.upper().encode()).hexdigest()[:12]


@functools.lru_cache(None)
def _build():
    on, pub, vintage = _untaxed()
    label = names_for(on, pub.may_print)
    R = {}
    for r in csv.DictReader(open(vintage.ROLLS / "2025_Property_Tax_Roll_20260910.csv", newline="")): R[r["P_ID"].replace(",", "")] = r
    N = vintage.load("2026_Property_Tax_Roll_20261216.csv")
    who, late = {}, set()
    for p, r in R.items():
        s = spellings(r)
        if not s and r["LEVY_CODE_1"] in ("E01", "TSA"):
            if not N.get(p, {}).get("owner"): stop(f"{r['TAX_MAP']}: no owner on either roll")
            s = [N[p]["owner"]]; late.add(p)
        who[p] = label(s) if s else ("", False)
    # city_schools: the 12 lots named above go on the City's row
    ours = [p for p, (o, _) in who.items() if o == CITY_SCHOOLS]
    if {R[p]["TAX_MAP"] for p in ours} != CITY_SCHOOL_LOTS or len(ours) != 12 or sum(round(_amt(R[p]["TOTAL_ASSMT"])) for p in ours) != CITY_SCHOOLS_VALUE or any(R[p]["LEVY_CODE_1"] != "E01" for p in ours):
        stop("the lots listed as City of Providence/Children's Friend are not the 12 school lots; read CITY_SCHOOL_LOTS")
    for p in ours: who[p] = ("City of Providence", True)
    rows, cls = {}, collections.defaultdict(collections.Counter)
    def row(o, named=True):
        u, n, t = PAGE.get(o) or (uid(o), o, "") if named else (WITHHELD, "", "")
        return rows.setdefault(u, dict(dict.fromkeys(COLS, ""), owner_uid=u, name=n, owner_type=t, of={o}, **{k: 0 for k in COLS if k.endswith(("_parcels", "exempt_value", "agreement_value", "taxed_value", "tax_billed", "roll_value"))}))
    hidden = set()
    for p, r in R.items():
        if r["LEVY_CODE_1"] not in ("E01", "TSA"): continue
        o, named = who[p]; x = row(o, named); v = round(_amt(r["TOTAL_ASSMT"])); k = "exempt" if r["LEVY_CODE_1"] == "E01" else "agreement"
        if not named: hidden.add(tuple(sorted(on.norm(" ".join(spellings(r)[:1]) or N[p]["owner"]).split())))
        x["of"].add(o); x[f"{k}_parcels"] += 1; x[f"{k}_value"] += v
        if p in late: x["named_from_2026_roll_parcels"] += 1; x["named_from_2026_roll_value"] += v
        if named and k == "exempt": cls[x["owner_uid"]][r["SHORT_DESC"]] += 1 + v / 1e13      # the class of most parcels; on a tie, of most value
    pay = json.load(open(UNT / "data/pilots.json")); by_page = {n: u for u, n, _ in PAGE.values()}
    for n, a in pay.items():
        x = rows[by_page[n]]; x["agreement_fiscal_year"], x["agreement_cash"] = a["year"], f'{a["amount"]:.0f}'
    # the auditor's agreements
    lots, tied, loose = collections.defaultdict(list), [], []
    for p, r in R.items(): lots["pvd:" + r["TAX_MAP"]].append(p)
    for a in csv.DictReader(open(AGREEMENTS)):
        at = a["address"]
        ps = lots["pvd:" + LOT[at]] if at in LOT else [] if at in NOBODY else [p for u in a["parcel_uids"].split() for p in lots[u]]
        if not ps and at not in NOBODY: stop(f"agreement at {at}: no lot on the roll")
        ps = [p for p in ps if R[p]["LEVY_CODE_1"] == "TSA"] or ps
        top = [p for p in ps if _amt(R[p]["TOTAL_TAXES"]) == max(_amt(R[q]["TOTAL_TAXES"]) for q in ps)]
        if ps and len({who[p] for p in top}) != 1: stop(f"agreement at {at}: its billed lots have more than one owner")
        o = who[top[0]] if ps else ("", False)
        (tied if o[1] else loose).append((a, o[0]))
    if loose:
        rows[NO_ROW] = dict(dict.fromkeys(COLS, 0), owner_uid=NO_ROW, owner_type="", of={""}, **{k: "" for k in COLS[10:16]},
                            name=f"({len(loose)} agreements with no one named owner: " + "; ".join(sorted(a["address"] for a, _ in loose)) + ")")
    for a, o in tied + [(a, None) for a, _ in loose]:
        x = rows[NO_ROW] if o is None else row(o); x["of"].add(o)
        x["stabilization_agreements"] = (x["stabilization_agreements"] or 0) + 1
        x["stabilization_billed"] = (x["stabilization_billed"] or 0) + _amt(a["billed"])
        if a["abated"]: x["stabilization_abated"] = (x["stabilization_abated"] or 0) + _amt(a["abated"])      # blank: the report prints no full-rate column
    # the same owners' other parcels
    at = {o: x for x in rows.values() for o in x["of"] if o}
    for p, r in R.items():
        if r["LEVY_CODE_1"] in ("E01", "TSA") or not who[p][1] or who[p][0] not in at: continue
        x = at[who[p][0]]; x["taxed_parcels"] += 1; x["taxed_value"] += round(_amt(r["TOTAL_ASSMT"])); x["tax_billed"] += _amt(r["TOTAL_TAXES"])
    side = {r["owner"]: r["side"] for r in on.table().values()}
    for u, x in rows.items():
        n = x["name"]
        if u in (WITHHELD, NO_ROW) or x["owner_type"]: pass
        elif n in RAIL: x["owner_type"] = "railroad"
        elif side.get(n) == "public": x["owner_type"] = "government"
        elif side.get(n) == "neither": x["owner_type"] = "not_placed"
        else: x["owner_type"] = CLASS.get(cls[u].most_common(1)[0][0], "business_entity") if cls[u] else "business_entity"
        x["tax_billed"] = round(x["tax_billed"], 2)
        for k in COLS[16:19]: x[k] = x[k] if x[k] == "" else round(x[k])
        if x["stabilization_agreements"] == "": x["stabilization_agreements"] = x["stabilization_billed"] = x["stabilization_abated"] = 0
    if WITHHELD in rows:
        x = rows[WITHHELD]; x["name"] = f"({len(hidden)} owners not named: may be private people)"
        for k in ("taxed_parcels", "taxed_value", "tax_billed"): x[k] = ""
        for k in COLS[16:19]: x[k] = 0
    out = [{k: x[k] for k in COLS} for x in sorted(rows.values(), key=lambda x: (x["owner_uid"] in (WITHHELD, NO_ROW), -x["exempt_value"], -x["agreement_value"], x["name"]))]
    s = lambda k: sum(x[k] or 0 for x in out)
    got = dict(exempt=(s("exempt_parcels"), s("exempt_value")), agreement=(s("agreement_parcels"), s("agreement_value")), agreements=(s("stabilization_agreements"), s("stabilization_billed")))
    if got["exempt"] != TOTALS["exempt"] or got["agreement"] != TOTALS["agreement"] or got["agreements"][0] != 66 or abs(got["agreements"][1] - TOTALS["agreements"][1]) > 5:
        stop(f"the rows add to {got}, the roll and the report to {TOTALS}")
    if len({x["owner_uid"] for x in out}) != len(out) or len({x["name"].upper() for x in out}) != len(out): stop("two rows are one owner")
    return out


def rows(): return [dict(r) for r in _build()]


def write(path):
    out = rows()
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, COLS); w.writeheader(); w.writerows(out)


DICTIONARY = {
    "file": "One row per owner with fully exempt property or property under a tax agreement on Providence's 2025 roll. Every such parcel is on exactly one row. The last two rows are not owners: one counts the owners not named because they may be private people, the other the agreements with no one named owner. Rows add to 2,488 exempt parcels, $10,583,895,743, and 137 agreement parcels, $1,160,868,400.",
    "owner_uid": "id of the row; the same as in v0.3 where the row's name did not change",
    "name": "Spellings are joined only by hand, on the same mailing address or the same parcel. Names that look alike but mail to different addresses are left apart. Brown University Health is Rhode Island and Miriam hospitals; Care New England is Women and Infants and Butler hospitals. Agencies are listed apart from the State and the City. The City's row includes 12 lots, nearly all of them public schools, $156,652,900, that the roll lists as \"City of Providence/Children's Friend\".",
    "owner_type": "government, railroad, university and hospital by name; religious and nonprofit by the roll's class for the owner's exempt parcels; not_placed: the roll does not show whether it is a public body; business_entity: every other",
    "exempt_parcels / exempt_value": "parcels with levy code E01 (fully exempt), and their assessed value, dollars",
    "agreement_parcels / agreement_value": "parcels with levy code TSA (tax stabilization agreement), and their assessed value as the roll lists it. The roll lists $43,436,500 twice: 350 Eddy St. (on CV South Street's row) and the units at 225 Weybosset St.",
    "taxed_parcels / taxed_value / tax_billed": "the owner's other parcels, those under the 8% law included, their assessed value and the tax the roll bills",
    "agreement_fiscal_year / agreement_cash": "for the seven owners with a payment agreement: the payment in place of taxes, and its year",
    "agreement_value_basis / agreement_requested / agreement_credit / agreement_pct_met": "blank: Boston publishes these, Providence does not",
    "stabilization_agreements / stabilization_billed / stabilization_abated": "the agreements in the Internal Auditor's fiscal 2025 report, for tax year 2024, a year before the roll: how many, the tax billed, and the full-rate tax less that. Each is on the row of the 2025 owner of its billed lot. 0 means none in that report, even if the owner has parcels under an agreement in 2025. Abated is blank where the report prints no full-rate column.",
    "named_from_2026_roll_parcels / named_from_2026_roll_value": "of this row's parcels, those the 2025 roll lists with no owner, named by the owner the City's 2026 roll gives the same parcel, a year later. 135 parcels, $741,455,700, in all",
}
def write_dictionary(path): pathlib.Path(path).write_text(json.dumps(DICTIONARY, indent=1) + "\n")
if __name__ == "__main__":
    o = rows(); print(len(o), "rows"); [print(r) for r in o[:12] + o[-3:]]
