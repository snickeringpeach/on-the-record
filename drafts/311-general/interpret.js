/* The generalized 311: a resident's words -> four levels (explicit, category, domain, abstract), the owner at each,
   and whether the words read as a different public problem than the type they match. Dec 9 2026, Claude for Liam.
   Built on the desk's matcher (../desk/matcher.js, v6, unchanged) and the ladder (../ladder/ladder_*.csv, via
   general-data.json from build_data.py). No AI model, no network. Every rule below is Claude's [C].
   v1 written before any scoring, from RESULT.md section 2 and the build prompt's named moves (REGISTRATION.md). */
(function (root) {
  "use strict";
  var M = (typeof module !== "undefined" && module.exports) ? null : root.DeskMatcher;
  var VERSION = "v2";
  // Reading rules: the resident's own words override the matched type's abstract when one fires (first match wins).
  // rx must hit and needs must hit; unless, if it hits, cancels the rule.
  // v2 (dev revision 1, from reading dev misses): noise first; bus stops and street-level crisis added; rats split by
  // cause (business -> health, trash set out -> clean public space, other outdoor -> health); a sidewalk with trash or
  // dumped items on it is a cleanliness problem, not a walkability one; the words-only override needs a wider margin.
  var RULES = [
    { code: "QUIET", why: "noise",
      rx: /\bnoise\b|\bnoisy\b|\bloud\b|\bmusic\b|\bblasting\b|\bparty\b|\bparties\b|\byelling\b|\bscreaming\b|\bhonking\b|\bdecibel|\balarm (is |keeps |going|has been)/,
      needs: /./, unless: /\bloud (crack|bang) (and|then) (the )?(light|wire|tree)/ },
    { code: "TRANSIT", why: "a bus stop or transit stop",
      rx: /\bbus (stop|sign|shelter|lane)s?\b|\bmbta\b|\bt stop\b|\bbus ?stop\b/, needs: /./ },
    { code: "CRISIS", why: "needles, drug use or human waste in public",
      rx: /\bneedles?\b|\bsyringes?\b|drug paraphernalia|\bhuman (feces|waste|excrement)\b|\bencampments?\b|\bhomeless\b/, needs: /./ },
    { code: "ROAD", why: "a bike lane that is blocked or broken",
      rx: /\bbike ?lanes?\b|\bbicycle lanes?\b|\bbike paths?\b|\bcycle ?tracks?\b|\bbike bureau\b/,
      needs: /block|park|car\b|cars\b|truck|van\b|vehicle|deliver|uber|lyft|idl|stopp|barrier|bollard|post|flex|plastic|knock|damag|broken|missing|danger/ },
    { code: "WALK", why: "a sidewalk that is blocked or can't be walked",
      rx: /\bside ?walks?\b|\bcurb ?(cut|ramp)s?\b|\bwheelchairs?\b|\bstrollers?\b|\bwalk(ing)? in the (street|road)\b/,
      needs: /block|park|car\b|cars\b|truck|van\b|vehicle|bush|branch|hedge|overgr|vine|ice\b|icy|snow|shovel|impass|can'?t walk|cannot walk|no room|ramp|walk(ing)? in the (street|road)/,
      unless: /\b(pothole|street light|streetlight)\b|trash|garbage|litter|bags?\b|mattress|bottles|glass|dump|missed|pick ?up/ },
    { code: "HEALTH", why: "rats at a business",
      rx: /\brats?\b|\brodents?\b|\bmice\b/, needs: /restaurant|store|business|shop|market|dumpster|bakery|deli\b|cafe/ },
    { code: "CLEAN", why: "rats drawn by trash set out on the street",
      rx: /\brats?\b|\brodents?\b/, needs: /trash|garbage|bags?\b|barrels?|bins?\b/,
      unless: /\b(my|our|the) (apartment|unit|kitchen|bathroom|bedroom|ceiling|walls?|basement)\b|\blandlord\b/ },
    { code: "HEALTH", why: "rats outdoors",
      rx: /\brats?\b|\brodents?\b/,
      needs: /outside|out front|yard|street|alley|sidewalk|park\b|burrow|holes?\b|construction|vacant|lot\b|neighbou?r|running|everywhere/,
      unless: /\b(my|our|the) (apartment|unit|kitchen|bathroom|bedroom|ceiling|walls?|basement)\b|\blandlord\b|\binside (my|our|the) (home|house|apartment|unit)\b/ },
    { code: "HEALTH", why: "food safety at a business",
      rx: /\brestaurant\b|\bkitchen staff\b|\bfood (truck|establishment|store)\b|\bdeli\b|\bbakery\b|\bsupermarket\b|\bgrocery\b/,
      needs: /rat|mice|mouse|roach|pest|dirty|unsanitary|filth|food|gloves/ }
  ];
  var PERSIST = /\bagain\b|\bstill\b|\bfor (weeks|months|years|days)\b|\b(several|many|multiple|few|two|three|\d+) (weeks|months|years|times)\b|\b(weeks|months|years) (now|ago)\b|\bover a (week|month|year)\b|\bfor (over |more than )?(a|the past|the last) (week|month|year|while)\b|\breported (this |it )?(before|already|previously|multiple|many|several|numerous|countless|\d+)\b|\bprevious(ly)? (report|request|case|ticket)s?\b|\balready (reported|called|submitted|filed)\b|\b(keeps|kept|continues|continued|repeatedly|constantly|ongoing|recurring|every (day|night|week|morning)|daily|nightly|chronic)\b|\b(second|third|fourth|fifth|\d+(st|nd|rd|th)) time\b|\bnever (fixed|came|addressed|done|responded)\b|\bclosed (without|but)\b/;
  // v1: the pooled reading of both cities' types overrode the matched type's abstract when it led by 2.0. On dev it was
  // right 25 times in 52 (and 5 in 14 at 4.0), so v2 drops it: with no rule, the abstract is the matched type's.
  var MARGIN = Infinity;

  function lower(t) { return String(t || "").toLowerCase().replace(/[’']/g, "'"); }
  function firstSentence(t) {
    var s = String(t || "").replace(/\s+/g, " ").trim(), m = s.match(/^(.{8,}?[.!?])(\s|$)/);
    s = m ? m[1] : s;
    return s.length > 160 ? s.slice(0, 157).replace(/\s+\S*$/, "") + "..." : s;
  }
  function build(data, matcher) {
    M = matcher || M;
    var G = { data: data, city: {}, pooled: null };
    var pool = [];
    Object.keys(data.cities).forEach(function (c) {
      var C = data.cities[c];
      G.city[c] = { idx: M.build(C.types.map(function (t) { return { name: t.name, description: t.match_text, cases: t.cases }; })),
                    byName: {} };
      C.types.forEach(function (t) {
        G.city[c].byName[t.name] = t;
        pool.push({ name: c + "|" + t.name, description: t.match_text, cases: t.cases, abstract: t.ladder.abstract });
      });
    });
    G.pooled = M.build(pool);
    G.poolAbs = {}; pool.forEach(function (p) { G.poolAbs[p.name] = p.abstract; });
    return G;
  }
  function absByCode(G, code) { return G.data.abstracts_by_code[code]; }
  function readAbstract(G, text, typeAbstract) {
    var t = lower(text);
    for (var i = 0; i < RULES.length; i++) {
      var r = RULES[i];
      if (r.rx.test(t) && r.needs.test(t) && !(r.unless && r.unless.test(t)))
        return { abstract: absByCode(G, r.code), by: "rule", why: r.why };
    }
    var best = {}, ranked = M.rank(G.pooled, text);
    ranked.forEach(function (x) { var a = G.poolAbs[x.name]; if (x.score > 0 && !(a in best)) best[a] = x.score; });
    var top = null; Object.keys(best).forEach(function (a) { if (!top || best[a] > best[top]) top = a; });
    var sT = best[typeAbstract] || 0;
    if (top && top !== typeAbstract && best[top] >= sT + MARGIN)
      return { abstract: top, by: "words", why: "the words match " + top.toLowerCase() + " types more closely" };
    return { abstract: typeAbstract, by: "type", why: "" };
  }
  function interpret(G, city, text, opts) {
    opts = opts || {};
    var C = G.data.cities[city], I = G.city[city];
    var ranked = String(text || "").trim().split(/\s+/).length >= 2 ? M.rank(I.idx, text).filter(function (x) { return x.score > 0; }) : [];
    var top = ranked.slice(0, 3).map(function (x) { return I.byName[x.name]; });
    var chosen = opts.type ? I.byName[opts.type] : (ranked.length && ranked[0].score >= (opts.minScore || 0) ? top[0] : I.byName[C.catch_all]);
    var L = chosen.ladder;
    var read = readAbstract(G, text, L.abstract);
    var persistText = PERSIST.test(lower(text));
    return {
      version: VERSION, city: city, type: chosen, candidates: top,
      explicit: { said: firstSentence(text), owner: L.explicit_owner, share: L.explicit_owner_share, status: L.explicit_status },
      category: { name: chosen.name, owner: L.category_owner, share: L.category_owner_share, status: L.category_status },
      domain: { name: L.domain, owner: L.domain_owner, share: L.domain_owner_share, status: L.domain_status },
      abstract: { name: read.abstract, owner: G.data.owners[city][read.abstract] },
      typeAbstract: { name: L.abstract, owner: G.data.owners[city][L.abstract] },
      differs: read.abstract !== L.abstract, reading: read,
      persist: { said: !!opts.persistAnswer, inText: persistText }
    };
  }
  var api = { build: build, interpret: interpret, readAbstract: readAbstract, PERSIST: PERSIST, RULES: RULES, VERSION: VERSION };
  if (typeof module !== "undefined" && module.exports) module.exports = api; else root.General311 = api;
})(this);
