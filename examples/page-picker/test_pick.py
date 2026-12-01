"""Offline tests: the percentages check, picking, "none of these", failures, big sites, scoring and the made-up site."""

import unittest

import pick as pk
import run
from websites import PAGES, QUESTIONS, KEY


def fixed(top, value=0.9):
    """A stand-in decision model that always puts `value` on the option starting with `top`."""
    def decide(question, caller_words, labels):
        hit = [l for l in labels if l.startswith(top)][0]
        rest = (1 - value) / (len(labels) - 1)
        return {l: (value if l == hit else rest) for l in labels}
    return decide


class ReadAnswers(unittest.TestCase):
    labels = ["a", "b", pk.NONE]

    def test_good(self):
        p = {"a": 0.5, "b": 0.3, pk.NONE: 0.2}
        self.assertEqual(pk.read_answers(p, self.labels), p)

    def test_missing_option(self):
        with self.assertRaises(ValueError):
            pk.read_answers({"a": 0.5, "b": 0.5}, self.labels)

    def test_extra_option(self):
        with self.assertRaises(ValueError):
            pk.read_answers({"a": 0.4, "b": 0.3, pk.NONE: 0.2, "c": 0.1}, self.labels)

    def test_bad_sum(self):
        with self.assertRaises(ValueError):
            pk.read_answers({"a": 0.5, "b": 0.5, pk.NONE: 0.5}, self.labels)

    def test_out_of_range(self):
        with self.assertRaises(ValueError):
            pk.read_answers({"a": 1.2, "b": -0.2, pk.NONE: 0.0}, self.labels)

    def test_not_a_dict(self):
        with self.assertRaises(ValueError):
            pk.read_answers([0.5, 0.5], self.labels)


class PickPages(unittest.TestCase):
    def test_hands_over_top_two_in_order(self):
        def decide(q, w, labels):
            p = {l: 0.0 for l in labels}
            p[labels[3]], p[labels[1]], p[pk.NONE] = 0.6, 0.3, 0.1
            return p
        picked, action, _ = pk.pick_pages("x", PAGES, decide)
        self.assertEqual(action, "answer")
        self.assertEqual([x["id"] for x in picked], [PAGES[3]["id"], PAGES[1]["id"]])

    def test_hand_over_one(self):
        picked, _, _ = pk.pick_pages("x", PAGES, fixed("Prices"), hand_over=1)
        self.assertEqual([x["id"] for x in picked], ["prices"])

    def test_none_second_is_skipped(self):
        def decide(q, w, labels):
            p = {l: 0.0 for l in labels}
            p[labels[0]], p[pk.NONE] = 0.6, 0.4
            return p
        picked, action, _ = pk.pick_pages("x", PAGES, decide)
        self.assertEqual((action, [x["id"] for x in picked]), ("answer", ["home"]))

    def test_none_first_passes_on(self):
        picked, action, p = pk.pick_pages("x", PAGES, fixed(pk.NONE))
        self.assertEqual((picked, action), ([], "pass on"))
        self.assertIsNotNone(p)

    def test_failure_passes_on(self):
        def broken(*a):
            raise TimeoutError
        self.assertEqual(pk.pick_pages("x", PAGES, broken), ([], "pass on", None))

    def test_nonsense_passes_on(self):
        self.assertEqual(pk.pick_pages("x", PAGES, lambda *a: {"a": 1.0}), ([], "pass on", None))

    def test_options_end_with_none(self):
        seen = {}
        def decide(q, w, labels):
            seen["labels"], seen["q"] = labels, q
            return fixed("Home")(q, w, labels)
        pk.pick_pages("x", PAGES, decide)
        self.assertEqual(seen["labels"][-1], pk.NONE)
        self.assertEqual(len(seen["labels"]), len(PAGES) + 1)
        self.assertEqual(seen["q"], pk.QUESTION)

    def test_duplicate_descriptions_refused(self):
        with self.assertRaises(ValueError):
            pk.pick_pages("x", [PAGES[0], dict(PAGES[0], id="copy")], fixed("Home"))


class BigSites(unittest.TestCase):
    big = [{"id": f"p{i}", "title": f"Page {i}", "path": f"/p{i}", "summary": f"topic {i}", "text": f"topic {i}"}
           for i in range(300)]

    def test_too_big_without_search(self):
        with self.assertRaises(ValueError):
            pk.pick_pages("x", self.big, fixed(pk.NONE))

    def test_shortlist_used(self):
        seen = {}
        def decide(q, w, labels):
            seen["n"] = len(labels)
            return fixed("Page 299")(q, w, labels)
        rank = lambda w, pages: list(reversed(pages))
        picked, action, _ = pk.pick_pages("x", self.big, decide, rank=rank, shortlist_size=40)
        self.assertEqual(seen["n"], 41)
        self.assertEqual(picked[0]["id"], "p299")

    def test_shortlist_capped_below_limit(self):
        seen = {}
        def decide(q, w, labels):
            seen["n"] = len(labels)
            return fixed(pk.NONE)(q, w, labels)
        pk.pick_pages("x", self.big, decide, rank=lambda w, p: p, shortlist_size=1000)
        self.assertEqual(seen["n"], pk.MAX_OPTIONS)


class AnswerCall(unittest.TestCase):
    def test_llm_gets_only_picked_pages(self):
        seen = []
        gaps = []
        out = pk.answer_call("x", PAGES, fixed("Prices"), lambda w, pages: seen.extend(pages) or "ok", gaps, hand_over=1)
        self.assertEqual(out["pages"], ["prices"])
        self.assertEqual([p["id"] for p in seen], ["prices"])
        self.assertEqual(gaps, [])

    def test_pass_on_logs_gap_and_skips_llm(self):
        gaps = []
        def llm(*a):
            raise AssertionError("the LLM must not be called")
        out = pk.answer_call("Do you sell boats?", PAGES, fixed(pk.NONE), llm, gaps)
        self.assertEqual(out["action"], "pass on")
        self.assertEqual(gaps, ["Do you sell boats?"])


class Score(unittest.TestCase):
    key = {"a": {"p1"}, "b": {"p2"}, "c": set()}

    def test_counts(self):
        s = pk.score({"a": ["p1", "p9"], "b": ["p9", "p2"], "c": ["p3"]}, self.key)
        self.assertEqual((s["right_first"], s["wrong_page"], s["caught"]), (1, 1, 0))

    def test_pass_on_is_not_a_wrong_page(self):
        s = pk.score({"a": [], "b": [], "c": []}, self.key)
        self.assertEqual((s["right_first"], s["wrong_page"], s["caught"]), (0, 0, 1))

    def test_wrong_page_counts_only_first_two(self):
        s = pk.score({"a": ["p8", "p9", "p1"], "b": ["p2"], "c": []}, self.key)
        self.assertEqual(s["wrong_page"], 1)


class MadeUpSite(unittest.TestCase):
    def setUp(self):
        self.search = {q: run.search_hand_over(t, PAGES) for q, t in QUESTIONS.items()}
        self.gaps = []
        self.decider = {q: pk.answer_call(t, PAGES, run.stand_in_decide, run.stand_in_llm, self.gaps)["pages"]
                        for q, t in QUESTIONS.items()}

    def test_key_covers_questions(self):
        self.assertEqual(set(KEY), set(QUESTIONS))

    def test_search_puts_the_guide_first_on_the_leak_complaint(self):
        self.assertEqual(self.search["q1"][0], "guide")

    def test_search_hands_over_wrong_pages(self):
        self.assertEqual(pk.score(self.search, KEY)["wrong_page"], 2)

    def test_decision_model_no_wrong_pages(self):
        s = pk.score(self.decider, KEY)
        self.assertEqual((s["wrong_page"], s["caught"], s["right_first"]), (0, 2, 4))

    def test_literal_reading_misses_softeners(self):
        self.assertEqual(self.decider["q5"], [])
        self.assertIn(QUESTIONS["q5"], self.gaps)


if __name__ == "__main__":
    unittest.main()
