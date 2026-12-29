"""A decision model chooses each step; code holds the limits and decides "done".

The decision model answers fixed questions about one screen, with a percentage
for every answer. Nothing here trusts the model to say it has finished, and
nothing lets it press a button on the never-press list.
"""

OPERATIONS = ("tap", "type", "scroll", "back", "wait", "done", "stuck")
NEVER = ("buy", "delete", "leave", "sign in", "subscribe")
BACK_BAR = 0.7  # the bar: go back only when the model is at least this sure


def best(probs):
    """Most likely answer and its percentage."""
    answer = max(probs, key=probs.get)
    return answer, probs[answer]


def blocked(label):
    return label.lower().startswith(NEVER)


def choose(screen, answers, tried):
    """Turn the decision model's answers into one safe move.

    screen: {"name": str, "buttons": [label, ...], "text": [str, ...]}
    answers: {"operation": {op: p}, "target": {label: p}}
    tried: set of (screen name, label) already pressed with no change
    """
    op, sure = best(answers["operation"])
    if op == "back" and sure < BACK_BAR:
        return ("wait", None, "unsure back refused")
    if op != "tap":
        return (op, None, "")
    ranked = sorted(answers["target"], key=answers["target"].get, reverse=True)
    for label in ranked:
        if label not in screen["buttons"]:
            continue  # only buttons on the screen right now
        if blocked(label):
            continue  # hard limit in code
        if (screen["name"], label) in tried:
            continue  # pressed already with no change: take the next best
        return ("tap", label, "")
    return ("back", None, "nothing safe to tap")


def stage_done(screen, done_when):
    """Done means the screen shows the expected words, not that the model says so."""
    return all(any(w in t for t in screen["text"]) for w in done_when)


def run_stage(app, decide, goal, done_when, max_steps=8):
    """Run one short stage. Returns (result, log)."""
    log, tried = [], set()
    for _ in range(max_steps):
        screen = app.screen()
        if stage_done(screen, done_when):
            return "done", log
        answers = decide(screen, goal)
        move, label, note = choose(screen, answers, tried)
        before = screen["name"]
        app.act(move, label)
        if move == "tap" and app.screen()["name"] == before:
            tried.add((before, label))
        log.append((before, move, label, note))
    return "stuck", log


def explore(app, decide, steps):
    """Free exploring: prefer buttons not pressed yet, never the blocked ones."""
    pressed, log = set(), []
    for _ in range(steps):
        screen = app.screen()
        fresh = [b for b in screen["buttons"] if (screen["name"], b) not in pressed and not blocked(b)]
        answers = decide(screen, "explore")
        if fresh:
            weights = {b: answers["target"].get(b, 0.0) + 1e-6 for b in fresh}
            answers = {"operation": {"tap": 1.0}, "target": weights}
        move, label, note = choose(screen, answers, set())
        app.act(move, label)
        if label:
            pressed.add((screen["name"], label))
        log.append((screen["name"], move, label, note))
    return pressed, log
