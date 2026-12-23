"""Made-up log types and a wavering stand-in LLM. Seeded, so runs repeat."""
import random


def log_types(n=90, seed=7):
    rng = random.Random(seed)
    types = [f"type-{i:03d}" for i in range(n)]
    truth = {t: ("abnormal" if rng.random() < 0.3 else "normal") for t in types}
    return types, truth


def wavering_llm(truth, flip=0.33, seed=11):
    """Right most of the time, but on a share of log types it gives the
    other answer about half the time it is asked."""
    rng = random.Random(seed)
    shaky = {t for t in truth if rng.random() < flip}
    ask = random.Random(seed + 1)

    def llm(t):
        if t in shaky and ask.random() < 0.5:
            return "normal" if truth[t] == "abnormal" else "abnormal"
        return truth[t]

    return llm
