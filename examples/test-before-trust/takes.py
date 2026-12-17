"""Test a decision on past work, set a bar, and send what falls below it to an LLM.

The decision model makes the first call on each part of a raw recording.
Parts below the bar go to the LLM. A decision is only handed over after it
passes a test on past work with the right answers marked.
"""

GROUPS = ["keeper", "redone_later", "false_start", "aside"]


def safe_decide(decide, part, context=(), groups=GROUPS):
    """Call the decision model. Any error or odd answer counts as unsure."""
    try:
        group, sure = decide(part, context, groups)   # the decision model sees the whole transcript
    except Exception:
        return None, 0.0
    if group not in groups or not isinstance(sure, (int, float)) or not 0 <= sure <= 1:
        return None, 0.0
    return group, float(sure)


def plan_takes(parts, decide, llm_decide, bar=0.70):
    """Return (keep, cut, unsure). The LLM sees only the unsure parts."""
    keep, cut, unsure = [], [], []
    for part in parts:
        group, sure = safe_decide(decide, part, parts)
        if group is None or sure < bar:
            unsure.append(part)
        elif group == "keeper":
            keep.append(part)
        else:
            cut.append(part)
    if unsure:
        chosen = llm_decide(unsure)                # list of parts the LLM keeps
        ids = {p["id"] for p in unsure}
        keep += [p for p in chosen if p["id"] in ids]
        cut += [p for p in unsure if p not in chosen]
    keep.sort(key=lambda p: p["id"])
    cut.sort(key=lambda p: p["id"])
    return keep, cut, unsure


def coverage_table(labelled, decide, bars=(0.0, 0.5, 0.7, 0.8, 0.9, 0.95), groups=GROUPS):
    """For each bar: how many items the decision model settles alone, and how many of those are right."""
    answers = [(safe_decide(decide, item, labelled, groups), item["truth"]) for item in labelled]
    rows = []
    for bar in bars:
        settled = [(g, t) for (g, s), t in answers if g is not None and s >= bar]
        right = sum(1 for g, t in settled if g == t)
        rows.append({"bar": bar, "settled": len(settled), "of": len(labelled),
                     "accuracy": right / len(settled) if settled else None})
    return rows


def ready(labelled, decide, bar, target=0.95, min_share=0.5, groups=GROUPS):
    """Hand a decision over only if, at this bar, it is right often enough on enough of the work."""
    row = coverage_table(labelled, decide, bars=(bar,), groups=groups)[0]
    share = row["settled"] / row["of"] if row["of"] else 0
    if row["accuracy"] is None or row["accuracy"] < target:
        return False, f"right on {0 if row['accuracy'] is None else row['accuracy']:.0%} of settled items, target {target:.0%}"
    if share < min_share:
        return False, f"settles only {share:.0%} of items, target {min_share:.0%}"
    return True, f"settles {share:.0%}, right on {row['accuracy']:.0%}"
