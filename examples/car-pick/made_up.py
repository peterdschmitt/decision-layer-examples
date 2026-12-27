"""Made-up cars and buyers, a stand-in decision model and a stand-in large LLM."""
import random

KINDS = ["kei", "compact", "minivan", "suv", "truck", "van"]


def cars(n=40, seed=1):
    rng = random.Random(seed)
    out = []
    for i in range(n):
        kind = KINDS[i % len(KINDS)]
        out.append({"name": f"{kind}-{i}", "kind": kind,
                    "seats": {"kei": 4, "compact": 5, "minivan": 7, "suv": 5, "truck": 2, "van": 8}[kind],
                    "height": rng.choice([1.5, 1.6, 1.8, 1.95, 2.1]),
                    "monthly": rng.randint(9, 45)})
    return out


def buyers(n=60, seed=2):
    rng = random.Random(seed)
    return [{"id": i, "wants": rng.choice(KINDS), "seats": rng.choice([1, 2, 4, 5, 6]),
             "budget": rng.choice([15, 25, 35, 50]), "parking_height": rng.choice([1.55, 2.0, 2.5])}
            for i in range(n)]


def true_best(buyer, options):
    """The car the buyer would really want among the options (for the stand-ins)."""
    ranked = sorted(options, key=lambda c: (c["kind"] != buyer["wants"], c["monthly"], c["name"]))
    return ranked[0]["name"]


def decide(buyer, options, seed=7):
    """Fast; sure when one car clearly fits, unsure when several look alike. Order sways it a little."""
    best = true_best(buyer, options)
    same_kind = [c for c in options if c["kind"] == buyer["wants"]]
    rng = random.Random(f"{seed}-{buyer['id']}-{options[0]['name']}")
    scores = {c["name"]: 0.02 for c in options}
    if len(same_kind) <= 1:
        sure = best if rng.random() > 0.12 else rng.choice([c["name"] for c in options])
        scores[sure] = 0.8
    else:
        for c in same_kind:
            scores[c["name"]] = 0.3 + rng.uniform(-0.05, 0.05)
        scores[best] += 0.05
    scores[options[0]["name"]] += 0.04          # a small pull toward whatever is listed first
    total = sum(scores.values())
    return {k: v / total for k, v in scores.items()}


def llm_pick(buyer, top5, seed=11):
    """Slow and costly; right most of the time among the top five."""
    rng = random.Random(f"{seed}-{buyer['id']}")
    best = true_best(buyer, [_CARS[n] for n in top5])
    others = [n for n in top5 if n != best]
    return rng.choice(others) if others and rng.random() < 0.2 else best


_CARS = {c["name"]: c for c in cars()}
