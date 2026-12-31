import unittest

from layer import BAR, FAULTS, TRIES, compare, repair, share
from made_up import Meter, gather_clues, items, make_decision_model, make_write_fix, passes, setups


def fixed_decide(fault, sure=0.9):
    return lambda item, clues, faults: (fault, sure)


class RepairTests(unittest.TestCase):
    def setUp(self):
        self.meter = Meter()
        self.write_fix = make_write_fix(self.meter)
        self.item = {"id": 1, "truth": "wrong_order", "hard": False}

    def test_right_fault_fixes_first_try(self):
        fix, fault, sure, tries = repair(self.item, gather_clues, fixed_decide("wrong_order"), self.write_fix, passes)
        self.assertTrue(fix["good"])
        self.assertEqual((fault, sure, tries), ("wrong_order", 0.9, 1))

    def test_wrong_fault_gives_up_after_limit(self):
        fix, _, _, tries = repair(self.item, gather_clues, fixed_decide("wrong_value"), self.write_fix, passes)
        self.assertIsNone(fix)
        self.assertEqual(tries, TRIES)

    def test_llm_writes_once_per_try(self):
        repair(self.item, gather_clues, fixed_decide("wrong_value"), self.write_fix, passes, tries=3)
        self.assertAlmostEqual(self.meter.cost, 3 * 0.006)

    def test_error_is_fed_back(self):
        seen = []

        def decide(item, clues, faults):
            seen.append(list(clues))
            return ("wrong_order" if len(seen) > 1 else "wrong_value"), 0.9

        fix, _, _, tries = repair(self.item, gather_clues, decide, self.write_fix, passes)
        self.assertEqual(tries, 2)
        self.assertTrue(any(c.startswith("error:") for c in seen[1]))

    def test_decide_must_pick_from_list(self):
        with self.assertRaises(ValueError):
            repair(self.item, gather_clues, fixed_decide("a paragraph of prose"), self.write_fix, passes)

    def test_below_bar_names_no_fault(self):
        seen = []

        def write_fix(item, clues, fault):
            seen.append(fault)
            return {"id": 1, "fault_fixed": "x", "good": True}

        fix, named, _, _ = repair(self.item, gather_clues, fixed_decide("wrong_order", BAR - 0.01), write_fix, passes)
        self.assertIsNone(named)
        self.assertEqual(seen, [None])

    def test_decision_model_gives_a_percentage(self):
        m = Meter()
        fault, sure = make_decision_model(m)(self.item, gather_clues(self.item), FAULTS)
        self.assertIn(fault, FAULTS)
        self.assertIsInstance(sure, float)


class CompareTests(unittest.TestCase):
    def setUp(self):
        self.r = compare(items(), setups(), gather_clues, passes)

    def test_same_items_for_both(self):
        self.assertEqual(self.r["split"]["items"], self.r["llm_both"]["items"])

    def test_split_cheaper(self):
        self.assertLess(share(self.r["split"], self.r["llm_both"], "cost"), 0.7)

    def test_split_faster(self):
        self.assertLess(share(self.r["split"], self.r["llm_both"], "seconds"), 0.7)

    def test_split_fixes_about_as_many(self):
        self.assertGreaterEqual(self.r["split"]["fixed"], self.r["llm_both"]["fixed"] - 10)

    def test_counts_failed_tries(self):
        self.assertGreater(self.r["llm_both"]["cost"], 200 * (0.004 + 0.006))

    def test_deterministic(self):
        self.assertEqual(self.r, compare(items(), setups(), gather_clues, passes))

    def test_share_handles_zero(self):
        self.assertEqual(share({"cost": 1}, {"cost": 0}, "cost"), 0.0)


if __name__ == "__main__":
    unittest.main()
