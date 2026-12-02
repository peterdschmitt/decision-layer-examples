"""Offline tests: the percentages check, each path through pick_role, scoring, the bar check and the made-up requests."""

import unittest

import role as rl
import run
from access_requests import REQUESTS, KEY, roles

ROLES = roles("secretmanager.secretAccessor", "secretmanager.viewer", "iam.securityReviewer")
LABELS = [rl.label(r) for r in ROLES] + [rl.NONE]


def sure_of(i, pct):
    def decide(q, request, labels):
        rest = (1 - pct) / (len(labels) - 1)
        return {l: (pct if l == labels[i] else rest) for l in labels}
    return decide


def llm_says(i):
    return lambda q, request, labels: labels[i]


def boom(*a):
    raise TimeoutError


class ReadAnswers(unittest.TestCase):
    def test_good(self):
        p = {l: 0.25 for l in LABELS}
        self.assertEqual(rl.read_answers(p, LABELS), p)

    def test_missing(self):
        with self.assertRaises(ValueError):
            rl.read_answers({LABELS[0]: 1.0}, LABELS)

    def test_bad_sum(self):
        with self.assertRaises(ValueError):
            rl.read_answers({l: 0.5 for l in LABELS}, LABELS)

    def test_out_of_range(self):
        p = {l: 0.0 for l in LABELS}
        p[LABELS[0]], p[LABELS[1]] = 1.5, -0.5
        with self.assertRaises(ValueError):
            rl.read_answers(p, LABELS)


class PickRole(unittest.TestCase):
    def test_label_shows_permissions(self):
        self.assertEqual(rl.label(ROLES[0]), "secretmanager.secretAccessor: reads secret values (3 permissions)")

    def test_options_end_with_none(self):
        seen = {}
        def decide(q, request, labels):
            seen["labels"], seen["q"] = labels, q
            return sure_of(0, 0.99)(q, request, labels)
        rl.pick_role("x", ROLES, decide, llm_says(1))
        self.assertEqual(seen["labels"], LABELS)
        self.assertEqual(seen["q"], rl.QUESTION)

    def test_sure_pick_stands_and_llm_not_called(self):
        def llm(*a):
            raise AssertionError("the LLM must not be called")
        self.assertEqual(rl.pick_role("x", ROLES, sure_of(0, 0.95), llm), ("secretmanager.secretAccessor", "decision model"))

    def test_at_the_bar_stands(self):
        self.assertEqual(rl.pick_role("x", ROLES, sure_of(1, 0.90), llm_says(0))[1], "decision model")

    def test_below_bar_goes_to_llm(self):
        self.assertEqual(rl.pick_role("x", ROLES, sure_of(2, 0.60), llm_says(1)), ("secretmanager.viewer", "LLM"))

    def test_sure_none_asks_the_user(self):
        self.assertEqual(rl.pick_role("x", ROLES, sure_of(3, 0.97), llm_says(0)), (None, "ask the user"))

    def test_llm_none_asks_the_user(self):
        self.assertEqual(rl.pick_role("x", ROLES, sure_of(0, 0.4), llm_says(3)), (None, "ask the user"))

    def test_decider_down_asks_llm(self):
        self.assertEqual(rl.pick_role("x", ROLES, boom, llm_says(0)), ("secretmanager.secretAccessor", "LLM"))

    def test_nonsense_percentages_ask_llm(self):
        self.assertEqual(rl.pick_role("x", ROLES, lambda *a: {"a": 1.0}, llm_says(0))[1], "LLM")

    def test_invented_role_goes_to_person(self):
        llm = lambda q, r, labels: "roles/madeUp: does everything"
        self.assertEqual(rl.pick_role("x", ROLES, sure_of(0, 0.3), llm), (None, "person"))

    def test_both_down_goes_to_person(self):
        self.assertEqual(rl.pick_role("x", ROLES, boom, boom), (None, "person"))

    def test_decision_model_alone_ignores_bar(self):
        self.assertEqual(rl.pick_role("x", ROLES, sure_of(2, 0.40), None), ("iam.securityReviewer", "decision model"))

    def test_decision_model_alone_down_goes_to_person(self):
        self.assertEqual(rl.pick_role("x", ROLES, boom, None), (None, "person"))

    def test_llm_alone(self):
        self.assertEqual(rl.pick_role("x", ROLES, None, llm_says(1)), ("secretmanager.viewer", "LLM"))


class Score(unittest.TestCase):
    key = {"a": {"right": "r1", "over_broad": {"big"}}, "b": {"right": None, "over_broad": {"big"}}}

    def test_counts(self):
        s = rl.score({"a": ("big", "LLM"), "b": (None, "ask the user")}, self.key)
        self.assertEqual((s["right"], s["over_broad"], s["to_llm"], s["to_person"]), (1, 1, 1, 0))

    def test_none_right_when_nothing_granted(self):
        s = rl.score({"a": ("r1", "decision model"), "b": (None, "person")}, self.key)
        self.assertEqual((s["right"], s["to_person"]), (2, 1))


class BarCheck(unittest.TestCase):
    key = {"a": {"right": "r1", "over_broad": {"big"}}, "b": {"right": "r2", "over_broad": set()}}

    def test_rows(self):
        rows = rl.bar_check([("a", "big", 0.65), ("b", "r2", 0.95)], self.key, bars=(0.6, 0.9))
        self.assertEqual([(r["kept"], r["wrong"], r["over_broad"]) for r in rows], [(2, 1, 1), (1, 0, 0)])
        self.assertEqual(rl.lowest_safe_bar(rows), 0.9)

    def test_no_safe_bar(self):
        rows = rl.bar_check([("a", "big", 0.99)], self.key, bars=(0.9,))
        self.assertIsNone(rl.lowest_safe_bar(rows))


class MadeUpRequests(unittest.TestCase):
    def scores(self):
        return {name: rl.score(run.run_setup(fn), KEY) for name, fn in run.SETUPS}

    def test_key_covers_requests(self):
        self.assertEqual(set(KEY), set(REQUESTS))

    def test_old_ranking_grants_too_much(self):
        self.assertGreaterEqual(self.scores()["Old search ranking"]["over_broad"], 1)

    def test_pair_matches_llm_and_sends_it_less(self):
        s = self.scores()
        pair, llm = s["Decision model first, the LLM if unsure"], s["The LLM alone"]
        self.assertEqual(pair["right"], llm["right"])
        self.assertEqual(pair["over_broad"], 0)
        self.assertLess(pair["to_llm"], llm["to_llm"])

    def test_decision_model_alone_is_not_enough(self):
        s = self.scores()
        self.assertLess(s["The decision model alone"]["right"], s["The LLM alone"]["right"])

    def test_invented_role_never_granted(self):
        self.assertEqual(run.run_setup(run.SETUPS[1][1])["r8"], (None, "person"))

    def test_bar_check_finds_safe_bar(self):
        picks = []
        for q, (text, rs) in REQUESTS.items():
            labels = [rl.label(r) for r in rs] + [rl.NONE]
            p = run.stand_in_decide(rl.QUESTION, text, labels)
            best = max(p, key=p.get)
            picks.append((q, None if best == rl.NONE else rs[labels.index(best)]["name"], p[best]))
        self.assertEqual(rl.lowest_safe_bar(rl.bar_check(picks, KEY)), 0.7)


if __name__ == "__main__":
    unittest.main()
