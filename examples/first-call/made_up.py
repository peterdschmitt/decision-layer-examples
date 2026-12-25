"""Made-up help desk messages, a stand-in decision model and a stand-in LLM."""
import random

TEMPLATES = {
    "quick action": ["open a ticket for my {x}", "who is my manager", "reset my {x} password"],
    "answer from search": ["what is the policy on {x}", "how many vacation days for {x}",
                           "where is the {x} form"],
    "hand to specialists": ["my {x} broke and I need a replacement and a refund",
                            "help me plan a move of my team's {x}",
                            "compare our {x} contract options"],
}
THINGS = ["laptop", "VPN", "badge", "travel", "parental leave", "printer", "cloud"]


def messages(n=200, seed=5):
    rng = random.Random(seed)
    out = []
    for i in range(n):
        path = rng.choice(sorted(TEMPLATES))
        text = rng.choice(TEMPLATES[path]).format(x=rng.choice(THINGS))
        out.append({"id": i, "text": f"{text} (#{i})", "path": path})
    return out


def decide(msg, paths, seed=9):
    """Fast and usually right; unsure on about one message in seven."""
    rng = random.Random(seed * 1000 + msg["id"])
    if rng.random() < 0.14:
        wrong = rng.choice([p for p in paths if p != msg["path"]])
        scores = {p: 0.2 for p in paths}
        scores[wrong], scores[msg["path"]] = 0.45, 0.35
    else:
        scores = {p: 0.03 for p in paths}
        scores[msg["path"]] = 0.94
    return scores, 0.3


def llm_router(msg, paths, seed=13):
    """Slower; right most of the time, but not always."""
    rng = random.Random(seed * 1000 + msg["id"])
    if rng.random() < 0.06:
        return rng.choice([p for p in paths if p != msg["path"]]), 8.5
    return msg["path"], 8.5
