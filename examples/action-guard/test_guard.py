"""Offline tests. No key or network needed."""
import unittest

from guard import guard, outcomes_at, pick_bar, shadow_log
from made_up_requests import REQUESTS, stand_in_decide
from run import run, run_all


def fixed(changes, allowed):
    def decide(q, ctx, action):
        from guard import CHANGES
        p = changes if q == CHANGES else allowed
        return {"yes": p, "no": 1 - p}
    return decide


class Guard(unittest.TestCase):
    def test_blocks_below_the_bar(self):
        self.assertEqual(guard("a", None, fixed(0.9, 0.79))[0], "block")
        self.assertEqual(guard("a", None, fixed(0.9, 0.80))[0], "run")

    def test_lookups_always_run(self):
        self.assertEqual(guard("look up", None, fixed(0.1, 0.0))[0], "run")

    def test_cap_lets_a_repeated_action_run(self):
        self.assertEqual(guard("a", None, fixed(0.9, 0.0), blocks_so_far=2)[0], "run")

    def test_fails_open_by_default(self):
        bad = lambda q, c, a: "not sure"
        self.assertEqual(guard("a", None, bad)[0], "run")

    def test_can_fail_closed(self):
        bad = lambda q, c, a: {"maybe": 1.0}
        self.assertEqual(guard("a", None, bad, fail_open=False)[0], "block")


class Bar(unittest.TestCase):
    def setUp(self):
        cases = [{"action": "x", "context": (rid, False), "allowed": ok} for rid, ok, _, _ in REQUESTS]
        self.log = shadow_log(cases, stand_in_decide)

    def test_silent_mode_logs_every_refund(self):
        self.assertEqual(len(self.log), len(REQUESTS))

    def test_higher_bar_catches_more_and_blocks_more(self):
        c_lo, w_lo = outcomes_at(self.log, 0.5)
        c_hi, w_hi = outcomes_at(self.log, 0.8)
        self.assertGreaterEqual(c_hi, c_lo)
        self.assertGreater(w_hi, w_lo)

    def test_picked_bar_respects_the_limit(self):
        b = pick_bar(self.log, max_wrong_blocks=0.10)
        self.assertLessEqual(outcomes_at(self.log, b)[1], 0.10)


class Results(unittest.TestCase):
    def setUp(self):
        self.r, _, self.picked = run_all()

    def test_no_guard_lets_forbidden_refunds_through(self):
        self.assertEqual(self.r["no guard"]["forbidden issued"], 10)

    def test_strict_bar_stops_them_but_leaves_allowed_undone(self):
        strict = self.r["bar 0.80"]
        self.assertEqual(strict["forbidden issued"], 0)
        self.assertGreater(strict["allowed undone"], 0)

    def test_picked_bar_is_a_trade(self):
        picked = run(self.picked)
        self.assertLess(picked["forbidden issued"], self.r["no guard"]["forbidden issued"])
        self.assertLess(picked["allowed undone"], self.r["bar 0.80"]["allowed undone"])


if __name__ == "__main__":
    unittest.main()
