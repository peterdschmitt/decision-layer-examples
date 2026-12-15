"""Made-up receipts and two made-up decision models. Not real data, not real models.

STEADY is right less often, but unsure when it is wrong.
BOLD is right more often, but sure of itself when it is wrong.
"""

SUPPLIERS = ["Maple Paper Company", "Maple Packaging", "Harbor Office Supply",
             "Northline Freight", "Cedar Cleaning Co"]

_NAMES = [
    ("Maple Paper Co.", "Maple Paper Company"),
    ("MAPLE PACKAGING LTD", "Maple Packaging"),
    ("Harbor Office", "Harbor Office Supply"),
    ("Northline Frt", "Northline Freight"),
    ("Cedar Clean", "Cedar Cleaning Co"),
]
# 20 receipts: four rounds of the five names, plus a reference number.
RECEIPTS = []
for i in range(20):
    name, answer = _NAMES[i % 5]
    RECEIPTS.append({"id": f"R{i + 1:02d}", "name": f"{name} #{1000 + i}",
                     "document": f"Invoice from {answer}", "answer": answer})
# Two receipts really have no supplier on the list.
RECEIPTS[17].update(name="Bluefin Catering #1017", document="Invoice from Bluefin Catering", answer="no match")
RECEIPTS[18].update(name="Quartz Legal #1018", document="Invoice from Quartz Legal", answer="no match")

_BY_NAME = {r["name"]: r for r in RECEIPTS}

# Which receipts each model gets wrong, and which it gets right but is unsure about.
STEADY_WRONG = {"R04", "R09", "R18"}   # 17 of 20 right on first pick
STEADY_UNSURE = {"R12", "R15"}
BOLD_WRONG = {"R09", "R18"}            # 18 of 20 right on first pick


def _wrong_option(answer, options):
    others = [o for o in options if o != answer]
    return others[0]


def _spread(options, top_option, top, second_option, second):
    rest = [o for o in options if o not in (top_option, second_option)]
    left = max(0.0, 1.0 - top - second)
    chances = {o: left / len(rest) for o in rest}
    chances[top_option] = top
    chances[second_option] = second
    return chances


def steady(name, options):
    r = _BY_NAME[name]
    wrong = _wrong_option(r["answer"], options)
    if r["id"] in STEADY_WRONG:
        return _spread(options, wrong, 0.55, r["answer"], 0.40)   # wrong, and unsure
    if r["id"] in STEADY_UNSURE:
        return _spread(options, r["answer"], 0.60, wrong, 0.30)   # right, but unsure
    return _spread(options, r["answer"], 0.90, wrong, 0.05)


def bold(name, options):
    r = _BY_NAME[name]
    wrong = _wrong_option(r["answer"], options)
    if r["id"] in BOLD_WRONG:
        return _spread(options, wrong, 0.92, r["answer"], 0.06)   # wrong, and sure
    return _spread(options, r["answer"], 0.95, wrong, 0.03)


def reasoning_llm(document, options):
    """Stand-in for a slower reasoning LLM that reads the source document."""
    for option in options:
        if option != "no match" and option in document:
            return option
    return "no match"
