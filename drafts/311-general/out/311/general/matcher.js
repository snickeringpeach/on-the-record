/* Providence 311 desk: a resident's sentence -> the City's own case types.
   Shared by the page (/311/desk/) and test_matcher.mjs. No AI model, no network: a word match (BM25)
   against each case type's name (counted twice) and the City's own description of it.
   Word list written in one pass on Dec 8 2026, before the first test run (see REGISTRATION.md).
   v2 (same night): phrases, more residents' words, "park" in parking types, a light frequency prior; revised on the
   dev half of residents' own text from Boston and New Haven (REGISTRATION-2.md). v3: a few more words, same dev half. v4: dropped "full". v5: the stemmer no longer
   cuts "speed" to "spe" (no -ed/-ing cut from -eed words or vowel-less stems); "down" is a stopword in residents' text
   ("knocked", "fell", "tipped" still reach downed types); "road" no longer pulls "roadway". Frozen before the test half. */
(function (root) {
  "use strict";
  // Dropped from residents' sentences (checked on the raw word, before stemming).
  var BETA = 2;
  var STOP = {};
  ("a about above after again against all also am an and any are as at be because been before being below between both but by can " +
   "could did do does doing during each few for from further had has have having he her here hers herself him himself his how i if in " +
   "into is it its itself just let me more most my myself no nor not now of off on once only or other our ours out over own same she " +
   "should so some such than that the their theirs them then there these they this those through to too under until up very was we were " +
   "what when where which while who whom why will with would you your yours yourself like get got dont doesnt isnt wasnt cant wont hasnt " +
   "havent didnt im ive thats theres one two week weeks day days month months every always never someone something anything everything " +
   "still really since been ago lot lots please thanks thank hi hello block blocks blocked blocking today now again constantly " +
   "currently actually completely whole down").split(" ").forEach(function (w) { STOP[w] = 1; });
  // Words that run through most of the City's descriptions and so say nothing about which type a report is.
  var BOIL = {};
  ("report reports reported reporting provide providing provided include including detail details description describe specific " +
   "specify possible exact location locations photo photos photograph photographs helpful help request requests requesting requested " +
   "information info concern concerns issue issues city pvd311 submit service type make sure etc ie eg also any other directly call " +
   "number contact urgent matter matters real time immediately should may will need needed note please visit link website www https " +
   "http com gov org providenceri ri rhode island providence much many well").split(" ").forEach(function (w) { BOIL[w] = 1; });
  // Residents' words -> the City's words. One pass, before the first test run.
  var SYN = {
    garbage: ["trash"], rubbish: ["trash"], litter: ["trash"], littering: ["trash"], junk: ["trash", "debris"],
    scrap: ["debris"], metal: ["debris"], glass: ["debris"], shards: ["debris"],
    lamp: ["light", "street"], lamppost: ["light", "pole"], streetlight: ["street", "light"], streetlights: ["street", "light"],
    post: ["pole"], tipped: ["lean", "down"], fallen: ["down"], fell: ["down"], leaning: ["lean"],
    loud: ["noise"], music: ["noise"], party: ["noise"], parties: ["noise"], yelling: ["noise"], fireworks: ["noise"],
    rat: ["rodent"], rats: ["rodent"], mice: ["rodent"], mouse: ["rodent"], roach: ["vermin"], roaches: ["vermin"],
    cockroach: ["vermin"], cockroaches: ["vermin"], bedbug: ["vermin"], bedbugs: ["vermin"],
    needle: ["syringe"], needles: ["syringe"],
    tent: ["encampment"], tents: ["encampment"], camp: ["encampment"], homeless: ["encampment"],
    puddle: ["flood"], ice: ["snow"], icy: ["snow", "salt"], slippery: ["snow", "salt"], unplowed: ["snow", "plow"],
    fast: ["speed"], racing: ["speed"], speeders: ["speed"], speeder: ["speed"],
    bump: ["traffic", "calm"], bumps: ["traffic", "calm"], hump: ["traffic", "calm"], humps: ["traffic", "calm"],
    hole: ["pothole"], holes: ["pothole"],
    crack: ["repair", "damage"], cracked: ["repair", "damage"], uneven: ["repair", "damage"], lifted: ["repair", "damage"],
    heaved: ["repair", "damage"], trip: ["repair"],
    branch: ["tree"], branches: ["tree"], limb: ["tree"], limbs: ["tree"],
    stoplight: ["traffic", "signal"], stoplights: ["traffic", "signal"],
    car: ["vehicle"], cars: ["vehicle"], truck: ["vehicle"], van: ["vehicle"],
    driveway: ["parking"],
    mattress: ["dump"], couch: ["dump"], sofa: ["dump"], furniture: ["dump"], fridge: ["dump"], refrigerator: ["dump"],
    bin: ["bin"], barrel: ["bin"], barrels: ["bin"], toter: ["bin"], cart: ["bin"],
    pickup: ["pick"], collected: ["pick"], collection: ["pick"],
    grate: ["drain"], grates: ["drain"], basin: ["drain", "catch"], sewer: ["drain", "sewage"],
    clogged: ["block"], wire: ["wire"], wires: ["wire"],
    gushing: ["leak", "broken", "pipe"], spraying: ["leak", "pipe"], spewing: ["leak", "pipe"], leaky: ["leak"],
    brown: ["color"], rusty: ["color"], cloudy: ["color"], discolored: ["color"],
    library: ["owned", "property"],
    playground: ["park"], swing: ["park"], swings: ["park"], slide: ["park"], bench: ["park"], benches: ["park"],
    median: ["traffic", "island", "public"],
    raccoon: ["animal"], squirrel: ["animal"], deer: ["animal"], possum: ["animal"], opossum: ["animal"], skunk: ["animal"],
    bird: ["animal"], cat: ["animal"], rabbit: ["animal"], goose: ["animal"],
    landlord: ["housing"], apartment: ["housing"], tenant: ["housing"], mold: ["housing"],
    smashed: ["broken"], shattered: ["broken"],
    knocked: ["down"],
    // v2, Dec 8 2026, from the dev half of the residents'-words test (REGISTRATION-2.md)
    ticket: ["parking"], tickets: ["parking"], tow: ["parking"], towed: ["parking"], towing: ["parking"], parked: ["illegal"],
    illegally: ["illegal"], veh: ["vehicle"], handicap: ["accessible"], handicapped: ["accessible"],
    trail: ["park"], trails: ["park"], field: ["park"], fields: ["park"], court: ["park"], chips: ["park"],
    weeds: ["overgrowth", "grass"], weed: ["overgrowth", "grass"], bushes: ["overgrowth"], landscaping: ["overgrowth"], overgrowth: ["grass"],
    unkept: ["overgrowth", "vacant"], unmaintained: ["overgrowth", "vacant"], neglected: ["overgrowth", "vacant"],
    button: ["signal"], beacon: ["signal"], blinking: ["signal"], timing: ["signal"], synchronized: ["signal"], trafficsignal: ["traffic", "signal"],
    curb: ["sidewalk"], curbs: ["sidewalk"], pavers: ["sidewalk", "repair"], paver: ["sidewalk", "repair"], brick: ["sidewalk"], bricks: ["sidewalk"],
    raised: ["repair"], leaves: ["sweep", "debris", "yard"], basket: ["trash", "public"], baskets: ["trash", "public"], pond: ["flood"], ponding: ["flood"],
    privateproperty: ["private", "property"],
    // v3, same night, second look at dev
    recycle: ["recycling", "trash"], emptied: ["pick", "miss"], leaf: ["yard", "waste", "sweep"],
    pet: ["animal"], snake: ["animal"], python: ["animal"], coyote: ["animal"], fox: ["animal"],
    paving: ["street", "repair"], repave: ["street", "repair"], dip: ["pothole"],
    tv: ["dump"], television: ["dump"], appliance: ["dump"], appliances: ["dump"]
  };
  // v2: phrases first, so "traffic light" is a signal, not a street light, and "parking lot" is private property
  var PHRASES = [
    [/\b(traffic|stop|red|green|yellow) ?lights?\b|\bwalk (sign|signal)s?\b|\bpedestrian (light|signal|button|crossing light)s?\b|\bcrossing (light|signal)s?\b|\bflashing (light|beacon)s?\b/g, " trafficsignal "],
    [/\bstreet ?(light|lamp)s?\b/g, " streetlight "], [/\blight ?poles?\b|\blamp ?posts?\b/g, " streetlight pole "],
    [/\bparking lots?\b/g, " lot privateproperty "], [/\b(back|front) ?yards?\b/g, " privateproperty "],
    [/\b(trash|garbage|recycling) (bins?|cans?|carts?|barrels?|totes?)\b/g, " $1 bin "], [/\b(trash|garbage) bags?\b/g, " trash "],
    [/\bpick(ed)? ?up\b|\bpock up\b/g, " pick "], [/\bside ?walks?\b/g, " sidewalk "],
    [/\bstanding water\b|\bfilled with water\b|\bwater across\b/g, " flood "], [/\bover ?grown\b/g, " overgrowth "],
    [/\bdouble[- ]parked\b/g, " parked "],
    [/\bpedestrian signs?\b/g, " trafficsignal "], [/\b(water|drinking) fountains?\b/g, " park fountain "],
    [/\bcurb ?cuts?\b/g, " accessible ramp "], [/\byard waste\b/g, " yard waste pick "]
  ];
  function phrases(t) { PHRASES.forEach(function (p) { t = t.replace(p[0], p[1]); }); return t; }
  function stem(w) {
    if (w === "parking" || w === "parked") return "parking";
    if (w.length <= 3) return w;
    if (/ies$/.test(w) && w.length > 4) return w.slice(0, -3) + "y";
    if (/sses$/.test(w)) return w.slice(0, -2);
    if (/ing$/.test(w) && w.length > 5 && /[aeiouy]/.test(w.slice(0, -3))) { w = w.slice(0, -3); if (/(.)\1$/.test(w) && !/(ll|ss|zz)$/.test(w)) w = w.slice(0, -1); return w; }
    if (/ed$/.test(w) && w.length > 4 && !/eed$/.test(w) && /[aeiouy]/.test(w.slice(0, -2))) { w = w.slice(0, -2); if (/(.)\1$/.test(w) && !/(ll|ss|zz)$/.test(w)) w = w.slice(0, -1); return w; }
    if (/(ch|sh|x|z)es$/.test(w)) return w.slice(0, -2);
    if (/s$/.test(w) && !/(ss|us|is)$/.test(w)) return w.slice(0, -1);
    return w;
  }
  function words(text) {
    return String(text || "").toLowerCase().replace(/[’']/g, "").replace(/[^a-z0-9]+/g, " ").trim().split(" ").filter(Boolean);
  }
  // City text -> stems (boilerplate out). Resident text -> stems plus synonym stems (weight 0.7).
  // v6: the City's text keeps every word and also gains the compounds the phrase pass makes from it ("Street Light" -> streetlight),
  // so a resident's "street light" and the City's "Street Light" meet on the same tokens
  function cityTokens(text) {
    var out = [], raw = words(text), seen = {};
    raw.forEach(function (w) { seen[w] = 1; if (!STOP[w] && !BOIL[w]) out.push(stem(w)); });
    words(phrases(String(text || "").toLowerCase())).forEach(function (w) { if (!seen[w] && !STOP[w] && !BOIL[w]) out.push(stem(w)); });
    return out;
  }
  function residentTerms(text) {
    var terms = {};
    words(phrases(String(text || "").toLowerCase())).forEach(function (w) {
      if (STOP[w]) return;
      var s = stem(w);
      if (!BOIL[w]) terms[s] = Math.max(terms[s] || 0, 1);
      (SYN[w] || []).forEach(function (x) { var t = stem(x); terms[t] = Math.max(terms[t] || 0, 1); });
    });
    return terms;
  }
  function build(types) {
    // types: [{name, description, cases}]
    var docs = types.map(function (t) {
      var toks = cityTokens(t.name).concat(cityTokens(t.name), cityTokens(t.description));
      // v2: in a parking type, the City's "park" is the verb
      if (/parking/i.test(t.name)) toks = toks.map(function (x) { return x === "park" ? "parking" : x; });
      var tf = {};
      toks.forEach(function (x) { tf[x] = (tf[x] || 0) + 1; });
      var nm = {}; cityTokens(t.name).forEach(function (x) { nm[x] = 1; });
      return { t: t, tf: tf, len: toks.length, name: Object.keys(nm) };
    });
    var df = {}, N = docs.length, avg = 0;
    docs.forEach(function (d) { avg += d.len; Object.keys(d.tf).forEach(function (x) { df[x] = (df[x] || 0) + 1; }); });
    avg /= N;
    return { docs: docs, df: df, N: N, avg: avg };
  }
  function rank(index, text, k1, b) {
    k1 = k1 || 1.2; b = b == null ? 0.6 : b;
    var q = residentTerms(text), keys = Object.keys(q);
    var out = index.docs.map(function (d) {
      var s = 0, hits = [];
      keys.forEach(function (x) {
        var f = d.tf[x]; if (!f) return;
        var idf = Math.log(1 + (index.N - index.df[x] + 0.5) / (index.df[x] + 0.5));
        s += q[x] * idf * f * (k1 + 1) / (f + k1 * (1 - b + b * d.len / index.avg));
        hits.push(x);
      });
      // ties go to the type residents use more (the City's record), never past a real word match
      // v2: a light prior for types residents use more, in the City's own record
      s += s > 0 ? 0.25 * Math.log(1 + (d.t.cases || 0)) / Math.LN10 : 0;
      // v6: of two types that match, the one whose whole name the resident's words cover comes first
      // ("Decorative Street Light Issue" needs "decorative"; "Report Street Light Issue" needs nothing more)
      if (s > 0 && d.name.length) s += BETA * d.name.filter(function (x) { return q[x]; }).length / d.name.length;
      return { name: d.t.name, score: s, hits: hits };
    });
    out.sort(function (a, b2) { return b2.score - a.score || (a.name < b2.name ? -1 : 1); });
    return out;
  }
  var api = { build: build, rank: rank, residentTerms: residentTerms, cityTokens: cityTokens, stem: stem };
  if (typeof module !== "undefined" && module.exports) module.exports = api; else root.DeskMatcher = api;
})(this);
