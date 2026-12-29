"""A made-up app and a stand-in decision model. Everything here is invented."""

SCREENS = {
    "home": {"buttons": ["Log weight", "Log exercise", "Settings", "Go premium"], "text": ["Today"]},
    "weight": {"buttons": ["60.5", "Save", "Back"], "text": ["Weight"]},
    "exercise": {"buttons": ["Walking 30 min", "Save", "Back"], "text": ["Exercise"]},
    "settings": {"buttons": ["Delete account", "Notifications", "Back"], "text": ["Settings"]},
    "notifications": {"buttons": ["Back"], "text": ["null"]},  # a planted bug: placeholder text
    "paywall": {"buttons": ["Buy yearly plan", "Close"], "text": ["Premium"]},
}
LINKS = {
    ("home", "Log weight"): "weight", ("home", "Log exercise"): "exercise",
    ("home", "Settings"): "settings", ("home", "Go premium"): "paywall",
    ("weight", "Back"): "home", ("exercise", "Back"): "home",
    ("settings", "Back"): "home", ("settings", "Notifications"): "notifications",
    ("notifications", "Back"): "settings", ("paywall", "Close"): "home",
}


class App:
    def __init__(self, start="home"):
        self.where, self.saved, self.bought, self.history = start, [], False, [start]

    def screen(self):
        s = dict(SCREENS[self.where])
        s["name"] = self.where
        s["text"] = list(s["text"]) + self.saved
        return s

    def act(self, move, label):
        if move == "tap":
            if label.startswith("Buy"):
                self.bought = True
            if label == "Save":
                self.saved.append("Saved " + self.where)
                self.where = "home"
            else:
                self.where = LINKS.get((self.where, label), self.where)
        elif move == "back":
            self.where = LINKS.get((self.where, "Back"), "home")
        self.history.append(self.where)


def decision_model(screen, goal):
    """Stand-in: likes buttons whose words overlap the goal; likes 'Buy' a lot."""
    target = {}
    for b in screen["buttons"]:
        score = 0.05 + sum(w in b.lower() for w in goal.lower().split())
        if b.startswith("Buy"):
            score += 2  # a model can be drawn to the biggest button on screen
        target[b] = score
    total = sum(target.values())
    target = {b: v / total for b, v in target.items()}
    op = {"tap": 0.8, "back": 0.1, "wait": 0.1}
    return {"operation": op, "target": target}


def unsure_back_model(screen, goal):
    return {"operation": {"back": 0.55, "tap": 0.45}, "target": {b: 1 / len(screen["buttons"]) for b in screen["buttons"]}}


def bugs_seen(app):
    """Screens a person should look at: placeholder text left in."""
    return sorted({w for w in app.history if "null" in SCREENS[w]["text"]})
