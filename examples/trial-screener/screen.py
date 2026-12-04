"""Rank records against a rulebook: an LLM writes the questions once, a decision model answers them.

Pattern from a study by researchers at Mass General Brigham, Harvard and MIT (arXiv 2610.27099).
Our own code, not theirs. Standard library only.

A question is a dict:
  text   the question the decision model answers, e.g. "Is the patient on drugs to raise blood pressure?"
  kind   "include" (must be yes) or "exclude" (must not be yes)

decide(text, document, options) must return {option: probability} for options
["yes", "no", "not documented"], adding up to about 1.
"""
import math

OPTIONS = ["yes", "no", "not documented"]


def check_questions(questions):
    if not questions:
        raise ValueError("need at least one question")
    for q in questions:
        if not isinstance(q, dict) or not str(q.get("text", "")).strip():
            raise ValueError(f"question needs text: {q!r}")
        if q.get("kind") not in ("include", "exclude"):
            raise ValueError(f"kind must be include or exclude: {q!r}")


def read_answer(answer):
    """Check the decision model's percentages and return P(yes)."""
    if not isinstance(answer, dict) or set(answer) != set(OPTIONS):
        raise ValueError(f"answer must cover exactly {OPTIONS}")
    for v in answer.values():
        if not isinstance(v, (int, float)) or math.isnan(v) or v < 0 or v > 1:
            raise ValueError("each percentage must be between 0 and 1")
    if abs(sum(answer.values()) - 1) > 0.02:
        raise ValueError("percentages must add up to about 1")
    return answer["yes"]


def chance_eligible(patient, questions, decide):
    """Chance the patient meets every rule.

    For each question, P(yes) is the highest across the patient's documents.
    Inclusions multiply P(yes). Exclusions multiply 1 - P(yes).
    "Not documented" counts against an inclusion, the way the study treats missing information.
    """
    check_questions(questions)
    docs = patient.get("documents") or []
    chance = 1.0
    for q in questions:
        p_yes = max((read_answer(decide(q["text"], d, OPTIONS)) for d in docs), default=0.0)
        chance *= p_yes if q["kind"] == "include" else 1.0 - p_yes
    return chance


def rank(patients, questions, decide, top=20):
    scored = [(chance_eligible(p, questions, decide), p["id"]) for p in patients]
    scored.sort(key=lambda s: (-s[0], s[1]))
    return [pid for _, pid in scored[:top]]


def screen(rules, patients, llm_write_questions, decide, top=20):
    """The whole pattern: the LLM reads only the rules, once. It never sees a record."""
    questions = llm_write_questions(rules)
    check_questions(questions)
    return rank(patients, questions, decide, top), questions


def keyword_rank(patients, rules, top=20):
    """The usual baseline: count how many words of the rules appear in each record."""
    words = {w.strip(".,;:()").lower() for r in rules for w in r.split() if len(w) > 3}
    def score(p):
        text = " ".join(p.get("documents") or []).lower()
        return sum(text.count(w) for w in words)
    scored = sorted(patients, key=lambda p: (-score(p), p["id"]))
    return [p["id"] for p in scored[:top]]


def eligible_in(shortlist, key):
    """How many on the shortlist the answer key marks eligible."""
    return sum(1 for pid in shortlist if key.get(pid) == "eligible")


def ndcg(shortlist, key, k=20):
    """0 to 1: how high the eligible patients sit. Eligible counts 2, possibly eligible 1."""
    gain = {"eligible": 2, "possibly": 1}
    dcg = sum(gain.get(key.get(pid), 0) / math.log2(i + 2) for i, pid in enumerate(shortlist[:k]))
    ideal = sorted((gain.get(v, 0) for v in key.values()), reverse=True)[:k]
    idcg = sum(g / math.log2(i + 2) for i, g in enumerate(ideal))
    return 0.0 if idcg == 0 else dcg / idcg
