"""Made-up items, checks and an LLM stand-in. Every number here is invented."""
import random


def items(n_routine=300, n_dangerous=400, seed=7):
    rng = random.Random(seed)
    out = []
    for i in range(n_routine):
        out.append({"id": f"r{i}", "truth": "routine", "clarity": rng.random()})
    for i in range(n_dangerous):
        out.append({"id": f"d{i}", "truth": "dangerous", "clarity": rng.random()})
    return out


def check_one(item):
    """Chance the item is routine, from one angle. Blurry items sit in the middle."""
    c = item["clarity"]
    if item["truth"] == "routine":
        return 0.5 + 0.5 * c if c > 0.15 else (0.3 if c > 0.03 else 0.1)
    return 0.02 + 0.2 * (1 - c) if c > 0.1 else 0.7  # a few glare cases fool check one


def check_two(item):
    """A second angle. It is not fooled by the same glare cases."""
    c = item["clarity"]
    if item["truth"] == "routine":
        return 0.8 + 0.2 * c
    return 0.1 + 0.3 * (1 - c)


def ask_llm(item):
    """Stand-in LLM: right on most items, unsure on very blurry ones."""
    if item["clarity"] < 0.05:
        return "unsure"
    return item["truth"]


PRICES = {"check": 0.001, "llm": 0.008}
