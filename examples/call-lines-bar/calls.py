"""Answer questions about recorded calls: a decision model picks, an LLM writes.

The decision model reads each call and answers one question with a percentage,
plus the lines that support the answer. Each product feature has its own bar:
strict where a false alarm is costly, loose where a miss is. Only calls that
clear the feature's bar reach the LLM, and the LLM sees only the chosen lines.

Standard library only. The model functions are passed in, so this runs offline.
"""

BARS = {"competitor_alert": 0.90, "pain_point_summary": 0.60}


def pick_calls(calls, question, decide, bar, top=20):
    """Return [(chance, call_id, lines)] for calls that clear the bar, surest first."""
    picked = []
    for call in calls:
        chance, lines = decide(call["text"], question)
        if not 0.0 <= chance <= 1.0:
            continue  # an answer that makes no sense is never used
        if chance >= bar:
            picked.append((chance, call["id"], lines))
    picked.sort(key=lambda row: (-row[0], row[1]))
    return picked[:top]


def answer_from_calls(calls, question, decide, write, feature, bars=BARS, top=20):
    """Pick calls with the feature's bar, then let the LLM write from those lines only."""
    picked = pick_calls(calls, question, decide, bars[feature], top)
    if not picked:
        return {"answer": "No call clears the bar for this question.", "sent": {}, "llm_called": False}
    excerpts = {call_id: lines for _, call_id, lines in picked}
    return {"answer": write(question, excerpts), "sent": excerpts, "llm_called": True}


def share_of_text_sent(calls, sent):
    """How much of the call text the LLM actually received (0 to 1)."""
    total = sum(len(c["text"].splitlines()) for c in calls)
    used = sum(len(lines) for lines in sent.values())
    return used / total if total else 0.0
