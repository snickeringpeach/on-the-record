"""Off the Roll's $0 parcels (Dec 24 2026): the built page and its two data files agree on 50 Convent St., unit B, with the ordinance's figures."""
import html, json, pathlib, re
import offroll
H = pathlib.Path(__file__).parent; D = H / "site/off-the-roll/data"
t = html.unescape(re.sub("<[^>]+>", "", (H / "site/off-the-roll/index.html").read_text()))
assert "each with its bill on another lot" not in t and t.count("$898,482") == 3          # the text, the note under the table, the correction
assert round(offroll.UNIT_B) == 898_482 and round(offroll.HOSPITAL) == 2_418_027 and round(24_481_800 * .0367, 2) == offroll.UNIT_B
L = json.load(open(D / "tsa-ledger.json")); z = L["zero_billed"]
assert z["parcels"] == 68 and z["every_one_in_an_agreement_billed_on_another_lot"] is False and "898,482.06" in z["note"]
assert [d["main_address"] for d in L["ledger"] if "note" in d] == ["50 Convent St"] and round(sum(d["abated"] for d in L["ledger"]) - L["abated"]) in range(-40, 41)
z = json.load(open(D / "roll-2026.json"))["agreements"]["2025"]["zero_billed"]; assert (z["parcels"], z["billed_on_another_lot"]) == (68, 67) and "898,482.06" in z["note"]
for x in ("unpaid", "not paid", "did not pay"): assert x not in offroll.CORRECTION_ZERO + offroll.ZERO + offroll.AFTER_TABLE + offroll._B_NOTE
print("off the roll, the $0 parcels: page and data files agree")
