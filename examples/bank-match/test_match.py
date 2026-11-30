import unittest

import match as m
from month import BANK, LEDGER, TRUTH


def line(text, amount=-312.48, day="2026-11-05", id="x"):
    return {"id": id, "date": day, "amount": amount, "text": text}


def entry(id, text, amount=-312.48, day="2026-11-04", ref=None):
    e = {"id": id, "date": day, "amount": amount, "text": text}
    if ref:
        e["ref"] = ref
    return e


def sure_of(label_start, p=0.9):
    """A stand-in decision model that is p sure of the option whose label starts with label_start."""
    def decide(q, ln, labels):
        others = [l for l in labels if not l.startswith(label_start)]
        rest = (1 - p) / len(others)
        return {l: (p if l.startswith(label_start) else rest) for l in labels}
    return decide


def llm_says(label_start, confidence="high"):
    def pick(q, ln, labels):
        hit = [l for l in labels if l.startswith(label_start)]
        return (hit[0] if hit else None), confidence
    return pick


def boom(*a):
    raise RuntimeError("down")


class Rules(unittest.TestCase):
    def test_reference_proves_a_match(self):
        e = m.rule_match(line("ACH ACME INV-1041", 1240.0), [entry("l1", "Acme", 1240.0, ref="INV-1041")], set())
        self.assertEqual(e["id"], "l1")

    def test_single_same_amount_entry_near_date_is_proof(self):
        e = m.rule_match(line("ANYTHING"), [entry("l2", "Uline")], set())
        self.assertEqual(e["id"], "l2")

    def test_two_same_amount_entries_are_not_proof(self):
        self.assertIsNone(m.rule_match(line("ULN"), [entry("l2", "Uline"), entry("l3", "Office Depot")], set()))

    def test_used_entries_are_skipped(self):
        self.assertIsNone(m.rule_match(line("ULN"), [entry("l2", "Uline")], {"l2"}))


class Evidence(unittest.TestCase):
    def test_vowels_dropped_name_is_evidence(self):
        ev = m.evidence_for(line("ACH DEBIT ULN 4471"), entry("l2", "Bill payment Uline"))
        self.assertTrue(any("Uline" in x for x in ev))

    def test_no_evidence_for_unrelated_name(self):
        self.assertEqual(m.evidence_for(line("ACH DEBIT ULN 4471"), entry("l3", "Bill payment Office Depot")), [])

    def test_shortlist_is_same_amount_closest_first(self):
        opts = m.shortlist(line("X", day="2026-11-05"), [entry("a", "A", day="2026-11-01"),
                                                         entry("b", "B", day="2026-11-04"),
                                                         entry("c", "C", amount=-1.0)], set())
        self.assertEqual([o["entry"]["id"] for o in opts], ["b", "a"])


class CoinToss(unittest.TestCase):
    def test_one_option_is_separable(self):
        self.assertTrue(m.separable([{"entry": {}, "evidence": []}]))

    def test_no_evidence_on_two_options_is_a_coin_toss(self):
        self.assertFalse(m.separable([{"entry": {}, "evidence": []}, {"entry": {}, "evidence": []}]))

    def test_tied_evidence_is_a_coin_toss(self):
        self.assertFalse(m.separable([{"entry": {}, "evidence": ["a"]}, {"entry": {}, "evidence": ["b"]}]))

    def test_more_evidence_on_one_option_is_separable(self):
        self.assertTrue(m.separable([{"entry": {}, "evidence": ["a"]}, {"entry": {}, "evidence": []}]))

    def test_coin_toss_never_reaches_a_model(self):
        opts = [{"entry": entry("a", "A"), "evidence": []}, {"entry": entry("b", "B"), "evidence": []}]
        r = m.match_line(line("X"), opts, boom, boom)
        self.assertEqual(r["by"], "person")


class Tiers(unittest.TestCase):
    def setUp(self):
        self.opts = m.shortlist(line("ACH DEBIT ULN 4471"),
                                [entry("l2", "Bill payment Uline"), entry("l3", "Bill payment Office Depot")], set())

    def test_decision_model_pick_stands_at_the_bar(self):
        r = m.match_line(line("ACH DEBIT ULN 4471"), self.opts, sure_of("l2", 0.70), boom)
        self.assertEqual((r["entry_id"], r["by"]), ("l2", "decision model"))

    def test_below_the_bar_goes_to_the_llm(self):
        r = m.match_line(line("ACH DEBIT ULN 4471"), self.opts, sure_of("l2", 0.69), llm_says("l2"))
        self.assertEqual((r["entry_id"], r["by"]), ("l2", "LLM"))

    def test_none_of_these_goes_to_the_llm(self):
        r = m.match_line(line("ACH DEBIT ULN 4471"), self.opts, sure_of(m.NONE, 0.95), llm_says("l2"))
        self.assertEqual(r["by"], "LLM")

    def test_llm_needs_high_confidence(self):
        r = m.match_line(line("ACH DEBIT ULN 4471"), self.opts, sure_of("l2", 0.5), llm_says("l2", "medium"))
        self.assertEqual(r["by"], "person")

    def test_decision_model_failure_falls_to_llm(self):
        r = m.match_line(line("ACH DEBIT ULN 4471"), self.opts, boom, llm_says("l2"))
        self.assertEqual(r["by"], "LLM")

    def test_bad_percentages_count_as_failure(self):
        bad = lambda q, ln, labels: {labels[0]: 1.5}
        r = m.match_line(line("ACH DEBIT ULN 4471"), self.opts, bad, llm_says("l2"))
        self.assertEqual(r["by"], "LLM")

    def test_both_models_failing_goes_to_a_person(self):
        r = m.match_line(line("ACH DEBIT ULN 4471"), self.opts, boom, boom)
        self.assertEqual(r["by"], "person")

    def test_llm_naming_a_missing_option_goes_to_a_person(self):
        r = m.match_line(line("ACH DEBIT ULN 4471"), self.opts, sure_of("l2", 0.5), lambda *a: ("l99", "high"))
        self.assertEqual(r["by"], "person")

    def test_no_options_goes_to_a_person(self):
        self.assertEqual(m.match_line(line("X"), [], boom, boom)["by"], "person")


class ReadAnswers(unittest.TestCase):
    def test_accepts_good_answers(self):
        self.assertEqual(m.read_answers({"a": 0.6, "b": 0.4}, ["a", "b"]), {"a": 0.6, "b": 0.4})

    def test_rejects_missing_option(self):
        with self.assertRaises(ValueError):
            m.read_answers({"a": 1.0}, ["a", "b"])

    def test_rejects_sum_off(self):
        with self.assertRaises(ValueError):
            m.read_answers({"a": 0.6, "b": 0.6}, ["a", "b"])


class Month(unittest.TestCase):
    """The made-up month: stand-ins that pick the option with the most evidence."""

    @staticmethod
    def evidence_picker(p):
        def decide(q, ln, labels):
            opts = [l for l in labels if l != m.NONE]
            best = max(opts, key=lambda l: (0 if "no evidence found" in l else l.count(";") + 1))
            rest = (1 - p) / (len(labels) - 1)
            return {l: (p if l == best else rest) for l in labels}
        return decide

    def run_month(self, **kw):
        llm = lambda q, ln, labels: (labels[0], "high")      # an LLM that takes the closest date
        res = m.reconcile(BANK, LEDGER, self.evidence_picker(0.9), llm, **kw)
        return m.score(res, TRUTH)

    def test_rules_only_leaves_work_for_a_person(self):
        s = self.run_month(use_decider=False, use_llm=False)
        self.assertEqual(s["wrong"], 0)
        self.assertGreater(s["for_person"], 0)

    def test_full_tiers_make_no_wrong_matches_here(self):
        s = self.run_month()
        self.assertEqual(s["wrong"], 0)

    def test_full_tiers_leave_less_for_a_person_than_rules(self):
        self.assertLess(self.run_month()["for_person"], self.run_month(use_decider=False, use_llm=False)["for_person"])

    def test_coin_tosses_stay_with_a_person(self):
        res = m.reconcile(BANK, LEDGER, self.evidence_picker(0.9), lambda q, ln, labels: (labels[0], "high"))
        self.assertEqual(res["b4"]["by"], "person")
        self.assertEqual(res["b5"]["by"], "person")

    def test_an_llm_guessing_coin_tosses_makes_wrong_matches(self):
        s = self.run_month(use_decider=False, skip_coin_tosses=False)
        self.assertGreater(s["wrong"], 0)

    def test_bank_fee_with_no_entry_goes_to_a_person(self):
        res = m.reconcile(BANK, LEDGER, self.evidence_picker(0.9), lambda *a: (None, "low"))
        self.assertEqual(res["b9"]["entry_id"], None)


class BarCheck(unittest.TestCase):
    PICKS = [("b1", "l1", 0.95), ("b2", "l2", 0.82), ("b3", "l9", 0.55), ("b4", "l4", 0.74)]
    TRUTH = {"b1": "l1", "b2": "l2", "b3": "l3", "b4": "l4"}

    def test_counts_kept_and_wrong_per_bar(self):
        rows = m.bar_check(self.PICKS, self.TRUTH, bars=(0.5, 0.7, 0.9))
        self.assertEqual(rows, [{"bar": 0.5, "kept": 4, "wrong": 1},
                                {"bar": 0.7, "kept": 3, "wrong": 0},
                                {"bar": 0.9, "kept": 1, "wrong": 0}])

    def test_lowest_safe_bar(self):
        self.assertEqual(m.lowest_safe_bar(m.bar_check(self.PICKS, self.TRUTH, bars=(0.5, 0.7, 0.9))), 0.7)

    def test_no_safe_bar(self):
        self.assertIsNone(m.lowest_safe_bar([{"bar": 0.9, "kept": 2, "wrong": 1}]))


if __name__ == "__main__":
    unittest.main()
