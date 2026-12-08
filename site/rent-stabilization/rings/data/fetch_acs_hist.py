#!/usr/bin/env python3
"""ACS 1-year B25064 (median gross rent), Providence city, 2013-2019 from the sequence-based summary files,
2021+ from the table-based files; plus Zillow ZORI for Providence city. Merges into data/backtest_raw.json."""
import csv, io, json, os, subprocess, zipfile

HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "data")
RAW = os.path.join(D, "backtest_raw.json")
raw = json.load(open(RAW))
acs = {int(k): v for k, v in raw.get("acs_b25064", {}).items()}

def curl(url, out):
    subprocess.run(["curl", "-sL", "-m", "120", url, "-o", out], check=True)
    return out

# ---- sequence-based, 2013-2019 ----
for y in range(2013, 2020):
    if y in acs: continue
    base = f"https://www2.census.gov/programs-surveys/acs/summary_file/{y}"
    lookup = None
    for cand in ["documentation/user_tools/ACS_1yr_Seq_Table_Number_Lookup.txt",
                 "documentation/user_tools/Sequence_Number_and_Table_Number_Lookup.txt",
                 "documentation/user_tools/ACS_1yr_Seq_Table_Number_Lookup.csv"]:
        p = f"/tmp/lookup_{y}.txt"
        r = subprocess.run(["curl", "-sL", "-m", "120", "-o", p, "-w", "%{http_code}", f"{base}/{cand}"], capture_output=True, text=True)
        if r.stdout.strip() == "200" and os.path.getsize(p) > 10000:
            lookup = p; break
    if not lookup:
        print(y, "no lookup"); continue
    seq = start = None
    with open(lookup, newline="", encoding="latin-1") as f:
        rows = list(csv.reader(f))
    hdr = [h.strip().lower() for h in rows[0]]
    ti = hdr.index("table id"); si = hdr.index("sequence number"); sp = hdr.index("start position")
    for r in rows[1:]:
        if r[ti].strip() == "B25064" and r[sp].strip() not in ("", " "):
            try:
                seq = int(r[si]); start = int(float(r[sp])); break
            except ValueError:
                pass
    if seq is None:
        print(y, "B25064 not in lookup"); continue
    zp = f"/tmp/ri1yr_{y}.zip"
    if not os.path.exists(zp):
        curl(f"{base}/data/1_year_by_state/RhodeIsland_All_Geographies.zip", zp)
    z = zipfile.ZipFile(zp)
    names = z.namelist()
    g = [n for n in names if n.lower().startswith(f"g{y}1ri") and n.lower().endswith(".csv")][0]
    e = [n for n in names if n.lower().startswith(f"e{y}1ri{seq:04d}")][0]
    m = [n for n in names if n.lower().startswith(f"m{y}1ri{seq:04d}")][0]
    logrec = None
    for r in csv.reader(io.TextIOWrapper(z.open(g), encoding="latin-1")):
        if len(r) > 49 and r[2] == "160" and r[49].startswith("Providence city"):
            logrec = r[4]; break
    if logrec is None:
        print(y, "no Providence logrecno"); continue
    est = moe = None
    for r in csv.reader(io.TextIOWrapper(z.open(e), encoding="latin-1")):
        if r[5] == logrec:
            est = r[start - 1]; break
    for r in csv.reader(io.TextIOWrapper(z.open(m), encoding="latin-1")):
        if r[5] == logrec:
            moe = r[start - 1]; break
    try:
        acs[y] = {"estimate": float(est), "error": float(moe)}
    except (TypeError, ValueError):
        print(y, "bad value", est, moe); continue
    print(y, acs[y])

# ---- table-based, 2021+ ----
for y in (2021, 2022, 2023, 2024):
    if y in acs: continue
    p = curl(f"https://www2.census.gov/programs-surveys/acs/summary_file/{y}/table-based-SF/data/1YRData/acsdt1y{y}-b25064.dat", f"/tmp/b25064_{y}.dat")
    for line in open(p, encoding="latin-1"):
        if line.startswith("1600000US4459000"):
            f = line.rstrip("\n").split("|")
            acs[y] = {"estimate": float(f[1]), "error": float(f[2])}
            print(y, acs[y])

raw["acs_b25064"] = {str(k): v for k, v in sorted(acs.items())}

# ---- Zillow ZORI, Providence city ----
zp = "/tmp/zori_city.csv"
curl("https://files.zillowstatic.com/research/public_csvs/zori/City_zori_uc_sfrcondomfr_sm_month.csv", zp)
with open(zp, newline="", encoding="utf-8") as f:
    r = csv.DictReader(f)
    for row in r:
        if row["RegionName"] == "Providence" and row["StateName"] == "RI":
            zori = {k: float(v) for k, v in row.items() if k[:2] == "20" and v}
            raw["zori_monthly"] = zori
            print("ZORI", min(zori), max(zori), len(zori))
            break

json.dump(raw, open(RAW, "w"), indent=1)
print("merged")
