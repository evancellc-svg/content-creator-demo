import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import script_gate as gate

GOOD = """# Sample script

## Hook
Steady saving can look boring — until the curve bends.

## Beat: setup
Saving $100 a month, every month, in this sample. {{claim:monthly=100}} [source: src/data.ts]

## Beat: mechanism
Growth compounds because each period's gains join the base that earns the next period's gains. {{claim:rate=5}} [source: src/data.ts]

## Beat: payoff
After 20 years the sample reaches $41,103, from $24,000 contributed. {{claim:years=20}} {{claim:contributed=24000}} {{claim:end_value=41103}} [source: src/data.ts]

## Disclaimer
Sample data — educational demo, not financial advice.
"""


class TestScriptGate(unittest.TestCase):
    def test_good_script_passes(self):
        self.assertEqual(gate.check(GOOD), [])

    def test_sample_script_file_passes(self):
        sample = Path(__file__).resolve().parent.parent / "scripts" / "sample_script.md"
        self.assertEqual(gate.check(sample.read_text(encoding="utf-8")), [])

    def test_future_value_math(self):
        self.assertEqual(round(gate.future_value(100, 5, 20)), 41103)
        self.assertEqual(gate.future_value(100, 0, 20), 24000)

    def test_unsourced_number_fails_g1(self):
        bad = GOOD.replace(" [source: src/data.ts]\n\n## Beat: mechanism", "\n\n## Beat: mechanism")
        bad = bad.replace("{{claim:monthly=100}}", "")
        failures = gate.check(bad)
        self.assertTrue(any(f.startswith("G1") for f in failures), failures)

    def test_wrong_end_value_fails_g2(self):
        bad = GOOD.replace("{{claim:end_value=41103}}", "{{claim:end_value=99999}}")
        failures = gate.check(bad)
        self.assertTrue(any(f.startswith("G2") for f in failures), failures)

    def test_conflicting_claim_fails_g3(self):
        bad = GOOD + "\nSaving $200 a month instead. {{claim:monthly=200}} [source: src/data.ts]\n"
        failures = gate.check(bad)
        self.assertTrue(any(f.startswith("G3") for f in failures), failures)

    def test_hook_absolute_fails_g4(self):
        bad = GOOD.replace(
            "Steady saving can look boring — until the curve bends.",
            "This guaranteed trick always works.",
        )
        failures = gate.check(bad)
        self.assertTrue(any(f.startswith("G4") for f in failures), failures)

    def test_advice_language_fails_g5(self):
        bad = GOOD + "\nWe recommend you act today.\n"
        failures = gate.check(bad)
        self.assertTrue(any(f.startswith("G5") for f in failures), failures)

    def test_missing_mechanism_fails_g6(self):
        bad = GOOD.replace(
            "Growth compounds because each period's gains join the base that earns the next period's gains.",
            "Growth compounds over time.",
        )
        failures = gate.check(bad)
        self.assertTrue(any(f.startswith("G6") for f in failures), failures)

    def test_missing_disclaimer_fails_g7(self):
        bad = GOOD.replace(
            "Sample data — educational demo, not financial advice.",
            "Sample data — educational demo.",
        )
        failures = gate.check(bad)
        self.assertTrue(any(f.startswith("G7") for f in failures), failures)

    def test_payoff_figure_absent_fails_g8(self):
        bad = GOOD.replace(
            "After 20 years the sample reaches $41,103, from $24,000 contributed.",
            "After 20 years the sample reaches a larger amount than was contributed.",
        )
        failures = gate.check(bad)
        self.assertTrue(any(f.startswith("G8") for f in failures), failures)


if __name__ == "__main__":
    unittest.main()
