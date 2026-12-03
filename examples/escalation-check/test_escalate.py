import math
import unittest

from escalate import (bands, band_report, bands_where_llm_wins, check_case, compare,
                      decision_model_alone, errors, fit_evidence, in_band, llm_as_evidence,
                      llm_final_in, llm_final_where_it_wins, sent_to_llm, sign_test)
from made_up_cases import make_cases


def case(p, llm, truth):
    return {"p": p, "llm": llm, "truth": truth}


class CheckCase(unittest.TestCase):
    def test_good_case(self):
        check_case(case(0.4, True, False))

    def test_missing_key(self):
        with self.assertRaises(ValueError):
            check_case({"p": 0.4, "llm": True})

    def test_p_out_of_range(self):
        for p in (-0.1, 1.2, float("nan"), "0.5", None):
            with self.assertRaises(ValueError):
                check_case(case(p, True, True))

    def test_answers_must_be_bool(self):
        with self.assertRaises(ValueError):
            check_case(case(0.5, "yes", True))
        with self.assertRaises(ValueError):
            check_case(case(0.5, True, 1))


class Bands(unittest.TestCase):
    def test_cover_zero_to_one(self):
        b = bands((0.3, 0.7))
        self.assertEqual(b, [(0.0, 0.3), (0.3, 0.7), (0.7, 1.0)])

    def test_unsorted_edges_are_sorted(self):
        self.assertEqual(bands((0.7, 0.3)), bands((0.3, 0.7)))

    def test_bad_edges(self):
        with self.assertRaises(ValueError):
            bands((0.0, 0.5))
        with self.assertRaises(ValueError):
            bands((0.5, 1.0))

    def test_in_band_edges(self):
        self.assertTrue(in_band(0.3, 0.3, 0.7))
        self.assertFalse(in_band(0.7, 0.3, 0.7))
        self.assertTrue(in_band(1.0, 0.9, 1.0))


class SignTest(unittest.TestCase):
    def test_no_disagreements(self):
        self.assertEqual(sign_test(0, 0), 1.0)

    def test_even_split_is_not_significant(self):
        self.assertGreater(sign_test(10, 10), 0.5)

    def test_lopsided_is_significant(self):
        self.assertLess(sign_test(20, 2), 0.01)

    def test_known_value(self):
        # 9 wins, 1 loss: two-sided p = 2 * 11 / 1024
        self.assertTrue(math.isclose(sign_test(9, 1), 22 / 1024))

    def test_symmetric(self):
        self.assertEqual(sign_test(3, 12), sign_test(12, 3))


class BandReport(unittest.TestCase):
    def test_llm_wins_clearly_in_middle_band(self):
        cases = [case(0.5, True, True) for _ in range(30)] + [case(0.45, True, True) for _ in range(10)]
        # decision model says yes at 0.5 (right), no at 0.45 (wrong): LLM right on all
        cases += [case(0.4, True, True) for _ in range(20)]
        wins = bands_where_llm_wins(cases, edges=(0.3, 0.7), min_cases=30)
        self.assertEqual(wins, [(0.3, 0.7)])

    def test_too_few_cases_never_wins(self):
        cases = [case(0.4, True, True) for _ in range(10)]
        self.assertEqual(bands_where_llm_wins(cases, edges=(0.3, 0.7), min_cases=30), [])

    def test_small_edge_is_not_a_win(self):
        cases = [case(0.4, True, True) for _ in range(3)] + [case(0.6, True, True) for _ in range(40)]
        rows = band_report(cases, edges=(0.3, 0.7), min_cases=30)
        mid = rows[1]
        self.assertEqual(mid["llm_only"], 3)
        self.assertFalse(mid["llm_wins"])

    def test_llm_worse_is_not_a_win(self):
        cases = [case(0.2, True, False) for _ in range(50)]
        self.assertEqual(bands_where_llm_wins(cases, edges=(0.3, 0.7)), [])

    def test_counts(self):
        cases = [case(0.8, True, True), case(0.8, False, True), case(0.8, True, False)]
        row = band_report(cases, edges=(0.5,), min_cases=1)[1]
        self.assertEqual((row["cases"], row["dm_right"], row["llm_right"]), (3, 2, 1))

    def test_bad_case_raises(self):
        with self.assertRaises(ValueError):
            band_report([case(2.0, True, True)])


class Setups(unittest.TestCase):
    def test_decision_model_alone(self):
        self.assertTrue(decision_model_alone(case(0.5, False, True)))
        self.assertFalse(decision_model_alone(case(0.49, True, True)))

    def test_llm_final_only_inside_band(self):
        decide = llm_final_in(0.3, 0.7)
        self.assertFalse(decide(case(0.6, False, True)))
        self.assertTrue(decide(case(0.8, False, True)))

    def test_llm_final_where_it_wins(self):
        decide = llm_final_where_it_wins([(0.3, 0.5)])
        self.assertTrue(decide(case(0.4, True, False)))
        self.assertTrue(decide(case(0.6, False, False)))
        self.assertTrue(llm_final_where_it_wins([])(case(0.6, False, False)))

    def test_errors_and_sent(self):
        cases = [case(0.9, False, True), case(0.4, True, True), case(0.1, False, True)]
        self.assertEqual(errors(cases, decision_model_alone), 2)
        self.assertEqual(errors(cases, llm_final_in(0.3, 0.7)), 1)
        self.assertEqual(sent_to_llm(cases, 0.3, 0.7), 1)


class Evidence(unittest.TestCase):
    def test_useful_llm_gets_weight(self):
        a, w, b = fit_evidence([c for c in make_cases(1500, 0.9, seed=1) if 0.1 <= c["p"] < 0.9], steps=1500)
        self.assertGreater(w, 0.5)

    def test_random_llm_gets_little_weight(self):
        a, w, b = fit_evidence([c for c in make_cases(1500, 0.5, seed=2) if 0.1 <= c["p"] < 0.9], steps=1500)
        self.assertLess(abs(w), 0.25)

    def test_outside_band_uses_decision_model(self):
        decide = llm_as_evidence((1.0, 100.0, 0.0), 0.1, 0.9)
        self.assertTrue(decide(case(0.95, False, True)))
        self.assertFalse(decide(case(0.5, False, True)))

    def test_needs_cases(self):
        with self.assertRaises(ValueError):
            fit_evidence([])


class Compare(unittest.TestCase):
    def test_middling_llm_matches_ibm_pattern(self):
        rows, wins, _ = compare(make_cases(2000, 0.65, 7), make_cases(2000, 0.65, 8))
        change = {r["setup"]: r["change"] for r in rows}
        self.assertGreater(change["LLM final on all unsure cases"], 0)
        self.assertLessEqual(change["LLM final on coin flips only"], 0)
        self.assertLessEqual(change["LLM answer as one more piece of evidence"], 0)

    def test_strong_llm_earns_more_cases(self):
        rows, wins, _ = compare(make_cases(2000, 0.95, 7), make_cases(2000, 0.95, 8))
        change = {r["setup"]: r["change"] for r in rows}
        self.assertLess(change["LLM final on all unsure cases"], change["LLM final on coin flips only"])
        self.assertIn((0.3, 0.5), wins)

    def test_made_up_cases_repeat(self):
        self.assertEqual(make_cases(50, seed=3), make_cases(50, seed=3))


if __name__ == "__main__":
    unittest.main()
