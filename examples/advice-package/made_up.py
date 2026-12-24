"""Made-up task history, a stand-in LLM that proposes advice, and a stand-in
decision model. Seeded, so runs repeat."""
import random

FAMILIES = {
    "warehouse audit": ["round totals to two decimals", "write output to report.csv"],
    "capacity plan": ["use weekly buckets", "include overtime column"],
    "invoice check": ["flag duplicates by invoice number", "dates in ISO format"],
}


def history(n=60, seed=3):
    rng = random.Random(seed)
    runs = []
    names = sorted(FAMILIES)
    for i in range(n):
        fam = names[i % len(names)]
        fails = [r for r in FAMILIES[fam] if rng.random() < 0.5]
        if rng.random() < 0.1:
            fails.append("server timeout")     # an environment fault, not a rule
        runs.append({"id": i, "family": fam,
                     "task_text": f"{fam} for site {rng.randint(1, 9)} audit report",
                     "failed_checks": fails})
    return runs


def new_task(family="warehouse audit"):
    return {"family": family, "text": f"{family} for site 4 audit report",
            "hidden_rules": FAMILIES[family]}


def decide(question, a, b, unrelated=()):
    """Stand-in decision model: a percentage for 'yes'."""
    if question == "related":
        return {"yes": 0.93 if a["family"] == b["family"] else 0.12}
    if question == "supports":
        hits = sum(1 for r in b if a["rule"] in r.get("failed_checks", []))
        elsewhere = sum(1 for r in unrelated if a["rule"] in r.get("failed_checks", []))
        if elsewhere:
            return {"yes": 0.15}
        return {"yes": min(0.99, 0.4 + 0.2 * hits)}
    raise ValueError(question)


def propose(task, related):
    """Stand-in LLM: proposes advice from every check that failed in the
    related runs, plus one confident-sounding guess with a weak citation."""
    items = []
    seen = set()
    for r in related:
        for rule in r["failed_checks"]:
            if rule not in seen:
                seen.add(rule)
                cites = [x["id"] for x in related if rule in x["failed_checks"]][:3]
                items.append({"text": f"Remember: {rule}.", "rule": rule, "cites": cites})
    if related:
        items.append({"text": "Remember: sort rows by date.", "rule": "sort rows by date",
                      "cites": [related[0]["id"]]})
    return items
