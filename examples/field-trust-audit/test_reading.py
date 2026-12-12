import unittest

from made_up_reports import LYING_FIELD, QUESTIONS, ask_llm, decide, make_reports, past_rows
from reading import accuracy, best, fields_to_distrust, read_report

PAST = make_reports(300, seed=1)
NEW = make_reports(500, seed=2)
ROWS = past_rows(PAST)


def run(always_ask):
    results, sent = [], 0
    for rep in NEW:
        answers, who = read_report(rep, QUESTIONS, decide, ask_llm, bar=0.94, always_ask=always_ask)
        results.append((answers, rep["key"]))
        sent += sum(w == "llm" for w in who.values())
    return accuracy(results), sent / (len(NEW) * len(QUESTIONS))


class ReadReport(unittest.TestCase):
    Q = {"a": ["yes", "no"]}

    def test_sure_answer_stands(self):
        answers, who = read_report("r", self.Q, lambda r, f, o: {"yes": 0.97, "no": 0.03}, lambda r, f, o: "no")
        self.assertEqual((answers["a"], who["a"]), ("yes", "decision model"))

    def test_unsure_answer_goes_to_llm(self):
        answers, who = read_report("r", self.Q, lambda r, f, o: {"yes": 0.7, "no": 0.3}, lambda r, f, o: "no")
        self.assertEqual((answers["a"], who["a"]), ("no", "llm"))

    def test_distrusted_field_always_goes_to_llm(self):
        answers, who = read_report("r", self.Q, lambda r, f, o: {"yes": 0.99, "no": 0.01},
                                   lambda r, f, o: "no", always_ask=("a",))
        self.assertEqual(who["a"], "llm")

    def test_error_goes_to_llm(self):
        def broken(r, f, o):
            raise TimeoutError
        answers, who = read_report("r", self.Q, broken, lambda r, f, o: "no")
        self.assertEqual(who["a"], "llm")

    def test_best_breaks_ties_the_same_way(self):
        self.assertEqual(best({"a": 0.5, "b": 0.5}), best({"b": 0.5, "a": 0.5}))


class Audit(unittest.TestCase):
    def test_flags_only_the_lying_field(self):
        self.assertEqual(fields_to_distrust(ROWS), [LYING_FIELD])

    def test_pooled_numbers_hide_it(self):
        pooled = [x for r in ROWS.values() for x in r]
        gap = sum(p for p, _ in pooled) / len(pooled) - sum(ok for _, ok in pooled) / len(pooled)
        lying = ROWS[LYING_FIELD]
        lying_gap = sum(p for p, _ in lying) / len(lying) - sum(ok for _, ok in lying) / len(lying)
        self.assertLess(gap, lying_gap / 3)

    def test_too_few_rows_is_flagged(self):
        self.assertEqual(fields_to_distrust({"x": [(0.9, True)] * 5}), ["x"])

    def test_honest_field_not_flagged(self):
        self.assertEqual(fields_to_distrust({"x": [(0.9, True)] * 9 * 3 + [(0.9, False)] * 3}), [])


class OnNewReports(unittest.TestCase):
    def test_audit_raises_accuracy(self):
        self.assertGreater(run(tuple(fields_to_distrust(ROWS)))[0], run(())[0] + 0.03)

    def test_audit_sends_more_to_llm(self):
        self.assertGreater(run(tuple(fields_to_distrust(ROWS)))[1], run(())[1])

    def test_same_seed_same_reports(self):
        self.assertEqual(make_reports(10, 4), make_reports(10, 4))


if __name__ == "__main__":
    unittest.main()
