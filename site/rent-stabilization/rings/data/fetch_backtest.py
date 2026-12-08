#!/usr/bin/env python3
"""Pull the raw inputs for the cap backtest. Runs on the Mac (the cloud box can't reach bls.gov).

Writes:
  data/rolls/{year}.csv          Providence property tax rolls (Socrata CSV export)
  data/backtest_raw.json         CPI-U Northeast monthly (BLS v1 API), ACS B25064 1-yr, roll summaries
"""
import csv, json, os, statistics, subprocess, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "data")
ROLLS = {
    2013: "a6uy-vymr", 2015: "r8g6-9zdt", 2016: "czje-unnn", 2017: "ku9m-5rhr",
    2018: "yghh-hsch", 2019: "twey-459r", 2020: "y9h5-fefu", 2021: "fawc-z8zq",
    2022: "c3q4-f95q", 2023: "fd8d-n74v", 2024: "xvti-7dtw", 2025: "6ub4-iebe", 2026: "p9dd-mw2m",
}

def get(url, data=None, headers=None):
    req = urllib.request.Request(url, data=data, headers=headers or {})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()

# ---- 1. rolls -------------------------------------------------------------
def fetch_rolls():
    os.makedirs(os.path.join(D, "rolls"), exist_ok=True)
    for y, sid in ROLLS.items():
        p = os.path.join(D, "rolls", f"{y}.csv")
        if os.path.exists(p) and os.path.getsize(p) > 100000:
            continue
        url = f"https://data.providenceri.gov/api/views/{sid}/rows.csv?accessType=DOWNLOAD"
        print("roll", y, flush=True)
        subprocess.run(["curl", "-sL", "-m", "300", url, "-o", p], check=True)

def norm(h):
    return h.strip().lower().replace("_", " ").replace("-", " ").replace(".", "")

def col(headers, *cands):
    hn = [norm(h) for h in headers]
    for c in cands:
        if c in hn:
            return headers[hn.index(c)]
    raise KeyError(f"{cands} not in {headers}")

def money(s):
    s = (s or "").replace("$", "").replace(",", "").strip()
    try:
        return float(s)
    except ValueError:
        return None

def roll_summary():
    """Per year, per (class, levy) : count, median tax, mean tax, sum tax, median assessment."""
    out = {}
    for y in sorted(ROLLS):
        p = os.path.join(D, "rolls", f"{y}.csv")
        with open(p, newline="", encoding="utf-8-sig") as f:
            r = csv.reader(f)
            headers = next(r)
            c_class = col(headers, "class")
            c_desc = col(headers, "class desc", "class descrip", "short desc")
            c_levy = col(headers, "levy code", "levy code 1")
            c_tax = col(headers, "total taxes")
            c_ass = col(headers, "total assessment", "total assmt")
            ix = {h: i for i, h in enumerate(headers)}
            groups = {}
            for row in r:
                if len(row) < len(headers):
                    continue
                k = (row[ix[c_class]].strip(), row[ix[c_levy]].strip())
                t = money(row[ix[c_tax]]); a = money(row[ix[c_ass]])
                if t is None:
                    continue
                g = groups.setdefault(k, {"desc": row[ix[c_desc]].strip(), "tax": [], "ass": []})
                g["tax"].append(t)
                if a is not None:
                    g["ass"].append(a)
        summ = {}
        for k, g in groups.items():
            tx = [t for t in g["tax"] if t > 0]
            if len(tx) < 20:
                continue
            summ[f"{k[0]}|{k[1]}"] = {
                "class": k[0], "levy": k[1], "desc": g["desc"], "n": len(tx),
                "median_tax": statistics.median(tx), "mean_tax": statistics.fmean(tx), "sum_tax": sum(tx),
                "median_assmt": statistics.median(g["ass"]) if g["ass"] else None,
            }
        out[y] = summ
        print("summarised", y, len(summ), "groups", flush=True)
    return out

# ---- 2. BLS CPI-U Northeast ------------------------------------------------
def fetch_cpi():
    series = ["CUUR0100SA0"]
    monthly = {}
    for (a, b) in [(2012, 2021), (2017, 2026)]:
        body = json.dumps({"seriesid": series, "startyear": str(a), "endyear": str(b)}).encode()
        raw = get("https://api.bls.gov/publicAPI/v1/timeseries/data/", body, {"Content-Type": "application/json"})
        j = json.loads(raw)
        if j.get("status") != "REQUEST_SUCCEEDED":
            print("BLS", j.get("status"), j.get("message"), file=sys.stderr)
        for s in j["Results"]["series"]:
            for d in s["data"]:
                if d["period"].startswith("M") and d["period"] != "M13":
                    try:
                        monthly[f"{d['year']}-{d['period'][1:]}"] = float(d["value"])
                    except ValueError:
                        pass
    return dict(sorted(monthly.items()))

# ---- 3. ACS B25064 1-year, Providence city ----------------------------------
def fetch_acs():
    out = {}
    for y in range(2012, 2025):
        if y == 2020:
            continue
        url = f"https://api.censusreporter.org/1.0/data/show/acs{y}_1yr?table_ids=B25064&geo_ids=16000US4459000"
        try:
            j = json.loads(get(url))
            d = j["data"]["16000US4459000"]["B25064"]
            out[y] = {"estimate": d["estimate"]["B25064001"], "error": d["error"]["B25064001"]}
        except Exception as e:
            print("ACS", y, e, file=sys.stderr)
    return out

if __name__ == "__main__":
    fetch_rolls()
    raw = {"rolls": roll_summary(), "cpi_monthly": fetch_cpi(), "acs_b25064": fetch_acs()}
    with open(os.path.join(D, "backtest_raw.json"), "w") as f:
        json.dump(raw, f, indent=1)
    print("wrote backtest_raw.json")
