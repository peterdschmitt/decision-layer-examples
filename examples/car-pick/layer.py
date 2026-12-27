"""A decision model makes the pick; code enforces hard limits; a large LLM sees only unsure cases.

The decision model gives a percentage for each option. Because option order can
sway it, the same question is asked in several shuffled orders and averaged. If
the top option clears the bar, it stands. Otherwise the LLM picks from the top five.
"""
import random

BAR = 0.50


def allowed(buyer, cars):
    """Code, not a model: drop cars that break budget, seats or parking height."""
    return [c for c in cars
            if c["monthly"] <= buyer["budget"]
            and c["seats"] >= buyer["seats"]
            and c["height"] <= buyer["parking_height"]]


def averaged_scores(buyer, options, decide, orders=3, seed=0):
    rng = random.Random(seed)
    totals = {c["name"]: 0.0 for c in options}
    for _ in range(orders):
        shuffled = rng.sample(options, len(options))
        for name, p in decide(buyer, shuffled).items():
            totals[name] += p / orders
    return totals


def pick(buyer, cars, decide, llm_pick, bar=BAR, orders=3):
    """Return (car name or None, who decided, top score)."""
    options = allowed(buyer, cars)
    if not options:
        return None, "no car fits", 0.0
    totals = averaged_scores(buyer, options, decide, orders, seed=buyer["id"])
    best = max(totals, key=totals.get)
    if totals[best] >= bar:
        return best, "decision model", totals[best]
    top5 = sorted(totals, key=totals.get, reverse=True)[:5]
    return llm_pick(buyer, top5), "large LLM", totals[best]


def run(buyers, cars, decide, llm_pick, llm_cost=10.0, dm_cost=0.3, bar=BAR):
    """Pick for every buyer; report who decided, broken limits and relative cost."""
    picks, who = {}, {"decision model": 0, "large LLM": 0, "no car fits": 0}
    for b in buyers:
        name, by, _ = pick(b, cars, decide, llm_pick, bar)
        picks[b["id"]] = name
        who[by] += 1
    by_name = {c["name"]: c for c in cars}
    broken = sum(1 for b in buyers if picks[b["id"]] and by_name[picks[b["id"]]] not in allowed(b, cars))
    coupled = dm_cost * len(buyers) + llm_cost * who["large LLM"]
    llm_only = llm_cost * len(buyers)
    return {"picks": picks, "who": who, "broken_limits": broken,
            "cost_vs_llm_only": coupled / llm_only if llm_only else 0.0}


def agreement(picks, reference):
    keys = [k for k in reference if k in picks]
    return sum(picks[k] == reference[k] for k in keys) / len(keys) if keys else 0.0
