"""Match bank lines to ledger entries in tiers: rules, a decision model, an LLM, a person.

Standard library only. The model calls are passed in as functions, so the tiers can be
checked offline with stand-ins and then wired to a real decision model and LLM.

A bank line is {"id", "date", "amount", "text"}.
A ledger entry is {"id", "date", "amount", "text", "ref"?}.
An option is a ledger entry with the evidence found for it: {"entry", "evidence": [str]}.
"""

from datetime import date

QUESTION = "Which ledger entry is this bank line?"
NONE = "none of these"
VOWELS = set("aeiou")


def _day(value):
    return value if isinstance(value, date) else date.fromisoformat(value)


def _squash(text):
    """Lower-case letters only, vowels dropped: 'Uline' -> 'ln', 'ULN 4471' -> 'ln'."""
    letters = [c for c in text.lower() if c.isalpha()]
    return "".join(c for c in letters if c not in VOWELS)


def rule_match(line, ledger, used):
    """Tier 1. Return a ledger entry only when a rule can prove the match, else None.

    Proof is a shared reference, or a single open entry with the same amount within 5 days.
    """
    open_entries = [e for e in ledger if e["id"] not in used]
    for e in open_entries:
        ref = e.get("ref")
        if ref and ref.lower() in line["text"].lower() and e["amount"] == line["amount"]:
            return e
    same = [e for e in open_entries if e["amount"] == line["amount"]
            and abs((_day(e["date"]) - _day(line["date"])).days) <= 5]
    return same[0] if len(same) == 1 else None


def evidence_for(line, entry):
    """Plain-words evidence that this entry is the bank line. Empty when there is none."""
    found = []
    bank = _squash(line["text"])
    for word in entry["text"].split():
        key = _squash(word)
        if len(word) >= 4 and len(key) >= 2 and key in bank:
            found.append(f"bank text has '{word}' with the vowels dropped")
            break
    ref = entry.get("ref")
    if ref and ref.lower() in line["text"].lower():
        found.append(f"bank text shows the reference {ref}")
    return found


def shortlist(line, ledger, used, window_days=7):
    """Open entries with the same amount near the date, closest date first, with evidence."""
    near = [e for e in ledger if e["id"] not in used and e["amount"] == line["amount"]
            and abs((_day(e["date"]) - _day(line["date"])).days) <= window_days]
    near.sort(key=lambda e: abs((_day(e["date"]) - _day(line["date"])).days))
    return [{"entry": e, "evidence": evidence_for(line, e)} for e in near]


def separable(options):
    """False for a coin toss: two or more options and no single option has the most evidence."""
    if len(options) == 1:
        return True
    counts = sorted((len(o["evidence"]) for o in options), reverse=True)
    return counts[0] > 0 and counts[0] > counts[1]


def option_label(option):
    e = option["entry"]
    why = "; ".join(option["evidence"]) or "no evidence found"
    return f"{e['id']}: {e['date']} {e['text']} ({why})"


def read_answers(p, labels):
    """Check the decision model's percentages. Returns the dict or raises ValueError."""
    if not isinstance(p, dict) or set(p) != set(labels):
        raise ValueError("answers do not cover the options")
    if any(not isinstance(v, (int, float)) or v < 0 or v > 1 for v in p.values()):
        raise ValueError("a percentage is outside 0 to 1")
    if abs(sum(p.values()) - 1) > 0.02:
        raise ValueError("percentages do not add up to 1")
    return p


def match_line(line, options, decide, llm_pick, bar=0.70, skip_coin_tosses=True):
    """Tiers 2 to 4 for one line. Returns {"entry_id", "by", "p"}.

    decide(question, line, labels) -> {label: probability}, labels include NONE.
    llm_pick(question, line, labels) -> (label or None, "high" | "medium" | "low").
    """
    if not options:
        return {"entry_id": None, "by": "person", "p": None}
    if skip_coin_tosses and not separable(options):  # coin toss: no model guesses
        return {"entry_id": None, "by": "person", "p": None}
    labels = [option_label(o) for o in options]
    ids = {label: o["entry"]["id"] for label, o in zip(labels, options)}
    try:
        p = read_answers(decide(QUESTION, line, labels + [NONE]), labels + [NONE])
        best = max(p, key=p.get)
        if best != NONE and p[best] >= bar:
            return {"entry_id": ids[best], "by": "decision model", "p": p[best]}
    except Exception:
        pass                                         # decision model failed: ask the LLM
    try:
        pick, confidence = llm_pick(QUESTION, line, labels)
        if pick in ids and confidence == "high":
            return {"entry_id": ids[pick], "by": "LLM", "p": None}
    except Exception:
        pass
    return {"entry_id": None, "by": "person", "p": None}  # everything else is reviewed


def reconcile(bank, ledger, decide, llm_pick, bar=0.70, use_decider=True, use_llm=True,
              skip_coin_tosses=True):
    """Run every tier over a month. Largest amounts first. Returns {bank_id: result}."""
    used, results = set(), {}
    no_decider = lambda *a: (_ for _ in ()).throw(RuntimeError("off"))
    no_llm = lambda *a: (None, "low")
    for line in sorted(bank, key=lambda l: -abs(l["amount"])):
        e = rule_match(line, ledger, used)
        if e:
            used.add(e["id"])
            results[line["id"]] = {"entry_id": e["id"], "by": "rules", "p": None}
            continue
        options = shortlist(line, ledger, used)
        r = match_line(line, options, decide if use_decider else no_decider,
                       llm_pick if use_llm else no_llm, bar, skip_coin_tosses)
        if r["entry_id"]:
            used.add(r["entry_id"])
        results[line["id"]] = r
    return results


def score(results, truth):
    """Score against an answer key {bank_id: ledger_id or None}."""
    made = {b: r["entry_id"] for b, r in results.items() if r["entry_id"]}
    right = sum(1 for b, e in made.items() if truth.get(b) == e)
    true_pairs = sum(1 for e in truth.values() if e)
    by = {}
    for r in results.values():
        by[r["by"]] = by.get(r["by"], 0) + 1
    return {
        "matches": len(made),
        "wrong": len(made) - right,
        "found": right / true_pairs if true_pairs else 0.0,
        "for_person": by.get("person", 0),
        "by": by,
    }


def bar_check(picks, truth, bars=(0.5, 0.6, 0.7, 0.8, 0.9)):
    """picks: [(bank_id, ledger_id, probability)]. For each bar, how many picks stand and how many are wrong."""
    rows = []
    for bar in bars:
        kept = [(b, e) for b, e, p in picks if p >= bar]
        wrong = sum(1 for b, e in kept if truth.get(b) != e)
        rows.append({"bar": bar, "kept": len(kept), "wrong": wrong})
    return rows


def lowest_safe_bar(rows):
    """The lowest bar with no wrong picks, or None. Choose it on one batch, confirm it on a fresh one."""
    safe = [r for r in rows if r["wrong"] == 0 and r["kept"] > 0]
    return min(r["bar"] for r in safe) if safe else None
