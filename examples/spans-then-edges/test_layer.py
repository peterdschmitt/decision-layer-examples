import unittest

from layer import BAR, GAP, check_spans, find_spans, overlap, score
from made_up import is_match, review, transcript


def marks(values):
    pieces = [{"i": i, "v": v} for i, v in enumerate(values)]
    return pieces, (lambda p: p["v"])


class FindSpansTests(unittest.TestCase):
    def test_run_of_yes_is_one_span(self):
        pieces, f = marks([0, 1, 1, 1, 0])
        self.assertEqual(find_spans(pieces, f), [(1, 3)])

    def test_below_bar_is_no(self):
        pieces, f = marks([0, BAR - 0.01, BAR - 0.01, 0])
        self.assertEqual(find_spans(pieces, f), [])

    def test_short_gap_is_bridged(self):
        pieces, f = marks([1] + [0] * GAP + [1])
        self.assertEqual(find_spans(pieces, f), [(0, GAP + 1)])

    def test_long_gap_splits(self):
        pieces, f = marks([1] + [0] * (GAP + 1) + [1])
        self.assertEqual(find_spans(pieces, f), [(0, 0), (GAP + 2, GAP + 2)])

    def test_span_at_end_is_kept(self):
        pieces, f = marks([0, 0, 1])
        self.assertEqual(find_spans(pieces, f), [(2, 2)])

    def test_nothing_found_in_clean_show(self):
        pieces, f = marks([0] * 20)
        self.assertEqual(find_spans(pieces, f), [])


class CheckAndScoreTests(unittest.TestCase):
    def test_review_can_drop(self):
        self.assertEqual(check_spans([], [(0, 1)], lambda p, s, e: None), [])

    def test_review_can_move_edges(self):
        self.assertEqual(check_spans([], [(0, 5)], lambda p, s, e: (s + 1, e)), [(1, 5)])

    def test_overlap(self):
        self.assertEqual(overlap((0, 3), (0, 3)), 1.0)
        self.assertEqual(overlap((0, 1), (2, 3)), 0.0)

    def test_score_counts_show_cut(self):
        self.assertEqual(score([(0, 4)], [(1, 4)])["show_cut"], 1)

    def test_score_empty(self):
        self.assertEqual(score([], [])["precision"], 1.0)


class MadeUpRunTests(unittest.TestCase):
    def setUp(self):
        self.pieces, self.truth = transcript()
        self.alone = score(find_spans(self.pieces, is_match), self.truth)
        self.checked = score(check_spans(self.pieces, find_spans(self.pieces, is_match), review), self.truth)

    def test_decision_model_alone_cuts_into_show(self):
        self.assertGreater(self.alone["show_cut"], 0)

    def test_llm_check_cuts_less_show(self):
        self.assertLess(self.checked["show_cut"], self.alone["show_cut"])

    def test_llm_check_raises_precision(self):
        self.assertGreater(self.checked["precision"], self.alone["precision"])


if __name__ == "__main__":
    unittest.main()
