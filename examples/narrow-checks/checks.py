"""Split one yes-or-no call into narrow questions, let a decision model answer each,
and let a plain rule in code make the call. Standard library only."""

SPAM_CHECKS = {
    "prize": "Does it claim the reader won a prize, cash or a gift?",
    "action": "Does it urge the reader to call or text a number?",
    "promo": "Is it selling a product, service or offer?",
    "link": "Does it ask the reader to open a link?",
    "personal": "Is it a personal message between people who know each other?",
}

TOXIC_CHECKS = {
    "insult": "Does the comment insult or demean a person or group?",
    "threat": "Does it threaten or wish harm on someone?",
    "obscene": "Does it use obscene or vulgar language?",
    "identity": "Does it attack people for who they are?",
    "hostile": "Is its tone hostile or mocking toward someone?",
}


class Refused(Exception):
    """The decision model gave no usable answer."""


def ask(decide, question, item, bar=0.5):
    """One narrow question. decide() returns {"yes": p, "no": q}. Anything else is refused."""
    chances = decide(question, item, ["yes", "no"])
    if not isinstance(chances, dict) or set(chances) != {"yes", "no"}:
        raise Refused(question)
    return chances["yes"] >= bar


def run_checks(item, checks, decide, bar=0.5):
    """Ask every question. Keep every answer: it is the record of why a call was made."""
    return {key: ask(decide, q, item, bar) for key, q in checks.items()}


def spam_rule(a):
    return (not a["personal"]) and (a["prize"] or a["action"] or a["promo"] or a["link"])


def any_rule(a):
    return any(a.values())


def call(item, checks, rule, decide, bar=0.5):
    """Returns (flagged, answers). A refusal flags nothing and says so."""
    try:
        answers = run_checks(item, checks, decide, bar)
    except Refused as r:
        return None, {"refused": str(r)}
    return rule(answers), answers


def lone_fires(records, labels, flagged_label):
    """On clean items, count how often each question was the only yes.
    A question that fires alone on many clean items is the one to drop or rewrite."""
    counts = {}
    for item, answers in records.items():
        if labels[item] == flagged_label or "refused" in answers:
            continue
        yes = [k for k, v in answers.items() if v]
        if len(yes) == 1:
            counts[yes[0]] = counts.get(yes[0], 0) + 1
    return dict(sorted(counts.items(), key=lambda kv: -kv[1]))


def score(flags, labels, flagged_label):
    """flags: item -> True/False/None (None = refused, counted as wrong)."""
    right = false_alarms = misses = 0
    for item, flag in flags.items():
        truth = labels[item] == flagged_label
        if flag is None:
            misses += truth
            false_alarms += 0
            continue
        right += flag == truth
        false_alarms += flag and not truth
        misses += truth and not flag
    n = len(flags)
    return {"right": right / n if n else 0.0, "false_alarms": false_alarms, "misses": misses, "n": n}
