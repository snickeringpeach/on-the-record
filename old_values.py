#!/usr/bin/env python3
"""old_values.py - figures this site has corrected, and a check that none of them comes back.

  python3 old_values.py [--site DIR] [--pdf] [--all]     exit 1 if an old value stands outside a corrections list

Reads every page under site/ (visible text, title, meta and share tags, JSON-LD, alt text, scripts, comments) and every csv, json, geojson,
js, txt, xml and py file; --pdf adds the PDFs (needs pdftotext). A corrections list may name an old value: those lines are skipped, by the
same reading check_live.py uses. A rule can say what makes the number right in its place ("unless"), and which pages it is for ("on").
A new correction: add its old value here in the same commit. check_live.py calls check() on what is about to go out. Dec 23 2026."""
import argparse, fnmatch, html, pathlib, re, shutil, subprocess, sys
import check_live as cl

N = lambda n: r"(?<![\w.,$/+])" + n.replace(",", ",?") + r"(?![\d]|,\d|\.\d)"          # a bare number, with or without its commas
D = lambda n: r"\$" + re.escape(n) + r"(?![\d])"
M = lambda n: r"\$" + re.escape(n) + r" ?(?:million|M)\b"
B = lambda n: r"\$" + re.escape(n) + r" ?(?:billion|B)\b"

# (line, old value as a pattern, what replaced it, {on: pages, unless: pattern in the same passage})
R = []
def rule(line, old, new, on="*", unless=None, off=(), year=False): R.append((line, re.compile(old, re.I), new, on.split(), re.compile(unless, re.I) if unless else None, off, year))

# rent (Dec 23)
rule("rent", N("26,165"), "20,860 to 30,796")
rule("rent", N("26,030") + "|" + N("17,659"), "20,860 to 30,796 (the count of Dec 24)")
rule("rent", r"\b69(?:\.4)? ?(?:%|percent)", "about half; 44 to 59 percent", on="rent-stabilization/* index.html wards/* cv.html", unless=r"54\.6|17,?659|\b\d\d ?(?:–|to) ?69")
rule("rent", r"\b60 ?(?:to|–|-) ?65 ?(?:%|percent)|59\.8%|65\.4%", "about half; 44 to 59 percent")
rule("rent", r"\b46 ?(?:to|–|-) ?65 ?(?:%|percent)|most likely 50 to 60", "about half; 44 to 59 percent", on="rent-stabilization/* index.html wards/* cv.html")
rule("rent", N("11,538"), "11,633 to 14,620")
rule("rent", N("27,871") + "|" + N("27,900") + "|" + N("27,736") + "|" + N("19,699"), "23,325 to 32,538 in Ring 1")
rule("rent", N("11,424") + "|" + N("11,416"), "7,253 to 12,827 parcels", on="rent-stabilization/*")
rule("rent", r"\$3\.6 ?(?:to|–|-) ?\$?9\.[56]|\$2\.[67] ?(?:to|–|-) ?\$?9\.[56]", "$3.0 to $11.2 million a year")
rule("rent", N("5,100") + r" (?:households|move)|\b3,500 ?(?:to|–|-) ?5,100\b", "4,100 to 6,000 a year")
rule("rent", r"\b8,500 ?(?:to|–|-) ?12,500\b", "10,000 to 14,800 after three years")
rule("rent", r"\$6\.5 ?(?:to|–|-) ?\$?7\.5 ?M|\$3\.5 ?(?:to|–|-) ?\$?5\.3 ?M", "$3.5 to $5.4 million", on="rent-stabilization/*")
rule("rent", r"\b20\.3 ?(?:to|–|-) ?30\.4 ?%", "20.7 to 31.2%, residential tax codes", on="rent-stabilization/*")
rule("rent", r"\b87 ?(?:%|percent) of rental", "83 to 87 percent", unless=r"\b83\b")
rule("rent", r"\b57 ?(?:%|percent) in Ward 8", "30 to 50 percent, subsidized homes counted")
rule("rent", r"subsidized homes (?:has not been placed|are not in these ward counts)|has not been placed by ward|leaving out subsidized homes", "the wards count subsidized homes (Dec 24)", on="rent-stabilization/* index.html wards/*")
rule("rent", r"(?<!vetoed )final text covers|\bthe ordinance covers\b", "the vetoed text would cover")
rule("rent", r"\+33%|(?:rose|prices)[^.]{0,40}\b33%", "38%, 2015 to 2026", on="rent-stabilization/*", unless=r"\b38%")
rule("rent", r"\b7 of 54 Providence", "69 HUD properties")

# Off the Roll, the 2028 page, terms, coming up (Dec 23)
MALL = r"mall|Providence Place"
rule("roll", r"(?:%s)[^.]{0,160}(?:\$500,000|\$0\.5 ?(?:M\b|million))|\$500,000[^.]{0,60}(?:%s)" % (MALL, MALL), "about $1.2 million a year; $1,163,325 in fiscal 2025", unless=r"\$1\.2 million|1,163,|1,182,")
rule("roll", r"(?:%s)[^.]{0,120}\$1(?:\.0+)? ?(?:M\b|million)|~\$1(?:\.00?)? ?M\b" % MALL, "about $1.2 million a year; $1,163,325 in fiscal 2025", unless=r"\$1\.2 million|1,163,|1,182,")
rule("roll", M("24.9") + "|" + M("26.8"), "$21.3 million, the mall's bill at the full commercial rate", off=("housing/*", "offers/*", "off-the-roll/boston/*", "off-the-roll/terms/*"))      # Boston hospitals there
rule("roll", B("7.18"), "$7.08 billion private on the 2025 roll", unless=r"7\.08")
rule("roll", r"\"private\": 7179543500|\"homestead_saves\": 389\b", "$7.08 billion private; the churches row −$370", on="off-the-roll/data/*")
rule("roll", M("19.0"), "$17.8 million on the 2025 roll, $14.9 million on the 2026 roll")
rule("roll", M("33.9"), "$32.6 million on the 2025 roll")
rule("roll", r"20,140 (?:owner|homes)[^.]{0,60}exempt", "4,363 homes have an exemption", unless="4,?363")
rule("roll", r"\b34 parcels", "the bills are on other lots in the same agreements")
rule("roll", r"each with its bill on another lot|\"every_one_in_an_agreement_billed_on_another_lot\": true|\"billed_on_another_lot\": 68", "all but 50 Convent St., unit B (Dec 24)", on="off-the-roll/*")
rule("roll", M("575.5") + "|" + N("575,472,600"), "$575.9 million, Providence College on the 2025 roll", on="off-the-roll/*")
rule("roll", r"Every organization on the (?:2025 )?roll", "every owner of exempt or agreement property (Dec 24)", on="off-the-roll/*")
rule("roll", M("648.4") + "|City of Providence,public,government,338,", "$812.7 million, the City on the 2026 roll with the 12 school lots (Dec 25)", on="off-the-roll/*", unless=r"812\.7")
rule("roll", r"already exempt, under a tax agreement", "exempt on the roll, but billed $2.42 million under its agreement in 2025 (Dec 26)", on="off-the-roll/*")
rule("roll", D("9,493,343"), "$10,493,343")
rule("roll", r"\$45\.7 ?(?:million|M)", "$140.4 million, Moses Brown", on="off-the-roll/*")
rule("roll", M("231.6"), "$329.1 million")
rule("roll", r"\$625,000", "$612,000, fiscal 2025", on="off-the-roll/* index.html coming-up/*")
rule("roll", r"(?:four|4)\s+tax.stabilization agreements[^.]{0,20} end|twenty[^.]{0,30}agreements end", "two end in 2028; larger ones in 2029 and 2030")
rule("roll", r"−\$389|−\$944", "−$370 and −$899", unless="before owners were sorted")
rule("roll", r"\b80 owners", "67 owners on the 2026 roll", year=True, unless="2025 roll")
rule("roll", B("12.51"), "$12.54 billion on the 2026 roll", year=True, unless=r"2025|^\S+$")
rule("roll", B("10.58"), "$10.77 billion on the 2026 roll", year=True, unless=r"2025|^\S+$")
rule("roll", r"\$3\.00 (?:in cash|cash|per)|\$5\.93", "$3.03 and $5.98, fiscal 2026", year=True, unless="fiscal 2025")
rule("roll", r"\$14\.2 ?(?:million|M)", "$14.3 million, fiscal 2026", year=True, on="off-the-roll/* index.html cv.html", unless="fiscal 2025")

rule("coming up", r"No right turns on red downtown|ban goes citywide in January 2028", "vetoed Dec. 23; starts only on an override, and citywide takes another vote", on="coming-up/* index.html")

# crash counts by ward, and the 2028 headline (branch year-turn, Dec 26)
rule("wards", N("1,150") + "|" + N("1,637") + "|" + N("2,064") + "|" + N("3,612"), "1,495, 1,411, 2,288 and 3,249 crashes in Wards 14, 5, 6 and 4", on="wards/*")
rule("311", r"Not answered (?:yet|as of)|Some may be reports begun online", "the City answered on Dec. 15 and 18", on="311/*")
rule("311", r"waive the fee on Nov\. 20 and again", "the City declined on Dec. 14 and Dec. 15", on="311/*")
rule("roll", r"Whether any has been paid has not been reported|no payment from it has been found|no payment found\)", "the City received the first $218,937 of back taxes on Oct. 1; no payment in lieu of taxes is reported", on="off-the-roll/*")
rule("cliffs", r"two institutional payments change", "one does: Brown's", on="cliffs/* index.html")

# Downtown Ledger
rule("downtown", r"Master Plan[^.]{0,20} in May 2026", "July 15, 2025")
rule("downtown", r"listed closed|\bEvery block\b|downtown-ledger/streets/|\"place_checks\"", "the street pages and their listings were taken down (Dec 26)", on="downtown-ledger/* index.html about/* sitemap.xml")

# the sewer page and Compared
rule("sewer", r"\$626", "a 2014 figure, about $877 in July 2026 dollars", unless=r"2014|877")
rule("sewer", N("64,046"), "a 2014 projection for 2026", unless="2014|project")
rule("sewer", r"(?:for a|the) (?:combined-sewer )?tunnel now estimated|biggest debt|more than doubled since 2014", "$1.4 billion is the estimate for Phase III, a project cost", on="index.html sewer/* about/* compared/* cv.html")
rule("sewer", r"(?:every|each) Providence home[^.]{0,60}\$309", "residential buildings of up to six units, and condominiums")
rule("compared", B("1.72"), "about $1.97 billion")
rule("compared", D("22,400") + "|" + D("10,800"), "about $12,400 a household at most")
rule("compared", D("11,513"), "about $11,700")
rule("compared", D("380,565"), "$391,217")
rule("compared", r"\$4\.74 billion|\$3\.7[–-]4\.74", "$3.7 billion")
rule("compared", r"\$254 (?:a|per)\b", "about $193 a property", on="compared/*")
rule("compared", r"\b87 of 173|\b87 approved", "88 of 173")
rule("compared", r"authorized in December 2024", "January 2025")
rule("compared", r"inland Hialeah", "northwest Hialeah and Miami Lakes only")

# Inside the Line
rule("barrier", r"\b(?:589|590)\b[^.]{0,40}polic", "584 insured units under 216 policies")
rule("barrier", D("4,120"), "$3,894, the median policy behind the barrier", unless="covered unit|4,060")
rule("barrier", D("2,183"), "$1,849, zone V")
rule("barrier", N("9,493"), "9,217 people within half a mile")
rule("barrier", D("23,100"), "$22,900", on="inside-the-line/* index.html compared/*")
rule("barrier", r"\b81 (?:high|harbor|days)|on 81 days", "79 days by Providence dates")
rule("barrier", r"\b75 (?:coastal|parcels)|\b301 acres", "68 parcels on 283 acres")
rule("barrier", r"\b522 (?:parcels|lots)|\b293 acres", "509 parcels on 282 acres")
rule("barrier", r"\b190 closures|\b190 times", "190 operations: 161 closures and 29 tests")
rule("barrier", r"closes? the (?:river )?gates when (?:the|a storm) tide is (?:forecast|expected) to reach", "about 7.68 feet is the Corps' closing level; it decides when to close")
rule("barrier", r"r = 0\.2[^.]{0,40}114|114 closures: r", "113 of those closures")
rule("barrier", r"Civil Engineers[^.]{0,30}1961", "April 1962")
rule("barrier", r"\$811 in East Providence", "$800")
rule("barrier", r"12 to 15 f(?:t|eet)[^.]{0,60}low end", "12 to 17 feet")
rule("barrier", r"83% chance[^.]{0,80}historic El Ni", "1 in 4 for November to January, the December 10 outlook", unless="October 8|Oct\\. 8|December 10")
rule("barrier", r"no matching NID location|mostly from 2010", "all 73 dams placed; ratings mostly dated 2025")
rule("barrier", r"249 (?:claims )?(?:were )?paid", "249 filed, 226 paid")
rule("barrier", r"\bdry to 22 ft|more than a mile beyond the river maps", "off the river maps; about a mile")
rule("barrier", r"2020-11-16,[^\n]*(?<!,7\.0),6\.7,", "7 outside, 6.7 inside", on="*.csv")

# El Nino, housing, bike crashes, 311
rule("el nino", r"no (?:fish )?survey (?:from|between)? ?1967", "winter flounder were counted every year")
rule("el nino", r"1950[–-]51 to 2025", "1949–50 to 2025–26")
rule("housing", N("1,681"), "1,830 homes, January to October 2026", on="housing/* index.html", year=True)
rule("housing", r"\b300 ?new homes", "346, January to October 2026", year=True)
rule("housing", r"\b697 of the homes|\b683 of 1,013", "674 (26%) and 661 (65%)")
rule("housing", r"Figure 2\.1, the .multi", "Figure 2.3")
rule("bike", r"6,000 to 8,000 (?:fewer )?crashes|report[_ ]?number\"", "5,500 to 8,200 in 2015 through 2018", on="bike-crashes/*")
rule("311", N("15,735") + "|" + N("23,433"), "15,897 of 23,680, read Dec 22", year=True)
rule("311", r"\b833 (?:of the )?records", "1,013 last changed on Feb. 25, 2026", on="311/*")
rule("311", r"\(855\) ?743-1102", "911 or 1-800-640-1595 for gas", on="311/*")

# whales, bears, manatees
rule("whales", r"\b88% of strike|88%\s*(?:\(7 of 8|Fair)|\b7 of 8\b", "3 of 5 (60%)", on="replays/* index.html work.html", unless=r"Corrected Dec\. 2\d, 2026: (?:was|this line)")
rule("whales", r"\b4 of 5\b[^.]{0,60}(?:strike|top 5%)", "3 of 5 (60%)", on="replays/*", unless=r"positions used before|placed by hand|was rebuilt|Corrected Dec\. 2\d, 2026: (?:was|this line)")
rule("whales", N("31,368") + r"|\b178 (?:records|events)", "31,358 and 168")
rule("whales", r"\b13\.5% is a share|\b13\.5% of the year", "12.5%", on="replays/*")
rule("whales", N("1,518"), "1,565 lethal-weighted ship km a day", on="replays/*")
rule("bears", r"differs? from Moln.r[^.]{0,30}in three|(?<!not an )upper bound on fasting", "four differences; not an upper bound", on="replays/*")
rule("manatees", r"\b67% of (?:boat|watercraft)|carcass the state recovered|every death on record, 1974", "76%, beside 74% of other carcasses; every carcass on record", on="replays/* work.html index.html")

# wildfire: the forecast page's list of tests keeps each row as it was run, and says so
RUN = r"registered|\bbars?\b|W-[A-Z]|Beside|Mark set|\[\d*\.?\d+,|area-time ranked"
rule("wildfire", r"\b240 (?:western )?(?:fire )?starts", "238 starts", on="replays/* index.html work.html", unless=RUN)
rule("wildfire", r"\b(?:the West's |of )69(?: town| by|:|\b)", "66 town fires", on="replays/*", unless=RUN)
rule("wildfire", r"\b(?:35|33) of (?:California's )?44|\b44 town-fire", "33 of 41", on="replays/*", unless=RUN)
rule("wildfire", r"\b9\.3 ?h(?:ours)?\b", "a range, median 3.0 hours", on="replays/*", unless="Mati")
rule("wildfire", r"about 1\.7(?:×| times) too high", "about 2.0 times, California as a whole", on="replays/*")
rule("wildfire", r"\b0\.787\b|\b0\.716\b", "0.785 against 0.715, with the missing fires in", on="replays/index.html replays/wildfire/index.html replays/wildfire/forecast/*", unless=r"registered|this page gave|W-[A-Z]")
rule("wildfire", r"\b282 thousand\b", "464 thousand acres", on="replays/*")
rule("wildfire", r"\bof the 62\b|\bWest's 62\b", "61", on="replays/*", unless=RUN)

# fire response: calls placed again (Dec 26)
rule("fire", N("5,231") + r"|\b25% *over|about the same as Ward 5", "3,457 calls and 21% in Ward 5, or 4,262 and 27% (Dec 26)", on="fire-response/*")
rule("fire", N("90,814") + "|" + N("135,539") + "|" + N("10,513") + "|" + N("3,696"), "91,726 medical of 136,923 placed; 9,129 not; Ward 2 has 3,781", on="fire-response/* index.html")
rule("fire", r"\b55 percent (?:in|of) Ward 2|Ward 2 was again slowest|Ward 10 is among the two fastest", "54 percent; 75 calls are too few to rank; only Ward 2's place is firm", on="fire-response/* index.html")
rule("fire", r"widened by 1\.3 minutes|\"did_mean\": 1\.311", "1.2 minutes and 14 points", on="fire-response/*")

# Liam's own pages (check with --site on that folder)
rule("cv", r"Completed MS coursework", "M.S. program in Mathematics; 30 credits earned, no degree conferred")
rule("cv", r"datetime=\"2026-06-12\"|June 12, 2026", "June 15, 2026", on="index.html writing.html cv.html")

# (page or file, words in the passage, why it may stay)
KEEP = [
    ("rent-stabilization/index.html", "26,030 (69.0%)", "the top of the range, in a table that gives both ends"),
    ("rent-stabilization/data/owner_range.json", "", "holds both ends of the range"),
    ("off-the-roll/data/exempt-groups.json", "", "as first published, with a note in the file that gives the corrected figures"),
    ("off-the-roll/data/roll-summary.json", "575472600", "as first published: its owners are as the roll spells them, each spelling apart"),
    ("off-the-roll/data/roll-2026.json", '"homestead_saves": 389', "under 2025_as_published"),
    ("replays/right-whale/index.html", "the 7 of 8 was cold", "the source line, naming the check of the figure it replaced"),
    ("off-the-roll/data/incidence.json", "", "as first published, with a note in the file that gives the corrected figures"),
]

TEXT = {".csv", ".json", ".geojson", ".js", ".txt", ".xml", ".py"}


def flat(s): return re.sub(r"\s+", " ", html.unescape(s)).strip()


def passages(f, b):
    """(where, text) for everything in a file that can carry a figure; corrections lists left out"""
    s = b.decode("utf-8", "replace")
    if not f.endswith(".html"):
        s = re.sub(r'"(?:Correction|Corrected)\b[^"\\]*(?:\\.[^"\\]*)*"', '""', s)      # a correction kept in a data file
        for i, line in enumerate(s.splitlines(), 1): yield f"line {i}", line
        return
    p = cl.Lines(); p.feed(s); p.close(); p.flush()
    for t, boxed, _, _ in p.out:
        if not (boxed or cl.CORR.match(t)): yield "text", t
    for t in re.findall(r"(?is)<title[^>]*>(.*?)</title>", s): yield "title", flat(t)
    for t in re.findall(r"(?is)<meta\b[^>]*>", s):
        m = re.search(r"""(?is)\bcontent=("|')(.*?)\1""", t)
        if m: yield "meta", flat(m[2])
    for t in re.findall(r"""(?is)\b(?:alt|aria-label|title|datetime)="([^"]*)\"""", s): yield "attribute", flat(t)
    for t in re.findall(r"(?is)<time[^>]*>", s): yield "attribute", t
    for t in re.findall(r"(?is)<script\b[^>]*>(.*?)</script>", s):
        for x in t.splitlines(): yield "script", x
    for t in re.findall(r"(?s)<!--(.*?)-->", s): yield "comment", flat(t)


def check(files, year=False):
    """files: {path under site/: bytes}. Returns [(path, where, line, matched, passage, new)]; year adds figures only out of date"""
    out = []
    for f, b in sorted(files.items()):
        if pathlib.PurePosixPath(f).suffix not in TEXT | {".html"} or "vendor" in f or b is None: continue
        rules = [r for r in R if any(fnmatch.fnmatch(f, g) for g in r[3]) and not any(fnmatch.fnmatch(f, g) for g in r[5]) and (year or not r[6])]
        if not f.endswith(".html"):                              # a data file is read whole first: most hold none of this
            s = b.decode("utf-8", "replace"); rules = [r for r in rules if r[1].search(s)]
        if not rules: continue
        for where, t in passages(f, b):
            if not re.search(r"\d|ordinance|debt|survey|bound|record", t): continue
            for line, old, new, _, unless, _, _ in rules:
                for m in old.finditer(t):
                    if unless and unless.search(t[max(0, m.start() - 300):m.end() + 300]): continue
                    if any(fnmatch.fnmatch(f, k) and w in t for k, w, _ in KEEP): continue
                    out.append((f, where, line, m[0], t[max(0, m.start() - 90):m.end() + 90], new)); break
    return out


def main():
    p = argparse.ArgumentParser(); p.add_argument("--site", default=str(pathlib.Path(__file__).resolve().parent / "site"))
    p.add_argument("--pdf", action="store_true"); p.add_argument("--all", action="store_true", help="also figures that are only a year old")
    a = p.parse_args(); root = pathlib.Path(a.site)
    files = {f.relative_to(root).as_posix(): f.read_bytes() for f in root.rglob("*") if f.is_file() and f.suffix in TEXT | {".html"}}
    if not files: sys.exit("old_values: nothing there to read")
    if a.pdf:
        if not shutil.which("pdftotext"): sys.exit("old_values: --pdf needs pdftotext")
        for f in root.rglob("*.pdf"): files[f.relative_to(root).as_posix() + ".txt"] = flat(subprocess.run(["pdftotext", str(f), "-"], capture_output=True, check=True).stdout.decode("utf-8", "replace")).replace(". ", ".\n").encode()
    bad = check(files, a.all)
    for f, where, line, old, t, new in bad: print(f"  /{f}  [{line}, {where}]  {old!r}  now {new}\n      ...{t}...")
    print(f"old_values: {len(files)} files, {len(R)} old values, " + (f"{len(bad)} STILL STANDING" if bad else "none standing"))
    sys.exit(bool(bad))


if __name__ == "__main__": main()
