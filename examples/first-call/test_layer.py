import unittest
from layer import first_call, compare, judge_disagreements, PATHS, BAR
from made_up import messages, decide, llm_router


def sure(path):
    return lambda m, p: ({x: (0.9 if x == path else 0.05) for x in p}, 0.3)


def unsure(path):
    return lambda m, p: ({x: (0.5 if x == path else 0.25) for x in p}, 0.3)


def llm(path):
    return lambda m, p: (path, 8.5)


MSG = {"id": 0, "text": "x", "path": "quick action"}


class TestFirstCall(unittest.TestCase):
    def test_sure_decision_model_decides(self):
        self.assertEqual(first_call(MSG, sure("quick action"), llm("answer from search")),
                         ("quick action", "decision model", 0.3))

    def test_close_call_goes_to_llm(self):
        path, who, secs = first_call(MSG, unsure("quick action"), llm("answer from search"))
        self.assertEqual((path, who), ("answer from search", "llm"))
        self.assertAlmostEqual(secs, 8.8)

    def test_bar_can_be_lowered(self):
        self.assertEqual(first_call(MSG, unsure("quick action"), llm("x"), bar=0.4)[1], "decision model")


class TestCompare(unittest.TestCase):
    def test_full_agreement(self):
        r = compare([MSG, MSG], sure("quick action"), llm("quick action"))
        self.assertEqual(r["agreement"], 1.0)
        self.assertEqual(r["disagreements"], [])

    def test_disagreement_listed(self):
        r = compare([MSG], sure("quick action"), llm("hand to specialists"))
        self.assertEqual(r["agreement"], 0.0)
        self.assertEqual(r["disagreements"][0]["llm"], "hand to specialists")

    def test_timing(self):
        r = compare([MSG], sure("quick action"), llm("quick action"))
        self.assertLess(r["decision model seconds per message"], r["llm seconds per message"])

    def test_share_below_bar(self):
        r = compare([MSG], unsure("quick action"), llm("quick action"))
        self.assertEqual(r["share below the bar"], 1.0)

    def test_empty(self):
        self.assertEqual(compare([], sure("x"), llm("x"))["agreement"], 0.0)


class TestJudge(unittest.TestCase):
    def test_tally(self):
        d = [{"message": "a", "decision model": "quick action", "llm": "answer from search"},
             {"message": "b", "decision model": "quick action", "llm": "answer from search"},
             {"message": "c", "decision model": "quick action", "llm": "answer from search"}]
        truth = {"a": "quick action", "b": "answer from search", "c": "hand to specialists"}
        self.assertEqual(judge_disagreements(d, truth), {"decision model": 1, "llm": 1, "neither": 1})


class TestMadeUp(unittest.TestCase):
    def test_agreement_in_range(self):
        r = compare(messages(), decide, llm_router)
        self.assertTrue(0.7 < r["agreement"] < 0.95)

    def test_some_disagreements_are_llm_mistakes(self):
        msgs = messages()
        r = compare(msgs, decide, llm_router)
        tally = judge_disagreements(r["disagreements"], {m["text"]: m["path"] for m in msgs})
        self.assertGreater(tally["decision model"], 0)

    def test_repeatable(self):
        self.assertEqual(compare(messages(), decide, llm_router)["agreement"],
                         compare(messages(), decide, llm_router)["agreement"])

    def test_paths_and_bar(self):
        self.assertEqual(len(PATHS), 3)
        self.assertTrue(0 < BAR < 1)


if __name__ == "__main__":
    unittest.main()
