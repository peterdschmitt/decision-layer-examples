"""Made-up data. It shows the arithmetic only and says nothing about any real model."""

# One raw recording, split at pauses. "truth" is the group a person marked.
PARTS = [
    {"id": "p01", "text": "Okay, one more time.", "truth": "aside", "dm": ("aside", 0.97)},
    {"id": "p02", "text": "Tired of ads that don't", "truth": "false_start", "dm": ("false_start", 0.91)},
    {"id": "p03", "text": "Tired of ads that don't sell?", "truth": "said_again_later", "dm": ("said_again_later", 0.74)},
    {"id": "p04", "text": "Sorry, sorry.", "truth": "aside", "dm": ("aside", 0.99)},
    {"id": "p05", "text": "Tired of ads that don't sell?", "truth": "keeper", "dm": ("keeper", 0.88)},
    {"id": "p06", "text": "We make all of", "truth": "false_start", "dm": ("keeper", 0.41)},
    {"id": "p07", "text": "We make all of it for you.", "truth": "keeper", "dm": ("keeper", 0.93)},
    {"id": "p08", "text": "Start today, it's free.", "truth": "said_again_later", "dm": ("keeper", 0.55)},
    {"id": "p09", "text": "Start today. It's free.", "truth": "keeper", "dm": ("keeper", 0.81)},
    {"id": "p10", "text": "Ugh.", "truth": "aside", "dm": ("aside", 0.95)},
]


def decide(part, groups):
    """Stand-in for the decision model: a group and how sure it is."""
    return part["dm"]


def llm_decide(unsure):
    """Stand-in for the LLM reading only the unsure parts. Here it gets them right."""
    return [p for p in unsure if p["truth"] == "keeper"]


# Past work with the right answers marked, for two different decisions.
def _labelled(rows):
    return [{"id": f"x{i:02d}", "truth": t, "dm": (g, s)} for i, (t, g, s) in enumerate(rows)]


TAKES_PAST = _labelled(
    [("keeper", "keeper", 0.9)] * 8 + [("false_start", "false_start", 0.85)] * 5
    + [("aside", "aside", 0.97)] * 4 + [("said_again_later", "said_again_later", 0.75)] * 2
    + [("said_again_later", "keeper", 0.6)] * 1)

CUTAWAY = ["stay_on_speaker", "cut_away"]
CUTAWAY_PAST = _labelled(   # a taste call: the decision model is often sure and wrong
    [("stay_on_speaker", "stay_on_speaker", 0.8)] * 6 + [("stay_on_speaker", "cut_away", 0.8)] * 5
    + [("cut_away", "cut_away", 0.75)] * 5 + [("cut_away", "stay_on_speaker", 0.72)] * 4)
