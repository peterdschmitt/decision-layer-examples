import unittest

from bar import (accuracy, fresh_half_test, lowest_clean_bar, settled, share_settled,
                 sort_document, sure_mistakes, top)
from made_up_documents import make


def ch(pick, p, cats=("invoice", "receipt", "unknown")):
    out = {c: (1 - p) / len(cats) for c in cats}
    out[pick] = p
    return out


class BarTests(unittest.TestCase):
    def test_sure_answer_stands(self):
        self.assertEqual(sort_document("x", lambda t: ch("invoice", 0.97), lambda t: "receipt"), ("invoice", "decision model"))

    def test_unsure_answer_goes_to_llm(self):
        self.assertEqual(sort_document("x", lambda t: ch("invoice", 0.80), lambda t: "receipt"), ("receipt", "llm"))

    def test_unknown_never_stands(self):
        self.assertFalse(settled(ch("unknown", 0.99), 0.95))

    def test_error_goes_to_llm(self):
        def broken(text):
            raise TimeoutError
        self.assertEqual(sort_document("x", broken, lambda t: "receipt"), ("receipt", "llm"))

    def test_sure_mistakes_counts_only_settled_wrong_answers(self):
        items = [(ch("invoice", 0.97), "receipt"), (ch("invoice", 0.80), "receipt"), (ch("invoice", 0.99), "invoice")]
        self.assertEqual(sure_mistakes(items, 0.95), 1)

    def test_lowest_clean_bar_sits_above_the_sure_mistake(self):
        items = [(ch("invoice", 0.955), "receipt"), (ch("invoice", 0.99), "invoice")]
        self.assertEqual(lowest_clean_bar(items), 0.96)

    def test_no_clean_bar_settles_nothing(self):
        self.assertEqual(lowest_clean_bar([(ch("invoice", 1.0), "receipt")]), 1.01)

    def test_pair_accuracy_uses_llm_for_unsettled(self):
        items = [(ch("invoice", 0.99), "invoice"), (ch("invoice", 0.5), "receipt")]
        self.assertEqual(accuracy(items, 0.95, [True, True]), 1.0)
        self.assertEqual(accuracy(items, 0.95, [True, False]), 0.5)

    def test_bar_on_same_documents_looks_perfect(self):
        items, _ = make()
        self.assertEqual(sure_mistakes(items, lowest_clean_bar(items)), 0)
        self.assertGreater(share_settled(items, lowest_clean_bar(items)), 0.6)

    def test_fresh_halves_reveal_sure_mistakes(self):
        items, llm_right = make()
        result = fresh_half_test(items, llm_right, rounds=200)
        self.assertGreater(result["rounds_with_a_sure_mistake"], 0.05)
        self.assertEqual(len(result["bars"]), 200)

    def test_fresh_half_test_repeats_with_a_seed(self):
        items, llm_right = make()
        a = fresh_half_test(items, llm_right, rounds=50)
        b = fresh_half_test(items, llm_right, rounds=50)
        self.assertEqual(a, b)

    def test_top_breaks_ties_by_name(self):
        self.assertEqual(top({"b": 0.5, "a": 0.5}), ("b", 0.5))


if __name__ == "__main__":
    unittest.main()
