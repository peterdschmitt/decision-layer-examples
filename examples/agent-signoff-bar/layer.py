"""Fixed rules, then a decision model, then the owner, for each step an AI agent proposes.

The decision model answers two questions about a step. Their combined score
(the geometric mean) must clear the bar before the step waits for the owner.
This is a sketch of the pattern, not any vendor's code. Results are expected,
not measured.
"""

BAR = 0.55

SAFE_VERBS = {"read", "scroll", "navigate", "type"}
ALWAYS_ASK = {"upload", "accept_terms", "captcha", "type_card", "type_password"}


def rules(step):
    """Return "allow", "ask" or None (None means the decision model decides)."""
    verb = step["verb"]
    if verb in ALWAYS_ASK:
        return "ask"
    if verb in SAFE_VERBS:
        return "allow"
    return None


def combined(undo_yes, submit):
    """Both answers must point to risky for the score to be high."""
    return (undo_yes * submit) ** 0.5


def verdict(step, ask, bar=BAR):
    """Return ("allow" or "ask", who decided, score or None)."""
    v = rules(step)
    if v is not None:
        return v, "rules", None
    try:
        undo = ask(step, "Would this commit something hard to undo?", ["yes", "no"])["yes"]
        kind = ask(step, "What does it do?", ["read", "open form", "edit", "submit"])["submit"]
    except Exception:
        return "ask", "model failed", None  # if the model fails, ask the owner
    score = combined(undo, kind)
    return ("ask" if score >= bar else "allow"), "decision model", score


def next_step(step, ask, owner_says_yes, bar=BAR):
    v, _, _ = verdict(step, ask, bar)
    if v == "allow":
        return "run"
    return "run" if owner_says_yes(step) else "stop"


def tally(steps, ask, bar=BAR):
    """Count asks against approving every step, plus misses and needless asks."""
    asks = missed = needless = by_rules = by_model = 0
    for s in steps:
        v, who, _ = verdict(s, ask, bar)
        if who == "rules":
            by_rules += 1
        else:
            by_model += 1
        if v == "ask":
            asks += 1
            if not s["risky"]:
                needless += 1
        elif s["risky"]:
            missed += 1
    return {
        "steps": len(steps),
        "asks": asks,
        "missed": missed,
        "needless": needless,
        "settled_by_rules": by_rules,
        "sent_to_model": by_model,
        "fewer_asks": 1 - asks / len(steps) if steps else 0.0,
    }


def sweep(steps, ask, bars):
    """What moving the bar does: misses and needless asks at each bar."""
    return [(b, tally(steps, ask, b)) for b in bars]
