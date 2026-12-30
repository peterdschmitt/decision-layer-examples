import unittest

from layer import AGREE, FLOOR, LIKELY, cost_share, evaluate, passes, triage
from made_up import PRICES, ask_llm, check_one, check_two, items


def const(v):
    return lambda item: v


class LayerTests(unittest.TestCase):
    def test_floor_goes_to_person_without_llm(self):
        called = []
        r = triage({}, const(FLOOR - 0.01), const(1.0), lambda i: called.append(1) or "routine")
        self.assertEqual(r, ("person", False))
        self.assertEqual(called, [])

    def test_agreement_clears_without_llm(self):
        self.assertEqual(triage({}, const(LIKELY), const(AGREE), const("dangerous")), ("clear", False))

    def test_disagreement_goes_to_llm(self):
        self.assertEqual(triage({}, const(0.9), const(AGREE - 0.01), const("routine")), ("clear", True))
        self.assertEqual(triage({}, const(0.9), const(0.1), const("dangerous")), ("person", True))

    def test_middle_goes_to_llm(self):
        self.assertEqual(triage({}, const(0.4), const(1.0), const("unsure")), ("person", True))

    def test_llm_unsure_never_clears(self):
        self.assertEqual(triage({}, const(0.5), const(0.0), const("unsure"))[0], "person")

    def test_check_one_alone_would_miss_glare(self):
        glare = {"truth": "dangerous", "clarity": 0.05}
        self.assertGreaterEqual(check_one(glare), LIKELY)
        self.assertEqual(triage(glare, check_one, check_two, ask_llm)[0], "person")

    def test_route_clears_no_dangerous_item(self):
        route, _ = evaluate(items(), check_one, check_two, ask_llm, PRICES)
        self.assertEqual(route["dangerous_cleared"], 0)

    def test_route_cheaper_than_llm_alone(self):
        route, alone = evaluate(items(), check_one, check_two, ask_llm, PRICES)
        self.assertLess(cost_share(route, alone), 0.5)

    def test_route_calls_llm_on_fewer_items(self):
        route, alone = evaluate(items(), check_one, check_two, ask_llm, PRICES)
        self.assertLess(route["llm_calls"], alone["llm_calls"])

    def test_limits_pass_on_made_up_data(self):
        route, alone = evaluate(items(), check_one, check_two, ask_llm, PRICES)
        self.assertTrue(all(passes(route, alone, 400, 300).values()))

    def test_limits_fail_when_route_misses(self):
        route = {"dangerous_cleared": 20, "routine_cleared": 280, "cost": 1.0}
        alone = {"dangerous_cleared": 0, "routine_cleared": 283, "cost": 4.0}
        self.assertFalse(passes(route, alone, 400, 300)["safety"])

    def test_limits_fail_when_too_costly(self):
        route = {"dangerous_cleared": 0, "routine_cleared": 283, "cost": 3.0}
        alone = {"dangerous_cleared": 0, "routine_cleared": 283, "cost": 4.0}
        self.assertFalse(passes(route, alone, 400, 300)["cost"])

    def test_cost_share_zero_safe(self):
        self.assertEqual(cost_share({"cost": 1}, {"cost": 0}), 0.0)


if __name__ == "__main__":
    unittest.main()
