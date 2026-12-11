"""An LLM fills in each field of a form. A decision model decides which values are filed.

`fill_in(form)` is your LLM: it returns {field: value or None}, where None means
"not on this form".
`decide(form, question)` is your decision model: it returns {"yes": chance, "no": chance}.
"""

NOT_ON_FORM = "not on this form"


def question(field, value):
    said = NOT_ON_FORM if value is None else f"“{value}”"
    return f"The form’s {field} is {said}. Is that right?"


def file_form(form, fill_in, decide, bar):
    """Returns (filed, to_person). A person sees to_person with the LLM's guess filled in."""
    values = fill_in(form)
    filed, to_person = {}, {}
    for field, value in values.items():
        try:
            p = decide(form, question(field, value))["yes"]
        except Exception:
            p = 0.0  # any error: a person sees it, as before
        (filed if p >= bar else to_person)[field] = value
    return filed, to_person


def set_bar(past, target=0.95):
    """past: list of (chance of yes, value was right). Lowest bar whose filed values meet target.
    Returns 1.01 (nothing filed) when no bar meets it."""
    for bar in sorted({p for p, _ in past}):
        kept = [ok for p, ok in past if p >= bar]
        if kept and sum(kept) / len(kept) >= target:
            return bar
    return 1.01


def score(past, bar):
    """Share filed and share of filed values that are right, for a list of (chance, right)."""
    kept = [ok for p, ok in past if p >= bar]
    filed = len(kept) / len(past) if past else 0.0
    right = sum(kept) / len(kept) if kept else None
    return filed, right


def by_field(rows, bar):
    """rows: list of (field, was_blank, chance, right). Per-field (share filed, share right)."""
    out = {}
    for f in sorted({r[0] for r in rows}):
        out[f] = score([(p, ok) for g, _, p, ok in rows if g == f], bar)
    return out


def blanks_vs_values(rows, bar):
    blanks = [(p, ok) for _, blank, p, ok in rows if blank]
    values = [(p, ok) for _, blank, p, ok in rows if not blank]
    return {"blank": score(blanks, bar), "value": score(values, bar)}
