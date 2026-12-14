"""Made-up call notes and a made-up decision model, written to show the arithmetic.

Nothing here says how any real model performs.
"""

CALLS = [
    {"id": "C1", "text": "Rep: Thanks for joining.\nBuyer: We also looked at Acme.\nBuyer: Price is our main worry.\nRep: Let's talk next steps."},
    {"id": "C2", "text": "Rep: Quick check-in.\nBuyer: Onboarding was slow for us.\nBuyer: Our team struggled with setup.\nRep: I'll send a guide."},
    {"id": "C3", "text": "Rep: Welcome back.\nBuyer: All good so far.\nRep: Great, talk soon."},
    {"id": "C4", "text": "Rep: Hi there.\nBuyer: Someone mentioned Acme might be cheaper.\nBuyer: Not sure yet.\nRep: Happy to compare."},
    {"id": "C5", "text": "Rep: Morning.\nBuyer: Reporting is confusing.\nBuyer: Exports keep failing.\nRep: Let me log that."},
]

# Made-up percentages a decision model might give, per question.
_CHANCES = {
    "Does the buyer mention a competitor?": {"C1": 0.96, "C2": 0.02, "C3": 0.01, "C4": 0.74, "C5": 0.03},
    "Does the buyer describe a pain point?": {"C1": 0.65, "C2": 0.93, "C3": 0.05, "C4": 0.30, "C5": 0.88},
}
_KEYWORDS = {
    "Does the buyer mention a competitor?": ("acme",),
    "Does the buyer describe a pain point?": ("worry", "slow", "struggled", "confusing", "failing"),
}


def decision_model(text, question):
    """Return (chance, supporting lines) for one call and one question."""
    call_id = next(c["id"] for c in CALLS if c["text"] == text)
    lines = [l for l in text.splitlines() if any(k in l.lower() for k in _KEYWORDS[question])]
    return _CHANCES[question][call_id], lines


def llm_write(question, excerpts):
    """Stands in for the LLM: writes from the excerpts it was given, nothing else."""
    parts = [f"{cid}: " + " / ".join(lines) for cid, lines in excerpts.items()]
    return f"{question} -> " + " | ".join(parts)
