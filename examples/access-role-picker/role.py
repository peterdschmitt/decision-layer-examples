"""Pick the narrowest access role: a decision model decides first, an LLM takes only the unsure requests.

The decision model answers one question with a percentage for every candidate role, plus "none of these".
At or above the bar its pick stands. Below the bar, or if it fails, the LLM picks from the same list.
An LLM pick that is not on the list never becomes a grant: a person decides instead.
"""

QUESTION = "Pick the role that lets the user do exactly what they asked, with the least extra access."
NONE = "none of these"


def label(role):
    """The option the models read: name, what it does, and how many permissions it carries."""
    return f"{role['name']}: {role['does']} ({role['permissions']} permissions)"


def read_answers(p, labels):
    """Check the decision model's percentages. Raise ValueError if they make no sense."""
    if not isinstance(p, dict) or set(p) != set(labels):
        raise ValueError("percentages must cover every option and nothing else")
    if any(not isinstance(v, (int, float)) or v < 0 or v > 1 for v in p.values()):
        raise ValueError("each percentage must be between 0 and 1")
    if abs(sum(p.values()) - 1) > 0.02:
        raise ValueError("percentages must add up to about 1")
    return p


def _result(choice, labels, roles, by):
    if choice == NONE:
        return None, "ask the user"  # no listed role fits: ask what they need
    return roles[labels.index(choice)]["name"], by


def pick_role(request, roles, decide=None, llm_pick=None, bar=0.90):
    """Return (role name or None, who decided). Who: "decision model", "LLM", "ask the user" or "person".

    decide(question, request, labels) -> {label: probability}; labels end with "none of these".
    llm_pick(question, request, labels) -> one of the labels (anything else is refused).
    Pass decide=None for the LLM alone, llm_pick=None for the decision model alone (then bar is ignored).
    """
    labels = [label(r) for r in roles] + [NONE]
    if decide is not None:
        try:
            p = read_answers(decide(QUESTION, request, labels), labels)
            best = max(p, key=p.get)
            if llm_pick is None or p[best] >= bar:
                return _result(best, labels, roles, "decision model")
        except Exception:
            if llm_pick is None:
                return None, "person"  # decision model down and no LLM: a person decides
    try:
        pick = llm_pick(QUESTION, request, labels)
    except Exception:
        return None, "person"
    if pick in labels:
        return _result(pick, labels, roles, "LLM")
    return None, "person"  # the LLM named a role that is not on the list


def score(results, key):
    """Score picks against an answer key written before the run.

    results: {request id: (role name or None, who)}.
    key: {request id: {"right": role name or None, "over_broad": set of role names that grant too much}}.
    A request whose right answer is None is right when nothing is granted.
    """
    right = sum(1 for q, (role, _) in results.items() if role == key[q]["right"])
    over_broad = sum(1 for q, (role, _) in results.items() if role in key[q]["over_broad"])
    to_llm = sum(1 for _, who in results.values() if who == "LLM")
    to_person = sum(1 for _, who in results.values() if who == "person")
    return {"right": right, "over_broad": over_broad, "to_llm": to_llm, "to_person": to_person, "requests": len(results)}


def bar_check(picks, key, bars=(0.5, 0.6, 0.7, 0.8, 0.9, 0.95)):
    """picks: [(request id, role name or None, percentage)] from the decision model at any certainty.
    For each bar: how many picks would stand, how many are wrong, how many are over-broad."""
    rows = []
    for b in bars:
        kept = [(q, r) for q, r, pct in picks if pct >= b]
        rows.append({"bar": b, "kept": len(kept),
                     "wrong": sum(1 for q, r in kept if r != key[q]["right"]),
                     "over_broad": sum(1 for q, r in kept if r in key[q]["over_broad"])})
    return rows


def lowest_safe_bar(rows):
    """The lowest bar with no wrong picks. Confirm it on a fresh batch before you rely on it."""
    safe = [r["bar"] for r in rows if r["kept"] and r["wrong"] == 0]
    return min(safe) if safe else None
