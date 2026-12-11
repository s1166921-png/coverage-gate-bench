import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent

class BenchmarkTests(unittest.TestCase):
    def test_frozen_cases(self):
        data = json.loads((ROOT / "cases.json").read_text(encoding="utf-8"))
        with (ROOT / "cases.json").open(encoding="utf-8") as f:
            run = subprocess.run([sys.executable, str(ROOT / "coverage_gate.py")],
                stdin=f, capture_output=True, text=True, check=True)
        actual = json.loads(run.stdout)
        self.assertEqual(len(actual), 14)
        for c, a in zip(data, actual, strict=True):
            with self.subTest(case=c["id"]):
                self.assertEqual(a["id"], c["id"])
                self.assertEqual(a["decision"], c["expected"])
        self.assertEqual(sum(a["naive_close"] and a["decision"] != "close" for a in actual), 11)

    def test_bad_input(self):
        for s in ("{}", "[null]", '[{"id":"x"}]'):
            with self.subTest(s=s):
                run = subprocess.run([sys.executable, str(ROOT / "coverage_gate.py")],
                    input=s, text=True, capture_output=True)
                self.assertEqual(run.returncode, 2)
                self.assertIn("input error:", run.stderr)

if __name__ == "__main__":
    unittest.main()
