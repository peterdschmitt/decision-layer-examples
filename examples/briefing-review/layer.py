"""Two decision models decide what happens to each story; the LLM only rewrites.

Each check asks a narrow question and gets back how sure the decision model is
that the problem is real. A problem counts only when both decision models reach
the bar. Then the LLM gets one rewrite, which runs only if every check clears.
"""

BARS = {"claim_not_supported": 0.80, "source_does_not_fit": 0.60}


def problems(story, jev, decider, bars=BARS):
    """Questions where both decision models are at or above the bar."""
    found = []
    for question, bar in bars.items():
        if jev(question, story) >= bar and decider(question, story) >= bar:
            found.append(question)
    return found


def clears(story, jev, bars=BARS):
    """True when every follow-up check is under its bar."""
    return all(jev(question, story) < bar for question, bar in bars.items())


def review(story, jev, decider, llm_rewrite, bars=BARS):
    """Return (story that runs, outcome, problems found)."""
    found = problems(story, jev, decider, bars)
    if not found:
        return story, "published as written", found
    rewrite = llm_rewrite(story, found)
    if rewrite is not None and clears(rewrite, jev, bars):
        return rewrite, "published rewrite", found
    return story, "kept original", found


def run_day(stories, jev, decider, llm_rewrite, bars=BARS):
    """Review every story; count outcomes and keep pairs for people to read."""
    counts = {"published as written": 0, "published rewrite": 0, "kept original": 0}
    published, pairs = [], []
    for story in stories:
        out, outcome, _ = review(story, jev, decider, llm_rewrite, bars)
        counts[outcome] += 1
        published.append(out)
        if outcome == "published rewrite":
            pairs.append((story, out))
    return {"counts": counts, "published": published, "pairs": pairs}


def claims_changed(original, rewrite):
    """True when the rewrite does not make exactly the original's claims."""
    return {c["text"] for c in original["claims"]} != {c["text"] for c in rewrite["claims"]}


def backed(story):
    """True when every claim is supported and every source fits (needs truth)."""
    return all(c["supported"] for c in story["claims"]) and all(s["fits"] for s in story["sources"])


def share_backed(stories):
    return sum(backed(s) for s in stories) / len(stories) if stories else 0.0
