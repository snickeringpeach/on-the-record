#!/usr/bin/env python3
"""tax_side.py: how much of Providence's levy sits on parcels with covered homes, and what a drop in their assessed value would move onto
everyone else at a fixed levy. Inputs: ../whole_count.csv, ../2025_Property_Tax_Roll_20260910.csv. A sensitivity; the size of the value effect
is not estimated here.

Two groups, never added into one estimate:
  homes  parcels on residential tax codes, where the whole value and the whole bill are for housing
  other  parcels taxed as commercial property (most of them shops with apartments above) or under a tax agreement. One assessed value covers
         the shops and the apartments, and the records do not split it; a tax agreement can set the bill apart from the value. Their full
         value and bills are reported beside the first group, as the most that could belong to homes, and no value drop is run on them.
"""
import csv, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE)
RES = ("OO01", "NO01", "OO2-5", "NOO2-5", "C610", "C11")
num = lambda s: float(re.sub(r"[^0-9.]", "", s or "") or 0)
def load():
    roll = {}
    for r in csv.DictReader(open(os.path.join(UP, "2025_Property_Tax_Roll_20260910.csv"), encoding="utf-8-sig", errors="replace")): roll.setdefault(r["TAX_MAP"], r)
    return roll, list(csv.DictReader(open(os.path.join(UP, "whole_count.csv"))))
def side(roll, rows, end):
    """end is TOP or BOTTOM. Returns (homes, other)."""
    levy = sum(num(r["TOTAL_TAXES"]) for r in roll.values()); out = []
    cov = [m for m in rows if m[end + "_CLASS"] == "covered" and int(m[end + "_HOMES"])]
    assert all(m["LEVY_CODE_1"] in RES + ("C01", "TSA") for m in cov)
    for res in (True, False):
        c = [m for m in cov if (m["LEVY_CODE_1"] in RES) == res]
        out.append(dict(units=sum(int(m[end + "_HOMES"]) for m in c), parcels=len(c), assessed=sum(num(roll[m["TAX_MAP"]]["TOTAL_ASSMT"]) for m in c), taxes=sum(num(roll[m["TAX_MAP"]]["TOTAL_TAXES"]) for m in c)))
        out[-1]["levy_share"] = out[-1]["taxes"] / levy
    h = out[0]; tx = h["taxes"]; h["tax_per_unit"] = tx / h["units"]
    # At a fixed levy the rate rises to make up what comes off covered parcels' bills, and covered parcels pay their share of the rise.
    # If every class's rate rises alike, others pay (L - T) * g, where 1 + g = L / (L - d*T).
    onto = lambda d: (levy - tx) * (levy / (levy - tx * d) - 1)
    h.update(off_1pct=tx * .01, onto_1pct=onto(.01), off_6_7=[tx * .06, tx * .07], onto_6_7=[onto(.06), onto(.07)])
    return out
if __name__ == "__main__":
    roll, rows = load()
    print(f"2025 roll: assessed ${sum(num(r['TOTAL_ASSMT']) for r in roll.values()) / 1e9:,.2f}B, taxes ${sum(num(r['TOTAL_TAXES']) for r in roll.values()) / 1e6:,.1f}M")
    for end in ("BOTTOM", "TOP"):
        for name, d in zip(("homes", "other"), side(roll, rows, end)): print(end.lower(), name, {k: v if isinstance(v, (int, list)) else round(v, 4) for k, v in d.items()})
