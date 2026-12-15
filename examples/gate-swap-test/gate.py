"""A decision model picks a supplier; only confident, clear picks go straight through.

Everything else goes to a slower reasoning LLM that reads the source document.
gate_report counts the three numbers to watch when you compare two decision models
behind the same bar: useful matches, wrong matches let through, and load on the LLM.
"""

BAR = 0.80   # the top pick must reach this percentage
LEAD = 0.15  # and beat the second pick by at least this much

STRAIGHT = "straight through"
TO_LLM = "reasoning LLM"


def _valid(chances):
    """Percentages must each be between 0 and 1 and there must be at least two options."""
    if not isinstance(chances, dict) or len(chances) < 2:
        return False
    return all(isinstance(p, (int, float)) and 0.0 <= p <= 1.0 for p in chances.values())


def match_supplier(receipt, suppliers, decide, reason, bar=BAR, lead=LEAD):
    """Return (supplier, route). decide is the decision model, reason is the LLM."""
    options = list(suppliers) + ["no match"]
    chances = decide(receipt["name"], options)
    if _valid(chances):
        ranked = sorted(chances.items(), key=lambda kv: kv[1], reverse=True)
        (best, top), (_, second) = ranked[0], ranked[1]
        if top >= bar and round(top - second, 4) >= lead:
            return best, STRAIGHT
    return reason(receipt["document"], options), TO_LLM


def first_pick_accuracy(receipts, suppliers, decide):
    """Share of receipts where the decision model's top pick is right, before any bar."""
    options = list(suppliers) + ["no match"]
    right = 0
    for r in receipts:
        chances = decide(r["name"], options)
        if _valid(chances) and max(chances, key=chances.get) == r["answer"]:
            right += 1
    return right / len(receipts)


def gate_report(receipts, suppliers, decide, reason, bar=BAR, lead=LEAD):
    """Count useful matches, wrong matches let through, and how often the LLM is called."""
    useful = wrong = llm_load = 0
    for r in receipts:
        pick, route = match_supplier(r, suppliers, decide, reason, bar, lead)
        if route == TO_LLM:
            llm_load += 1
        elif pick == r["answer"]:
            useful += 1
        else:
            wrong += 1
    return {"useful": useful, "wrong": wrong, "llm_load": llm_load, "total": len(receipts)}


def safe_to_switch(old, new):
    """Switch only if wrong matches do not rise. Accuracy alone is not enough."""
    return new["wrong"] <= old["wrong"]
