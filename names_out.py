"""x-otr-morning, Dec 23 2026: the owners of the units at 225 Weybosset St. are private people and are not named in the files this site publishes.
Two copies pass through here: the tax-agreement ledger from ../untaxed and the owner file from ../records. Numbers are untouched. check() stops the build
if a name is back. (offroll.py takes this over when the Off the Roll corrections of the same day go in.)"""
import csv, json, pathlib
ROLL = pathlib.Path(__file__).parent.parent / "untaxed" / "data" / "roll" / "2025_Property_Tax_Roll_20260910.csv"
WITHHELD = "UNIT OWNER AT 225 WEYBOSSET ST (NOT NAMED)"
_org = lambda s: bool({"LLC", "LP", "LLP", "INC", "CORP", "CORPORATION", "UNIVERSITY", "PARTNERS", "BAC"} & set(s.upper().replace(",", " ").replace(".", "").split()))

def ledger(src, out):
    d = json.load(open(src))
    for x in d["ledger"]:
        if all(a.upper().startswith("225 WEYBOSSET ST UNIT") for a in x["addresses"]): x["owner"] = WITHHELD
    json.dump(d, open(out, "w"), indent=2)

def owners(src, out):
    rows = list(csv.DictReader(open(src)))
    hit = [r for r in rows if r["exempt_parcels"] == r["taxed_parcels"] == "0" and r["agreement_parcels"] == "1" and r["stabilization_agreements"] == "0" and not _org(r["name"])]
    if len(hit) > 1: raise SystemExit("build stopped (names_out.py): more than the one unit owner would be withheld; look at them")
    for r in hit: r["owner_uid"], r["name"] = "pvd:c:withheld", WITHHELD
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)

def check(site):
    if not ROLL.exists(): print("names_out: the roll is not here, so the published files were not searched for unit owners' names"); return
    names = set()
    for r in csv.DictReader(open(ROLL)):
        if r["TAX_MAP"].startswith("024-0417-") and r["TAX_MAP"] != "024-0417-0000":
            a, b, c = (r[k].replace("NULL", "").strip().upper() for k in ("OWNER_LAST_NAME", "OWNER_FIRST_NAME", "OWNER_COMPANY"))
            names |= {s for s in (c, f"{a} {b}".strip(), f"{b} {a}".strip()) if len(s) > 5 and not _org(s)}
    if not names: raise SystemExit("build stopped (names_out.py): no unit owners found on the roll to search for")
    hits = [str(f.relative_to(site)) for f in (site / "off-the-roll").rglob("*") if f.is_file() and any(s in f.read_text(errors="ignore").upper() for s in names)]
    if hits: raise SystemExit(f"build stopped (names_out.py): a private owner's name is in {hits}")
    print(f"names_out: {len(names)} spellings searched for in off-the-roll/, none found")
