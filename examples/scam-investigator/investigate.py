"""Investigate a website step by step.

The LLM plans each step and writes the report. A decision model makes every
pick. Plain code runs the pick, keeps the evidence and stops at a time limit.
"""
import time

VERDICTS = ("scam", "not a scam", "not enough evidence")


class Refused(ValueError):
    """A step the loop will not act on."""


def check_step(step):
    """Accept a step only if it is a question with two or more distinct options."""
    if not isinstance(step, dict):
        raise Refused("a step must be a dict with a question and options")
    question, options = step.get("question"), step.get("options")
    if not isinstance(question, str) or not question.strip():
        raise Refused("empty question")
    if not isinstance(options, list) or len(options) < 2:
        raise Refused("a step needs at least two options")
    if len(set(options)) != len(options) or not all(isinstance(o, str) and o for o in options):
        raise Refused("options must be distinct, non-empty strings")
    return question, options


def investigate(url, llm, decide, tools, limit_s=120, clock=time.monotonic):
    """Run one investigation. Returns a dict with the verdict, the evidence and the report.

    `finished` is False when the run hit the time limit or the picker answered
    outside the list. Then the verdict is "not enough evidence", as in the post.
    """
    ledger, start = [], clock()
    while clock() - start < limit_s:
        question, options = check_step(llm.next_step(url, ledger))
        pick = decide(question, options)
        if pick not in options:
            return _end(url, llm, ledger, "not enough evidence", False, "answered outside the list")
        if pick in VERDICTS:
            return _end(url, llm, ledger, pick, True, "")
        ledger.append((pick, tools.run(url, pick)))
    return _end(url, llm, ledger, "not enough evidence", False, "out of time")


def _end(url, llm, ledger, verdict, finished, why):
    return {
        "verdict": verdict,
        "finished": finished,
        "why": why,
        "ledger": list(ledger),
        "report": llm.write_report(url, ledger, verdict),
    }


def score(results, key):
    """Share judged right, runs that did not finish, and the median run time in seconds.

    A run that did not finish counts as wrong. "not enough evidence" counts as wrong.
    """
    urls = list(key)
    right = sum(results[u]["verdict"] == key[u] for u in urls)
    unfinished = sum(not results[u]["finished"] for u in urls)
    times = sorted(results[u]["seconds"] for u in urls)
    mid = len(times) // 2
    median = times[mid] if len(times) % 2 else (times[mid - 1] + times[mid]) / 2
    return {"right": right / len(urls), "unfinished": unfinished, "median_s": median}
