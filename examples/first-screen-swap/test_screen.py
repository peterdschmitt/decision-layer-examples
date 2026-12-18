import unittest

from made_up import BEFORE, CHANGE, MARKED, decide, new_screen, old_llm, old_screen
from screen import (DecisionFailed, QUESTIONS, bill_after, check_answer, compare,
                    first_screen, ready)


def remark(i, text):
    return {"id": i, "text": text, "truth": "fine"}


class FirstScreen(unittest.TestCase):
    def test_yes_moves_on(self):
        sent, stopped, _ = first_screen([remark("a", "what's your line id")], decide, old_llm)
        self.assertEqual([r["id"] for r, _ in sent], ["a"])
        self.assertEqual(stopped, [])

    def test_sure_no_stops(self):
        sent, stopped, _ = first_screen([remark("a", "haha same")], decide, old_llm)
        self.assertEqual(sent, [])
        self.assertEqual([r["id"] for r in stopped], ["a"])

    def test_unsure_no_moves_on(self):
        sent, _, _ = first_screen([remark("a", "we should hang out for real")], decide, old_llm)
        self.assertEqual(len(sent), 1)

    def test_sure_no_with_a_harm_type_moves_on(self):
        def sure_meetup(r, q):
            return {"invites_contact_swap": "no", "type": "meeting_up"}, 0.99
        sent, _, _ = first_screen([remark("a", "see you at the park")], sure_meetup, old_llm)
        self.assertEqual(len(sent), 1)

    def test_type_travels_with_remark(self):
        sent, _, _ = first_screen([remark("a", "where do you live")], decide, old_llm)
        self.assertEqual(sent[0][1], "personal_details")

    def test_old_llm_steps_in_on_failure(self):
        sent, stopped, used = first_screen([remark("a", "%%noise%%")], decide, old_llm)
        self.assertEqual(used, ["a"])
        self.assertEqual(len(sent) + len(stopped), 1)

    def test_bad_answer_counts_as_failure(self):
        def broken(r, q):
            return {"invites_contact_swap": "maybe", "type": "none"}, 0.99
        _, _, used = first_screen([remark("a", "hello")], broken, old_llm)
        self.assertEqual(used, ["a"])

    def test_check_answer_rejects_unknown_type(self):
        with self.assertRaises(ValueError):
            check_answer({"invites_contact_swap": "no", "type": "spam"})

    def test_questions_are_fixed_lists(self):
        for options in QUESTIONS.values():
            self.assertIsInstance(options, list)
            self.assertGreaterEqual(len(options), 2)


class Swap(unittest.TestCase):
    def test_new_screen_misses_nothing_on_marked(self):
        result = compare(MARKED, new_screen, old_screen)
        self.assertEqual(result["new"]["missed"], [])

    def test_new_screen_sends_on_fewer(self):
        result = compare(MARKED, new_screen, old_screen)
        self.assertLess(result["new"]["sent_on"], result["old"]["sent_on"])

    def test_refuses_swap_with_more_misses(self):
        def lax(remarks):
            return [r["id"] for r in remarks if "line id" in r["text"]]
        ok, why = ready(compare(MARKED, lax, old_screen))
        self.assertFalse(ok)
        self.assertIn("misses", why)

    def test_bill_shape(self):
        after, total = bill_after(BEFORE, CHANGE)
        self.assertAlmostEqual(total, 0.152, places=2)
        self.assertGreater(after["second"], BEFORE["second"])
        self.assertLess(after["first"], BEFORE["first"])


if __name__ == "__main__":
    unittest.main()
