"""Pick roles four ways on the made-up requests and score each against the answer key, then run the bar check.

    python3 run.py

Offline only. The models are stand-ins that read from a table we wrote. Replace them with your own calls:
decide(question, request, labels) -> {label: probability} and llm_pick(question, request, labels) -> label.
"""

import role as rl
from access_requests import REQUESTS, KEY

# What the stand-in decision model says for each request: (start of its top option, its percentage).
DECIDER_VIEW = {
    "r1": ("secretmanager.secretAccessor", 0.97), "r2": ("storage.objectViewer", 0.95),
    "r3": ("secretmanager.secretAccessor", 0.62), "r4": ("bigquery.dataViewer", 0.93),
    "r5": (rl.NONE, 0.55), "r6": ("compute.instanceAdmin", 0.91),
    "r7": ("owner", 0.50), "r8": (rl.NONE, 0.96),
}
# What the stand-in LLM picks. On r8 it names a role that is not on the list.
LLM_VIEW = {
    "r1": "secretmanager.secretAccessor", "r2": "storage.objectViewer", "r3": "secretmanager.viewer",
    "r4": "bigquery.dataViewer", "r5": rl.NONE, "r6": "compute.instanceAdmin",
    "r7": "secretmanager.secretAccessor", "r8": "bigquery.dataEditor: deletes datasets",
}
BY_TEXT = {text: q for q, (text, _) in REQUESTS.items()}


def stand_in_decide(question, request, labels):
    top, pct = DECIDER_VIEW[BY_TEXT[request]]
    hit = [l for l in labels if l.startswith(top)][0]
    rest = (1 - pct) / (len(labels) - 1)
    return {l: (pct if l == hit else rest) for l in labels}


def stand_in_llm(question, request, labels):
    want = LLM_VIEW[BY_TEXT[request]]
    hits = [l for l in labels if l.startswith(want)]
    return hits[0] if hits else want  # an invented role comes back as plain text


def search_ranking(request, roles):
    """The old way: the role whose description shares the most words with the request goes on top."""
    words = set(request.lower().replace(".", " ").split())
    best = max(roles, key=lambda r: len(words & set(r["does"].lower().replace(",", " ").split())))
    return best["name"], "search ranking"


SETUPS = [
    ("Old search ranking", lambda text, roles: search_ranking(text, roles)),
    ("The LLM alone", lambda text, roles: rl.pick_role(text, roles, None, stand_in_llm)),
    ("The decision model alone", lambda text, roles: rl.pick_role(text, roles, stand_in_decide, None)),
    ("Decision model first, the LLM if unsure", lambda text, roles: rl.pick_role(text, roles, stand_in_decide, stand_in_llm)),
]


def run_setup(fn):
    return {q: fn(text, roles) for q, (text, roles) in REQUESTS.items()}


def main():
    print(f"{'setup':42} {'right':>5} {'over-broad':>10} {'to LLM':>6} {'to person':>9}")
    for name, fn in SETUPS:
        s = rl.score(run_setup(fn), KEY)
        print(f"{name:42} {s['right']:>2} of {s['requests']} {s['over_broad']:>7} {s['to_llm']:>9} {s['to_person']:>9}")

    picks = []
    for q, (text, roles) in REQUESTS.items():
        labels = [rl.label(r) for r in roles] + [rl.NONE]
        p = stand_in_decide(rl.QUESTION, text, labels)
        best = max(p, key=p.get)
        name = None if best == rl.NONE else roles[labels.index(best)]["name"]
        picks.append((q, name, p[best]))
    rows = rl.bar_check(picks, KEY)
    print("\nbar   kept wrong over-broad")
    for r in rows:
        print(f"{r['bar']:.2f} {r['kept']:>5} {r['wrong']:>5} {r['over_broad']:>10}")
    print("lowest bar with no wrong picks:", rl.lowest_safe_bar(rows), "(confirm it on a fresh batch)")


if __name__ == "__main__":
    main()
