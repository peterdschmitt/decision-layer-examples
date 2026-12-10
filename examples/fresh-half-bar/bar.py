"""Decision model first, LLM when unsure, and a bar tested on documents it never saw.

`chances` is what your decision model returns for one document: {category: chance}, with
"unknown" as one of the categories.
"""

import random


def top(chances):
    best = max(chances, key=lambda k: (chances[k], k))
    return best, chances[best]


def settled(chances, bar):
    """True when the decision model's answer stands without the LLM."""
    best, p = top(chances)
    return best != "unknown" and p >= bar


def sort_document(text, decide, ask_llm, bar=0.95):
    try:
        chances = decide(text)
    except Exception:
        return ask_llm(text), "llm"  # any error or delay: the LLM decides, as before
    if settled(chances, bar):
        return top(chances)[0], "decision model"
    return ask_llm(text), "llm"


def sure_mistakes(items, bar):
    """items: list of (chances, right_answer). Settled answers that are wrong."""
    return sum(1 for ch, right in items if settled(ch, bar) and top(ch)[0] != right)


def share_settled(items, bar):
    return sum(1 for ch, _ in items if settled(ch, bar)) / len(items)


def accuracy(items, bar, llm_right):
    """Pair accuracy: settled answers from the decision model, the rest from the LLM.
    llm_right[i] says whether the LLM gets item i right."""
    right = 0
    for (ch, answer), ok in zip(items, llm_right):
        right += (top(ch)[0] == answer) if settled(ch, bar) else ok
    return right / len(items)


def lowest_clean_bar(items, start=0.50, step=0.01):
    """Lowest bar with no sure mistake on these items. 1.01 if none is clean (nothing settled)."""
    bar = start
    while bar <= 1.0 + 1e-9:
        if sure_mistakes(items, round(bar, 2)) == 0:
            return round(bar, 2)
        bar += step
    return 1.01


def fresh_half_test(items, llm_right, rounds=2000, seed=7):
    """Set the bar on one random half, score it on the other, many times.

    Returns the share of rounds where at least one sure mistake got through on the
    unseen half, the share where the pair fell short of the LLM alone, and the bars chosen."""
    rng = random.Random(seed)
    idx = list(range(len(items)))
    leaked = short = 0
    bars = []
    for _ in range(rounds):
        rng.shuffle(idx)
        half = len(idx) // 2
        first, second = idx[:half], idx[half:]
        bar = lowest_clean_bar([items[i] for i in first])
        bars.append(bar)
        test = [items[i] for i in second]
        test_llm = [llm_right[i] for i in second]
        leaked += sure_mistakes(test, bar) > 0
        short += accuracy(test, bar, test_llm) < sum(test_llm) / len(test_llm)
    return {"rounds_with_a_sure_mistake": leaked / rounds, "rounds_short_of_llm": short / rounds, "bars": bars}
