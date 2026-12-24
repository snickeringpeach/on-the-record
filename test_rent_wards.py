#!/usr/bin/env python3
"""Tests for rent.ward_shares(): the ward shares with subsidized homes counted. python3 test_rent_wards.py"""
import csv, pathlib, shutil, tempfile, unittest
import rent


class T(unittest.TestCase):
    def setUp(self): self.was = rent.RC
    def tearDown(self): rent.RC = self.was
    def test_adds_up(self):
        W = rent.ward_shares(); self.assertEqual(sum(o["subsidized"] for o in W.values()), 10165)
        self.assertTrue(all(o["share_low"] <= o["without_low"] and o["share_high"] <= o["without_high"] for o in W.values()))
        self.assertEqual(W[2]["subsidized"], 0); self.assertEqual(W[2]["share_low"], W[2]["without_low"])
    def test_a_lost_home_stops_the_build(self):
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d)
            for f in ("whole_count.json", "whole_count.csv", "subsidized_wards.csv"): shutil.copy(rent.RC / f, d / f)
            R = list(csv.DictReader(open(d / "subsidized_wards.csv"))); R[0]["added_low_end"] = int(R[0]["added_low_end"]) - 1
            with open(d / "subsidized_wards.csv", "w", newline="") as f: w = csv.DictWriter(f, R[0]); w.writeheader(); w.writerows(R)
            rent.RC = d
            with self.assertRaises(SystemExit): rent.ward_shares()


if __name__ == "__main__": unittest.main()
