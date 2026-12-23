"""Brown's own 10-year agreement with the City: what is due, when, and in which fiscal year. Dec 23 2026 (x-otr-brown-year).
Section II of the 2023 Memorandum of Agreement gives dates, not fiscal years. The City's fiscal year starts July 1, so a July 1
payment falls in the year that starts that day. Brown's reports say the same: nothing under this agreement in fiscal 2024,
$6 million in fiscal 2025 and $6 million in fiscal 2026. ../untaxed/data/college-schedule.json had every payment a year early.
check() stops the build if that file and the agreement disagree. `python3 moa.py` reads both agreements' PDFs and tests check()."""
import copy, json, pathlib, re, subprocess
DATA = pathlib.Path(__file__).resolve().parent.parent / "untaxed" / "data"
DUE = {"2024-08-01": 6_000_000, "2025-07-01": 6_000_000, "2026-07-01": 5_000_000, "2027-07-01": 5_000_000,
       "2028-07-01": 4_000_000, "2029-07-01": 4_000_000, "2030-07-01": 4_000_000, "2031-07-01": 4_000_000,
       "2032-07-01": 4_000_000, "2033-07-01": 4_000_000}
assert sum(DUE.values()) == 46_000_000

def fiscal_year(day):
    y, m = int(day[:4]), int(day[5:7])
    return y + 1 if m >= 7 else y

def check(schedule):
    """Returns the schedule, or stops the build if its brown_moa column is not the agreement's payments by fiscal year."""
    want = {fiscal_year(d): v for d, v in DUE.items()}
    have = {r["fy"]: r["brown_moa"] for r in schedule["rows"] if r["brown_moa"]}
    if have != want or schedule["totals"]["brown_moa"] != sum(want.values()):
        bad = [f"fiscal {y}: file {have.get(y, 0):,}, agreement {want.get(y, 0):,}" for y in sorted(have.keys() | want.keys()) if have.get(y) != want.get(y)]
        raise SystemExit("build stopped: ../untaxed/data/college-schedule.json and Brown's agreement (moa.py, section II) disagree on brown_moa.\n  "
                         + "\n  ".join(bad or [f"total: file {schedule['totals']['brown_moa']:,}, agreement {sum(want.values()):,}"]))
    return schedule

def load():
    return check(json.load(open(DATA / "college-schedule.json")))

if __name__ == "__main__":
    text = lambda f: subprocess.run(["pdftotext", "-layout", str(DATA / "src" / f), "-"], capture_output=True, text=True, check=True).stdout
    num = lambda s: int(s.replace(",", ""))
    MONTH = {"July": "07", "August": "08"}
    pdf = {f"{y}-{MONTH[m]}-01": num(v) for m, y, v in re.findall(r"^\s*(July|August) 1, (20\d\d)\s+\$([\d,]+)\s*$", text("2023_MOA_amended.pdf"), re.M)}
    assert pdf == DUE, pdf
    s = load()
    ex = text("2023_MOU_proposed.pdf").split("EXHIBIT A - VOLUNTARY PAYMENTS SCHEDULE")[1].split("EXHIBIT B")[0]
    rows = {int(r[0]): [num(x) for x in r[1:]] for r in re.findall(r"^\s*(20\d\d)" + r"\s+\$([\d,]+)" * 5, ex, re.M)}
    assert rows == {r["fy"]: [r[k] for k in ("brown", "jwu", "pc", "risd", "total")] for r in s["rows"]} and len(rows) == 20
    def year_early(t):
        v = [r["brown_moa"] for r in t["rows"]]
        for r, x in zip(t["rows"], v[1:] + [0]): r["brown_moa"] = x
    def one_amount(t): t["rows"][4]["brown_moa"] = 4_000_000
    def total(t): t["totals"]["brown_moa"] = 47_000_000
    def dropped(t): t["rows"] = [r for r in t["rows"] if r["fy"] != 2034]
    for plant in (year_early, one_amount, total, dropped):
        t = copy.deepcopy(s); plant(t)
        try: check(t)
        except SystemExit: continue
        raise AssertionError(f"check() let {plant.__name__} through")
    print("moa.py: 10 payments match the agreement's PDF, 20 fiscal years match Exhibit A, 4 planted faults stopped")
