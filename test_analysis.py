import unittest

from analysis import ROOT, calculate, difference
from simulate import database


class AnalysisTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = calculate()

    def test_denominators(self):
        for r in self.rows:
            self.assertEqual(r["assigned"], 3000 if r["segment"] == "All customers" else 1000)
            self.assertLessEqual(max(r["d7"], r["d30"]), r["paid"])
            self.assertLessEqual(r["net_lo"], r["net"])
            self.assertLessEqual(r["net"], r["net_hi"])
            self.assertAlmostEqual(r["net"], r["inc_fees"] - r["spend"], delta=.011)

    def test_constant_response(self):
        rows = [r for r in self.rows if r["arm"] == "Reward" and r["segment"] == "All customers"]
        self.assertEqual(len(rows), 11)
        for a, b in zip(rows, rows[1:]):
            self.assertEqual(a["paid"], b["awards"])
            self.assertAlmostEqual(a["net"] - b["net"], a["awards"] / 3, delta=.011)
        self.assertGreater(rows[5]["lift"], 0)
        self.assertLess(rows[5]["net"], 0)

    def test_windows_and_duplicates(self):
        db = database()
        for uid in range(1, 5):
            db.execute("INSERT INTO assignment VALUES (?, 'test', 'Reward', 0, 5)", (uid,))
        db.executemany("INSERT INTO fills VALUES (?,?,?)", [
            (1, -1, 2), (1, 0, 0), (1, 13, 5), (1, 13, 9), (1, 20, 7),
            (1, 29, 1), (1, 30, 50), (1, 43, 4), (2, 14, 7), (3, 0, 4), (3, 7, 0)])
        db.executescript((ROOT / "sql/outcomes.sql").read_text())
        rows = db.execute("SELECT returned, d7, d30, fees, awards FROM outcomes ORDER BY id")
        self.assertEqual([tuple(r) for r in rows], [
            (13, 1, 1, 22, 1), (None, 0, 0, 7, 0), (0, 0, 0, 4, 1), (None, 0, 0, 0, 0)])
        db.close()

    def test_strata(self):
        self.assertEqual(difference([[0, 0], [1, 1]], [[0, 0], [0, 0]], 100), (50, 50, 50))


if __name__ == "__main__":
    unittest.main()
