"""Turn a plain-words report request into a query with a chain of small decisions.

A decision model answers one fixed-choice question at a time. Code assembles the
accepted answers into a query. A last yes-or-no answer decides whether the query
runs or the request goes to the LLM. Near ties go to the user.
"""
from dataclasses import dataclass
from typing import Callable

BAR = 0.90   # act on a choice only at this certainty
TIE = 0.05   # two likely choices this close: ask the user
LIKELY = 0.30  # ...and both at least this likely


@dataclass
class Step:
    name: str
    question: str
    options: Callable[[dict], list]   # options depend on earlier answers


def rank(scores):
    """scores: {option: sure} -> [(option, sure), ...] best first."""
    return sorted(scores.items(), key=lambda kv: kv[1], reverse=True)


def assemble(plan):
    """Plain code, no model: turn accepted choices into a query."""
    query = {"dataset": plan["dataset"], "measure": plan["measure"], "period": plan["period"]}
    if plan.get("department", "all") != "all":
        query["filter"] = {"department": plan["department"]}
    return query


def build_report(request, steps, decide, ask_user, llm_build, run, bar=BAR, tie=TIE):
    """Return (how, result). how is 'decision model', 'asked user' or 'LLM'."""
    plan, asked = {}, False
    for step in steps:
        ranked = rank(decide(request, step.question, step.options(plan)))
        best, sure = ranked[0]
        next_sure = ranked[1][1] if len(ranked) > 1 else 0.0
        if next_sure >= LIKELY and sure - next_sure < tie:
            best = ask_user(step.question, [best, ranked[1][0]])
            asked = True
        elif sure < bar:
            return "LLM", llm_build(request)
        plan[step.name] = best
    query = assemble(plan)
    answer, sure = rank(decide(request, "Does this query match the request?", ["yes", "no"]))[0]
    if answer == "yes" and sure >= bar:
        return ("asked user" if asked else "decision model"), run(query)
    return "LLM", llm_build(request)


def tally(requests, steps, decide, ask_user, llm_build, run):
    """Count how each request was handled and how many came out right."""
    counts = {"decision model": 0, "asked user": 0, "LLM": 0}
    right = 0
    for r in requests:
        how, result = build_report(r["text"], steps, decide, ask_user, llm_build, run)
        counts[how] += 1
        right += result == r["answer"]
    return counts, right
