"""Parser tests for the MVP: 34 provinces, national totals, and the published sample values."""

import csv
import json
import unittest
from pathlib import Path

from pipeline.mvp_lenses import ADDITIVE, province_values
from pipeline.sources import vn_admin_units as U
from pipeline.sources.yearbook_text import last, load
from pipeline.sources._xlsx import read_xlsx

ROOT = Path(__file__).resolve().parent.parent
FIX = ROOT / "tests" / "fixtures"
TABLES = sorted({spec[4] for spec in __import__("pipeline.mvp_lenses", fromlist=["SPECS"]).SPECS} | {6} | set(ADDITIVE))


class YearbookTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tables = load(FIX / "nso" / "NG2025.txt", TABLES)
        cls.values = province_values(cls.tables)

    def test_every_table_has_34_provinces(self):
        for num, table in self.tables.items():
            self.assertEqual(set(table["provinces"]), set(U.PROVINCE_NAME), f"table {num}")

    def test_samples_match_lens_sources(self):
        want = {}
        with (FIX / "lens_sources.csv").open(encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                if row["lens_id"] in self.values:
                    want[row["lens_id"]] = (float(row["mau_Ha_Noi"]), float(row["mau_TP_HCM"]), float(row["mau_Lai_Chau"]))
        self.assertEqual(len(want), 25)
        for lid, (hn, hcm, lc) in want.items():
            got = (self.values[lid]["01"], self.values[lid]["79"], self.values[lid]["12"])
            for g, e in zip(got, (hn, hcm, lc)):
                self.assertAlmostEqual(g, e, delta=0.051, msg=lid)

    def test_additive_totals_match_the_national_row(self):
        for num, col in ADDITIVE.items():
            total = sum(last(row, col) or 0 for row in self.tables[num]["provinces"].values())
            national = last(self.tables[num]["national"], col)
            self.assertIsNotNone(national, num)
            # Rounding: each province is already rounded, so the sum may drift by about half a unit per province.
            self.assertAlmostEqual(total, national, delta=max(1.0, abs(national) * 0.001), msg=num)


class PciTest(unittest.TestCase):
    def test_samples_and_no_total_score(self):
        rows = read_xlsx(FIX / "pci" / "PCI-2025.xlsx", "PCI")
        self.assertNotIn("PCI", " ".join(str(c) for c in rows[0][1:11]))
        by = {}
        for r in rows[1:]:
            if r and isinstance(r[0], str) and U.province_code(r[0]):
                by[U.province_code(r[0])] = r
        self.assertEqual(len(by), 34)
        self.assertAlmostEqual(by["01"][1], 6.96, delta=0.02)
        self.assertAlmostEqual(by["79"][1], 7.29, delta=0.02)
        self.assertAlmostEqual(by["12"][1], 6.93, delta=0.02)
        self.assertEqual(U.fold(str(by["01"][10])), U.fold("Trung bình"))
        self.assertEqual(U.fold(str(by["79"][10])), U.fold("Khá"))


class ProvinceMapTest(unittest.TestCase):
    def test_csv_and_current_names(self):
        rows = list(csv.DictReader((FIX / "province_map_63_34.csv").open(encoding="utf-8")))
        self.assertEqual(len(rows), 63)
        current = {}
        for r in rows:
            current[r["ma_tinh_moi"]] = r["ten_hien_hanh_nso"]
        self.assertEqual(len(current), 34)
        self.assertEqual(current["75"], "Thành phố Đồng Nai")
        self.assertEqual(current["22"], "Thành phố Quảng Ninh")
        self.assertEqual(current["24"], "Thành phố Bắc Ninh")
        self.assertEqual(sum(1 for n in current.values() if n.startswith("Thành phố")), 9)

    def test_geoboundaries_feature_count(self):
        doc = json.loads((FIX / "gb_adm1.geojson").read_text(encoding="utf-8"))
        self.assertEqual(len(doc["features"]), 64)

    def test_shipped_map_keeps_the_archipelagos(self):
        world = json.loads((ROOT / "web" / "data" / "world.json").read_text(encoding="utf-8"))
        by = {a["id"]: world["states"][a["state"]]["fips"] for a in world["archipelagos"]}
        self.assertEqual(by["hoang_sa"], "48")
        self.assertEqual(by["truong_sa"], "56")
        self.assertEqual(len(world["states"]), 34)
        cities = {s["fips"] for s in world["states"] if s["type"] == "city"}
        self.assertTrue({"22", "24", "75", "01", "79"} <= cities)


class ShippedLensTest(unittest.TestCase):
    def test_shipped_values_match_the_parser(self):
        lenses = json.loads((ROOT / "web" / "data" / "lenses.json").read_text(encoding="utf-8"))
        world = json.loads((ROOT / "web" / "data" / "world.json").read_text(encoding="utf-8"))
        by_id = {l["id"]: l for l in lenses["lenses"]}
        self.assertFalse(any(l.get("level") == "former" for l in lenses["lenses"]))
        owner, states, cells = world["owner"], world["states"], lenses["cells"]

        def at(lid, fips):
            lens = by_id[lid]
            for c in cells:
                if owner[c] >= 0 and states[owner[c]]["fips"] == fips:
                    return lens["values"][cells.index(c)]
            raise AssertionError(fips)

        for lid, per in self.values.items() if False else province_values(load(FIX / "nso" / "NG2025.txt", TABLES)).items():
            for fips in ("01", "79", "12"):
                self.assertAlmostEqual(at(lid, fips), per[fips], delta=0.051, msg=f"{lid} {fips}")


if __name__ == "__main__":
    unittest.main()
