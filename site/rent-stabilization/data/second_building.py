#!/usr/bin/env python3
"""second_building.py: the range if no small landlord filed the proof the vetoed text asks for a second building (13-78(n)). Writes second_building.json.

Runs whole_count.py's own rules with that exemption switched off. A building it no longer exempts goes on to the other rules: some are new, and
at the low end an owner whose tax bill goes to the building is still taken to live there. Subsidized homes are added as in whole_count.py."""
import collections, json, os
import whole_count as W
HERE = os.path.dirname(os.path.abspath(__file__))

def main():
    src = open(W.__file__).read()
    for old, new in (('port[x["who"]] <= 2 and x["who"] in lives: return SEC', 'False: return SEC'), ('port[x["who"]] <= 1 and x["who"] in lives: return SEC', 'False: return SEC'),
                     ('and port[x["who"]] == 2\n', 'and False\n')):
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    ns = {"__name__": "no_filings", "__file__": W.__file__}; exec(compile(src, "whole_count.py without the second building", "exec"), ns); X = ns["sort_all"](); Z = json.load(open(os.path.join(HERE, "whole_count.json"))); out = {}
    for e in ("top", "bottom"):
        t = collections.Counter()
        for x in X: t[x[e][0]] += x[e][1]
        assert not any("second" in k for k in t) and t[W.HUD] == 358
        tot = sum(t.values()) + Z[e]["subsidized_added"]; out[e] = dict(covered=t[W.COV], rental_homes=tot, share=round(100 * t[W.COV] / tot, 2))
    json.dump(out, open(os.path.join(HERE, "second_building.json"), "w"), indent=1); print(out)

if __name__ == "__main__": main()
