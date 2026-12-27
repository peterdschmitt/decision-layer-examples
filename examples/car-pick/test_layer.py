import unittest

from layer import BAR, allowed, averaged_scores, pick, run, agreement
from made_up import cars, buyers, decide, llm_pick


def car(name, seats=5, height=1.6, monthly=20, kind="compact"):
    return {"name": name, "seats": seats, "height": height, "monthly": monthly, "kind": kind}


BUYER = {"id": 1, "wants": "compact", "seats": 4, "budget": 30, "parking_height": 1.7}


class LayerTests(unittest.TestCase):
    def test_bar(self):
        self.assertEqual(BAR, 0.50)

    def test_allowed_drops_broken_limits(self):
        cs = [car("ok"), car("tall", height=1.9), car("pricey", monthly=40), car("small", seats=2)]
        self.assertEqual([c["name"] for c in allowed(BUYER, cs)], ["ok"])

    def test_no_car_fits(self):
        name, by, _ = pick(BUYER, [car("tall", height=2.2)], decide, llm_pick)
        self.assertIsNone(name)
        self.assertEqual(by, "no car fits")

    def test_sure_pick_stands(self):
        sure = lambda b, opts: {c["name"]: (0.9 if c["name"] == "a" else 0.1 / (len(opts) - 1)) for c in opts}
        never = lambda b, top: self.fail("LLM should not be asked")
        name, by, score = pick(BUYER, [car("a"), car("b"), car("c")], sure, never)
        self.assertEqual((name, by), ("a", "decision model"))
        self.assertGreaterEqual(score, BAR)

    def test_unsure_goes_to_llm_with_top_five(self):
        flat = lambda b, opts: {c["name"]: 1 / len(opts) for c in opts}
        seen = {}
        def llm(b, top):
            seen["top"] = top
            return top[-1]
        cs = [car(f"c{i}") for i in range(8)]
        name, by, _ = pick(BUYER, cs, flat, llm)
        self.assertEqual(by, "large LLM")
        self.assertEqual(len(seen["top"]), 5)
        self.assertIn(name, seen["top"])

    def test_bar_is_inclusive(self):
        half = lambda b, opts: {c["name"]: (0.5 if c["name"] == "a" else 0.5 / (len(opts) - 1)) for c in opts}
        self.assertEqual(pick(BUYER, [car("a"), car("b")], half, lambda b, t: "b")[1], "decision model")

    def test_order_is_averaged(self):
        first = lambda b, opts: {c["name"]: (0.7 if i == 0 else 0.3 / (len(opts) - 1)) for i, c in enumerate(opts)}
        totals = averaged_scores(BUYER, [car("a"), car("b"), car("c")], first, orders=30)
        self.assertLess(max(totals.values()), 0.7)

    def test_scores_sum_to_one(self):
        totals = averaged_scores(BUYER, [car("a"), car("b")], decide)
        self.assertAlmostEqual(sum(totals.values()), 1.0, places=6)

    def test_run_never_breaks_limits(self):
        r = run(buyers(), cars(), decide, llm_pick)
        self.assertEqual(r["broken_limits"], 0)

    def test_run_counts_add_up(self):
        bs = buyers(30)
        r = run(bs, cars(), decide, llm_pick)
        self.assertEqual(sum(r["who"].values()), 30)

    def test_coupled_costs_less(self):
        r = run(buyers(), cars(), decide, llm_pick)
        self.assertLess(r["cost_vs_llm_only"], 1.0)

    def test_agreement(self):
        self.assertEqual(agreement({1: "a", 2: "b"}, {1: "a", 2: "c"}), 0.5)
        self.assertEqual(agreement({}, {}), 0.0)

    def test_made_up_repeatable(self):
        self.assertEqual(cars(), cars())
        self.assertEqual(buyers(5), buyers(5))


if __name__ == "__main__":
    unittest.main()
