"""Match the made-up month four ways and check the bar against the answer key.

    python3 run.py

Offline only. The decision model and the LLM are stand-ins you replace with your own calls:
decide(question, line, labels) -> {label: probability} and llm_pick(question, line, labels) -> (label, confidence).
"""

import match as m
from month import BANK, LEDGER, TRUTH


def stand_in_decide(question, line, labels):
    """Stand-in decision model: sure of the option with the most evidence, unsure when none has any."""
    options = [l for l in labels if l != m.NONE]
    scored = [(0 if "no evidence found" in l else l.count(";") + 1, l) for l in options]
    top, best = max(scored)
    if top == 0:
        return {l: (0.55 if l == m.NONE else 0.45 / len(options)) for l in labels}
    rest = 0.12 / (len(labels) - 1)
    return {l: (0.88 if l == best else rest) for l in labels}


def stand_in_llm(question, line, labels):
    """Stand-in LLM: always 'high' confidence, picks the closest date. Replace with your own call."""
    return labels[0], "high"


SETUPS = [
    ("Rules only", dict(use_decider=False, use_llm=False)),
    ("Rules, then the decision model", dict(use_decider=True, use_llm=False)),
    ("Rules, then the LLM", dict(use_decider=False, use_llm=True)),
    ("Rules, the decision model, then the LLM", dict(use_decider=True, use_llm=True)),
    ("Rules, then the LLM, guessing coin tosses", dict(use_decider=False, use_llm=True, skip_coin_tosses=False)),
]


def main():
    print(f"{'setup':42} {'wrong':>5} {'found':>6} {'person':>6}  by")
    for name, kw in SETUPS:
        s = m.score(m.reconcile(BANK, LEDGER, stand_in_decide, stand_in_llm, **kw), TRUTH)
        print(f"{name:42} {s['wrong']:>5} {s['found']:>6.0%} {s['for_person']:>6}  {s['by']}")

    # The bar check: every pick the decision model would make, at any percentage, against the key.
    picks, used = [], set()
    for line in BANK:
        options = m.shortlist(line, LEDGER, used)
        if len(options) < 2 or not m.separable(options):
            continue
        labels = [m.option_label(o) for o in options]
        p = stand_in_decide(m.QUESTION, line, labels + [m.NONE])
        best = max(p, key=p.get)
        if best != m.NONE:
            picks.append((line["id"], options[labels.index(best)]["entry"]["id"], p[best]))
    rows = m.bar_check(picks, TRUTH)
    print("\nbar   kept wrong")
    for r in rows:
        print(f"{r['bar']:.2f} {r['kept']:>5} {r['wrong']:>5}")
    print("lowest bar with no wrong picks:", m.lowest_safe_bar(rows), "(confirm it on a fresh batch)")


if __name__ == "__main__":
    main()
