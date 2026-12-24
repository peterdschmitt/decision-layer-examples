"""An advice package for an AI agent, built from its past attempts.

An LLM proposes advice, each item citing past runs. A decision model decides
which past runs are related to the new task and which advice the cited runs
support. The agent gets the short package, not the raw history.

Everything here is made up. What it would change in a real system is
expected, not measured.
"""

BAR = 0.80  # how sure the decision model must be


def related_runs(task, history, decide, bar=BAR):
    """Runs the decision model judges related to the task, most related first."""
    scored = []
    for run in history:
        sure = decide("related", task, run)["yes"]
        if sure >= bar:
            scored.append((sure, run["id"], run))
    scored.sort(key=lambda x: (-x[0], x[1]))
    return [run for _, _, run in scored]


def build_package(task, history, propose, decide, bar=BAR):
    """Return (package, log). Every decision is logged so each item is traceable."""
    log = []
    related = related_runs(task, history, decide, bar)
    related_ids = {r["id"] for r in related}
    unrelated = [r for r in history if r["id"] not in related_ids]
    log.append(("related", [r["id"] for r in related]))
    package = []
    for item in propose(task, related):
        cited = [r for r in related if r["id"] in item["cites"]]
        if not cited:
            log.append(("dropped: cites nothing related", item["text"]))
            continue
        # A rule that also fails across unrelated work is more likely a general
        # fault (a server timeout) than a rule of this task.
        sure = decide("supports", item, cited, unrelated)["yes"]
        if sure >= bar:
            support = sum(1 for r in cited if item["rule"] in r.get("failed_checks", []))
            package.append({"text": item["text"], "rule": item["rule"],
                            "cites": [r["id"] for r in cited],
                            "runs_supporting": support, "label": "supported"})
            log.append(("kept", item["text"], round(sure, 2)))
        else:
            log.append(("dropped: not supported", item["text"], round(sure, 2)))
    return package, log


def similar_runs(task, history, k=2):
    """The baseline: plain word overlap with the task, no judgment of fit."""
    words = set(task["text"].lower().split())

    def overlap(run):
        return len(words & set(run["task_text"].lower().split()))

    return sorted(history, key=lambda r: (-overlap(r), r["id"]))[:k]


def rules_known(task, given):
    """Which of the task's hidden rules the agent would learn from what it is given.
    `given` is either a package (list of advice) or a list of raw runs."""
    learned = set()
    for g in given:
        if "rule" in g:                       # an advice item
            learned.add(g["rule"])
        elif g.get("family") == task["family"]:   # a raw run: only same-family runs teach
            learned.update(g.get("failed_checks", []))
    return learned & set(task["hidden_rules"])


def misleading(task, given):
    """Rules the agent is told that do not apply to this task."""
    told = set()
    for g in given:
        if "rule" in g:
            told.add(g["rule"])
        else:
            told.update(g.get("failed_checks", []))
    return told - set(task["hidden_rules"])
