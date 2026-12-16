"""Cheap fixed rules read every page. A decision model rates each result.

Results rated healthy (or with no rating) are kept. Degraded or broken results send
the page to an LLM, which reads it again. The LLM never sees the pages the rules handled.
"""

RATINGS = ["healthy", "degraded", "broken"]
KEEP = {"healthy", "unknown"}   # no rating back: keep the rules' answer
RULES, LLM = "rules", "llm"


def _rating(rate, page, record):
    """Ask the decision model for a rating. Anything it cannot answer counts as unknown."""
    try:
        chances = rate(page, record, RATINGS)
    except Exception:
        return "unknown"
    if not isinstance(chances, dict) or not chances:
        return "unknown"
    if any(not isinstance(p, (int, float)) or p < 0 or p > 1 for p in chances.values()):
        return "unknown"
    best = max(chances, key=chances.get)
    return best if best in RATINGS else "unknown"


def extract(page, fields, rules, rate, llm):
    """Return (record, path, rating)."""
    record = rules(page, fields)
    rating = _rating(rate, page, record)
    if rating in KEEP:
        return record, RULES, rating
    return llm(page, fields), LLM, rating


def score(record, truth):
    """Share of fields right, out of 100. A wrong or missing field counts against it."""
    right = sum(1 for f, v in truth.items() if record.get(f) == v)
    return round(100 * right / len(truth))


def run_all(pages, fields, rules, rate, llm):
    results = [extract(p, fields, rules, rate, llm) for p in pages]
    llm_pages = sum(1 for _, path, _ in results if path == LLM)
    mean = round(sum(score(r, p["truth"]) for (r, _, _), p in zip(results, pages)) / len(pages))
    return {"score": mean, "llm_share": llm_pages / len(pages), "llm_pages": llm_pages}


def cost_ratio(llm_pages, total_pages, llm_cost=1.0, rate_cost=0.1):
    """Coupled cost as a share of the LLM reading every page. Costs are made up, per page."""
    coupled = total_pages * rate_cost + llm_pages * llm_cost
    return coupled / (total_pages * llm_cost)
