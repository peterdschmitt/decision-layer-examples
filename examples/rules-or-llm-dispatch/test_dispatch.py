import unittest

from dispatch import LLM, RULES, cost_ratio, extract, run_all, score
from made_up import FIELDS, PAGES, llm, rate, rules

PAGE = {"truth": {"name": "Camera", "price": "99.00"}}


def fixed(chances):
    return lambda page, record, ratings: chances


def must_not_call(page, fields):
    raise AssertionError("the LLM should not be called")


def rules_ok(page, fields):
    return dict(page["truth"])


class Extract(unittest.TestCase):
    def test_healthy_keeps_rules_and_skips_llm(self):
        rec, path, rating = extract(PAGE, FIELDS, rules_ok, fixed({"healthy": 0.9, "degraded": 0.1}), must_not_call)
        self.assertEqual((path, rating), (RULES, "healthy"))

    def test_degraded_goes_to_llm(self):
        _, path, _ = extract(PAGE, FIELDS, rules_ok, fixed({"healthy": 0.2, "degraded": 0.7}), llm_stub)
        self.assertEqual(path, LLM)

    def test_broken_goes_to_llm(self):
        _, path, _ = extract(PAGE, FIELDS, rules_ok, fixed({"broken": 0.8, "healthy": 0.2}), llm_stub)
        self.assertEqual(path, LLM)

    def test_no_rating_keeps_rules(self):
        _, path, rating = extract(PAGE, FIELDS, rules_ok, fixed({}), must_not_call)
        self.assertEqual((path, rating), (RULES, "unknown"))

    def test_bad_percentage_counts_as_unknown(self):
        _, path, rating = extract(PAGE, FIELDS, rules_ok, fixed({"broken": 1.7}), must_not_call)
        self.assertEqual((path, rating), (RULES, "unknown"))

    def test_decision_model_error_counts_as_unknown(self):
        def boom(page, record, ratings):
            raise TimeoutError("slow provider")
        _, path, rating = extract(PAGE, FIELDS, rules_ok, boom, must_not_call)
        self.assertEqual((path, rating), (RULES, "unknown"))

    def test_unexpected_label_counts_as_unknown(self):
        _, _, rating = extract(PAGE, FIELDS, rules_ok, fixed({"fine": 0.99}), must_not_call)
        self.assertEqual(rating, "unknown")


class Score(unittest.TestCase):
    def test_score_counts_wrong_and_missing(self):
        self.assertEqual(score({"name": "Camera", "price": None}, PAGE["truth"]), 50)
        self.assertEqual(score({"name": "Camera", "price": "N/A"}, PAGE["truth"]), 50)
        self.assertEqual(score(dict(PAGE["truth"]), PAGE["truth"]), 100)


class MadeUpRun(unittest.TestCase):
    def test_coupled_beats_rules_alone_and_llm_alone(self):
        rules_only = round(sum(score(rules(p, FIELDS), p["truth"]) for p in PAGES) / len(PAGES))
        llm_only = round(sum(score(llm(p, FIELDS), p["truth"]) for p in PAGES) / len(PAGES))
        coupled = run_all(PAGES, FIELDS, rules, rate, llm)
        self.assertEqual((rules_only, llm_only, coupled["score"]), (80, 75, 100))

    def test_llm_reads_only_the_broken_layout(self):
        coupled = run_all(PAGES, FIELDS, rules, rate, llm)
        self.assertEqual(coupled["llm_pages"], 4)
        self.assertAlmostEqual(coupled["llm_share"], 0.4)

    def test_cost_ratio(self):
        self.assertAlmostEqual(cost_ratio(4, 10), 0.5)
        self.assertAlmostEqual(cost_ratio(10, 10), 1.1)

    def test_rules_never_invent_a_value(self):
        for p in PAGES:
            for f, v in rules(p, FIELDS).items():
                self.assertIn(v, (p["truth"][f], None))


def llm_stub(page, fields):
    return dict(page["truth"])


if __name__ == "__main__":
    unittest.main()
