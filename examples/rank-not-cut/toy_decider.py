"""A stand-in decision model for running offline. It is a toy, not Jev or any real product.

It scores word overlap between the question and each table, and it mimics two
behaviors Beetl reported:
- Judged alone, a lookalike copy scores as high as the original.
- Judged side by side, the original wins and the copies drop.
It also scores some needed "helper" tables low, so a cut-off drops them.
"""

import re

WORDS = re.compile(r"[a-z]+")


def _words(text):
    return set(WORDS.findall(text.lower()))


def _raw(ask):
    question = ask.split("to answer:", 1)[1]
    table = ask.split("to answer:", 1)[0]
    overlap = len(_words(question) & _words(table) - {"the", "of", "in", "a", "how", "many", "what", "is", "per"})
    return min(0.95, 0.2 + 0.25 * overlap)


def decide(asks):
    raw = {name: _raw(ask) for name, ask in asks.items()}
    if len(asks) == 1:
        return raw  # alone: no way to tell a copy from the original
    out = {}
    for name, score in raw.items():
        if "_copy" in name or name.startswith("tmp_") or name.endswith("_old"):
            score *= 0.5  # side by side, copies look worse than the original
        if name.startswith("helper_"):
            score = min(score, 0.35)  # needed, but the model is unsure: a 50% bar drops it
        out[name] = round(score, 2)
    return out
