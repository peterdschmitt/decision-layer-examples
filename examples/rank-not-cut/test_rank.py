import unittest

from made_up_catalog import QUESTIONS, TABLES, big_catalog
from rank import build_asks, cut_at_bar, rank_one_at_a_time, rank_tables, recall, top_names
from toy_decider import decide


class RankTests(unittest.TestCase):
    def test_one_request_puts_the_original_first(self):
        self.assertEqual(rank_tables(QUESTIONS[0]["text"], TABLES, decide)[0], "orders")

    def test_one_at_a_time_lets_a_copy_tie_or_win(self):
        alone = rank_one_at_a_time(QUESTIONS[0]["text"], TABLES, decide)
        self.assertTrue(any("_copy" in n or n.startswith("tmp_") or n.endswith("_old") for n in alone[:3]))

    def test_one_request_keeps_every_needed_table(self):
        for q in QUESTIONS:
            self.assertEqual(recall(rank_tables(q["text"], TABLES, decide), q["needed"]), 1.0, q["text"])

    def test_a_cut_drops_needed_helper_tables(self):
        q = QUESTIONS[3]
        self.assertNotIn("helper_fx_rates", cut_at_bar(q["text"], TABLES, decide))
        self.assertIn("helper_fx_rates", rank_tables(q["text"], TABLES, decide))

    def test_top_is_respected(self):
        self.assertEqual(len(rank_tables(QUESTIONS[1]["text"], TABLES, decide, top=3)), 3)

    def test_ties_break_by_name_so_results_repeat(self):
        self.assertEqual(top_names({"b": 0.5, "a": 0.5, "c": 0.9}, 3), ["c", "a", "b"])

    def test_one_question_per_table(self):
        asks = build_asks("How many orders?", TABLES)
        self.assertEqual(len(asks), len(TABLES))
        self.assertIn("order_id", asks["orders"])

    def test_large_catalog_uses_two_rounds_and_still_finds_the_table(self):
        calls = []

        def counting(asks):
            calls.append(len(asks))
            return decide(asks)

        big = big_catalog()
        picked = rank_tables(QUESTIONS[0]["text"], big, counting)
        self.assertEqual(picked[0], "orders")
        self.assertGreater(len(calls), 2)
        self.assertTrue(all(n <= 190 for n in calls))

    def test_second_round_too_large_raises(self):
        with self.assertRaises(ValueError):
            rank_tables("orders", big_catalog(copies=400), decide, keep_per_batch=10)

    def test_small_catalog_is_one_request(self):
        calls = []
        rank_tables(QUESTIONS[0]["text"], TABLES, lambda a: calls.append(1) or decide(a))
        self.assertEqual(len(calls), 1)


if __name__ == "__main__":
    unittest.main()
