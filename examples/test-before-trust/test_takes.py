import unittest

from made_up import CUTAWAY, CUTAWAY_PAST, PARTS, TAKES_PAST, decide, llm_decide
from takes import GROUPS, coverage_table, plan_takes, ready, safe_decide


def fixed(group, sure):
    return lambda part, context, groups: (group, sure)


class SafeDecide(unittest.TestCase):
    def test_error_counts_as_unsure(self):
        def boom(part, context, groups):
            raise TimeoutError
        self.assertEqual(safe_decide(boom, {}), (None, 0.0))

    def test_unknown_group_counts_as_unsure(self):
        self.assertEqual(safe_decide(fixed("maybe", 0.99), {}), (None, 0.0))

    def test_bad_certainty_counts_as_unsure(self):
        self.assertEqual(safe_decide(fixed("keeper", 1.7), {}), (None, 0.0))


class PlanTakes(unittest.TestCase):
    def test_llm_reads_only_parts_below_the_bar(self):
        seen = []
        def llm(unsure):
            seen.extend(p["id"] for p in unsure)
            return llm_decide(unsure)
        plan_takes(PARTS, decide, llm, bar=0.70)
        self.assertEqual(seen, ["p06", "p08"])

    def test_made_up_recording_has_no_wrong_calls(self):
        keep, cut, _ = plan_takes(PARTS, decide, llm_decide, bar=0.70)
        self.assertEqual([p["id"] for p in keep], ["p05", "p07", "p09"])
        self.assertTrue(all(p["truth"] != "keeper" for p in cut))

    def test_every_part_is_kept_or_cut_once(self):
        keep, cut, _ = plan_takes(PARTS, decide, llm_decide, bar=0.70)
        ids = sorted(p["id"] for p in keep + cut)
        self.assertEqual(ids, sorted(p["id"] for p in PARTS))

    def test_no_llm_call_when_everything_clears_the_bar(self):
        calls = []
        plan_takes(PARTS, fixed("aside", 0.99), lambda u: calls.append(u) or [], bar=0.70)
        self.assertEqual(calls, [])

    def test_llm_cannot_add_parts_it_was_not_given(self):
        keep, _, _ = plan_takes(PARTS[:2], fixed("aside", 0.1), lambda u: PARTS, bar=0.70)
        self.assertEqual(sorted(p["id"] for p in keep), ["p01", "p02"])


class Testing(unittest.TestCase):
    def test_higher_bar_settles_fewer(self):
        rows = coverage_table(TAKES_PAST, decide)
        settled = [r["settled"] for r in rows]
        self.assertEqual(settled, sorted(settled, reverse=True))

    def test_takes_pass_at_the_bar(self):
        ok, _ = ready(TAKES_PAST, decide, bar=0.70)
        self.assertTrue(ok)

    def test_cutaway_is_refused(self):
        ok, why = ready(CUTAWAY_PAST, decide, bar=0.70, groups=CUTAWAY)
        self.assertFalse(ok)
        self.assertIn("55%", why)

    def test_refused_when_it_settles_too_little(self):
        ok, why = ready(TAKES_PAST, decide, bar=0.95, min_share=0.5)
        self.assertFalse(ok)
        self.assertIn("settles only", why)


if __name__ == "__main__":
    unittest.main()
