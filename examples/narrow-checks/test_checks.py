"""Offline tests. No key or network needed."""
import unittest

from checks import (SPAM_CHECKS, TOXIC_CHECKS, Refused, any_rule, ask, call, lone_fires,
                    score, spam_rule)
from made_up_items import COMMENTS, LOOSE, MESSAGES, answer_key, stand_in_decide
from run import run_all


def fixed(p):
    return lambda q, item, options: {"yes": p, "no": 1 - p}


class Ask(unittest.TestCase):
    def test_bar_decides_yes(self):
        self.assertTrue(ask(fixed(0.5), "Q?", "x"))
        self.assertFalse(ask(fixed(0.49), "Q?", "x"))

    def test_answer_outside_the_list_is_refused(self):
        with self.assertRaises(Refused):
            ask(lambda q, i, o: {"maybe": 1.0}, "Q?", "x")

    def test_refusal_flags_nothing(self):
        flag, answers = call("x", SPAM_CHECKS, spam_rule, lambda q, i, o: "not sure")
        self.assertIsNone(flag)
        self.assertIn("refused", answers)


class Rules(unittest.TestCase):
    def test_personal_message_is_never_spam(self):
        a = {k: True for k in SPAM_CHECKS}
        self.assertFalse(spam_rule(a))

    def test_any_sign_without_personal_is_spam(self):
        a = {k: False for k in SPAM_CHECKS}
        a["link"] = True
        self.assertTrue(spam_rule(a))

    def test_any_rule(self):
        self.assertFalse(any_rule({k: False for k in TOXIC_CHECKS}))
        self.assertTrue(any_rule({**{k: False for k in TOXIC_CHECKS}, "threat": True}))


class Counting(unittest.TestCase):
    def test_lone_fires_counts_only_clean_items(self):
        records = {"a": {"x": True, "y": False}, "b": {"x": True, "y": True}, "c": {"x": True, "y": False}}
        labels = {"a": "clean", "b": "clean", "c": "toxic"}
        self.assertEqual(lone_fires(records, labels, "toxic"), {"x": 1})

    def test_score_counts_refusals_as_wrong(self):
        s = score({"a": None, "b": True}, {"a": "spam", "b": "spam"}, "spam")
        self.assertEqual((s["right"], s["misses"]), (0.5, 1))


class MadeUpData(unittest.TestCase):
    def test_balanced_enough(self):
        key = answer_key()
        self.assertEqual(sum(key[t] == "spam" for t, _, _ in MESSAGES), 10)
        self.assertEqual(sum(key[t] == "toxic" for t, _, _ in COMMENTS), 8)

    def test_stand_in_only_answers_yes_or_no(self):
        for q in list(SPAM_CHECKS.values()):
            self.assertEqual(set(stand_in_decide(q, MESSAGES[0][0], ["yes", "no"])), {"yes", "no"})


class Results(unittest.TestCase):
    def setUp(self):
        self.r = run_all()

    def test_splitting_helps_on_spam(self):
        one, five = self.r["spam, one question"][0], self.r["spam, five questions"][0]
        self.assertGreater(five["right"], one["right"])
        self.assertLess(five["false_alarms"], one["false_alarms"])

    def test_splitting_hurts_on_comments(self):
        one, five = self.r["comments, one question"][0], self.r["comments, five questions"][0]
        self.assertLess(five["right"], one["right"])

    def test_the_count_finds_the_loose_question(self):
        _, records = self.r["comments, five questions"]
        counts = lone_fires(records, answer_key(), "toxic")
        self.assertEqual(next(iter(counts)), LOOSE)

    def test_dropping_the_loose_question_recovers(self):
        checks = {k: q for k, q in TOXIC_CHECKS.items() if k != LOOSE}
        key = answer_key()
        flags = {t: call(t, checks, any_rule, stand_in_decide)[0] for t, _, _ in COMMENTS}
        self.assertEqual(score(flags, key, "toxic")["false_alarms"], 0)


if __name__ == "__main__":
    unittest.main()
