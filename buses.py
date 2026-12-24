"""The weekend bus that didn't come back: RIPTA's Sept 27 2025 cuts, from its own timetables. Dec 23 2026, published on Liam's yes.
Figures: ../transit/before-after (e631a29, 8f06fc5), read cold in ../plan/cold65/transit-cuts (9f566fe). Fixed text: nothing here moves with a new feed.
Called from build.py: buses.render(page, SITE)."""

TITLE = "The weekend bus that didn’t come back — Providence, on the record"
DESC = "RIPTA's September 2025 cuts, from its own timetables: about 26,800 Rhode Island homes lost a Saturday bus, a Sunday bus or both."

def main():
    b = ['<main><div class="dateline">RHODE ISLAND · DEC. 23, 2026</div>',
         '<h1>The Weekend Bus That Didn&#8217;t Come Back</h1>',
         '<p class="deck">In September 2025, RIPTA&#8217;s cuts took the Saturday bus, the Sunday bus or both from about 26,800 Rhode Island homes. Nearly all of them still lack at least one of those days.</p>',
         '<p class="byline">By Liam Freaney · from RIPTA&#8217;s timetables and the 2020 Census</p>',
         '<div class="big"><div><b>26,800</b><span>homes lost bus service within a quarter mile on Saturday, on Sunday or on both</span></div>'
         '<div><b>19,000</b><span>of them were left with no weekend bus at all</span></div>'
         '<div><b>14,200</b><span>have no weekend bus today</span></div></div>',
         '<h2>What was cut</h2>',
         '<p>On Sept. 27, 2025, facing a <a href="https://www.yahoo.com/news/articles/ripta-board-approves-less-drastic-001306995.html">budget gap of about $10 million</a>, RIPTA cut service on more than 40 of its 67 routes. I compared the timetable in force the day before with the one that replaced it.</p>',
         '<p>About 26,800 Rhode Island homes lost bus service within a quarter mile on Saturday, on Sunday, or on both. For about 19,000 of them, that left no weekend bus at all. The other 7,800 kept a Saturday bus and lost Sunday. All of them still had a weekday bus.</p>',
         '<p>Seven routes stopped running on Saturday (18, 23, 58, 68, 69, 75 and 76) and seven on Sunday (6, 16, 23, 35, 68, 69 and 75). Leaving out summer routes, the system lost 26 percent of its Saturday trips, 28 percent of its Sunday trips and 13 percent of its weekday trips.</p>',
         '<div class="tablewrap"><table><tr><th>Trips a day, summer routes left out</th><th class="n">Before</th><th class="n">After</th><th class="n">Change</th></tr>'
         '<tr><td>Weekday</td><td class="n">2,639</td><td class="n">2,306</td><td class="n">&#8722;13%</td></tr>'
         '<tr><td>Saturday</td><td class="n">1,901</td><td class="n">1,405</td><td class="n">&#8722;26%</td></tr>'
         '<tr><td>Sunday</td><td class="n">1,400</td><td class="n">1,011</td><td class="n">&#8722;28%</td></tr></table></div>',
         '<h2>What has come back</h2>',
         '<p>In <a href="https://ripta.com/node/863">January 2026</a>, RIPTA brought back limited Saturday service on Route 69: eight trips, where there had been 32. On the December 2026 timetable, about 14,200 of those homes have no weekend bus within a quarter mile, and about 12,500 have one on Saturday but not Sunday.</p>',
         '<p>RIPTA also runs vans that riders <a href="https://turnto10.com/news/local/ripta-expands-flex-on-demand-service-to-pascoag-slatersville-woonsocket-manville-rideshare-service-trips-book-app-vans-pilot-program-june-25-2026">book by app or phone</a>, on weekends in parts of Narragansett and South Kingstown and on Saturdays in parts of Newport and Middletown. I didn&#8217;t count them. About 5,700 of the 26,800 homes are in those four towns.</p>',
         '<h2>What is planned</h2>',
         '<p>On Dec. 17, 2026, RIPTA&#8217;s board <a href="https://rhodeislandcurrent.com/2026/12/17/ri-transit-board-looks-to-restore-bus-service-but-15-3m-budget-gap-looms/">approved a spending plan</a> for the fiscal year that starts in July 2027. It would add 40 drivers, and it is $15.3 million short unless the state fills the gap. RIPTA says more drivers would let it start with crowding on its busiest routes, including the R-Line and routes 20, 22, 31 and 56. None of those five lost its weekend service.</p>',
         '<h2>How this was counted</h2>',
         '<p>I counted homes near a stop on the printed timetable, using the 2020 Census, which includes empty and summer homes. About 24,500 of the 26,800 were lived in. Distance is a straight line, so the walk can be longer. About 10,500 of these homes have another weekend bus within half a mile on every day they lost. This doesn&#8217;t count riders.</p>',
         '<p class="cite">RIPTA timetable files for Sept. 3&#8211;26, 2025, from Sept. 27, 2025, and December 2026 (<a href="https://mobilitydatabase.org/feeds/gtfs/mdb-624">Mobility Database</a>; Internet Archive). RIPTA, <a href="https://ripta.com/node/282">list of September 2025 changes</a>. Homes: Census Bureau, 2020 Census housing units by block.</p></main>']
    return "".join(b)

def render(page, SITE):
    (SITE / "buses").mkdir(exist_ok=True)
    (SITE / "buses" / "index.html").write_text(page(TITLE, DESC, "../", main(), "buses/"))
