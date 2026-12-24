"""El Niño 2026–27 and Rhode Island: the series page. B193, Oct 9 2026.
Rendered from ../el-nino (PLAN.md for the brief and piece list; figs/ for the four figures, their CSVs and README).
Called from build.py: el_nino.render(page, e, SITE, DATELINE). Not published until Liam says deploy.
Left out on purpose: all draft text (../el-nino/drafts are drafts; pieces are listed by title as "coming"),
PLAN.md's [C] readings and run order, and every number not printed in a figure.
Captions and source lines are the figure folder's README "Shows" and "Sources" columns, verbatim; figure 3 carries
the GSO data-use credit line. Only the derived CSVs are copied, never the raw trawl file.
Dec 23 2026: figures redrawn after the audit (plan/cold65/audit-elnino), in their own folder, each with a phone version.
Dec 24 2026: figure 4 redrawn on EIA's Dec 23 release; the other three are the same files."""
import pathlib, shutil

F = pathlib.Path(__file__).parent.parent / "el-nino" / "figs-2026-12-24"

FIGS = [
    ("1_providence_winters", "Nov–Mar precipitation, Nov–Apr snowfall (1998–99 missing), Dec–Feb mean temperature, 1949–50 to 2025–26, by class; seven winters are strong El Niños",
     "NOAA CPC RONI; ACIS &#8220;Providence Area&#8221; via NRCC"),
    ("2_river_peaks", "Annual peak flow, Pawtuxet (Cranston), Woonasquatucket (Centerdale), Moshassuck (Providence), years with an El Niño winter colored, whatever month the peak came (26 of the 74 colored peaks fell outside November–March)",
     "USGS peak streamflow 01116500, 01114500, 01114000; RONI"),
    ("3_flounder_vs_temperature", "Fox Island winter flounder per tow, and Jan–Mar bottom temperature, 1959–2024 (no winter bottom temperature on record for 1965 or 1967–77)",
     "URI Graduate School of Oceanography and RI DEM, Narragansett Bay Fish Trawl Survey"),
    ("4_heating_oil_vs_hdd", "RI heating oil, Oct–Mar average by season, El Niño seasons marked, with two weekly prices from this season: $6.13 on Oct 5 2026 and $4.78 on Dec 21 2026. Prices are before tax and not adjusted for inflation",
     "EIA weekly RI No. 2 heating oil residential price, released Dec 23 2026; RONI. The CSV also carries Nov–Mar HDD"),
]

PIECES = ["What&#8217;s coming", "Rivers, basements and who pays", "Homes and budgets", "Health",
          "On land: plants and animals", "In the bay", "Do they sense it?"]

def render(page, e, SITE, DATELINE):
    out = SITE / "el-nino"; (out / "figs").mkdir(parents=True, exist_ok=True)
    for f, _, _ in FIGS:
        for ext in (".png", "_phone.png", ".csv"):
            shutil.copy(F / (f + ext), out / "figs" / (f + ext))
    b = ['<main><div class="dateline">PROVIDENCE · UPDATED DEC. 24, 2026</div>',
         '<p class="cite" style="border-left:3px solid var(--record);padding-left:10px">Correction, Dec. 23, 2026: This page said there was no fish survey from 1967 to 1977. There was: winter flounder were counted every year, and what is missing is the winter bottom temperature, for 1965 and 1967 to 1977. The flounder chart left those years out, among them its highest, 362.5 fish a tow in 1968; it now shows them. The NOAA sentence below was given without its date, November 1997. The river chart stopped the Pawtuxet at 2022, before its second-highest peak on record, Dec. 19, 2023, and its colors could be read as winter floods; they mark the year, not the month. The heating oil chart ran the Oct. 5 price across the page as this season&#8217;s; by Dec. 14 it had fallen to $4.73. The winters chart gave its first winter as 1950–51, not 1949–50, and called November–April snowfall the whole season&#8217;s.</p>',
         '<h1>El Niño 2026–27 and Rhode Island</h1>',
         '<p class="deck">A series on El Niño and its effects in Rhode Island, for people and for plants, animals and marine life.</p>',
         '<p>NOAA&#8217;s <a href="https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/ensostuff/states/ri.disc.html">page for Rhode Island</a>, last updated in November 1997: &#8220;Although El Niño may have an impact on Rhode Island, historically there has not been a consistent response.&#8221;</p>',
         '<p>Winters here are classed by December–February RONI, the Relative ONI, NOAA&#8217;s index since February 2026: strong at +1.5 or more, El Niño at +0.5 or more, La Niña at &#8722;0.5 or less.</p>',
         '<h2>The record</h2>']
    for i, (f, shows, src) in enumerate(FIGS, 1):
        b.append(f'<figure style="margin:24px 0"><picture><source media="(max-width:560px)" srcset="figs/{f}_phone.png"><img src="figs/{f}.png" alt="Figure {i}: {shows}" style="max-width:100%;height:auto;display:block" loading="lazy"></picture>'
                 f'<figcaption>{shows}</figcaption>'
                 f'<p class="cite">Source: {src}. Data: <a href="figs/{f}.csv">{f}.csv</a></p></figure>')
    b.append('<h2>The series</h2><div class="tablewrap"><table><tr><th></th><th>Piece</th><th>Status</th></tr>')
    for i, t in enumerate(PIECES, 1):
        b.append(f'<tr><td>{i}</td><td>{t}</td><td>Coming</td></tr>')
    b.append('</table></div></main>')
    (out / "index.html").write_text(page("El Niño — Providence, on the record",
        "El Niño 2026–27 and Rhode Island: four figures from the public record, and the series to come.", "../", "".join(b), "el-nino/"))
    return {"n_figs": len(FIGS), "n_pieces": len(PIECES)}
