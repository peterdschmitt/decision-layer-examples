import unittest

from screen import (OPTIONS, chance_eligible, check_questions, eligible_in, keyword_rank, ndcg,
                    rank, read_answer, screen)
from made_up_trial import QUESTIONS, RULES, make_patients, stand_in_decide, stand_in_llm

INC = {"text": "Is it in septic shock?", "kind": "include"}
EXC = {"text": "Comfort measures only?", "kind": "exclude"}


def table(answers):
    """A fake decision model: answers[(question text, document)] = P(yes)."""
    def decide(text, doc, options):
        y = answers.get((text, doc), 0.0)
        return {"yes": y, "no": (1 - y) / 2, "not documented": (1 - y) / 2}
    return decide


class Checks(unittest.TestCase):
    def test_questions_need_text_and_kind(self):
        check_questions([INC, EXC])
        for bad in ([], [{"text": "", "kind": "include"}], [{"text": "x", "kind": "maybe"}], ["x"]):
            with self.assertRaises(ValueError):
                check_questions(bad)

    def test_read_answer(self):
        self.assertEqual(read_answer({"yes": 0.7, "no": 0.2, "not documented": 0.1}), 0.7)

    def test_read_answer_rejects_bad_percentages(self):
        for bad in ({"yes": 1.0}, {"yes": 0.7, "no": 0.7, "not documented": 0.1},
                    {"yes": -0.1, "no": 0.6, "not documented": 0.5}, {"yes": "high", "no": 0, "not documented": 0},
                    {"yes": float("nan"), "no": 0.5, "not documented": 0.5}, None):
            with self.assertRaises(ValueError):
                read_answer(bad)

    def test_options(self):
        self.assertEqual(OPTIONS, ["yes", "no", "not documented"])


class Chance(unittest.TestCase):
    def test_include_multiplies_yes(self):
        p = {"id": "a", "documents": ["d1"]}
        self.assertAlmostEqual(chance_eligible(p, [INC], table({(INC["text"], "d1"): 0.8})), 0.8)

    def test_exclude_multiplies_no(self):
        p = {"id": "a", "documents": ["d1"]}
        self.assertAlmostEqual(chance_eligible(p, [EXC], table({(EXC["text"], "d1"): 0.3})), 0.7)

    def test_highest_document_counts(self):
        p = {"id": "a", "documents": ["d1", "d2"]}
        ans = {(INC["text"], "d1"): 0.2, (INC["text"], "d2"): 0.9}
        self.assertAlmostEqual(chance_eligible(p, [INC], table(ans)), 0.9)

    def test_missing_counts_against_inclusion(self):
        self.assertEqual(chance_eligible({"id": "a", "documents": []}, [INC], table({})), 0.0)

    def test_missing_does_not_trigger_exclusion(self):
        self.assertEqual(chance_eligible({"id": "a", "documents": []}, [EXC], table({})), 1.0)

    def test_combined(self):
        p = {"id": "a", "documents": ["d1"]}
        ans = {(INC["text"], "d1"): 0.5, (EXC["text"], "d1"): 0.5}
        self.assertAlmostEqual(chance_eligible(p, [INC, EXC], table(ans)), 0.25)

    def test_bad_answer_raises(self):
        with self.assertRaises(ValueError):
            chance_eligible({"id": "a", "documents": ["d"]}, [INC], lambda t, d, o: {"yes": 2})


class Ranking(unittest.TestCase):
    def test_rank_orders_by_chance_then_id(self):
        pts = [{"id": "b", "documents": ["x"]}, {"id": "a", "documents": ["x"]}, {"id": "c", "documents": ["y"]}]
        dec = table({(INC["text"], "x"): 0.6, (INC["text"], "y"): 0.9})
        self.assertEqual(rank(pts, [INC], dec, top=3), ["c", "a", "b"])

    def test_top_limits(self):
        pts = [{"id": str(i), "documents": ["x"]} for i in range(30)]
        self.assertEqual(len(rank(pts, [INC], table({}), top=20)), 20)

    def test_llm_sees_only_rules(self):
        seen = []
        def llm(rules):
            seen.append(rules)
            return [INC]
        screen(["rule one"], [{"id": "a", "documents": ["secret note"]}], llm, table({}))
        self.assertEqual(seen, [["rule one"]])

    def test_screen_rejects_bad_llm_questions(self):
        with self.assertRaises(ValueError):
            screen(["r"], [], lambda rules: [{"text": "x"}], table({}))

    def test_keyword_rank_counts_rule_words(self):
        pts = [{"id": "a", "documents": ["nothing here"]}, {"id": "b", "documents": ["septic shock"]}]
        self.assertEqual(keyword_rank(pts, ["Septic shock"], top=1), ["b"])


class Scoring(unittest.TestCase):
    def test_eligible_in(self):
        self.assertEqual(eligible_in(["a", "b", "c"], {"a": "eligible", "b": "possibly", "c": "eligible"}), 2)

    def test_ndcg_perfect_and_empty(self):
        key = {"a": "eligible", "b": "possibly", "c": "not"}
        self.assertAlmostEqual(ndcg(["a", "b"], key), 1.0)
        self.assertEqual(ndcg(["c"], key), 0.0)
        self.assertEqual(ndcg(["a"], {"a": "not"}), 0.0)

    def test_ndcg_rewards_order(self):
        key = {"a": "eligible", "b": "not"}
        self.assertGreater(ndcg(["a", "b"], key), ndcg(["b", "a"], key))


class MadeUpTrial(unittest.TestCase):
    def test_repeatable(self):
        self.assertEqual(make_patients(20, seed=3), make_patients(20, seed=3))

    def test_one_question_per_rule(self):
        self.assertEqual(len(stand_in_llm(RULES)), len(RULES))
        self.assertEqual(len(QUESTIONS), len(RULES))

    def test_stand_in_answers_are_valid(self):
        for q in QUESTIONS:
            read_answer(stand_in_decide(q["text"], "started on norepinephrine", OPTIONS))

    def test_pair_beats_keyword_search_on_made_up_data(self):
        patients, key = make_patients()
        pair, _ = screen(RULES, patients, stand_in_llm, stand_in_decide)
        kw = keyword_rank(patients, RULES)
        self.assertGreater(eligible_in(pair, key), eligible_in(kw, key))
        self.assertGreater(ndcg(pair, key), ndcg(kw, key))


if __name__ == "__main__":
    unittest.main()
