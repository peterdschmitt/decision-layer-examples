"""An LLM reads; a decision model decides how well each option fits; code ranks.

The LLM turns a messy description into search terms. Plain search pulls the
likely options. The decision model answers one fixed question per option with
three possible answers and a percentage for each. Code ranks by those
percentages, so likely fits come first and close calls are easy to spot.
"""

ANSWERS = ("eligible", "excluded", "not_relevant")


def gain(p):
    """Expected value of an option: a fit counts 2, a ruled-out near miss counts 1."""
    return 2 * p["eligible"] + p["excluded"]


def close_call(p, bar=0.6):
    """True when no answer reaches the bar: worth a second look before acting."""
    return max(p.values()) < bar


def rank(note, llm_terms, search, decide, top=20):
    """Return a list of (option, percentages) best first."""
    terms = llm_terms(note)
    options = search(terms)[:top]
    scored = [(opt, decide(note, opt)) for opt in options]
    for _, p in scored:
        if set(p) != set(ANSWERS) or abs(sum(p.values()) - 1) > 1e-6:
            raise ValueError("decide() must return one percentage per answer, summing to 1")
    return sorted(scored, key=lambda x: gain(x[1]), reverse=True)


def eligible_in_top(ranked, truth, k=10):
    """Share of the top k that the person could really join."""
    top = ranked[:k]
    return sum(truth.get(opt["id"]) == "eligible" for opt, _ in top) / k if top else 0.0


def compare(people, llm_terms, search, judges, truth, top=20, k=10):
    """Run each judge through the same steps; report quality, cost and time per person."""
    out = {}
    for name, (decide, cost, seconds) in judges.items():
        scores = []
        for person in people:
            ranked = rank(person["note"], llm_terms, search, decide, top)
            scores.append(eligible_in_top(ranked, truth[person["id"]], k))
        out[name] = {"eligible_in_top": sum(scores) / len(scores),
                     "cost_per_person": cost * top, "seconds_per_person": seconds * top}
    return out
