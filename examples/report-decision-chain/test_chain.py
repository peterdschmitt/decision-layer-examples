import unittest

from chain import BAR, assemble, build_report, rank, tally
from made_up import REQUESTS, STEPS, ask_user, decide, llm_build, run


def go(text, decide_fn=decide, asker=ask_user):
    return build_report(text, STEPS, decide_fn, asker, llm_build, run)


class Chain(unittest.TestCase):
    def test_clear_request_built_by_decision_model(self):
        how, q = go("Total card spend for Engineering from March to May")
        self.assertEqual(how, "decision model")
        self.assertEqual(q["filter"], {"department": "engineering"})

    def test_no_department_means_no_filter(self):
        how, q = go("How many bills last month")
        self.assertNotIn("filter", q)
        self.assertEqual(q["measure"], "count")

    def test_near_tie_goes_to_user(self):
        asked = []
        def asker(question, choices):
            asked.append(choices)
            return "accounting"
        how, q = go("Total spend this year for acc team", asker=asker)
        self.assertEqual(how, "asked user")
        self.assertEqual(asked, [["accounting", "engineering"]])
        self.assertEqual(q["filter"], {"department": "accounting"})

    def test_unsure_step_goes_to_llm(self):
        how, result = go("Show me something about vendors")
        self.assertEqual(how, "LLM")
        self.assertEqual(result["built_by"], "LLM")

    def test_final_no_goes_to_llm(self):
        how, _ = go("Total spend last month but weird")
        self.assertEqual(how, "LLM")

    def test_query_not_run_when_final_check_unsure(self):
        ran = []
        def runner(q):
            ran.append(q)
            return q
        build_report("Total spend last month but weird", STEPS, decide, ask_user, llm_build, runner)
        self.assertEqual(ran, [])

    def test_low_score_below_bar_never_acted_on(self):
        def timid(request, question, options):
            return {o: BAR - 0.01 if i == 0 else 0.0 for i, o in enumerate(options)}
        how, _ = go("Total spend last month", decide_fn=timid)
        self.assertEqual(how, "LLM")

    def test_single_option_has_no_tie(self):
        def only(request, question, options):
            return {options[0]: 0.99}
        how, _ = go("anything", decide_fn=only)
        self.assertNotEqual(how, "asked user")

    def test_rank_orders_best_first(self):
        self.assertEqual(rank({"a": 0.1, "b": 0.9})[0], ("b", 0.9))

    def test_assemble_is_plain_code(self):
        q = assemble({"dataset": "spend", "measure": "count", "period": "q1", "department": "all"})
        self.assertEqual(q, {"dataset": "spend", "measure": "count", "period": "q1"})

    def test_tally_counts_every_request(self):
        counts, right = tally(REQUESTS, STEPS, decide, ask_user, llm_build, run)
        self.assertEqual(sum(counts.values()), len(REQUESTS))
        self.assertEqual(right, len(REQUESTS))

    def test_tally_split(self):
        counts, _ = tally(REQUESTS, STEPS, decide, ask_user, llm_build, run)
        self.assertEqual(counts, {"decision model": 3, "asked user": 1, "LLM": 2})


if __name__ == "__main__":
    unittest.main()
