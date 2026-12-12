"""Made-up reports. No real patients, hospitals or models.

Each report has five fields. The decision model stand-in is honest on four of them.
On "bone invaded" it sounds sure but is right only about half the time, the kind of
field a pooled check hides. The LLM stand-in is right more often but slower and gives no number.
"""

import random

QUESTIONS = {
    "nerve invasion": ["yes", "no"],
    "vessel invasion": ["yes", "no"],
    "bone invaded": ["yes", "no", "bone not removed"],
    "skin involved": ["yes", "no", "not reported"],
    "nodes positive": ["0", "1", "2 or more", "no neck dissection"],
}
LYING_FIELD = "bone invaded"


def make_reports(n, seed):
    rng = random.Random(seed)
    reports = []
    for i in range(n):
        key = {f: rng.choice(opts) for f, opts in QUESTIONS.items()}
        reports.append({"id": f"report-{seed}-{i}", "key": key, "seed": rng.random()})
    return reports


def _rng(report, field, salt):
    return random.Random(f"{report['id']}|{field}|{salt}")


def decide(report, field, options):
    """Stand-in decision model: {option: chance}."""
    rng = _rng(report, field, "dm")
    right = report["key"][field]
    if field == LYING_FIELD:
        p = min(0.99, max(0.5, rng.gauss(0.95, 0.03)))  # sounds sure...
        ok = rng.random() < 0.5                         # ...but is right half the time
    else:
        p = min(0.999, max(0.34, rng.gauss(0.94, 0.06)))
        ok = rng.random() < p                           # honest: right about as often as it says
    chosen = right if ok else rng.choice([o for o in options if o != right])
    rest = (1 - p) / (len(options) - 1)
    return {o: (p if o == chosen else rest) for o in options}


def ask_llm(report, field, options):
    """Stand-in LLM: right 97% of the time, no number attached."""
    rng = _rng(report, field, "llm")
    right = report["key"][field]
    return right if rng.random() < 0.97 else rng.choice([o for o in options if o != right])


def past_rows(reports):
    """{field: [(chance of chosen option, was_right)]} from reports with known answers."""
    rows = {f: [] for f in QUESTIONS}
    for r in reports:
        for f, opts in QUESTIONS.items():
            ch = decide(r, f, opts)
            option = max(ch, key=lambda k: (ch[k], k))
            rows[f].append((ch[option], option == r["key"][f]))
    return rows
