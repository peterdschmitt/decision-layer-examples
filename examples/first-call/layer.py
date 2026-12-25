"""The first call on every help desk message, made by a decision model.

The decision model picks a path from a fixed list and gives a percentage for
each. When it is sure enough (the bar), its pick stands. Close calls go to the
LLM. `compare()` measures, on held-back messages, how often the decision model
agrees with the LLM, how long each takes, and lists the disagreements to read.

Everything here is made up. What it would change in a real system is
expected, not measured.
"""

PATHS = ["quick action", "answer from search", "hand to specialists"]
BAR = 0.80


def first_call(message, decide, llm_router, bar=BAR):
    """Return (path, who decided, seconds spent)."""
    scores, secs = decide(message, PATHS)
    path = max(PATHS, key=lambda p: scores[p])
    if scores[path] >= bar:
        return path, "decision model", secs
    llm_path, llm_secs = llm_router(message, PATHS)
    return llm_path, "llm", secs + llm_secs


def compare(held_back, decide, llm_router, bar=BAR):
    """Agreement, timing and disagreements on messages the decision model never saw."""
    agree, dm_time, llm_time, sent_to_llm = 0, 0.0, 0.0, 0
    disagreements = []
    for msg in held_back:
        scores, dsecs = decide(msg, PATHS)
        dm_pick = max(PATHS, key=lambda p: scores[p])
        llm_pick, lsecs = llm_router(msg, PATHS)
        dm_time += dsecs
        llm_time += lsecs
        if scores[dm_pick] < bar:
            sent_to_llm += 1
        if dm_pick == llm_pick:
            agree += 1
        else:
            disagreements.append({"message": msg["text"], "decision model": dm_pick,
                                  "llm": llm_pick, "sure": round(scores[dm_pick], 2)})
    n = len(held_back)
    return {
        "messages": n,
        "agreement": agree / n if n else 0.0,
        "decision model seconds per message": dm_time / n if n else 0.0,
        "llm seconds per message": llm_time / n if n else 0.0,
        "share below the bar": sent_to_llm / n if n else 0.0,
        "disagreements": disagreements,
    }


def judge_disagreements(disagreements, truth):
    """Once a person reads the disagreements: who was right?"""
    tally = {"decision model": 0, "llm": 0, "neither": 0}
    for d in disagreements:
        right = truth.get(d["message"])
        if right == d["decision model"]:
            tally["decision model"] += 1
        elif right == d["llm"]:
            tally["llm"] += 1
        else:
            tally["neither"] += 1
    return tally
