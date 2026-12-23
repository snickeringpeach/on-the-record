# Slate: what runs, what's coming, what we have
As of Oct 1 2026. Everything under **Pieces** is Claude's suggestion **[C]**: the angles, the order and the dates. The numbers are from the files named next to them.

**Dec 22 2026:** a Dec 14 build did publish the three pages below; they were taken down Dec 22 on Liam's yes, and build.py's fold() now leaves them out by name.

**Before any ./deploy (found Dec 8, 2:30am):** fold() copies a sibling's git-ignored files, and this repo doesn't ignore them. inside-the-line ignores its local, not-deployed branch pages (site/index-branch.html, site/replay/upper-bay-sensors/, Dec 8 2:08am and 2:11am), so a plain ./deploy would publish them. Until that chat releases or removes them, publish with a path-limited commit (git add only your own site/ paths, then push as snickeringpeach), as the rent-stabilization rings release did. For the rent pages: ./publish_rent.

## 1. Release schedule (from civic-writing/substack-posts/pushed.json)
| When | Piece | Where |
|---|---|---|
| Oct 1, 12:00 | Clause R | Providence, on the record. The only piece scheduled there. I couldn't confirm from here that it went live. |
| — | The Tailor, two-doors-both-closed, ripta-transit-center, rent-roof-clause-eye | personal Substack: unpublished drafts with **no schedule** (checked Oct 1). Nothing fires. rent-roof-clause-eye still needs three fixes before it runs anywhere: cut the [COUNCIL] bracket unless Gardner is attributable; "who supports it" → "who has said he would reintroduce it"; "five volunteers" → paid part-time board (13-84(f)); "recommended exactly this" → "recommended the principle". |

Nothing is scheduled on either publication.

## 2. Data: what each project has and what it's missing
| Project | In hand | Missing | Arrives / who acts |
|---|---|---|---|
| **Off the Roll** | 2025 roll and CAMA; TSA auditor report (66 agreements); state PILOT, FY25 and FY26; 2023 college schedule | Care New England renewal; Brown University Health's 2026 payment; Providence Place after 2028; why 34 TSA parcels bill $0; state PILOT split by institution (still modeled); **CharterCARE: the Mar 4 2025 back-tax accord and whether a PILOT was ever signed** | PC's 30 parcels: 26-2565, ~Oct 15. The rest are questions for the Assessor or Grondin. |
| **Downtown Ledger** | 30 rows; walk network; measured lines; method settled Oct 1 | Every row is `research`, none verified by you, so field walks are needed; the APRA (drafted Sept 30, filed?) | You |
| **Inside the Line** | elevation, near-tanks table, O&M cost | Corps closure log with reasons (26-326, rolling, ~Oct 2); the 357 correction still owed to ecoRI | Corps; you to Bonnie |
| **Coming up** | 21 dated items plus further-out items | Council agendas past Oct 1 (posted weekly); the date Brown actually files with CPC (deadline Oct 20) | Refresh every Monday |
| **PVD311** (pvd311/SCOPE.md) | Scope; Boston as the test bed | All Providence case data | 26-2497/98/99, ~Oct 10. Boston needs one curl on your Mac. |
| **Crash hotspots** | 26-373, produced to you Oct 6 (505,572 crashes, 2015 – Sept 14 2026, with pedestrian and bicyclist counts); crash_hotspots_373.py re-run Oct 6; bike map live at /bike-crashes | Why 2024–25 Providence Police reports look thin; State Police reports lost coordinates after 2016 | Questions for RIDOT |
| **Zoo** | lease; $7.17M in payments; 12 yrs of USDA inspections | Vicki's answers; APHIS files; PO 574069 backup | Oct 9; open; ~Oct 27 |
| **WaterFire** | sweeping cost per lighting; PM2.5 through Sept 30 | river sediment, 475 Valley St (26-2293) | Oct 21 |
| **Heat / code enforcement** | n/a | 26-2304 complaints; Judiciary landlord-tenant filings | Oct 21; early to mid Oct. Promised to Beltran first. |
| **Rent stabilization in rings** (/rent-stabilization/rings/, live Dec 8; rings.py folds ../rent-coverage/rings/site and stops the build if the source page changes under its edits) | Rings, ward dark map, cap backtest 2015–2027, dials; code and data beside the page. **Five corrections queued (a list at the top, dated), ship with the next ./publish_rent:** Montgomery County's 26% is an upper bound (its 17,032 registered units include exempt ones); the backtest set the flat 4% to 2026 against the median to 2024 (year for year: +42% vs +52%); the registry's low end used Mountain View's 2022–23 fee ($96) beside the others' 2025–26 fees (its 2025–26 fee is $130: Ring 1 $3.6–9.6M, was $2.7–9.6M); a 1% drop in covered parcels' value moves ~$750,000 onto other taxpayers at a fixed levy, not $1.1M (that is what comes off their own bills; they pay their share of the higher rate); Berkeley's 1995 standard indexed net income at 100%, not 0.65 (0.65 is what its 1995 report weighed) | The January text, which may differ from the vetoed one Ring 3 describes. ACS 2025 (night/out/ACS2025.md) | Council in January; Liam on ACS 2025 |
| **Rent stabilization: held, Dec 8 night** (the text is in ../rent-coverage/night/rent_night_held.py, the private repo, so it stays out of this public one; ./preview_rings to look, touches nothing in site/; ./publish_rent --release-night releases it) | How the City got 'fewer than 44 percent' from its own workpaper (26-2542) and the steps to the count; the mixed-use buildings the count leaves out; the cap weights now that the Assessor keeps no I&E records (26-3082), checked against the 2024 Rental Housing Finance Survey (and capital work, which rides on CPI: 16–24% of rent in two-to-fours); covered buildings with open code cases (26-2304) against 13-71(e) and 13-74(f), and the lead clause's reach (90% of covered apartments pre-1978; RIDOH's 2023 count: 11% of pre-1980 rentals certified; the Providence count is a drafted, unfiled RIDOH ask, records/asks/2026-12-08/); if the registry comes later: when rents went on record in seven places, from when rent control began | Liam's OK | ./publish_rent --release-night |
| **Bulletin re-pulls due in Oct** | n/a | barrier Oct 2 · landlord-tenant Oct 8 · dismissed counts Oct 9 · rent coverage, exempt share, JWU Oct 15 · PM2.5 Oct 18 · crash and bike Oct 21 · enrollment Oct 23 · electricity and gas Oct 31 | Scripts exist for all but the records-fed rows |

**New on the record today, not yet on the site:** under the Mar 4 2025 accord, CharterCARE's first quarterly back-tax payment to Providence, **$218,937, is due today (Oct 1 2026)**. It is the first of 17 and covers about $3.7M of the **$10.29M** owed for 2024–25 (GoLocal; WPRI). The 2025 roll still bills 825 Chalkstone $2,418,027 under the 2014 CharterCARE TSA (Ord. 2014-25 No. 315). That treaty's preamble says it exists because a for-profit hospital costs the City its state PILOT. The hospitals are now nonprofit, so the bill goes to zero unless a PILOT replaces it, and the accord called for negotiating one within 45 days of closing. Whether that happened is not on the record. → Add to Coming up and to Off the Roll's "Not yet on the record."

## 3. Drafts (written Oct 1; all in civic-writing/pieces/, status: draft)
Each file's front matter lists what's Claude's (`claude:`) and what's still needed before it can run (`open:`). An independent fact-check pass ran Oct 1. Its corrections are in the files; the questions it raised are in each `open:`.

**Can run once one or two answers come back**
| Piece | Needs | Window |
|---|---|---|
| chartercare-first-payment | Grondin: was the Oct 1 installment paid? is there a PILOT? (CharterCARE's own 45-day PILOT deadline passed Apr 20) | this week (AG plan due Fri Oct 2) |
| tsa-22-of-66 | read one pre-2021 TSA ordinance's default clause; the auditor's reply on 350 Eddy; Brown on 342 Eddy | any week |
| mall-18-cents | one payment figure from Finance (statute: 10% of ~$5.9M to the City ≈ $500–600K; ProJo 2022: $1,006,234; the site says ~$1M); whether the 2027 revaluation is full | before Oct 24 |
| brown-count | the walk; check the site lots; 277 Brook carries a homestead exemption although Brown owns it (ask the assessor) | before Oct 20 or Nov 17 |
| state-pilot-line | the FY2028 gap from the November conferences; which year the $139.8M base belongs to | ~Nov 10 |

**Frame written; waiting on records or dates**
| Piece | Waiting on | When |
|---|---|---|
| new-deal-ii-the-offer (ecoRI) | your two scenes, the potholes paragraph, the ending; the form walk; 26-2497 | October slot |
| zoo-two-zebras (Eye) | Vicki's answers; the APHIS FOIA; [LAW] is yours | Oct 9 → |
| pc-29-parcels | 26-2565 (why); a walk on Lucille/Ventura | ~Oct 15 |
| ten-hotspots | Re-run on 26-373 done Oct 6 (new ten; Broad St as the pedestrian/bike list). Needs: the walk at each corner, Olneyville Square as one or two, City and RIDOT on the record | Walk now → Jan |
| waterfire-season-itemized | sediment (26-2293); the last lightings' sweeping costs and air | Oct 21 / Nov 7 |
| brown-endowment-vs-city | Brown's FY2026 report | mid-Oct |
| winter-bills | the final electric rate; the Nov 1 gas charge | ~Nov 1 |
| what-the-next-mayor-inherits | the election; the pension valuation; update every figure | week of Jan 4 |
