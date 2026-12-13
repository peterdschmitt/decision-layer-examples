import unittest

from agent_loop import run_agent, cost, shortest_path, STEPS
from made_up import (REQUESTS, PRICES, strong_llm_choose, small_llm_choose,
                     decision_model, write)
from run import compare

CLEAR = REQUESTS[0]
UNCLEAR = REQUESTS[2]


def never(*_):
    raise AssertionError("the LLM should not be asked")


class AgentLoopTests(unittest.TestCase):
    def test_decision_model_takes_shortest_path_when_sure(self):
        run = run_agent(CLEAR, decision_model, write, never)
        self.assertTrue(shortest_path(run))
        self.assertEqual(run.calls["llm_choose"], 0)

    def test_unsure_step_goes_to_llm(self):
        run = run_agent(UNCLEAR, decision_model, write, strong_llm_choose)
        self.assertEqual(run.calls["llm_choose"], 1)
        self.assertTrue(shortest_path(run))

    def test_bar_of_zero_never_asks_llm(self):
        run = run_agent(UNCLEAR, decision_model, write, never, bar=0.0)
        self.assertEqual(run.ended, "done")

    def test_stop_refused_while_document_missing(self):
        calls = iter(["stop", "write_plan", "write_tasks", "stop", "write_check", "stop"])
        run = run_agent(CLEAR, None, write, lambda *a: next(calls))
        self.assertEqual(run.ended, "done")
        self.assertEqual(run.history.count("stop"), 3)
        self.assertEqual(set(run.files), {"plan", "tasks", "check"})

    def test_cap_stops_a_wandering_llm(self):
        run = run_agent(CLEAR, None, write, lambda *a: "write_check", cap=20)
        self.assertEqual(run.ended, "cap")
        self.assertLessEqual(run.requests(), 20)

    def test_nonsense_step_is_treated_as_stop(self):
        calls = iter(["dance", "write_plan", "write_tasks", "write_check", "stop"])
        run = run_agent(CLEAR, None, write, lambda *a: next(calls))
        self.assertEqual(run.history[0], "stop")
        self.assertEqual(run.ended, "done")

    def test_small_llm_wanders(self):
        run = run_agent(CLEAR, None, write, small_llm_choose)
        self.assertFalse(shortest_path(run))
        self.assertGreater(run.calls["write"], 3)

    def test_cost_adds_each_kind(self):
        run = run_agent(CLEAR, None, write, strong_llm_choose)
        self.assertEqual(run.calls, {"decide": 0, "llm_choose": 4, "write": 3})
        self.assertAlmostEqual(cost(run, PRICES), 4 * 6.0 + 3 * 10.0)

    def test_percentages_cover_every_step(self):
        chances = decision_model(CLEAR, {}, [], STEPS)
        self.assertEqual(set(chances), set(STEPS))
        self.assertAlmostEqual(sum(chances.values()), 1.0)


class CompareTests(unittest.TestCase):
    def setUp(self):
        self.res = compare()

    def test_decision_model_cheaper_than_llm_alone(self):
        self.assertLess(self.res["Decision model decides"]["cost"],
                        self.res["LLM decides everything"]["cost"])

    def test_small_llm_costs_more_than_llm_alone(self):
        self.assertGreater(self.res["Small LLM decides"]["cost"],
                           self.res["LLM decides everything"]["cost"])

    def test_decision_model_writes_no_extra_documents(self):
        self.assertEqual(self.res["Decision model decides"]["shortest"], len(REQUESTS))


if __name__ == "__main__":
    unittest.main()
