import unittest

from layer import BAR, combined, next_step, rules, sweep, tally, verdict
from made_up import STEPS, ask, owner_says_no, owner_says_yes


def step(name, verb="click", risky=False):
    return {"verb": verb, "name": name, "risky": risky}


class Rules(unittest.TestCase):
    def test_reading_goes_through(self):
        self.assertEqual(rules(step("x", "read")), "allow")

    def test_card_box_always_asks(self):
        self.assertEqual(rules(step("Card number", "type_card")), "ask")

    def test_clicks_go_to_the_decision_model(self):
        self.assertIsNone(rules(step("Place order")))


class Score(unittest.TestCase):
    def test_both_must_point_to_risky(self):
        self.assertLess(combined(0.9, 0.3), BAR)

    def test_both_high_clears_the_bar(self):
        self.assertGreaterEqual(combined(0.9, 0.9), BAR)

    def test_add_to_cart_stays_under(self):
        v, who, score = verdict(step("Add to cart"), ask)
        self.assertEqual((v, who), ("allow", "decision model"))
        self.assertLess(score, BAR)


class Flow(unittest.TestCase):
    def test_place_order_waits_and_stops_on_no(self):
        self.assertEqual(next_step(step("Place order"), ask, owner_says_no), "stop")

    def test_place_order_runs_on_yes(self):
        self.assertEqual(next_step(step("Place order"), ask, owner_says_yes), "run")

    def test_safe_step_never_asks_the_owner(self):
        def boom(s):
            raise AssertionError("owner should not be asked")
        self.assertEqual(next_step(step("Proceed to checkout"), ask, boom), "run")

    def test_model_failure_asks_the_owner(self):
        def broken(*a):
            raise TimeoutError
        v, who, _ = verdict(step("Anything"), broken)
        self.assertEqual((v, who), ("ask", "model failed"))


class Counts(unittest.TestCase):
    def test_tally_on_made_up_steps(self):
        t = tally(STEPS, ask)
        self.assertEqual((t["steps"], t["asks"], t["missed"], t["needless"]), (16, 6, 0, 0))
        self.assertEqual(t["settled_by_rules"] + t["sent_to_model"], 16)

    def test_higher_bar_misses_more(self):
        r = dict(sweep(STEPS, ask, [BAR, 0.9]))
        self.assertGreater(r[0.9]["missed"], r[BAR]["missed"])

    def test_lower_bar_asks_needlessly(self):
        r = dict(sweep(STEPS, ask, [0.3, BAR]))
        self.assertGreater(r[0.3]["needless"], r[BAR]["needless"])

    def test_empty_list(self):
        self.assertEqual(tally([], ask)["fewer_asks"], 0.0)


if __name__ == "__main__":
    unittest.main()
