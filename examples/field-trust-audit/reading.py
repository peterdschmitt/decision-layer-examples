"""A decision model answers each field first. The LLM answers only what falls below the bar,
plus any field your audit says not to trust.

`decide(report, field, options)` is your decision model: it returns {option: chance}.
`ask_llm(report, field, options)` is your LLM: it returns one option.
"""


def best(chances):
    option = max(chances, key=lambda k: (chances[k], k))
    return option, chances[option]


def read_report(report, questions, decide, ask_llm, bar=0.94, always_ask=()):
    """Returns ({field: answer}, {field: "decision model" or "llm"})."""
    answers, who = {}, {}
    for field, options in questions.items():
        try:
            option, p = best(decide(report, field, options))
        except Exception:
            option, p = None, 0.0  # any error: the LLM answers, as before
        if option is not None and p >= bar and field not in always_ask:
            answers[field], who[field] = option, "decision model"
        else:
            answers[field], who[field] = ask_llm(report, field, options), "llm"
    return answers, who


def fields_to_distrust(past, gap=0.10, min_rows=20):
    """past: {field: [(chance of the chosen option, was_right), ...]}.
    A field is flagged when its average chance beats its accuracy by more than `gap`."""
    flagged = []
    for field, rows in sorted(past.items()):
        if len(rows) < min_rows:
            flagged.append(field)  # too few past answers to trust the numbers
            continue
        sure = sum(p for p, _ in rows) / len(rows)
        right = sum(ok for _, ok in rows) / len(rows)
        if sure - right > gap:
            flagged.append(field)
    return flagged


def accuracy(results):
    """results: list of ({field: answer}, {field: right answer}). Share of fields right."""
    total = right = 0
    for answers, key in results:
        for field, value in key.items():
            total += 1
            right += answers.get(field) == value
    return right / total if total else 0.0
