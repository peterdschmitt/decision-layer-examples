"""Made-up models and requests, written by us to show the arithmetic.

Nothing here says how any real model performs. The prices are relative units,
not dollars: a strong LLM costs much more per request than a small LLM, and a
decision model costs far less than either, as in published list prices.
"""

from agent_loop import NEEDED

PRICES = {"write": 10.0, "llm_choose": 6.0, "decide": 0.1}
SMALL_LLM_PRICES = {"write": 10.0, "llm_choose": 1.0, "decide": 0.1}

# Each made-up request. "unclear" requests make the decision model unsure on its first step.
REQUESTS = [
    {"id": "R1", "text": "Normalise queue names", "unclear": False},
    {"id": "R2", "text": "Merge two JSON settings files", "unclear": False},
    {"id": "R3", "text": "Honour Retry-After on busy servers", "unclear": True},
    {"id": "R4", "text": "Sort version numbers correctly", "unclear": False},
    {"id": "R5", "text": "Add a dry-run flag", "unclear": False},
    {"id": "R6", "text": "Rename a config key safely", "unclear": True},
]


def _next_missing(files):
    for name in NEEDED:
        if name not in files:
            return f"write_{name}"
    return "stop"


def strong_llm_choose(request, files, history, steps):
    """A strong LLM: always picks the right next step, at a high price per pick."""
    return _next_missing(files)


def small_llm_choose(request, files, history, steps):
    """A small LLM: cheap per pick, but it keeps asking for one more rewrite.

    After the three documents exist it asks to rewrite the check on most turns,
    so the strong LLM writes again and again until the cap stops it.
    """
    nxt = _next_missing(files)
    if nxt != "stop":
        return nxt
    rewrites = history.count("write_check")
    return "stop" if rewrites >= 6 else "write_check"


def decision_model(request, files, history, steps):
    """A made-up decision model: a percentage for every step."""
    nxt = _next_missing(files)
    if request["unclear"] and not files:
        sure = 0.55  # unsure: the LLM will pick this step
    else:
        sure = 0.96
    rest = (1.0 - sure) / (len(steps) - 1)
    return {s: (sure if s == nxt else rest) for s in steps}


def write(name, request, files):
    """Stands in for the strong LLM writing a document."""
    return f"{name} for: {request['text']}"
