import unittest

import stages
from made_up import CASES, STAGES, decide, llm_panel, llm_write
from stages import Counter, Stage, run_case, run_stage, tally


def case(cid):
    return next(c for c in CASES if c["id"] == cid)


class RunStage(unittest.TestCase):
    def test_sure_choice_needs_no_llm_call(self):
        count = Counter()
        out, how = run_stage({"symptom": "chest pain"}, STAGES[0], decide, llm_panel, llm_write, count)
        self.assertEqual((out, how, count.llm), ("cardiology", "decision", 0))

    def test_unsure_choice_goes_to_panel(self):
        count = Counter()
        out, how = run_stage({"symptom": "dizzy spells"}, STAGES[0], decide, llm_panel, llm_write, count)
        self.assertEqual((out, how), ("neurology", "panel"))
        self.assertEqual(count.llm, stages.PANEL_CALLS)

    def test_free_text_stays_with_llm(self):
        count = Counter()
        out, how = run_stage({"symptom": "knee injury"}, STAGES[2], decide, llm_panel, llm_write, count)
        self.assertEqual(how, "llm-write")
        self.assertEqual((count.llm, count.decision), (1, 0))

    def test_exactly_at_bar_is_accepted(self):
        def at_bar(c, q, opts):
            return [(opts[0], stages.BAR)]
        out, how = run_stage({}, Stage("x", "q?", ["a", "b"]), at_bar, llm_panel, llm_write, Counter())
        self.assertEqual((out, how), ("a", "decision"))

    def test_just_below_bar_goes_to_panel(self):
        def below(c, q, opts):
            return [(opts[0], stages.BAR - 0.01)]
        out, how = run_stage({"symptom": "dizzy spells"}, STAGES[1], below, llm_panel, llm_write, Counter())
        self.assertEqual(how, "panel")


class RunCase(unittest.TestCase):
    def test_known_case_finishes_with_one_llm_call(self):
        count = Counter()
        outcome, _ = run_case(dict(case("A")["facts"]), STAGES, decide, llm_panel, llm_write, count)
        self.assertEqual((outcome, count.llm), ("done", 1))

    def test_answers_match_marked_case(self):
        work = dict(case("C")["facts"])
        run_case(work, STAGES, decide, llm_panel, llm_write, Counter())
        for k, v in case("C")["answer"].items():
            self.assertEqual(work[k], v)

    def test_never_ready_goes_to_person_after_max_tries(self):
        outcome, path = run_case(dict(case("E")["facts"]), STAGES, decide, llm_panel, llm_write, Counter())
        self.assertEqual(outcome, "to person")
        self.assertEqual(len(path), stages.MAX_TRIES)

    def test_unsure_move_on_counts_as_no(self):
        def unsure_yes(c, q, opts):
            if q.startswith("Move on"):
                return [("yes", stages.BAR - 0.1), ("no", 0.1)]
            return decide(c, q, opts)
        outcome, _ = run_case({"symptom": "chest pain"}, STAGES, unsure_yes, llm_panel, llm_write, Counter())
        self.assertEqual(outcome, "to person")

    def test_decision_calls_are_counted(self):
        count = Counter()
        run_case(dict(case("A")["facts"]), STAGES, decide, llm_panel, llm_write, count)
        self.assertEqual(count.decision, 3 + len(STAGES))   # 3 choices + a move-on per stage


class Tally(unittest.TestCase):
    def setUp(self):
        self.t = tally(CASES, STAGES, decide, llm_panel, llm_write)

    def test_outcomes(self):
        self.assertEqual(self.t["outcomes"], {"done": 4, "to person": 1})
        self.assertEqual(self.t["right"], 4)

    def test_fewer_llm_calls_than_all_llm_workflow(self):
        self.assertLess(self.t["llm_calls"], self.t["llm_only_calls"])
        self.assertEqual(self.t["llm_calls"], 28)

    def test_panel_stages_counted(self):
        self.assertEqual(self.t["panel_stages"], 6)


if __name__ == "__main__":
    unittest.main()
