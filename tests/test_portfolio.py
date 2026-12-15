import csv
import sqlite3
import tempfile
import unittest
from pathlib import Path

from build import ROOT, load, reconcile, reports


class Portfolio(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = load(ROOT / "data" / "clients.csv")
        cls.tables = reports(cls.db)

    @classmethod
    def tearDownClass(cls):
        cls.db.close()

    def test_release_and_aggregations(self):
        reconcile(self.tables, 30000, 6636)
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM history").fetchone()[0], 180000)
        self.assertEqual(sum(r["positive_bill_ntd"] for r in self.tables["transitions"]), 1537381257)

    def test_every_month_reconciles(self):
        self.assertTrue(all(r["entered"] is None and r["exited"] is None
                            for r in self.tables["monthly"] if r["month_no"] == 4))
        sep = [r for r in self.tables["monthly"] if r["month_no"] == 9]
        self.assertEqual([sum(r[key] for r in sep) for key in ("entered", "exited", "two_plus")],
                         [991, 2271, 3130])

    def test_same_september_different_august(self):
        cells = {(r["aug_group"], r["sep_group"]): r for r in self.tables["portfolio_matrix"]}
        for key, counts in [((2, 0), (170, 447)), ((0, 0), (3037, 22735))]:
            self.assertEqual((cells[key]["defaults"], cells[key]["n"]), counts)
        self.assertNotIn((1, 0), cells)
        for i in range(3):
            self.assertAlmostEqual(sum(r["transition_share"] for k, r in cells.items() if k[0] == i),
                                   1, places=5)

    def test_sql_questions_run(self):
        self.db.executescript((ROOT / "sql/03_analysis.sql").read_text())

    def test_input_constraints(self):
        for statement in ("INSERT INTO clients SELECT * FROM clients WHERE client_id=1",
                          "UPDATE clients SET credit_limit=0 WHERE client_id=1",
                          "UPDATE clients SET default_next=2 WHERE client_id=1",
                          "UPDATE clients SET aug=-3 WHERE client_id=1"):
            with self.assertRaises(sqlite3.IntegrityError), self.db:
                self.db.execute(statement)

    def test_band_edges_and_direction(self):
        with tempfile.TemporaryDirectory() as folder:
            sample = Path(folder) / "small.csv"
            with sample.open("w", newline="") as stream:
                writer = csv.writer(stream)
                writer.writerow("client_id credit_limit sep_bill apr may jun jul aug sep default_next".split())
                for i, bill in enumerate([-1, 0, 1, 49, 50, 89, 90, 105], 1):
                    writer.writerow([i, 100, bill, 0, 0, -2, -1, 2, 1, 0])
            db = load(sample)
            rows = db.execute("SELECT * FROM cohorts ORDER BY client_id").fetchall()
            self.assertEqual([r["band"] for r in rows], [0, 0, 1, 1, 2, 2, 3, 3])
            self.assertEqual(rows[0]["positive_bill_ntd"], 0)
            self.assertEqual((rows[0]["aug_group"], rows[0]["sep_group"]), (2, 1))
            db.close()


if __name__ == "__main__":
    unittest.main()
