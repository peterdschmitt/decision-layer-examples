import unittest

from filing import NOT_ON_FORM, blanks_vs_values, by_field, file_form, question, score, set_bar
from made_up_forms import decide, fill_in, make_forms, rows

CAL = rows(make_forms(300, seed=1))
TEST = rows(make_forms(500, seed=2))
PAIRS = lambda rs: [(p, ok) for _, _, p, ok in rs]


class FileForm(unittest.TestCase):
    def test_splits_by_bar(self):
        form = {"a": "x", "b": "y"}
        chances = {"a": 0.9, "b": 0.4}
        decide_ = lambda f, q: {"yes": chances["a" if "’s a " in q else "b"]}
        filed, to_person = file_form(form, lambda f: dict(f), decide_, 0.8)
        self.assertEqual(filed, {"a": "x"})
        self.assertEqual(to_person, {"b": "y"})

    def test_blank_is_asked_as_not_on_form(self):
        self.assertIn(NOT_ON_FORM, question("signing date", None))

    def test_error_sends_to_person(self):
        def broken(f, q):
            raise TimeoutError
        filed, to_person = file_form({"a": "x"}, lambda f: dict(f), broken, 0.5)
        self.assertEqual(filed, {})
        self.assertEqual(to_person, {"a": "x"})

    def test_bar_above_one_files_nothing(self):
        form = make_forms(1, seed=9)[0]
        filed, to_person = file_form(form, fill_in, decide, 1.01)
        self.assertEqual(filed, {})
        self.assertEqual(len(to_person), 6)


class SetBar(unittest.TestCase):
    def test_lowest_bar_meeting_target(self):
        past = [(0.9, True), (0.8, True), (0.7, False), (0.6, True)]
        self.assertEqual(set_bar(past, 0.95), 0.8)

    def test_none_meets_target(self):
        self.assertEqual(set_bar([(0.9, False), (0.5, True)], 0.95), 1.01)

    def test_meets_target_where_set(self):
        bar = set_bar(PAIRS(CAL), 0.95)
        self.assertGreaterEqual(score(PAIRS(CAL), bar)[1], 0.95)

    def test_holds_near_target_on_unseen_forms(self):
        bar = set_bar(PAIRS(CAL), 0.95)
        filed, right = score(PAIRS(TEST), bar)
        self.assertGreater(right, 0.92)
        self.assertGreater(filed, 0.5)

    def test_stricter_target_files_less(self):
        b95 = set_bar(PAIRS(CAL), 0.95)
        b98 = set_bar(PAIRS(CAL), 0.98)
        self.assertLess(score(PAIRS(TEST), b98)[0], score(PAIRS(TEST), b95)[0])


class FieldByField(unittest.TestCase):
    def test_hard_field_misses_target(self):
        bar = set_bar(PAIRS(CAL), 0.95)
        per = by_field(TEST, bar)
        self.assertLess(per["foreign client"][1], 0.90)
        self.assertGreater(per["registration number"][1], 0.97)

    def test_blanks_filed_less_often(self):
        bar = set_bar(PAIRS(CAL), 0.95)
        bv = blanks_vs_values(TEST, bar)
        self.assertLess(bv["blank"][0], bv["value"][0])

    def test_same_seed_same_forms(self):
        self.assertEqual(rows(make_forms(20, seed=4)), rows(make_forms(20, seed=4)))


if __name__ == "__main__":
    unittest.main()
