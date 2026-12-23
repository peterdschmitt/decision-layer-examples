import unittest
from layer import (DecisionModel, judge, teach_from_llm, teach_from_outcomes,
                   wobble, agreement, shadow_report, BAR)
from made_up import log_types, wavering_llm
from run import simulate


class TestDecisionModel(unittest.TestCase):
    def test_unknown_type_is_unsure(self):
        self.assertLess(DecisionModel().decide("x")[1], BAR)

    def test_learns_majority(self):
        m = DecisionModel()
        for a in ("abnormal", "abnormal", "normal"):
            m.learn("x", a)
        self.assertEqual(m.decide("x"), ("abnormal", 2 / 3))


class TestJudge(unittest.TestCase):
    def test_sure_model_decides(self):
        m = DecisionModel()
        for _ in range(5):
            m.learn("x", "abnormal")
        pending = {}
        self.assertEqual(judge("x", m, lambda t: "normal", pending), ("abnormal", "decision model"))
        self.assertEqual(pending, {})

    def test_unsure_goes_to_llm_and_waits(self):
        pending = {}
        self.assertEqual(judge("x", DecisionModel(), lambda t: "abnormal", pending), ("abnormal", "llm"))
        self.assertEqual(pending, {"x": "abnormal"})


class TestTeaching(unittest.TestCase):
    def test_outcomes_only_when_known(self):
        m, pending = DecisionModel(), {"a": "normal", "b": "abnormal"}
        used = teach_from_outcomes(pending, lambda t: "abnormal" if t == "a" else None, m)
        self.assertEqual(used, 1)
        self.assertEqual(pending, {"b": "abnormal"})
        self.assertEqual(m.decide("a")[0], "abnormal")

    def test_llm_teaching_copies_answer(self):
        m, pending = DecisionModel(), {"a": "normal"}
        teach_from_llm(pending, m)
        self.assertEqual(m.decide("a"), ("normal", 1.0))
        self.assertEqual(pending, {})


class TestWobble(unittest.TestCase):
    def test_steady_llm(self):
        self.assertEqual(wobble(lambda t: "normal", ["a", "b"]), 0.0)

    def test_empty(self):
        self.assertEqual(wobble(lambda t: "normal", []), 0.0)

    def test_wavering_llm_wobbles(self):
        types, truth = log_types()
        self.assertGreater(wobble(wavering_llm(truth), types), 0.05)


class TestReports(unittest.TestCase):
    def test_agreement(self):
        m = DecisionModel()
        m.learn("a", "abnormal")
        self.assertEqual(agreement(m, {"a": "abnormal", "b": "abnormal"}, ["a", "b"]), 0.5)

    def test_shadow_report_counts(self):
        m = DecisionModel()
        for _ in range(3):
            m.learn("a", "normal")
        r = shadow_report(m, {"a": "normal", "b": "abnormal"}, ["a", "b"])
        self.assertEqual(r["sure enough to decide"], 1)
        self.assertEqual(r["right when sure"], 1)


class TestSimulation(unittest.TestCase):
    def test_outcomes_beat_llm_teaching(self):
        m1, types, truth, _, _ = simulate("llm")
        m2, _, _, _, _ = simulate("outcomes")
        self.assertGreater(agreement(m2, truth, types), agreement(m1, truth, types))

    def test_outcome_teaching_hands_calls_to_decision_model(self):
        _, _, _, _, who = simulate("outcomes")
        self.assertGreater(who["decision model"], who["llm"])

    def test_repeatable(self):
        self.assertEqual(simulate("llm")[4], simulate("llm")[4])


if __name__ == "__main__":
    unittest.main()
