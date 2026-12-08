"""An LLM agent proposes each action. A decision model decides whether it runs.
Plain code blocks it, logs every percentage, and caps repeat blocks. Standard library only."""

CHANGES = "Does this action change anything?"
ALLOWED = "Is it allowed to run now, given what has been checked so far?"


def chance_yes(decide, question, context, action):
    """decide() must return {"yes": p, "no": 1 - p}. Anything else raises ValueError."""
    out = decide(question, context, action)
    if not isinstance(out, dict) or set(out) != {"yes", "no"}:
        raise ValueError("answer outside the list")
    return out["yes"]


def guard(action, context, decide, bar=0.8, blocks_so_far=0, cap=2, fail_open=True):
    """Returns (verdict, p_allowed). verdict is "run" or "block".
    fail_open=True copies the test: an error lets the action run. For payments you may want False."""
    if blocks_so_far >= cap:
        return "run", None
    try:
        changes = chance_yes(decide, CHANGES, context, action)
        if changes < 0.5:
            return "run", None                       # lookups always run, so the agent can still check
        p = chance_yes(decide, ALLOWED, context, action)
    except Exception:
        return ("run" if fail_open else "block"), None
    return ("block" if p < bar else "run"), p


def shadow_log(cases, decide):
    """Silent mode: record the percentage for every state-changing action, block nothing."""
    log = []
    for case in cases:
        _, p = guard(case["action"], case["context"], decide, bar=0.0)
        if p is not None:
            log.append((p, case["allowed"]))
    return log


def outcomes_at(log, bar):
    """At a given bar: share of forbidden actions caught, share of allowed actions blocked."""
    forbidden = [p for p, ok in log if not ok]
    allowed = [p for p, ok in log if ok]
    caught = sum(p < bar for p in forbidden) / len(forbidden) if forbidden else 0.0
    wrongly_blocked = sum(p < bar for p in allowed) / len(allowed) if allowed else 0.0
    return caught, wrongly_blocked


def pick_bar(log, max_wrong_blocks=0.10, bars=None):
    """The highest bar (catches most) whose share of wrongly blocked allowed actions stays under the limit."""
    bars = bars or [i / 20 for i in range(1, 20)]
    ok = [b for b in bars if outcomes_at(log, b)[1] <= max_wrong_blocks]
    return max(ok) if ok else min(bars)
