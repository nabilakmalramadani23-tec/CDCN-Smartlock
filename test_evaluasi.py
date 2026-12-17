import unittest
from evaluasi import ROOT, THRESHOLD, metrics, read_scores


class EvaluasiTest(unittest.TestCase):
    def test_arsip(self):
        rows = read_scores(ROOT / "skor_awal.csv")
        m = metrics(rows)
        self.assertEqual((m["n"], m["correct"], m["accepted"], m["rejected"]), (138, 135, 1, 2))
        self.assertAlmostEqual(m["apcer"], 100 / 63)
        self.assertAlmostEqual(m["bpcer"], 200 / 75)
        self.assertAlmostEqual(m["acer"], (100 / 63 + 200 / 75) / 2)
        for domain, n, correct in [("Realme", 8, 6), ("SiW", 130, 129)]:
            local = metrics([row for row in rows if row[1] == domain])
            self.assertEqual((local["n"], local["correct"]), (n, correct))

    def test_ambang(self):
        rows = [("a", "SiW", 0, THRESHOLD), ("b", "SiW", 1, THRESHOLD)]
        self.assertEqual(metrics(rows)["correct"], 1)
        self.assertEqual(metrics(rows)["accepted"], 1)
        self.assertEqual(metrics(rows)["rejected"], 0)

    def test_skor_berubah(self):
        rows = read_scores(ROOT / "skor_awal.csv")
        rows[0] = (*rows[0][:3], 1.0)
        self.assertEqual(metrics(rows)["correct"], 134)


if __name__ == "__main__":
    unittest.main()
