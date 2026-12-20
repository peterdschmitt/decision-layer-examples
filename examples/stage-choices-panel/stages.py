"""Hand a multi-stage AI workflow's fixed-list choices to a decision model.

Each stage that ends in a choice from a fixed list goes to the decision model.
Below the bar, the old LLM panel makes the choice. Free text stays with the LLM.
The decision model also decides whether a stage moves on or runs again; after
MAX_TRIES the case goes to a person. Every LLM call is counted.
"""
BAR = 0.70
MAX_TRIES = 3
PANEL_CALLS = 4   # three experts and a manager, as in the post's example


class Stage:
    def __init__(self, name, question, options=None):
        self.name, self.question, self.options = name, question, options or []


class Counter:
    """Counts LLM calls and decision-model calls separately."""

    def __init__(self):
        self.llm = 0
        self.decision = 0


def run_stage(case, stage, decide, llm_panel, llm_write, count):
    if not stage.options:                       # free text, like a report
        count.llm += 1
        return llm_write(case, stage), "llm-write"
    count.decision += 1
    best, sure = decide(case, stage.question, stage.options)[0]
    if sure >= BAR:
        return best, "decision"
    count.llm += PANEL_CALLS                     # unsure: the old panel runs
    return llm_panel(case, stage), "panel"



def run_case(case, stages, decide, llm_panel, llm_write, count):
    """Returns (outcome, path). outcome is 'done' or 'to person'."""
    path = []
    for stage in stages:
        for _ in range(MAX_TRIES):
            case[stage.name], how = run_stage(case, stage, decide, llm_panel, llm_write, count)
            path.append((stage.name, how))
            count.decision += 1
            answer, sure = decide(case, f"Move on from {stage.name}?", ["yes", "no"])[0]
            if answer == "yes" and sure >= BAR:
                break
        else:
            return "to person", path
    return "done", path


def llm_only_calls(stages, tries=1):
    """LLM calls the old all-LLM workflow makes per case: a panel at every
    stage plus one move-on call per try."""
    return sum(PANEL_CALLS + 1 for _ in stages) * tries


def tally(cases, stages, decide, llm_panel, llm_write):
    count = Counter()
    outcomes = {"done": 0, "to person": 0}
    right = 0
    panel_stages = 0
    for c in cases:
        work = dict(c["facts"])
        outcome, path = run_case(work, stages, decide, llm_panel, llm_write, count)
        outcomes[outcome] += 1
        panel_stages += sum(1 for _, how in path if how == "panel")
        if outcome == "done" and all(work[k] == v for k, v in c["answer"].items()):
            right += 1
    return {"outcomes": outcomes, "right": right, "panel_stages": panel_stages,
            "llm_calls": count.llm, "decision_calls": count.decision,
            "llm_only_calls": llm_only_calls(stages) * len(cases)}
