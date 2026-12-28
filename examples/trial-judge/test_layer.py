import unittest

from layer import ANSWERS, close_call, compare, eligible_in_top, gain, rank
from made_up import CONDITIONS, decision_model, llm_judge, llm_terms, people, programs, search, truth_for


def flat(note, opt):
    return {a: 1 / 3 for a in ANSWERS}


class LayerTests(unittest.TestCase):
    def test_gain_order(self):
        self.assertGreater(gain({"eligible": 1, "excluded": 0, "not_relevant": 0}),
                           gain({"eligible": 0, "excluded": 1, "not_relevant": 0}))
        self.assertEqual(gain({"eligible": 0, "excluded": 0, "not_relevant": 1}), 0)

    def test_close_call(self):
        self.assertTrue(close_call({"eligible": 0.4, "excluded": 0.35, "not_relevant": 0.25}))
        self.assertFalse(close_call({"eligible": 0.9, "excluded": 0.05, "not_relevant": 0.05}))

    def test_rank_orders_by_gain(self):
        opts = [{"id": "a"}, {"id": "b"}, {"id": "c"}]
        table = {"a": {"eligible": 0.1, "excluded": 0.1, "not_relevant": 0.8},
                 "b": {"eligible": 0.8, "excluded": 0.1, "not_relevant": 0.1},
                 "c": {"eligible": 0.2, "excluded": 0.7, "not_relevant": 0.1}}
        ranked = rank("n", lambda n: ["x"], lambda t: opts, lambda n, o: table[o["id"]])
        self.assertEqual([o["id"] for o, _ in ranked], ["b", "c", "a"])

    def test_rank_respects_top(self):
        opts = [{"id": str(i)} for i in range(30)]
        self.assertEqual(len(rank("n", lambda n: [], lambda t: opts, flat, top=20)), 20)

    def test_rank_rejects_bad_answers(self):
        with self.assertRaises(ValueError):
            rank("n", lambda n: [], lambda t: [{"id": "a"}], lambda n, o: {"yes": 1.0})

    def test_llm_terms_used_for_search(self):
        seen = {}
        def s(terms):
            seen["terms"] = terms
            return []
        rank("Patient, 40, long history of asthma.", llm_terms, s, flat)
        self.assertEqual(seen["terms"], ["asthma"])

    def test_eligible_in_top(self):
        ranked = [({"id": "a"}, {}), ({"id": "b"}, {})]
        self.assertEqual(eligible_in_top(ranked, {"a": "eligible", "b": "excluded"}, k=2), 0.5)
        self.assertEqual(eligible_in_top([], {}, k=10), 0.0)

    def test_truth_labels(self):
        person = people(1)[0]
        labels = set(truth_for(person).values())
        self.assertTrue(labels <= set(ANSWERS))

    def test_judges_sum_to_one(self):
        person, opt = people(1)[0], programs()[0]
        for judge in (decision_model, llm_judge):
            self.assertAlmostEqual(sum(judge(person["note"], opt).values()), 1.0, places=6)

    def test_search_puts_matches_first(self):
        hits = search(["asthma"])
        self.assertEqual(hits[0]["condition"], "asthma")

    def test_compare_reports_both(self):
        folks = people(5)
        truth = {p["id"]: truth_for(p) for p in folks}
        res = compare(folks, llm_terms, search, {"a": (decision_model, 1.0, 1.0), "b": (llm_judge, 5.0, 20.0)}, truth)
        self.assertEqual(set(res), {"a", "b"})
        self.assertLess(res["a"]["cost_per_person"], res["b"]["cost_per_person"])

    def test_judging_beats_search_alone(self):
        folks = people(20)
        truth = {p["id"]: truth_for(p) for p in folks}
        judged = compare(folks, llm_terms, search, {"dm": (decision_model, 1, 1)}, truth)["dm"]["eligible_in_top"]
        unjudged = compare(folks, llm_terms, search, {"none": (flat, 1, 1)}, truth)["none"]["eligible_in_top"]
        self.assertGreaterEqual(judged, unjudged)

    def test_made_up_repeatable(self):
        self.assertEqual(programs(), programs())
        self.assertEqual(people(3), people(3))
        self.assertEqual(len(CONDITIONS), 6)


if __name__ == "__main__":
    unittest.main()
