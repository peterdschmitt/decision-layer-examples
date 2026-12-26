import unittest

from layer import BARS, problems, clears, review, run_day, claims_changed, backed, share_backed
from made_up import stories, jev, decider, llm_rewrite


def story(claims=(True,), sources=(True,), sid=0, version=0):
    return {"id": sid, "version": version,
            "claims": [{"text": f"c{k}", "supported": s} for k, s in enumerate(claims)],
            "sources": [{"id": f"s{k}", "fits": f} for k, f in enumerate(sources)]}


def fixed(scores):
    return lambda q, s: scores.get(q, 0.0)


class LayerTests(unittest.TestCase):
    def test_bars(self):
        self.assertEqual(BARS["claim_not_supported"], 0.80)
        self.assertEqual(BARS["source_does_not_fit"], 0.60)

    def test_both_must_agree(self):
        s = story()
        self.assertEqual(problems(s, fixed({"claim_not_supported": 0.9}), fixed({})), [])
        self.assertEqual(problems(s, fixed({"claim_not_supported": 0.9}),
                                  fixed({"claim_not_supported": 0.85})), ["claim_not_supported"])

    def test_bar_is_inclusive(self):
        both = fixed({"source_does_not_fit": 0.60})
        self.assertEqual(problems(story(), both, both), ["source_does_not_fit"])

    def test_clean_story_published_as_written(self):
        out, outcome, found = review(story(), fixed({}), fixed({}), lambda s, f: None)
        self.assertEqual(outcome, "published as written")
        self.assertEqual(found, [])

    def test_rewrite_published_when_it_clears(self):
        s = story(claims=(True, False))
        first = lambda q, st: 0.95 if st["version"] == 0 and q == "claim_not_supported" else 0.1
        rewrite = lambda st, f: story(claims=(True,), version=1)
        out, outcome, _ = review(s, first, first, rewrite)
        self.assertEqual(outcome, "published rewrite")
        self.assertEqual(out["version"], 1)

    def test_original_kept_when_rewrite_fails_check(self):
        s = story(claims=(False,))
        always = fixed({"claim_not_supported": 0.95})
        out, outcome, _ = review(s, always, always, lambda st, f: story(claims=(False,), version=1))
        self.assertEqual(outcome, "kept original")
        self.assertIs(out, s)

    def test_original_kept_when_llm_returns_nothing(self):
        s = story(claims=(False,))
        always = fixed({"claim_not_supported": 0.95})
        self.assertEqual(review(s, always, always, lambda st, f: None)[1], "kept original")

    def test_clears(self):
        self.assertTrue(clears(story(), fixed({"claim_not_supported": 0.79})))
        self.assertFalse(clears(story(), fixed({"source_does_not_fit": 0.6})))

    def test_claims_changed(self):
        a = story(claims=(True, True))
        self.assertFalse(claims_changed(a, story(claims=(True, True))))
        self.assertTrue(claims_changed(a, story(claims=(True,))))

    def test_backed(self):
        self.assertTrue(backed(story()))
        self.assertFalse(backed(story(claims=(False,))))
        self.assertFalse(backed(story(sources=(False,))))

    def test_share_backed_empty(self):
        self.assertEqual(share_backed([]), 0.0)

    def test_run_day_counts_add_up(self):
        day = stories(60)
        result = run_day(day, jev, decider, llm_rewrite)
        self.assertEqual(sum(result["counts"].values()), 60)
        self.assertEqual(len(result["published"]), 60)
        self.assertEqual(len(result["pairs"]), result["counts"]["published rewrite"])

    def test_made_up_is_repeatable(self):
        self.assertEqual(stories(10), stories(10))
        s = stories(1)[0]
        self.assertEqual(jev("claim_not_supported", s), jev("claim_not_supported", s))

    def test_review_lifts_share_backed(self):
        day = stories()
        result = run_day(day, jev, decider, llm_rewrite)
        self.assertGreaterEqual(share_backed(result["published"]), share_backed(day))


if __name__ == "__main__":
    unittest.main()
