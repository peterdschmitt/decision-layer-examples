import unittest

from gate import (BAR, LEAD, STRAIGHT, TO_LLM, first_pick_accuracy, gate_report,
                  match_supplier, safe_to_switch)
from made_up import RECEIPTS, SUPPLIERS, bold, reasoning_llm, steady

RECEIPT = {"name": "Maple Paper Co. #1", "document": "Invoice from Maple Paper Company",
           "answer": "Maple Paper Company"}


def fixed(chances):
    return lambda name, options: chances


def must_not_call(document, options):
    raise AssertionError("the LLM should not be called")


class MatchSupplier(unittest.TestCase):
    def test_clear_confident_pick_goes_straight_through(self):
        pick, route = match_supplier(RECEIPT, SUPPLIERS, fixed({"Maple Paper Company": 0.9, "Maple Packaging": 0.05}), must_not_call)
        self.assertEqual((pick, route), ("Maple Paper Company", STRAIGHT))

    def test_below_bar_goes_to_llm(self):
        pick, route = match_supplier(RECEIPT, SUPPLIERS, fixed({"Maple Packaging": 0.55, "Maple Paper Company": 0.40}), reasoning_llm)
        self.assertEqual((pick, route), ("Maple Paper Company", TO_LLM))

    def test_small_lead_goes_to_llm_even_above_bar(self):
        chances = {"Maple Packaging": 0.81, "Maple Paper Company": 0.70}
        self.assertEqual(match_supplier(RECEIPT, SUPPLIERS, fixed(chances), reasoning_llm)[1], TO_LLM)

    def test_exactly_at_bar_and_lead_goes_through(self):
        chances = {"Maple Paper Company": BAR, "Maple Packaging": BAR - LEAD - 0.001}
        self.assertEqual(match_supplier(RECEIPT, SUPPLIERS, fixed(chances), must_not_call)[1], STRAIGHT)

    def test_bad_percentage_goes_to_llm(self):
        chances = {"Maple Paper Company": 1.4, "Maple Packaging": 0.0}
        self.assertEqual(match_supplier(RECEIPT, SUPPLIERS, fixed(chances), reasoning_llm)[1], TO_LLM)

    def test_single_option_answer_goes_to_llm(self):
        self.assertEqual(match_supplier(RECEIPT, SUPPLIERS, fixed({"Maple Paper Company": 0.99}), reasoning_llm)[1], TO_LLM)

    def test_no_match_is_an_option(self):
        seen = {}
        def decide(name, options):
            seen["options"] = options
            return {"no match": 0.95, "Maple Packaging": 0.02}
        pick, route = match_supplier(RECEIPT, SUPPLIERS, decide, must_not_call)
        self.assertIn("no match", seen["options"])
        self.assertEqual((pick, route), ("no match", STRAIGHT))


class Report(unittest.TestCase):
    def test_bold_is_more_accurate_than_steady(self):
        self.assertAlmostEqual(first_pick_accuracy(RECEIPTS, SUPPLIERS, steady), 0.85)
        self.assertAlmostEqual(first_pick_accuracy(RECEIPTS, SUPPLIERS, bold), 0.90)

    def test_steady_lets_no_wrong_match_through(self):
        rep = gate_report(RECEIPTS, SUPPLIERS, steady, reasoning_llm)
        self.assertEqual(rep, {"useful": 15, "wrong": 0, "llm_load": 5, "total": 20})

    def test_bold_lets_its_confident_mistakes_through(self):
        rep = gate_report(RECEIPTS, SUPPLIERS, bold, reasoning_llm)
        self.assertEqual(rep, {"useful": 18, "wrong": 2, "llm_load": 0, "total": 20})

    def test_counts_add_up(self):
        for model in (steady, bold):
            rep = gate_report(RECEIPTS, SUPPLIERS, model, reasoning_llm)
            self.assertEqual(rep["useful"] + rep["wrong"] + rep["llm_load"], rep["total"])

    def test_switch_refused_when_wrong_matches_rise(self):
        old = gate_report(RECEIPTS, SUPPLIERS, steady, reasoning_llm)
        new = gate_report(RECEIPTS, SUPPLIERS, bold, reasoning_llm)
        self.assertFalse(safe_to_switch(old, new))
        self.assertTrue(safe_to_switch(new, old))


if __name__ == "__main__":
    unittest.main()
