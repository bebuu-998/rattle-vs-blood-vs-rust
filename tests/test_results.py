"""Check the published measurements offline with the Python standard library."""
from collections import Counter
from hashlib import sha256
from itertools import permutations, product
import json
from pathlib import Path
from statistics import median
import unittest

ROOT = Path(__file__).resolve().parents[1]
NAMES = ("rattle", "blood", "rust")


def load(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


SETS = [load(f"set-{n}.json") for n in range(1, 4)]
TRIALS = [trial for session in SETS for trial in session["trials"]]
RESULT = load("results.json")


class BenchmarkTests(unittest.TestCase):
    def test_inputs_and_binaries(self):
        for session in SETS:
            for key in ("fixture_sha256", "executable_sha256", "cpu", "cpu_model"):
                self.assertEqual(session[key], RESULT[key])
        portrait = (ROOT / "src" / "date.png").read_bytes()
        self.assertEqual(sha256(portrait).hexdigest(),
                         "eca81a36f582af7f5e56db0688742916963cd5b86e80a7038f0ca9a66909a1c4")

    def test_balanced_trials(self):
        plan = Counter({pair: 2 for pair in product((42, 314, 2026), permutations(NAMES))})
        for session in SETS:
            actual = Counter((t["seed"], tuple(t["order"])) for t in session["trials"])
            self.assertEqual(actual, plan)
        self.assertEqual(len(TRIALS), 108)
        self.assertEqual(RESULT["n"], len(TRIALS))

    def test_checkpoints_and_medians(self):
        for trial in TRIALS:
            self.assertEqual(set(trial["ns"]), set(NAMES))
            for values in trial["ns"].values():
                self.assertEqual(len(values), 31)
                self.assertTrue(all(x < y for x, y in zip([0] + values, values)))
        for name in NAMES:
            for index in range(31):
                ns = median(t["ns"][name][index] for t in TRIALS)
                self.assertAlmostEqual(ns / 1e6, RESULT["checkpoints_ms"][name][index])
            self.assertAlmostEqual(ns / 1e6, RESULT["median_ms"][name])
            for session in SETS:
                total = median(t["ns"][name][-1] for t in session["trials"])
                self.assertAlmostEqual(total / 1e6, session["median_ms"][name])

    def test_round_wins(self):
        wins = Counter(min(NAMES, key=lambda name: t["ns"][name][-1]) for t in TRIALS)
        self.assertEqual(dict(wins), RESULT["rounds_first"])

    def test_video_uses_separate_input_and_same_answer(self):
        audit = load("video/filmcheck.json")
        self.assertNotIn(audit["input"], RESULT["fixture_sha256"].values())
        self.assertEqual(set(audit["checks"]), set(NAMES))
        checks = list(audit["checks"].values())
        self.assertEqual(len({c["after_1"] for c in checks}), 1)
        for check in checks:
            self.assertEqual(check["after_2"], RESULT["fixture_sha256"]["answer.bin"])


if __name__ == "__main__":
    unittest.main()
