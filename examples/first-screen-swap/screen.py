"""First screen of a three-stage moderation flow, with a decision model in front.

The decision model answers two fixed questions about each remark and decides
what happens next: the remark either stops here or moves on to the later LLM
stages, which re-read it and write the reason. People make the final call.
"""

QUESTIONS = {
    "invites_contact_swap": ["yes", "no"],
    "type": ["personal_details", "meeting_up", "other", "none"],
}
BAR = 0.80  # a "no" stops a remark only at this certainty


class DecisionFailed(Exception):
    """Raised by a decision function that could not answer."""


def check_answer(answer):
    for question, options in QUESTIONS.items():
        if answer.get(question) not in options:
            raise ValueError(f"{question}: {answer.get(question)!r} is not one of {options}")
    return answer


def first_screen(remarks, decide, old_llm, bar=BAR):
    """Return (sent_on, stopped, used_old_llm).

    decide(remark, QUESTIONS) -> (answer, sure). If it fails, the old LLM
    answers instead and its answer is acted on as before.
    """
    sent_on, stopped, used_old = [], [], []
    for remark in remarks:
        try:
            answer, sure = decide(remark, QUESTIONS)
            check_answer(answer)
        except (DecisionFailed, ValueError):
            answer, sure = check_answer(old_llm(remark)), 1.0
            used_old.append(remark["id"])
        if answer["invites_contact_swap"] == "yes" or answer["type"] != "none" or sure < bar:
            sent_on.append((remark, answer["type"]))
        else:
            stopped.append(remark)
    return sent_on, stopped, used_old


def compare(marked, new_screen, old_screen):
    """Run both first screens on remarks people already marked.

    Each screen is a function remarks -> list of remark ids sent on.
    Returns the misses (real violations stopped) and the counts sent on.
    """
    bad = {r["id"] for r in marked if r["truth"] == "violation"}
    out = {}
    for name, screen in (("new", new_screen), ("old", old_screen)):
        sent = set(screen(marked))
        out[name] = {
            "caught": len(bad & sent),
            "missed": sorted(bad - sent),
            "sent_on": len(sent),
        }
    out["violations"] = len(bad)
    return out


def ready(result, extra_misses_allowed=0):
    """Swap only if the new screen misses no more than the old one (plus an allowance)."""
    new_missed = len(result["new"]["missed"])
    old_missed = len(result["old"]["missed"])
    if new_missed > old_missed + extra_misses_allowed:
        return False, f"misses {new_missed} real violations, the old screen missed {old_missed}"
    change = result["new"]["sent_on"] - result["old"]["sent_on"]
    return True, f"misses {new_missed} (old {old_missed}), sends on {change:+d} remarks"


def bill_after(before, change):
    """before: each stage's share of the old bill; change: cost multiplier per stage.

    Returns each stage's share of the old bill afterwards and the new total.
    """
    after = {stage: before[stage] * change.get(stage, 1.0) for stage in before}
    return after, sum(after.values())
