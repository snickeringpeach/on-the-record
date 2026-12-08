#!/usr/bin/env python3
"""Backtest of the analytic cap against the flat 4% (ordinance as written, 13-71(b)), 2015-2027.

AGA_t = s_op*d(opex) + s_tax*d(tax per unit) + s_noi*k*d(CPI-U Northeast), applied to rent year t using data through t-1.
Placeholder weights until the Assessor's income-and-expense data (APRA 26-3082) lands; opex index = CPI all items.
Inputs: data/backtest_raw.json (fetch_backtest.py + fetch_acs_hist.py) and data/rolls/*.csv.
Output: data/backtest.json
"""
import csv, json, os, statistics
from fetch_backtest import ROLLS, col, money

HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "data")
raw = json.load(open(os.path.join(D, "backtest_raw.json")))

# ---------------------------------------------------------------- tax per unit
def tax_series():
    """Median tax bill on non-owner-occupied 2-5 family parcels (class 2), by roll year.
    2021-2023 rolls carry one residential levy code (R01); there, non-owner-occupied = no exemption on the parcel."""
    cache = os.path.join(D, "tax_series.json")
    if os.path.exists(cache):
        return json.load(open(cache))
    out = {}
    for y in sorted(ROLLS):
        p = os.path.join(D, "rolls", f"{y}.csv")
        with open(p, newline="", encoding="utf-8-sig") as f:
            r = csv.reader(f); headers = next(r)
            ix = {h: i for i, h in enumerate(headers)}
            c_class = col(headers, "class"); c_levy = col(headers, "levy code", "levy code 1")
            c_tax = col(headers, "total taxes"); c_ex = col(headers, "total exemption", "total exemptions", "total exempt")
            c_ass = col(headers, "total assessment", "total assmt")
            g = {"2_noo": [], "2_oo": [], "1_noo": [], "apt": [], "2_noo_assmt": []}
            for row in r:
                if len(row) < len(headers): continue
                cl = row[ix[c_class]].strip(); lv = row[ix[c_levy]].strip().upper()
                t = money(row[ix[c_tax]]); ex = money(row[ix[c_ex]]) or 0.0; a = money(row[ix[c_ass]])
                if t is None or t <= 0: continue
                if cl == "2":
                    if lv == "R01": noo = ex == 0
                    else: noo = lv.startswith("NO")
                    g["2_noo" if noo else "2_oo"].append(t)
                    if noo and a: g["2_noo_assmt"].append(a)
                elif cl == "1":
                    noo = (ex == 0) if lv == "R01" else lv.startswith("NO")
                    if noo: g["1_noo"].append(t)
                elif cl in ("3", "03-610", "03-11+") or cl.startswith("03"):
                    g["apt"].append(t)
            out[str(y)] = {k: {"n": len(v), "median": statistics.median(v) if v else None,
                               "mean": statistics.fmean(v) if v else None} for k, v in g.items()}
        print("tax", y, {k: (v["n"], round(v["median"] or 0)) for k, v in out[str(y)].items()}, flush=True)
    json.dump(out, open(cache, "w"), indent=1)
    return out

TAX = tax_series()
def T(y, key="2_noo", stat="median"):
    if str(y) in TAX: return TAX[str(y)][key][stat]
    if y == 2014:  # roll not published; geometric midpoint of 2013 and 2015
        return (T(2013, key, stat) * T(2015, key, stat)) ** 0.5
    raise KeyError(y)

# ---------------------------------------------------------------- CPI
cpi_m = raw["cpi_monthly"]
def cpi_avg(y):
    v = [x for k, x in cpi_m.items() if k.startswith(str(y))]
    # 2025 has 11 months: BLS never published October 2025 (the shutdown month)
    return statistics.fmean(v) if len(v) >= 11 else None
cpi_latest = max(cpi_m)                                   # e.g. 2026-09
cpi_12m = cpi_m[cpi_latest] / cpi_m[f"{int(cpi_latest[:4])-1}{cpi_latest[4:]}"] - 1

# ---------------------------------------------------------------- ACS and ZORI
acs = {int(k): v for k, v in raw["acs_b25064"].items()}
zori_m = raw.get("zori_monthly", {})
def zori_avg(y):
    v = [x for k, x in zori_m.items() if k.startswith(str(y))]
    return (statistics.fmean(v), len(v)) if v else (None, 0)

# ---------------------------------------------------------------- the formula
S_TAX_BASIS = {"tax_per_covered_unit": 4120, "acs_median_gross_rent_2024": acs[2024]["estimate"]}
s_tax = 4120 / (12 * acs[2024]["estimate"])      # ~0.24
s_op = 0.30                                        # placeholder: non-tax operating costs / gross rent
s_noi = 1 - s_tax - s_op
PASS_THRESH, PASS_SHARE = 0.05, 0.50               # 13-73: 50% of a tax increase above 5%

def year_inputs(t):
    """Changes observed through year t-1, used to set the cap for rent year t."""
    if t <= 2026:
        d_cpi = cpi_avg(t - 1) / cpi_avg(t - 2) - 1
        cpi_note = f"{t-2}→{t-1} annual averages"
    else:  # 2027: CPI through the latest month, roll 2026 vs 2025
        d_cpi = cpi_12m
        cpi_note = f"12 months to {cpi_latest}"
    d_tax = T(t - 1) / T(t - 2) - 1
    return d_cpi, d_tax, cpi_note

rows = []
for t in range(2015, 2028):
    d_cpi, d_tax, note = year_inputs(t)
    f1 = s_op * d_cpi + s_tax * d_tax + s_noi * 1.00 * d_cpi
    f65 = s_op * d_cpi + s_tax * d_tax + s_noi * 0.65 * d_cpi
    pt = PASS_SHARE * s_tax * (d_tax - PASS_THRESH) if d_tax > PASS_THRESH else 0.0
    rows.append({
        "year": t, "cpi_note": note, "interpolated_tax": t in (2015, 2016),
        "d_cpi": d_cpi, "d_tax": d_tax,
        "flat4": 0.04, "flat4_plus_passthrough": 0.04 + pt, "passthrough": pt,
        "cpi100": d_cpi, "cpi65": 0.65 * d_cpi,
        "formula_k1": f1, "formula_k65": f65,
        "formula_k1_clip": min(max(f1, 0.01), 0.06), "formula_k65_clip": min(max(f65, 0.01), 0.06),
    })

# cumulative indices, base 2014 = 100 (rent year 2015 is the first increase)
def cum(key, upto=2026):
    v = 100.0; out = {2014: 100.0}
    for r in rows:
        if r["year"] > upto: break
        v *= 1 + r[key]; out[r["year"]] = v
    return out
cums = {k: cum(k) for k in ("flat4", "flat4_plus_passthrough", "cpi100", "cpi65", "formula_k1", "formula_k65", "formula_k1_clip", "formula_k65_clip")}
acs_idx = {y: 100 * v["estimate"] / acs[2014]["estimate"] for y, v in acs.items() if y >= 2014}
z15 = zori_avg(2015)[0]
zori_idx = {}
for y in range(2015, 2027):
    a, n = zori_avg(y)
    if a: zori_idx[y] = {"index_2015": 100 * a / z15, "avg": a, "months": n}

out = {
    "weights": {"s_tax": s_tax, "s_op": s_op, "s_noi": s_noi, "basis": S_TAX_BASIS, "opex_index": "CPI-U Northeast all items (placeholder)"},
    "clip": {"floor": 0.01, "ceiling": 0.06},
    "passthrough_rule": {"threshold": PASS_THRESH, "share": PASS_SHARE, "section": "13-73"},
    "cpi_latest_month": cpi_latest, "cpi_12m": cpi_12m,
    "cpi_annual": {y: cpi_avg(y) for y in range(2012, 2026)},
    "tax_median_2_5_noo": {y: T(y) for y in range(2013, 2027)},
    "tax_n_2_5_noo": {y: TAX[str(y)]["2_noo"]["n"] for y in sorted(int(k) for k in TAX)},
    "rows": rows, "cumulative_2014": cums,
    "acs_b25064": {y: v for y, v in acs.items()}, "acs_index_2014": acs_idx,
    "zori_index_2015": zori_idx,
}
json.dump(out, open(os.path.join(D, "backtest.json"), "w"), indent=1, default=float)

print(f"\nweights: s_tax={s_tax:.3f} s_op={s_op:.2f} s_noi={s_noi:.3f}   CPI 12m to {cpi_latest}: {cpi_12m:.2%}\n")
print("year  dCPI   dTax   | flat4  +pass | cpi100 cpi65 | k=1   k=.65 | k=1clip")
for r in rows:
    print(f"{r['year']}  {r['d_cpi']:6.1%} {r['d_tax']:6.1%} | 4.0%  {r['flat4_plus_passthrough']:5.1%} | {r['cpi100']:5.1%} {r['cpi65']:5.1%} | {r['formula_k1']:5.1%} {r['formula_k65']:5.1%} | {r['formula_k1_clip']:5.1%}" + ("  *interp. tax" if r['interpolated_tax'] else ""))
print("\ncumulative 2014=100 → 2026:", {k: round(v[2026], 1) for k, v in cums.items()})
print("ACS median gross rent index (2014=100):", {y: round(v, 1) for y, v in acs_idx.items()})
print("ZORI index (2015=100):", {y: (round(v['index_2015'], 1), v['months']) for y, v in zori_idx.items()})
print("tax medians 2-5 fam NOO:", {y: round(T(y)) for y in range(2013, 2027)})
