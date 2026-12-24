import unittest
from layer import (related_runs, build_package, similar_runs, rules_known,
                   misleading, BAR)
from made_up import history, new_task, propose, decide


class TestRelated(unittest.TestCase):
    def test_only_same_family(self):
        task = new_task()
        rel = related_runs(task, history(), decide)
        self.assertTrue(rel)
        self.assertTrue(all(r["family"] == task["family"] for r in rel))

    def test_bar_respected(self):
        self.assertEqual(related_runs(new_task(), history(), decide, bar=0.99), [])


class TestPackage(unittest.TestCase):
    def setUp(self):
        self.task = new_task()
        self.package, self.log = build_package(self.task, history(), propose, decide)

    def test_learns_all_hidden_rules(self):
        self.assertEqual(rules_known(self.task, self.package), set(self.task["hidden_rules"]))

    def test_drops_weak_guess(self):
        self.assertNotIn("sort rows by date", [p["rule"] for p in self.package])
        self.assertTrue(any(e[0] == "dropped: not supported" for e in self.log))

    def test_no_environment_faults(self):
        self.assertNotIn("server timeout", [p["rule"] for p in self.package])

    def test_every_item_cites_and_is_labelled(self):
        for p in self.package:
            self.assertTrue(p["cites"])
            self.assertEqual(p["label"], "supported")
            self.assertGreaterEqual(p["runs_supporting"], 1)

    def test_package_is_short(self):
        self.assertLess(len(self.package), len(history()))

    def test_nothing_misleading(self):
        self.assertEqual(misleading(self.task, self.package), set())


class TestBaselines(unittest.TestCase):
    def test_raw_history_misleads(self):
        task = new_task()
        self.assertTrue(misleading(task, history()))

    def test_similar_runs_returns_k(self):
        self.assertEqual(len(similar_runs(new_task(), history(), k=3)), 3)

    def test_rules_known_from_raw_runs_only_same_family(self):
        task = new_task()
        other = [{"family": "invoice check", "failed_checks": ["round totals to two decimals"]}]
        self.assertEqual(rules_known(task, other), set())


class TestEdgeCases(unittest.TestCase):
    def test_empty_history(self):
        package, log = build_package(new_task(), [], propose, decide)
        self.assertEqual(package, [])

    def test_item_citing_unrelated_run_is_dropped(self):
        def bad_propose(task, related):
            return [{"text": "x", "rule": "round totals to two decimals", "cites": [-1]}]
        package, log = build_package(new_task(), history(), bad_propose, decide)
        self.assertEqual(package, [])
        self.assertEqual(log[-1][0], "dropped: cites nothing related")

    def test_repeatable(self):
        a, _ = build_package(new_task(), history(), propose, decide)
        b, _ = build_package(new_task(), history(), propose, decide)
        self.assertEqual(a, b)

    def test_bar_constant(self):
        self.assertTrue(0 < BAR < 1)


if __name__ == "__main__":
    unittest.main()
