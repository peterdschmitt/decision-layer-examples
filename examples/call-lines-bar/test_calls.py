import unittest

from calls import pick_calls, answer_from_calls, share_of_text_sent, BARS
from made_up import CALLS, decision_model, llm_write

COMP = "Does the buyer mention a competitor?"
PAIN = "Does the buyer describe a pain point?"


def never(*_):
    raise AssertionError("the LLM should not be asked")


class CallLinesTests(unittest.TestCase):
    def test_strict_bar_keeps_only_sure_competitor_call(self):
        picked = pick_calls(CALLS, COMP, decision_model, BARS["competitor_alert"])
        self.assertEqual([cid for _, cid, _ in picked], ["C1"])

    def test_loose_bar_keeps_more_pain_calls(self):
        picked = pick_calls(CALLS, PAIN, decision_model, BARS["pain_point_summary"])
        self.assertEqual([cid for _, cid, _ in picked], ["C2", "C5", "C1"])

    def test_surest_first(self):
        picked = pick_calls(CALLS, PAIN, decision_model, 0.0)
        chances = [c for c, _, _ in picked]
        self.assertEqual(chances, sorted(chances, reverse=True))

    def test_top_limits_calls(self):
        picked = pick_calls(CALLS, PAIN, decision_model, 0.0, top=2)
        self.assertEqual(len(picked), 2)

    def test_llm_sees_only_chosen_lines(self):
        out = answer_from_calls(CALLS, COMP, decision_model, llm_write, "competitor_alert")
        self.assertEqual(out["sent"], {"C1": ["Buyer: We also looked at Acme."]})
        self.assertNotIn("Price", out["answer"])

    def test_no_call_clears_bar_means_no_llm(self):
        out = answer_from_calls(CALLS, COMP, decision_model, never, "competitor_alert", bars={"competitor_alert": 0.99})
        self.assertFalse(out["llm_called"])

    def test_bad_percentage_is_ignored(self):
        odd = lambda text, q: (1.7, ["x"])
        self.assertEqual(pick_calls(CALLS, COMP, odd, 0.5), [])

    def test_bar_is_inclusive(self):
        picked = pick_calls(CALLS, COMP, decision_model, 0.74)
        self.assertIn("C4", [cid for _, cid, _ in picked])

    def test_share_of_text_is_small(self):
        out = answer_from_calls(CALLS, PAIN, decision_model, llm_write, "pain_point_summary")
        self.assertLess(share_of_text_sent(CALLS, out["sent"]), 0.5)

    def test_share_of_text_empty(self):
        self.assertEqual(share_of_text_sent(CALLS, {}), 0.0)

    def test_quiet_call_never_reaches_llm(self):
        for feature, q in (("competitor_alert", COMP), ("pain_point_summary", PAIN)):
            out = answer_from_calls(CALLS, q, decision_model, llm_write, feature)
            self.assertNotIn("C3", out["sent"])

    def test_unknown_feature_raises(self):
        with self.assertRaises(KeyError):
            answer_from_calls(CALLS, COMP, decision_model, llm_write, "no_such_feature")


if __name__ == "__main__":
    unittest.main()
