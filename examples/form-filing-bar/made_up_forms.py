"""Made-up forms. No real filings, people or companies.

Each field has a made-up chance that the LLM is right, and the decision model's
chances overlap more on some fields than others. "foreign client" is the hard one:
names that appear elsewhere on the form make wrong values look right.
"""

import random

FIELDS = {
    # field: (LLM right when a value exists, how far wrong values sit below right ones)
    "registration number": (0.97, 0.45),
    "signing date": (0.92, 0.35),
    "company name": (0.90, 0.30),
    "signer name": (0.90, 0.30),
    "signer title": (0.85, 0.25),
    "foreign client": (0.75, 0.10),
}
BLANK_SHARE = 0.25  # about one field in four is "not on this form"


def _clip(x):
    return min(0.999, max(0.001, x))


def make_forms(n, seed):
    rng = random.Random(seed)
    forms = []
    for i in range(n):
        form = {"id": f"form-{seed}-{i}", "guess": {}, "right": {}, "chance": {}, "blank": {}}
        for field, (llm_ok, gap) in FIELDS.items():
            blank = rng.random() < BLANK_SHARE
            truth = None if blank else f"{field} {i}"
            ok = rng.random() < (llm_ok - 0.08 if blank else llm_ok)
            guess = truth if ok else (f"{field} {i}x" if blank or rng.random() < 0.7 else None)
            centre = 0.80 if ok else 0.80 - gap
            if blank:
                centre -= 0.10  # the decision model is less willing to file a blank
            form["guess"][field] = guess
            form["right"][field] = truth
            form["blank"][field] = blank
            form["chance"][field] = _clip(rng.gauss(centre, 0.10))
        forms.append(form)
    return forms


def fill_in(form):
    """Stand-in for the LLM."""
    return dict(form["guess"])


def decide(form, question):
    """Stand-in for the decision model: looks up the made-up chance for the field asked about."""
    for field, p in form["chance"].items():
        if question.startswith(f"The form’s {field} is "):
            return {"yes": p, "no": 1 - p}
    raise KeyError(question)


def rows(forms):
    """(field, was_blank, chance, right) for every field on every form."""
    out = []
    for f in forms:
        for field in FIELDS:
            out.append((field, f["blank"][field], f["chance"][field], f["guess"][field] == f["right"][field]))
    return out
