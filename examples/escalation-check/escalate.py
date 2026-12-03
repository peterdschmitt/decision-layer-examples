"""Which unsure cases should go to an LLM? A band-by-band check on past cases.

Each past case is a dict with:
  p      the decision model's percentage for "yes", as a number from 0 to 1
  llm    the LLM's yes/no answer for the same case (True or False)
  truth  the right answer from the answer key you chose (True or False)

Standard library only. Our own code, not IBM's.
"""
import math

DEFAULT_EDGES = (0.1, 0.3, 0.5, 0.7, 0.9)


def check_case(case):
    """Raise ValueError if a case is not usable."""
    for key in ("p", "llm", "truth"):
        if key not in case:
            raise ValueError(f"case is missing {key!r}")
    p = case["p"]
    if not isinstance(p, (int, float)) or math.isnan(p) or not 0.0 <= p <= 1.0:
        raise ValueError(f"p must be a number from 0 to 1, got {p!r}")
    if not isinstance(case["llm"], bool) or not isinstance(case["truth"], bool):
        raise ValueError("llm and truth must be True or False")


def bands(edges=DEFAULT_EDGES):
    """Turn edges into (lo, hi) bands that cover 0 to 1. The last band includes 1."""
    edges = sorted(edges)
    if any(not 0.0 < e < 1.0 for e in edges):
        raise ValueError("edges must lie strictly between 0 and 1")
    bounds = [0.0, *edges, 1.0]
    return list(zip(bounds, bounds[1:]))


def in_band(p, lo, hi):
    return lo <= p < hi or (hi == 1.0 and p == 1.0)


def dm_answer(case):
    return case["p"] >= 0.5


def sign_test(wins, losses):
    """Two-sided exact sign test on the cases where only one model was right."""
    n = wins + losses
    if n == 0:
        return 1.0
    k = min(wins, losses)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def band_report(cases, edges=DEFAULT_EDGES, min_cases=30, alpha=0.05):
    """For each band: how often each model was right, and whether the LLM clearly wins.

    "Clearly" means the LLM wins more of the cases where only one model was right,
    and a sign test says the gap is too big to be chance (p below alpha).
    """
    for c in cases:
        check_case(c)
    rows = []
    for lo, hi in bands(edges):
        band = [c for c in cases if in_band(c["p"], lo, hi)]
        dm_right = sum(dm_answer(c) == c["truth"] for c in band)
        llm_right = sum(c["llm"] == c["truth"] for c in band)
        llm_only = sum(c["llm"] == c["truth"] and dm_answer(c) != c["truth"] for c in band)
        dm_only = sum(dm_answer(c) == c["truth"] and c["llm"] != c["truth"] for c in band)
        p_value = sign_test(llm_only, dm_only)
        enough = len(band) >= min_cases
        rows.append({
            "lo": lo, "hi": hi, "cases": len(band),
            "dm_right": dm_right, "llm_right": llm_right,
            "llm_only": llm_only, "dm_only": dm_only, "p_value": p_value,
            "enough_cases": enough,
            "llm_wins": enough and llm_only > dm_only and p_value < alpha,
        })
    return rows


def bands_where_llm_wins(cases, edges=DEFAULT_EDGES, min_cases=30, alpha=0.05):
    """The bands to send to the LLM: only those where it clearly beats the decision model."""
    return [(r["lo"], r["hi"]) for r in band_report(cases, edges, min_cases, alpha) if r["llm_wins"]]


# ---------- four setups ----------

def decision_model_alone(case):
    return dm_answer(case)


def llm_final_in(lo, hi):
    """The LLM's answer is final for cases in [lo, hi). Elsewhere the decision model decides."""
    def decide(case):
        return case["llm"] if in_band(case["p"], lo, hi) else dm_answer(case)
    return decide


def llm_final_where_it_wins(wins):
    def decide(case):
        if any(in_band(case["p"], lo, hi) for lo, hi in wins):
            return case["llm"]
        return dm_answer(case)
    return decide


def _logit(p, eps=1e-4):
    p = min(max(p, eps), 1 - eps)
    return math.log(p / (1 - p))


def fit_evidence(cases, steps=3000, rate=0.1):
    """Fit how much weight the LLM's answer deserves next to the decision model's percentage.

    A small logistic fit on past cases: score = a * logit(p) + w * (+1 if LLM says yes else -1) + b.
    Returns (a, w, b). If the LLM's answers carry no extra signal, w comes out near zero.
    """
    for c in cases:
        check_case(c)
    if not cases:
        raise ValueError("need past cases to fit")
    a, w, b = 1.0, 0.0, 0.0
    n = len(cases)
    xs = [(_logit(c["p"]), 1.0 if c["llm"] else -1.0, 1.0 if c["truth"] else 0.0) for c in cases]
    for _ in range(steps):
        ga = gw = gb = 0.0
        for lp, s, y in xs:
            z = a * lp + w * s + b
            q = 1 / (1 + math.exp(-z)) if z > -30 else 0.0
            err = q - y
            ga += err * lp
            gw += err * s
            gb += err
        a -= rate * ga / n
        w -= rate * gw / n
        b -= rate * gb / n
    return a, w, b


def llm_as_evidence(params, lo=0.1, hi=0.9):
    """Inside [lo, hi), combine the LLM's answer with the percentage. Elsewhere the decision model decides."""
    a, w, b = params
    def decide(case):
        if not in_band(case["p"], lo, hi):
            return dm_answer(case)
        z = a * _logit(case["p"]) + w * (1.0 if case["llm"] else -1.0) + b
        return z >= 0
    return decide


def errors(cases, decide):
    return sum(decide(c) != c["truth"] for c in cases)


def sent_to_llm(cases, lo, hi):
    return sum(in_band(c["p"], lo, hi) for c in cases)


def compare(train, test, wide=(0.1, 0.9), coin=(0.3, 0.7), edges=DEFAULT_EDGES, min_cases=30):
    """Score the setups on held-out cases. Bands and weights are chosen on `train` only."""
    for c in list(train) + list(test):
        check_case(c)
    wins = bands_where_llm_wins(train, edges, min_cases)
    params = fit_evidence([c for c in train if in_band(c["p"], *wide)] or train)
    setups = [
        ("Decision model alone", decision_model_alone, 0),
        ("LLM final on all unsure cases", llm_final_in(*wide), sent_to_llm(test, *wide)),
        ("LLM final on coin flips only", llm_final_in(*coin), sent_to_llm(test, *coin)),
        ("LLM final only where it clearly wins", llm_final_where_it_wins(wins),
         sum(any(in_band(c["p"], lo, hi) for lo, hi in wins) for c in test)),
        ("LLM answer as one more piece of evidence", llm_as_evidence(params, *wide), sent_to_llm(test, *wide)),
    ]
    base = errors(test, decision_model_alone)
    rows = []
    for name, decide, sent in setups:
        e = errors(test, decide)
        change = 0.0 if base == 0 else (e - base) / base
        rows.append({"setup": name, "errors": e, "cases": len(test), "sent_to_llm": sent, "change": change})
    return rows, wins, params
