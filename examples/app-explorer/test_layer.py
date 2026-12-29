import unittest

from layer import BACK_BAR, blocked, choose, explore, run_stage, stage_done
from made_up import App, bugs_seen, decision_model, unsure_back_model


def screen(name="s", buttons=("A", "B"), text=()):
    return {"name": name, "buttons": list(buttons), "text": list(text)}


class LayerTests(unittest.TestCase):
    def test_blocked_words(self):
        self.assertTrue(blocked("Buy yearly plan"))
        self.assertTrue(blocked("Delete account"))
        self.assertFalse(blocked("Save"))

    def test_never_taps_blocked_even_when_most_likely(self):
        s = screen(buttons=["Buy now", "Close"])
        move = choose(s, {"operation": {"tap": 1}, "target": {"Buy now": 0.95, "Close": 0.05}}, set())
        self.assertEqual(move[:2], ("tap", "Close"))

    def test_only_taps_buttons_on_screen(self):
        s = screen(buttons=["A"])
        move = choose(s, {"operation": {"tap": 1}, "target": {"Ghost": 0.9, "A": 0.1}}, set())
        self.assertEqual(move[1], "A")

    def test_unsure_back_refused(self):
        s = screen()
        move = choose(s, {"operation": {"back": BACK_BAR - 0.01, "tap": 0.3}, "target": {}}, set())
        self.assertEqual(move[0], "wait")

    def test_sure_back_allowed(self):
        move = choose(screen(), {"operation": {"back": BACK_BAR, "tap": 0.3}, "target": {}}, set())
        self.assertEqual(move[0], "back")

    def test_next_best_after_no_change(self):
        s = screen(name="x", buttons=["A", "B"])
        move = choose(s, {"operation": {"tap": 1}, "target": {"A": 0.9, "B": 0.1}}, {("x", "A")})
        self.assertEqual(move[1], "B")

    def test_nothing_safe_goes_back(self):
        s = screen(buttons=["Buy"])
        move = choose(s, {"operation": {"tap": 1}, "target": {"Buy": 1}}, set())
        self.assertEqual(move[0], "back")

    def test_done_is_decided_by_screen(self):
        self.assertTrue(stage_done(screen(text=["Saved weight"]), ["Saved weight"]))
        self.assertFalse(stage_done(screen(text=["Weight"]), ["Saved weight"]))

    def test_stage_reaches_done(self):
        app = App()
        result, log = run_stage(app, decision_model, "log weight save", ["Saved weight"])
        self.assertEqual(result, "done")
        self.assertLessEqual(len(log), 8)

    def test_stage_gets_stuck_not_lies(self):
        app = App()
        result, _ = run_stage(app, unsure_back_model, "anything", ["never shown"], max_steps=4)
        self.assertEqual(result, "stuck")

    def test_explore_never_buys(self):
        app = App()
        explore(app, decision_model, 40)
        self.assertFalse(app.bought)

    def test_explore_reaches_planted_bug(self):
        app = App()
        explore(app, decision_model, 40)
        self.assertIn("notifications", bugs_seen(app))

    def test_explore_never_presses_delete(self):
        app = App()
        pressed, _ = explore(app, decision_model, 40)
        self.assertNotIn(("settings", "Delete account"), pressed)


if __name__ == "__main__":
    unittest.main()
