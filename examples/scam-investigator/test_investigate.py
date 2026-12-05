"""Offline tests. No key or network needed."""
import unittest

from investigate import VERDICTS, Refused, check_step, investigate, score
from made_up_sites import (DECIDE_S, LLM_PICK_S, PLAN_S, TOOL_S, Clock, StandInLLM,
                           StandInTools, make_sites, stand_in_decide, stand_in_llm_pick, tag)
from run import run_all


class FixedLLM:
    """Always asks the same question."""

    def __init__(self, options):
        self.options, self.reports = options, 0

    def next_step(self, url, ledger):
        return {"question": "What next?", "options": list(self.options)}

    def write_report(self, url, ledger, verdict):
        self.reports += 1
        return f"{verdict} after {len(ledger)} steps"


class CountingTools:
    def __init__(self, clock=None, cost=0):
        self.calls, self.clock, self.cost = [], clock, cost

    def run(self, url, action):
        self.calls.append(action)
        if self.clock:
            self.clock.spend(self.cost)
        return "ok [neutral]"


class CheckStep(unittest.TestCase):
    def test_accepts_a_question_with_options(self):
        self.assertEqual(check_step({"question": "Q?", "options": ["a", "b"]}), ("Q?", ["a", "b"]))

    def test_refuses_empty_question(self):
        with self.assertRaises(Refused):
            check_step({"question": " ", "options": ["a", "b"]})

    def test_refuses_one_option(self):
        with self.assertRaises(Refused):
            check_step({"question": "Q?", "options": ["a"]})

    def test_refuses_repeated_options(self):
        with self.assertRaises(Refused):
            check_step({"question": "Q?", "options": ["a", "a"]})

    def test_refuses_non_dict(self):
        with self.assertRaises(Refused):
            check_step("click something")


class Loop(unittest.TestCase):
    def test_verdict_ends_the_run_with_a_report(self):
        llm = FixedLLM(["click", "scam"])
        out = investigate("x", llm, lambda q, o: "scam", CountingTools())
        self.assertEqual((out["verdict"], out["finished"]), ("scam", True))
        self.assertEqual(llm.reports, 1)

    def test_never_acts_on_an_invented_option(self):
        tools = CountingTools()
        out = investigate("x", FixedLLM(["click", "scam"]), lambda q, o: "probably fine", tools)
        self.assertEqual(tools.calls, [])
        self.assertEqual((out["verdict"], out["finished"]), ("not enough evidence", False))
        self.assertEqual(out["why"], "answered outside the list")

    def test_code_runs_the_pick_and_keeps_the_evidence(self):
        picks = iter(["click", "scroll", "scam"])
        tools = CountingTools()
        out = investigate("x", FixedLLM(["click", "scroll", "scam"]), lambda q, o: next(picks), tools)
        self.assertEqual(tools.calls, ["click", "scroll"])
        self.assertEqual([a for a, _ in out["ledger"]], ["click", "scroll"])

    def test_stops_at_the_time_limit(self):
        clock = Clock()
        tools = CountingTools(clock, cost=50)
        out = investigate("x", FixedLLM(["click", "scam"]), lambda q, o: "click", tools,
                          limit_s=120, clock=clock)
        self.assertEqual(len(tools.calls), 3)
        self.assertEqual((out["verdict"], out["why"]), ("not enough evidence", "out of time"))


class StandIns(unittest.TestCase):
    def setUp(self):
        self.sites, self.key = make_sites()

    def test_made_up_data_is_balanced(self):
        self.assertEqual(len(self.sites), 66)
        self.assertEqual(sum(v == "scam" for v in self.key.values()), 33)
        self.assertTrue(all(v in VERDICTS for v in self.key.values()))

    def test_every_result_has_a_tag(self):
        tags = {tag(r) for acts in self.sites.values() for _, r in acts}
        self.assertEqual(tags, {"red flag", "checks out", "hint", "neutral"})

    def test_decision_model_only_picks_from_the_list(self):
        llm = StandInLLM(self.sites, Clock())
        step = llm.next_step("giveaway-01.example", [])
        self.assertIn(stand_in_decide(step["question"], step["options"]), step["options"])

    def test_llm_offers_untested_actions_and_verdicts(self):
        llm = StandInLLM(self.sites, Clock())
        step = llm.next_step("giveaway-01.example", [("read the page", "x [checks out]")])
        self.assertNotIn("read the page", step["options"])
        self.assertEqual(step["options"][-3:], list(VERDICTS))

    def test_a_hint_is_not_proof(self):
        q = "Evidence so far:\n- check the domain age: new [hint]\nWhat next?"
        self.assertEqual(stand_in_decide(q, list(VERDICTS)), "not enough evidence")

    def test_a_red_flag_means_scam(self):
        q = "Evidence so far:\n- fill the shipping form: asks for a card [red flag]\nWhat next?"
        self.assertEqual(stand_in_decide(q, ["click"] + list(VERDICTS)), "scam")

    def test_llm_alone_stops_when_the_surface_looks_clean(self):
        q = "Evidence so far:\n- read the page: fine [checks out]\n- check who runs it: fine [checks out]\n"
        self.assertEqual(stand_in_llm_pick(q, ["click the winners' names"] + list(VERDICTS)), "not a scam")
        self.assertEqual(stand_in_decide(q, ["click the winners' names"] + list(VERDICTS)),
                         "click the winners' names")

    def test_deciding_share_of_time_matches_the_study_roughly(self):
        pair = DECIDE_S / (PLAN_S + DECIDE_S + TOOL_S)
        alone = LLM_PICK_S / (PLAN_S + LLM_PICK_S + TOOL_S)
        self.assertAlmostEqual(pair, 0.14, places=2)
        self.assertAlmostEqual(alone, 0.70, places=2)


class Results(unittest.TestCase):
    def test_backpack_style_site(self):
        results, _ = run_all("pair")
        out = results["giveaway-01.example"]
        self.assertEqual(out["verdict"], "scam")
        self.assertIn("click the winners' names", [a for a, _ in out["ledger"]])
        alone, _ = run_all("llm alone")
        self.assertEqual(alone["giveaway-01.example"]["verdict"], "not a scam")

    def test_long_runs_time_out_for_the_llm_alone(self):
        alone, _ = run_all("llm alone")
        self.assertFalse(alone["sweepstakes-01.example"]["finished"])
        pair, _ = run_all("pair")
        self.assertTrue(pair["sweepstakes-01.example"]["finished"])

    def test_known_misses_are_shared(self):
        for picker in ("pair", "llm alone"):
            results, _ = run_all(picker)
            self.assertEqual(results["chat-app-scam-01.example"]["verdict"], "not a scam")
            self.assertEqual(results["new-small-shop-01.example"]["verdict"], "scam")

    def test_scores_on_the_made_up_data(self):
        pair, alone = score(*run_all("pair")), score(*run_all("llm alone"))
        self.assertEqual((round(pair["right"], 2), pair["unfinished"]), (0.91, 0))
        self.assertEqual((round(alone["right"], 2), alone["unfinished"]), (0.76, 4))
        self.assertLess(pair["median_s"], alone["median_s"])

    def test_score_counts_unfinished_as_wrong(self):
        results = {"a": {"verdict": "not enough evidence", "finished": False, "seconds": 120},
                   "b": {"verdict": "scam", "finished": True, "seconds": 20}}
        s = score(results, {"a": "scam", "b": "scam"})
        self.assertEqual((s["right"], s["unfinished"], s["median_s"]), (0.5, 1, 70))


if __name__ == "__main__":
    unittest.main()
