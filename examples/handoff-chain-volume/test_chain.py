import unittest

import chain
from chain import (break_even_volume, decision_model_pays, monthly_cost,
                   pick_desk, tally)
from made_up import CONVOS, decide, llm_pick, rules


class PickDesk(unittest.TestCase):
    def test_rule_goes_first(self):
        self.assertEqual(pick_desk("billing hotline call", rules, decide, llm_pick), ("billing", "rule"))

    def test_sure_decision_model_picks(self):
        desk, how = pick_desk("card charged twice", rules, decide, llm_pick)
        self.assertEqual((desk, how), ("billing", "decision model"))

    def test_unsure_goes_to_llm(self):
        self.assertEqual(pick_desk("several things", rules, decide, llm_pick)[1], "llm")

    def test_exactly_at_bar_is_accepted(self):
        def at_bar(text, desks):
            return [("delivery", chain.BAR)]
        self.assertEqual(pick_desk("x", rules, at_bar, llm_pick), ("delivery", "decision model"))

    def test_below_bar_goes_to_llm(self):
        def below(text, desks):
            return [("delivery", chain.BAR - 0.01)]
        self.assertEqual(pick_desk("x", rules, below, llm_pick)[1], "llm")

    def test_rule_wins_even_if_decision_model_disagrees(self):
        def wrong(text, desks):
            return [("delivery", 0.99)]
        self.assertEqual(pick_desk("billing hotline", rules, wrong, llm_pick)[0], "billing")


class Tally(unittest.TestCase):
    def test_counts_and_right(self):
        who, right = tally(CONVOS, rules, decide, llm_pick)
        self.assertEqual(who, {"rule": 1, "decision model": 3, "llm": 2})
        self.assertEqual(right, 6)


class Cost(unittest.TestCase):
    def test_small_volume_llm_only_is_cheaper(self):
        self.assertFalse(decision_model_pays(1_000, 600.0, 0.001, 0.2))

    def test_large_volume_chain_is_cheaper(self):
        self.assertTrue(decision_model_pays(5_000_000, 600.0, 0.001, 0.2))

    def test_break_even_is_where_chain_first_wins(self):
        be = break_even_volume(600.0, 0.001, 0.2)
        self.assertTrue(decision_model_pays(be, 600.0, 0.001, 0.2))
        self.assertFalse(decision_model_pays(be - 1, 600.0, 0.001, 0.2))

    def test_never_pays_if_everything_goes_to_llm(self):
        self.assertIsNone(break_even_volume(600.0, 0.001, 1.0))

    def test_server_cost_is_fixed(self):
        a, _ = monthly_cost(0, 600.0, 0.001, 0.2)
        self.assertEqual(a, 600.0)

    def test_more_sent_to_llm_raises_break_even(self):
        self.assertGreater(break_even_volume(600.0, 0.001, 0.5), break_even_volume(600.0, 0.001, 0.2))


if __name__ == "__main__":
    unittest.main()
