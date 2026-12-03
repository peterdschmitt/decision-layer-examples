"""Made-up past cases for trying the check. Not real data, and not IBM's.

The made-up decision model's percentages are honest: a case given 80% is "yes" about 80% of the time.
The made-up LLM is right a fixed share of the time, whatever the decision model says.
So the LLM looks strong on the coin flips and weak on the cases the decision model is fairly sure about,
the pattern IBM reported. Change llm_accuracy to see other patterns.
"""
import random


def make_cases(n=2000, llm_accuracy=0.65, seed=7):
    rng = random.Random(seed)
    cases = []
    for _ in range(n):
        r = rng.random()
        if r < 0.55:        # sure cases
            p = rng.choice([rng.uniform(0.0, 0.08), rng.uniform(0.92, 1.0)])
        elif r < 0.85:      # fairly sure
            p = rng.choice([rng.uniform(0.08, 0.3), rng.uniform(0.7, 0.92)])
        else:               # coin flips
            p = rng.uniform(0.3, 0.7)
        truth = rng.random() < p
        llm = truth if rng.random() < llm_accuracy else not truth
        cases.append({"p": round(p, 4), "llm": llm, "truth": truth})
    return cases
