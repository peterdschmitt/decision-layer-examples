"""Diagnose with a decision model, fix with an LLM.

The decision model names the most likely fault from a fixed list and says how
sure it is. The LLM writes only the fix. Code runs a real check and loops.
"""

FAULTS = ["wrong_command", "wrong_order", "missing_step", "wrong_value", "other"]
TRIES = 5


def repair(item, gather_clues, decide, write_fix, passes, tries=TRIES):
    """Return (fix or None, last fault, how sure, attempts used)."""
    fault, sure = None, None
    clues = list(gather_clues(item))
    for attempt in range(1, tries + 1):
        fault, sure = decide(item, clues, FAULTS)
        if fault not in FAULTS:
            raise ValueError("decide() must pick from FAULTS")
        fix = write_fix(item, clues, fault)
        ok, error = passes(item, fix)
        if ok:
            return fix, fault, sure, attempt
        item = dict(item, last_fix=fix)
        clues = list(gather_clues(item)) + [error]
    return None, fault, sure, tries  # hand to a person


def compare(items, setups, gather_clues, passes):
    """Run each setup over the same items. setups maps name -> (decide, write_fix, meter).

    meter() returns (cost, seconds) spent so far by that setup's calls, so the
    comparison counts every call, including failed tries.
    """
    out = {}
    for name, (decide, write_fix, meter) in setups.items():
        start_cost, start_time = meter()
        fixed = 0
        for item in items:
            fix, _, _, _ = repair(item, gather_clues, decide, write_fix, passes)
            fixed += fix is not None
        cost, secs = meter()
        out[name] = {
            "fixed": fixed,
            "items": len(items),
            "cost": round(cost - start_cost, 4),
            "seconds": round(secs - start_time, 2),
        }
    return out


def share(a, b, key):
    """a[key] as a share of b[key], e.g. the split's cost against the LLM doing both."""
    return round(a[key] / b[key], 3) if b[key] else 0.0
