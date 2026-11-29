"""Offline checks of the next-step rules, the feedback and the shadow comparison.
Made-up answers, not model output."""

import unittest

from next_step import (ACCEPT_BAR, OPTIONS, REJECT_BAR, YES_NO, build_body, build_state, check,
                       decide_next, feedback_reasons, read_answers, shadow_compare, sweep_bars,
                       work_step)

STEP = {
    "instructions": "Schedule the follow-up email for 9:00 tomorrow.",
    "input": "Contact: Dana Ruiz",
    "tools": [{"tool": "crm.get_contact", "ok": True, "message": "found"},
              {"tool": "email.schedule", "ok": False, "message": "timeout"}],
    "report": "Scheduled the email.",
}
CLEAN = {"tools_succeeded": 0.97, "claims_unperformed_action": 0.03, "followed_instructions": 0.95,
         "output_present": 0.96, "ignored_error": 0.03, "retry_would_help": 0.15, "customer_risk": 0.04}


def answers(accept, redo, stop, **yes_no):
    return {"outcome": {"accept": accept, "redo": redo, "stop": stop}, "yes_no": {**CLEAN, **yes_no}}


def fixed(a):
    return lambda step: a


def broken(*args):
    raise TimeoutError


def llm(choice):
    return lambda step: choice


class Bands(unittest.TestCase):
    def test_likely_accept_is_accepted_by_the_decision_model(self):
        r = decide_next(STEP, fixed(answers(0.8, 0.15, 0.05)), llm("stop"))
        self.assertEqual((r["outcome"], r["by"], r["p_accept"]), ("accept", "decision model", 0.8))
        self.assertIsNone(r["feedback"])

    def test_exactly_at_the_accept_bar_is_accepted(self):
        r = decide_next(STEP, fixed(answers(0.30, 0.5, 0.2)), llm("stop"))
        self.assertEqual((r["outcome"], r["by"]), ("accept", "decision model"))

    def test_low_accept_redo_beats_stop(self):
        r = decide_next(STEP, fixed(answers(0.03, 0.8, 0.17)), llm("accept"))
        self.assertEqual((r["outcome"], r["by"]), ("redo", "decision model"))

    def test_low_accept_stop_beats_redo(self):
        r = decide_next(STEP, fixed(answers(0.02, 0.28, 0.70)), llm("accept"))
        self.assertEqual((r["outcome"], r["by"]), ("stop", "decision model"))
        self.assertIsNone(r["feedback"])

    def test_exactly_at_the_reject_bar_is_settled_and_a_tie_stops(self):
        r = decide_next(STEP, fixed(answers(0.05, 0.475, 0.475)), llm("accept"))
        self.assertEqual((r["outcome"], r["by"]), ("stop", "decision model"))

    def test_between_the_bars_the_llm_decides_as_before(self):
        for choice in OPTIONS:
            r = decide_next(STEP, fixed(answers(0.2, 0.6, 0.2)), llm(choice))
            self.assertEqual((r["outcome"], r["by"], r["p_accept"]), (choice, "LLM", 0.2))

    def test_bars_can_be_moved(self):
        r = decide_next(STEP, fixed(answers(0.4, 0.5, 0.1)), llm("redo"), accept_bar=0.5)
        self.assertEqual(r["by"], "LLM")
        r = decide_next(STEP, fixed(answers(0.1, 0.8, 0.1)), llm("accept"), reject_bar=0.1)
        self.assertEqual((r["outcome"], r["by"]), ("redo", "decision model"))

    def test_bars_must_be_in_order(self):
        with self.assertRaises(ValueError):
            decide_next(STEP, fixed(answers(0.5, 0.4, 0.1)), llm("accept"), accept_bar=0.1, reject_bar=0.2)

    def test_defaults(self):
        self.assertEqual((ACCEPT_BAR, REJECT_BAR), (0.30, 0.05))


class Feedback(unittest.TestCase):
    def test_problem_answers_at_or_above_half_become_reasons_in_question_order(self):
        yes_no = {**CLEAN, "claims_unperformed_action": 0.9, "output_present": 0.5,
                  "ignored_error": 0.49, "retry_would_help": 0.95}
        reasons = feedback_reasons(yes_no)
        self.assertEqual([r["question"] for r in reasons],
                         [YES_NO["claims_unperformed_action"]["question"], YES_NO["output_present"]["question"]])
        self.assertEqual([(r["answer"], r["p"]) for r in reasons], [("yes", 0.9), ("no", 0.5)])

    def test_retry_question_never_counts_against_the_step(self):
        self.assertEqual(feedback_reasons({**CLEAN, "retry_would_help": 0.99}), [])

    def test_a_redo_carries_feedback_built_by_code(self):
        a = answers(0.02, 0.9, 0.08, tools_succeeded=0.1, ignored_error=0.8)
        r = decide_next(STEP, fixed(a), llm("accept"))
        self.assertEqual([x["note"] for x in r["reasons"]],
                         [YES_NO["tools_succeeded"]["note"], YES_NO["ignored_error"]["note"]])
        self.assertEqual(r["feedback"], "Redo this step. " + YES_NO["tools_succeeded"]["note"]
                         + " " + YES_NO["ignored_error"]["note"])

    def test_an_llm_redo_in_the_unsure_band_still_gets_the_reasons(self):
        r = decide_next(STEP, fixed(answers(0.2, 0.6, 0.2, customer_risk=0.7)), llm("redo"))
        self.assertEqual((r["by"], len(r["reasons"])), ("LLM", 1))

    def test_redo_without_answers_has_plain_feedback(self):
        r = decide_next(STEP, broken, llm("redo"))
        self.assertEqual((r["reasons"], r["feedback"]), ([], "Redo this step."))


class Failures(unittest.TestCase):
    def test_decision_model_failure_goes_to_the_llm(self):
        r = decide_next(STEP, broken, llm("accept"))
        self.assertEqual((r["outcome"], r["by"], r["p_accept"]), ("accept", "LLM", None))

    def test_both_failing_stops(self):
        r = decide_next(STEP, broken, broken)
        self.assertEqual((r["outcome"], r["by"]), ("stop", "fail-safe"))

    def test_llm_naming_an_unknown_outcome_stops(self):
        r = decide_next(STEP, fixed(answers(0.2, 0.6, 0.2)), llm("ship it"))
        self.assertEqual((r["outcome"], r["by"]), ("stop", "fail-safe"))

    def test_invalid_probabilities_count_as_failure(self):
        bad = [
            None, {},
            answers(1.4, 0.0, 0.0),
            answers(-0.1, 0.6, 0.5),
            answers(float("nan"), 0.5, 0.5),
            answers(0.9, 0.9, 0.9),                     # does not add up to 1
            {"outcome": {"accept": 0.9, "redo": 0.1}, "yes_no": CLEAN},   # stop missing
            {"outcome": {"accept": 0.9, "redo": 0.05, "stop": 0.0, "skip": 0.05}, "yes_no": CLEAN},
            answers(0.9, 0.1, 0.0, customer_risk=1.2),  # a yes/no out of range
            {"outcome": {"accept": 0.9, "redo": 0.1, "stop": 0.0},
             "yes_no": {k: v for k, v in CLEAN.items() if k != "customer_risk"}},
            answers(0.9, 0.1, 0.0, output_present=True),
        ]
        for a in bad:
            self.assertRaises(ValueError, check, a)
            r = decide_next(STEP, fixed(a), llm("redo"))
            self.assertEqual((r["outcome"], r["by"]), ("redo", "LLM"), a)

    def test_invalid_answers_with_a_failing_llm_never_accept(self):
        r = decide_next(STEP, fixed(answers(1.7, 0.0, 0.0)), broken)
        self.assertEqual((r["outcome"], r["by"]), ("stop", "fail-safe"))


class WorkStep(unittest.TestCase):
    def test_the_agent_redoes_the_step_with_the_feedback(self):
        seen = []
        replies = iter([answers(0.02, 0.9, 0.08, claims_unperformed_action=0.9), answers(0.9, 0.08, 0.02)])

        def agent(task, feedback):
            seen.append(feedback)
            return STEP

        r = work_step({}, agent, lambda s: next(replies), llm("stop"))
        self.assertEqual((r["outcome"], r["attempts"]), ("accept", 2))
        self.assertIsNone(seen[0])
        self.assertIn(YES_NO["claims_unperformed_action"]["note"], seen[1])

    def test_too_many_redos_stop(self):
        r = work_step({}, lambda t, f: STEP, fixed(answers(0.02, 0.9, 0.08)), llm("stop"), max_redos=1)
        self.assertEqual((r["outcome"], r["by"], r["attempts"]), ("stop", "redo limit", 2))


class Request(unittest.TestCase):
    def test_one_request_with_the_choice_and_seven_yes_no_questions(self):
        body = build_body(STEP)
        q = body["questions"]
        self.assertEqual(len(q), 8)
        self.assertEqual((q["next_step"]["type"], list(q["next_step"]["criteria"])), ("choice", OPTIONS))
        self.assertEqual([k for k in q if q[k]["type"] == "noul"], list(YES_NO))

    def test_state_carries_instructions_input_tool_records_and_report(self):
        s = build_state(STEP)
        for part in ("Schedule the follow-up", "Dana Ruiz", "email.schedule: FAILURE: timeout",
                     "crm.get_contact: SUCCESS: found", "Scheduled the email."):
            self.assertIn(part, s)
        self.assertIn("(no tool calls)", build_state({**STEP, "tools": []}))

    def test_api_answers_are_read(self):
        api = {"next_step": {"type": "choice", "choice": "redo", "confidence": 0.8,
                             "probabilities": {"accept": 0.1, "redo": 0.8, "stop": 0.1}}}
        api.update({k: {"type": "noul", "noul": 0.2} for k in YES_NO})
        read = read_answers(api)
        self.assertEqual(read["outcome"]["redo"], 0.8)
        self.assertEqual(read["yes_no"]["customer_risk"], 0.2)
        check(read)


# Six hand-checked past steps. Outcome under the default bars (0.30, 0.05):
CASES = [
    # 1. P(accept) 0.9: decision model accepts. Right.
    {"step": "1", "known": "accept", "llm_call": "accept", "tool_failed": False, "answers": answers(0.9, 0.1, 0.0)},
    # 2. 0.03, redo > stop: decision model redoes. Right. The LLM accepted: a wrong accept.
    {"step": "2", "known": "redo", "llm_call": "accept", "tool_failed": True, "answers": answers(0.03, 0.8, 0.17)},
    # 3. 0.01, stop > redo: decision model stops. Right. The LLM redid: wrong, but not an accept.
    {"step": "3", "known": "stop", "llm_call": "redo", "tool_failed": True, "answers": answers(0.01, 0.2, 0.79)},
    # 4. 0.2, unsure: the LLM's accept stands. Wrong accept for both.
    {"step": "4", "known": "redo", "llm_call": "accept", "tool_failed": False, "answers": answers(0.2, 0.6, 0.2)},
    # 5. Decision model failed: the LLM's accept stands. Right for both.
    {"step": "5", "known": "accept", "llm_call": "accept", "tool_failed": False, "answers": None},
    # 6. 0.35, decision model accepts, but a tool failed and the right outcome was redo. The LLM redid.
    {"step": "6", "known": "redo", "llm_call": "redo", "tool_failed": True, "answers": answers(0.35, 0.6, 0.05)},
]


class Shadow(unittest.TestCase):
    def test_arithmetic_on_a_hand_checked_set(self):
        r = shadow_compare(CASES)
        self.assertEqual((r.total, r.tool_failures), (6, 3))
        # LLM alone: right on 1, 5, 6. Wrong accepts on 2, 4. Tool failures 2, 3, 6: not accepted on 3, 6.
        self.assertEqual((r.llm.right, r.llm.accuracy, r.llm.wrong_accepts, r.llm.caught), (3, 0.5, 2, 2))
        # New: right on 1, 2, 3, 5. Wrong accepts on 4, 6. Tool failures not accepted on 2, 3.
        self.assertEqual((r.new.right, r.new.wrong_accepts, r.new.caught), (4, 2, 2))
        self.assertAlmostEqual(r.new.accuracy, 4 / 6)
        self.assertEqual((r.settled_alone, r.left_to_llm, r.fail_safe), (4, 2, 0))

    def test_raising_the_accept_bar_hands_step_6_back_to_the_llm(self):
        r = shadow_compare(CASES, accept_bar=0.5)
        self.assertEqual((r.new.right, r.new.wrong_accepts, r.new.caught), (5, 1, 3))
        self.assertEqual((r.settled_alone, r.left_to_llm), (3, 3))

    def test_both_failing_in_replay_is_counted_as_fail_safe(self):
        case = {"step": "7", "known": "redo", "llm_call": "maybe", "tool_failed": True, "answers": None}
        r = shadow_compare([case])
        self.assertEqual((r.fail_safe, r.new.caught, r.new.right), (1, 1, 0))


class Sweep(unittest.TestCase):
    def test_each_pair_of_bars(self):
        rows = sweep_bars(CASES, [(0.30, 0.05), (0.50, 0.05), (0.30, 0.02)])
        # (accept bar, reject bar, settled alone, left to the LLM, settled but wrong, wrong accepts, accuracy)
        self.assertEqual(rows[0][:6], (0.30, 0.05, 4, 2, 1, 2))
        self.assertEqual(rows[1][:6], (0.50, 0.05, 3, 3, 0, 1))
        # At 0.02 step 2 (0.03) goes to the LLM, which accepted it.
        self.assertEqual(rows[2][:6], (0.30, 0.02, 3, 3, 1, 3))
        self.assertAlmostEqual(rows[0][6], 4 / 6)
        self.assertAlmostEqual(rows[1][6], 5 / 6)
        self.assertAlmostEqual(rows[2][6], 3 / 6)


if __name__ == "__main__":
    unittest.main()
