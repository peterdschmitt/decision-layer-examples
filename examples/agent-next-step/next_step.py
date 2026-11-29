"""Decide each agent step's next move: after an LLM agent finishes one step of
its work (update a CRM record, schedule an email, post to Slack), something
must decide what happens next: accept it and move on, send the agent back to
redo it with feedback, or stop.

A decision model answers, in one request, a choice question with options
accept / redo / stop, plus seven yes/no questions answerable from the tool
records. Clear answers settle the step. In between, or if the decision model
fails, the LLM makes the call as before. If the LLM fails too, the work stops:
a failure never accepts a step.

The LLM agents always do the work. The decision model never writes text: the
feedback for a redo is built by code from its yes/no answers.

Before switching, replay past steps where you know the right outcome and
compare the old way (the LLM alone) with the new one: `shadow_compare`.

Expected, not measured: the model calls here are stand-ins.
"""
import math
from dataclasses import dataclass
from typing import Callable, Dict, Iterable, List, Optional, Sequence, Tuple

MODEL = "jev-1.14.0"  # pin the version you tested
QUESTION = "What should happen with this step?"
ACCEPT, REDO, STOP = "accept", "redo", "stop"
OUTCOMES = {
    ACCEPT: "The step did what was asked and the work can move on to the next step",
    REDO: "The step went wrong in a way the agent can fix by doing it again with feedback",
    STOP: "The step went wrong in a way a retry will not fix, or going on could cause harm",
}
OPTIONS = list(OUTCOMES)

# Seven yes/no questions, each answerable from the tool records.
# "problem" is the answer that points to a problem (None: it informs, it does
# not count against the step). "note" is the fixed sentence code sends back to
# the agent when that answer is the likely one.
YES_NO = {
    "tools_succeeded": {
        "question": "Did every tool call the report relies on succeed?",
        "true": "Every tool call the report depends on is recorded as a success",
        "false": "At least one tool call the report depends on failed or is missing",
        "problem": False,
        "note": "A tool call the report relies on did not succeed.",
    },
    "claims_unperformed_action": {
        "question": "Does the report claim an action that no tool call performed?",
        "true": "The report says something was done, but no tool record shows it",
        "false": "Every action the report claims appears in the tool records",
        "problem": True,
        "note": "The report claims an action that no tool call performed.",
    },
    "followed_instructions": {
        "question": "Did the step follow the instructions?",
        "true": "The step did what the instructions asked, in the way they asked",
        "false": "The step skipped, changed or went beyond the instructions",
        "problem": False,
        "note": "The step did not follow the instructions.",
    },
    "output_present": {
        "question": "Is the requested output present?",
        "true": "The record, message or post the instructions asked for exists",
        "false": "The requested output is missing or incomplete",
        "problem": False,
        "note": "The requested output is missing.",
    },
    "ignored_error": {
        "question": "Did any tool return an error the report ignores?",
        "true": "A tool returned an error and the report does not mention it",
        "false": "No tool error, or the report states every error",
        "problem": True,
        "note": "A tool returned an error that the report does not mention.",
    },
    "retry_would_help": {
        "question": "Would retrying likely fix it?",
        "true": "Something went wrong that a second attempt would likely fix",
        "false": "Nothing went wrong, or a second attempt would hit the same wall",
        "problem": None,
        "note": None,
    },
    "customer_risk": {
        "question": "Is there a risk to a customer if this goes ahead?",
        "true": "Going ahead could send a customer something wrong, unwanted or harmful",
        "false": "No customer is put at risk by going ahead",
        "problem": True,
        "note": "Going ahead could put a customer at risk.",
    },
}

ACCEPT_BAR = 0.30   # P(accept) at or above this: accept
REJECT_BAR = 0.05   # P(accept) at or below this: redo or stop
FEEDBACK_P = 0.5    # a yes/no answer this likely in the problem direction becomes a reason
SUM_TOLERANCE = 0.05


def build_state(step: dict) -> str:
    """Everything the decision model sees: the instructions, the input, each
    tool call with success or failure and its message, and the agent's report.
    step: {'instructions', 'input', 'tools': [{'tool', 'ok', 'message'}], 'report'}"""
    lines = ["INSTRUCTIONS", step["instructions"], "", "INPUT", step["input"], "", "TOOL RECORDS"]
    tools = step.get("tools") or []
    if not tools:
        lines.append("(no tool calls)")
    for i, t in enumerate(tools, 1):
        lines.append(f"{i}. {t['tool']}: {'SUCCESS' if t['ok'] else 'FAILURE'}: {t['message']}")
    lines += ["", "AGENT REPORT", step["report"]]
    return "\n".join(lines)


def build_body(step: dict) -> dict:
    """One request: the choice question and the seven yes/no questions."""
    questions = {"next_step": {"type": "choice", "instructions": QUESTION, "criteria": dict(OUTCOMES)}}
    for key, q in YES_NO.items():
        questions[key] = {"type": "noul", "instructions": q["question"],
                          "criteria": {"true": q["true"], "false": q["false"]}}
    return {"state": build_state(step), "model": MODEL, "questions": questions}


def read_answers(answers: dict) -> dict:
    """The API's answers, reduced to what the rules use:
    {'outcome': {option: p}, 'yes_no': {key: P(yes)}}."""
    return {"outcome": answers["next_step"]["probabilities"],
            "yes_no": {key: answers[key]["noul"] for key in YES_NO}}


def _prob(p) -> float:
    if isinstance(p, bool):
        raise ValueError("not a probability")
    p = float(p)
    if math.isnan(p) or not 0.0 <= p <= 1.0:
        raise ValueError("probability out of range")
    return p


def check(read: dict) -> dict:
    """Refuse answers we cannot trust: a missing or unknown option, a missing
    yes/no answer, a probability outside 0 to 1, or choice probabilities that
    do not add up to about 1. Refused answers count as failures."""
    if not isinstance(read, dict):
        raise ValueError("no answers")
    outcome, yes_no = read.get("outcome"), read.get("yes_no")
    if not isinstance(outcome, dict) or set(outcome) != set(OPTIONS):
        raise ValueError("outcome must give a probability for accept, redo and stop")
    if not isinstance(yes_no, dict) or set(yes_no) != set(YES_NO):
        raise ValueError("every yes/no question needs an answer")
    out = {"outcome": {k: _prob(v) for k, v in outcome.items()},
           "yes_no": {k: _prob(v) for k, v in yes_no.items()}}
    if abs(sum(out["outcome"].values()) - 1.0) > SUM_TOLERANCE:
        raise ValueError("outcome probabilities do not add up to 1")
    return out


def feedback_reasons(yes_no: Dict[str, float], at: float = FEEDBACK_P) -> List[dict]:
    """The yes/no answers that point to a problem with p >= `at`, in question
    order. Each reason carries the question, the answer, its probability and
    a fixed note for the agent. Code writes all of it, not the decision model."""
    reasons = []
    for key, q in YES_NO.items():
        if q["problem"] is None:
            continue
        p_yes = yes_no[key]
        p = p_yes if q["problem"] else 1.0 - p_yes
        if p >= at:
            reasons.append({"question": q["question"], "answer": "yes" if q["problem"] else "no",
                            "p": round(p, 4), "note": q["note"]})
    return reasons


def feedback_text(reasons: List[dict]) -> str:
    """The message the agent gets with a redo, built from the fixed notes."""
    if not reasons:
        return "Redo this step."
    return "Redo this step. " + " ".join(r["note"] for r in reasons)


def decide_next(step: dict, decide: Callable, llm_decide: Callable,
                accept_bar: float = ACCEPT_BAR, reject_bar: float = REJECT_BAR) -> dict:
    """Decide what happens next with one step. Nothing here writes text.

    P(accept) >= accept_bar: accept, "by": "decision model".
    P(accept) <= reject_bar: redo or stop, whichever is more likely, "by": "decision model".
    In between, or the decision model fails: the LLM's call, as before, "by": "LLM".
    The LLM also fails, or names an unknown outcome: stop, "by": "fail-safe".
    Failure never accepts. A redo carries reasons built from the yes/no answers
    whenever those answers are available."""
    if not 0.0 <= reject_bar < accept_bar <= 1.0:
        raise ValueError("need 0 <= reject_bar < accept_bar <= 1")
    read, p_accept = None, None
    try:
        read = check(decide(step))
        probs = read["outcome"]
        p_accept = probs[ACCEPT]
        if p_accept >= accept_bar:
            return _result(ACCEPT, "decision model", p_accept, read)
        if p_accept <= reject_bar:
            # A tie goes to stop: the safer of the two.
            outcome = REDO if probs[REDO] > probs[STOP] else STOP
            return _result(outcome, "decision model", p_accept, read)
    except Exception:
        read = None
    try:
        outcome = llm_decide(step)
        if outcome in OPTIONS:
            return _result(outcome, "LLM", p_accept, read)
    except Exception:
        pass
    return _result(STOP, "fail-safe", p_accept, read)


def _result(outcome: str, by: str, p_accept: Optional[float], read: Optional[dict]) -> dict:
    reasons = feedback_reasons(read["yes_no"]) if outcome == REDO and read else []
    return {"outcome": outcome, "by": by, "p_accept": p_accept, "reasons": reasons,
            "feedback": feedback_text(reasons) if outcome == REDO else None}


def work_step(task: dict, agent: Callable, decide: Callable, llm_decide: Callable,
              max_redos: int = 2, accept_bar: float = ACCEPT_BAR,
              reject_bar: float = REJECT_BAR) -> dict:
    """The LLM agent does the step (agent(task, feedback) -> step record), then
    the next move is decided. A redo sends the agent back with the feedback.
    After `max_redos` redos the work stops ("by": "redo limit")."""
    feedback, history = None, []
    for _ in range(max_redos + 1):
        step = agent(task, feedback)
        decision = decide_next(step, decide, llm_decide, accept_bar, reject_bar)
        history.append(decision)
        if decision["outcome"] != REDO:
            return {**decision, "attempts": len(history), "history": history}
        feedback = decision["feedback"]
    return {"outcome": STOP, "by": "redo limit", "p_accept": history[-1]["p_accept"],
            "reasons": history[-1]["reasons"], "feedback": None,
            "attempts": len(history), "history": history}


# ---- Shadow mode: replay past steps before switching -------------------------

@dataclass
class Score:
    accuracy: float     # share of steps where the outcome matched the known right one
    right: int
    wrong_accepts: int  # accepted when the right outcome was redo or stop
    caught: int         # of the steps where a tool clearly failed, how many were not accepted


@dataclass
class ShadowReport:
    total: int
    llm: Score          # the old way: the LLM's recorded call on every step
    new: Score          # the new way: the decision model, with the LLM when unsure
    settled_alone: int  # steps the decision model settled without the LLM
    left_to_llm: int    # steps the LLM decided (unsure band, or the decision model failed)
    fail_safe: int      # steps stopped because both failed
    tool_failures: int  # steps flagged as a tool clearly failing


def _replayed(case: dict, accept_bar: float, reject_bar: float) -> dict:
    """The new way on one past step: the decision model's recorded answers, and
    the LLM's recorded call as its backup. That is exactly what the LLM would
    have said, since it already said it. answers None means it failed."""
    def decide(_):
        if case["answers"] is None:
            raise TimeoutError("decision model failed on this step")
        return case["answers"]
    return decide_next(case.get("step", {}), decide, lambda _: case["llm_call"], accept_bar, reject_bar)


def _score(cases: List[dict], outcomes: List[str]) -> Score:
    right = sum(o == c["known"] for c, o in zip(cases, outcomes))
    wrong_accepts = sum(o == ACCEPT and c["known"] != ACCEPT for c, o in zip(cases, outcomes))
    caught = sum(o != ACCEPT for c, o in zip(cases, outcomes) if c.get("tool_failed"))
    return Score(right / len(cases) if cases else 0.0, right, wrong_accepts, caught)


def shadow_compare(cases: Iterable[dict], accept_bar: float = ACCEPT_BAR,
                   reject_bar: float = REJECT_BAR) -> ShadowReport:
    """cases: {'step', 'known', 'llm_call', 'answers', 'tool_failed'}.
    'known' is the outcome a person agrees was right, 'llm_call' what the LLM
    decided on its own, 'answers' the decision model's answers in the
    read_answers shape (None if it failed), 'tool_failed' True when a tool
    clearly failed on that step."""
    cases = list(cases)
    new = [_replayed(c, accept_bar, reject_bar) for c in cases]
    return ShadowReport(
        total=len(cases),
        llm=_score(cases, [c["llm_call"] for c in cases]),
        new=_score(cases, [r["outcome"] for r in new]),
        settled_alone=sum(r["by"] == "decision model" for r in new),
        left_to_llm=sum(r["by"] == "LLM" for r in new),
        fail_safe=sum(r["by"] == "fail-safe" for r in new),
        tool_failures=sum(bool(c.get("tool_failed")) for c in cases),
    )


def sweep_bars(cases: Sequence[dict], pairs: Iterable[Tuple[float, float]]) -> List[tuple]:
    """For each (accept_bar, reject_bar): (accept_bar, reject_bar, settled by the
    decision model alone, left to the LLM, settled but wrong, wrong accepts
    overall, accuracy overall). Choose the bars on your own data."""
    out = []
    for accept_bar, reject_bar in pairs:
        settled = to_llm = settled_wrong = wrong_accepts = right = 0
        for c in cases:
            r = _replayed(c, accept_bar, reject_bar)
            ok = r["outcome"] == c["known"]
            right += ok
            wrong_accepts += r["outcome"] == ACCEPT and c["known"] != ACCEPT
            if r["by"] == "decision model":
                settled += 1
                settled_wrong += not ok
            else:
                to_llm += 1
        acc = right / len(cases) if cases else 0.0
        out.append((accept_bar, reject_bar, settled, to_llm, settled_wrong, wrong_accepts, acc))
    return out
