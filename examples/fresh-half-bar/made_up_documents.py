"""Made-up documents with a decision model's chances and a known right answer. No real data.

Most documents are easy, and the decision model is very sure and right. A few are hard, and it is
unsure. A rare few are the dangerous kind: it is very sure and wrong. The LLM sets the ceiling: right on the easy ones and most hard ones.
"""

import random

CATEGORIES = ["invoice", "receipt", "contract", "letter"]


def make(n=300, sure_wrong=2, seed=11):
    rng = random.Random(seed)
    items, llm_right = [], []
    for i in range(n):
        right = rng.choice(CATEGORIES)
        kind = rng.random()
        if i < sure_wrong:  # rare: very sure and wrong, the LLM would get it right
            pick = rng.choice([c for c in CATEGORIES if c != right])
            p, llm_ok = rng.uniform(0.95, 0.958), True
        elif kind < 0.75:  # easy: very sure and right, the LLM gets it right too
            pick, p, llm_ok = right, rng.uniform(0.96, 0.999), True
        else:  # hard: unsure, often wrong, and the LLM misses some
            pick = right if rng.random() < 0.4 else rng.choice(CATEGORIES)
            p, llm_ok = rng.uniform(0.3, 0.9), rng.random() < 0.88
        chances = {c: (1 - p) / len(CATEGORIES) for c in CATEGORIES + ["unknown"]}
        chances[pick] = p
        items.append((chances, right))
        llm_right.append(llm_ok)
    order = list(range(n))
    rng.shuffle(order)
    return [items[i] for i in order], [llm_right[i] for i in order]
