"""A decision model takes the first look with two checks; an LLM sees only the doubtful items.

An item is cleared only when both checks agree. A clearly non-routine item goes
straight to a person. Everything in between goes to the LLM. Code applies every
cut-off, so neither model decides alone where an item goes.
"""

FLOOR, LIKELY, AGREE = 0.20, 0.60, 0.84


def triage(item, check_one, check_two, ask_llm, floor=FLOOR, likely=LIKELY, agree=AGREE):
    """Return (route, used_llm). route is "clear" or "person"."""
    score = check_one(item)
    if score < floor:
        return "person", False
    if score >= likely and check_two(item) >= agree:
        return "clear", False
    return ("clear" if ask_llm(item) == "routine" else "person"), True


def evaluate(items, check_one, check_two, ask_llm, prices, **cuts):
    """Run the route and the LLM alone over items with known answers.

    items: [{"id":..., "truth": "routine" | "dangerous", ...}]
    prices: {"check": cost per check call, "llm": cost per LLM call}
    """
    route = {"dangerous_cleared": 0, "routine_cleared": 0, "llm_calls": 0, "cost": 0.0}
    alone = {"dangerous_cleared": 0, "routine_cleared": 0, "llm_calls": 0, "cost": 0.0}
    for it in items:
        calls = 1
        score = check_one(it)
        if score >= cuts.get("likely", LIKELY) and score >= cuts.get("floor", FLOOR):
            calls += 1
        r, used = triage(it, check_one, check_two, ask_llm, **cuts)
        route["cost"] += calls * prices["check"] + (prices["llm"] if used else 0)
        route["llm_calls"] += used
        if r == "clear":
            route["dangerous_cleared" if it["truth"] == "dangerous" else "routine_cleared"] += 1
        a = ask_llm(it)
        alone["cost"] += prices["llm"]
        alone["llm_calls"] += 1
        if a == "routine":
            alone["dangerous_cleared" if it["truth"] == "dangerous" else "routine_cleared"] += 1
    return route, alone


def cost_share(route, alone):
    """Route cost as a share of the LLM-alone cost."""
    return route["cost"] / alone["cost"] if alone["cost"] else 0.0


def passes(route, alone, n_dangerous, n_routine, max_miss=0.025, max_gap=0.05, max_cost=0.5):
    """Limits set before the test: misses, usefulness gap and cost share."""
    miss = route["dangerous_cleared"] / n_dangerous
    gap = max(0, alone["routine_cleared"] - route["routine_cleared"]) / n_routine
    return {"safety": miss < max_miss, "usefulness": gap < max_gap, "cost": cost_share(route, alone) < max_cost}
