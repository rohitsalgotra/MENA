from __future__ import annotations
import csv, importlib.util, json, sys, unittest, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sp = importlib.util.spec_from_file_location(
    "mena_campaign", ROOT / "tools/run_control_shard.py"
)
r = importlib.util.module_from_spec(sp)
sys.modules[sp.name] = r
sp.loader.exec_module(r)


class CampaignTests(unittest.TestCase):
    def test_manifest_paired_structure(self):
        with (ROOT / "protocol/manifest_v2_3.csv").open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 26400)
        m = {}
        for row in rows:
            m.setdefault((row["task_id"], row["replication"]), set()).add(
                (row["setting"], row["paired_seed"])
            )
        self.assertEqual(len(m), 2400)
        self.assertTrue(
            all(len(x) == 11 and len({seed for _, seed in x}) == 1 for x in m.values())
        )

    def test_de_full_matches_historical(self):
        for seed in [33, 71, 3832]:
            p = r.legacy.make_classical("sphere", 5)
            expected = r.legacy.DE(pop_size=30, variant="full").run(p, 167, seed)
            actual = r.de_family(p, 167, seed, "B01_DE_full")
            self.assertEqual(actual.best_f, expected["best_f"])
            self.assertEqual(actual.evals, expected["evaluations"])
            self.assertEqual(len(actual.trace), len(expected["history"]))
            for a, b in zip(actual.trace, expected["history"]):
                self.assertAlmostEqual(a, b, places=9)

    def test_archive_memory_distinct_from_memoryless(self):
        p = r.legacy.make_classical("sphere", 3)
        aa = r.archive_family(p, 300, 51, True)
        bb = r.archive_family(p, 300, 51, False)
        self.assertTrue(
            all(aa.trace[i] <= aa.trace[i - 1] for i in range(1, len(aa.trace)))
        )
        self.assertNotEqual(aa.best_f, bb.best_f)

    def test_immutable_raw_audit(self):
        z = zipfile.ZipFile(ROOT / "../Benchmark/runs.zip")
        meta = json.loads(z.read("manifest.json"))
        self.assertEqual(meta["totals"]["valid_records"], 377910)
        self.assertEqual(meta["totals"]["nonfinite_excluded"], 2340)
        self.assertIsNone(z.testzip())

    def test_checkpoint_last(self):
        h = [15, 10, 10, 5, 5, 1]
        o = r.checkpoint_history(h, 1.0)
        self.assertEqual(o[-1]["evaluation"], 6)
        self.assertEqual(o[-1]["best_regret"], 0.0)


if __name__ == "__main__":
    unittest.main()
