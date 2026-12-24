"""The tax-sale counts on /wards/: the built page, its data file and the correction's own figures, all against data/tax-sale-wards.json."""
import html, json, pathlib, re
import wards_page
H = pathlib.Path(__file__).parent; J = json.load(open(H / "data/tax-sale-wards.json")); T = {o["ward"]: o for o in J["wards"]}
A, O, B = "tax_sale_2026", "tax_sale_2026_owner_occ", "tax_sale_all_three"
assert sorted(T) == list(range(1, 16)) and all(set(o) == {"ward", A, O, B} for o in T.values())          # totals only
assert sum(o[A] for o in T.values()) == 668 == J["properties_listed"]["2026"] - 1 and sum(o[B] for o in T.values()) == 97

page = (H / "site/wards/index.html").read_text()
for w, o in T.items():
    sec = page[page.index(f'<h2 id="ward-{w}">'):]
    m = re.search(r"<b>Tax sale\.</b> (\d+) parcels on the 2026 list, (\d+) of them taxed as owner-occupied; (\d+) (has|have) been on all three", sec)
    assert [int(x) for x in m.groups()[:3]] == [o[A], o[O], o[B]] and (m[4] == "has") == (o[B] == 1), w
    row = re.search(rf'<tr><td><a href="#ward-{w}">.*?</tr>', page)[0]
    assert int(re.findall(r'<td class="n">([^<]*)</td>', row)[-1]) == o[A], w
for o in json.load(open(H / "site/wards/data/wards.json")): assert all(o[k] == T[o["ward"]][k] for k in (A, O, B))

n = html.unescape(re.sub("<[^>]+>", "", wards_page.TAXSALE))
one, two = n.split("changes in ten wards: ")[1].split("changes in seven: ")
P = r"(\d+) \((\d+), now (\d+)\)"
a, b = ([tuple(map(int, x)) for x in re.findall(P, s)] for s in (one, two))
assert len(a) == 10 and len(b) == 7 and all(T[w][A] == now for w, was, now in a) and all(T[w][B] == now for w, was, now in b)
assert sum(now - was for _, was, now in a) == 668 - 655 and sum(now - was for _, was, now in b) == 97 - 88
print("wards tax sale: page, data file and correction agree")
