"""Who teaches the decision model? A small, stdlib-only sketch.

The decision model decides when it is sure. Below the bar, the LLM decides.
The LLM's answers are held until an outcome (a confirmed fault or a person's
call) arrives, and only outcomes are used to teach the decision model.

Everything here is made up. What it would change in a real system is
expected, not measured.
"""

BAR = 0.80  # how sure the decision model must be to decide on its own


class DecisionModel:
    """A tiny stand-in: per log type it keeps a running count of answers it
    was taught, and reports the share of the most common one as how sure it is."""

    def __init__(self):
        self.seen = {}

    def decide(self, log_type):
        counts = self.seen.get(log_type)
        if not counts:
            return "normal", 0.5
        answer = max(sorted(counts), key=lambda a: counts[a])
        total = sum(counts.values())
        return answer, counts[answer] / total

    def learn(self, log_type, answer):
        counts = self.seen.setdefault(log_type, {})
        counts[answer] = counts.get(answer, 0) + 1


def judge(log_type, model, llm, pending, bar=BAR):
    """Return (answer, who decided). Unsure calls go to the LLM and wait."""
    answer, sure = model.decide(log_type)
    if sure >= bar:
        return answer, "decision model"
    answer = llm(log_type)
    pending[log_type] = answer
    return answer, "llm"


def teach_from_outcomes(pending, outcome_of, model):
    """Teach only from what happened. Returns how many lessons were used."""
    used = 0
    for log_type in list(pending):
        truth = outcome_of(log_type)
        if truth is not None:
            model.learn(log_type, truth)
            del pending[log_type]
            used += 1
    return used


def teach_from_llm(pending, model):
    """The pattern to avoid: copy the LLM's answers straight in."""
    used = 0
    for log_type, answer in list(pending.items()):
        model.learn(log_type, answer)
        del pending[log_type]
        used += 1
    return used


def wobble(llm, log_types):
    """Ask the LLM twice about each log type; return the share that changed."""
    if not log_types:
        return 0.0
    changed = sum(1 for t in log_types if llm(t) != llm(t))
    return changed / len(log_types)


def agreement(model, truth, log_types):
    """Share of log types where the decision model's answer matches the truth."""
    if not log_types:
        return 0.0
    right = sum(1 for t in log_types if model.decide(t)[0] == truth[t])
    return right / len(log_types)


def shadow_report(model, truth, log_types, bar=BAR):
    """Before letting the decision model decide alone: how often would it
    have been sure, and how often right when sure?"""
    sure = [t for t in log_types if model.decide(t)[1] >= bar]
    right = sum(1 for t in sure if model.decide(t)[0] == truth[t])
    return {
        "log types": len(log_types),
        "sure enough to decide": len(sure),
        "right when sure": right,
        "share right when sure": (right / len(sure)) if sure else 0.0,
    }
