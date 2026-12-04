"""A made-up trial and made-up patients, to show the arithmetic. Not real data, not the study's data.

Rules loosely modelled on a septic-shock trial. Notes say the same thing in different words,
the way real charts do, so keyword search misses some of them.
"""
import random

RULES = [
    "Age 18 years or older",
    "Septic shock",
    "Hypotension requiring vasopressor therapy",
    "Lactate above 2 mmol/L in the 24 hours before enrollment",
    "Exclude: comfort measures only",
    "Exclude: cardiac arrest during this admission",
]

# What a stand-in LLM writes from RULES: one narrow question per rule.
QUESTIONS = [
    {"text": "Is the patient 18 or older?", "kind": "include", "fact": "adult"},
    {"text": "Is the patient in septic shock?", "kind": "include", "fact": "shock"},
    {"text": "Is the patient getting drugs to raise blood pressure?", "kind": "include", "fact": "pressors"},
    {"text": "Was lactate above 2 in the last day?", "kind": "include", "fact": "lactate"},
    {"text": "Is care limited to comfort measures?", "kind": "exclude", "fact": "comfort"},
    {"text": "Did the patient have a cardiac arrest this admission?", "kind": "exclude", "fact": "arrest"},
]

# Ways a chart can say each fact. The first phrase uses the rule's own words.
PHRASES = {
    "adult": ["age 67 years", "67 y/o man", "elderly woman"],
    "shock": ["septic shock", "sepsis with refractory hypotension", "distributive shock from pneumonia"],
    "pressors": ["vasopressor therapy started", "started on norepinephrine", "levophed drip"],
    "lactate": ["lactate 4.1 mmol/L", "lactic acid 3.8", "lac 5.2 this morning"],
    "comfort": ["comfort measures only", "transitioned to hospice care", "CMO per family meeting"],
    "arrest": ["cardiac arrest with ROSC", "coded on day 2, ROSC after 8 min", "PEA arrest"],
}
FILLER = ["chest x-ray unremarkable", "tolerating diet", "family at bedside", "plan discussed with team",
          "septic workup sent", "blood pressure checked", "vasopressor not needed", "lactate pending"]


def make_patients(n=200, seed=11):
    rng = random.Random(seed)
    patients, key, facts = [], {}, {}
    for i in range(n):
        pid = f"P{i:03d}"
        has = {f: rng.random() < share for f, share in
               [("adult", 0.97), ("shock", 0.25), ("pressors", 0.3), ("lactate", 0.35), ("comfort", 0.08), ("arrest", 0.06)]}
        if has["shock"] and rng.random() < 0.6:
            has["pressors"] = has["lactate"] = True
        docs = []
        for f, present in has.items():
            if present:
                docs.append(rng.choice(PHRASES[f]))
        docs += rng.sample(FILLER, 3)
        rng.shuffle(docs)
        patients.append({"id": pid, "documents": docs})
        meets = all(has[f] for f in ("adult", "shock", "pressors", "lactate")) and not (has["comfort"] or has["arrest"])
        near = sum(has[f] for f in ("adult", "shock", "pressors", "lactate")) == 3 and not (has["comfort"] or has["arrest"])
        key[pid] = "eligible" if meets else "possibly" if near else "not"
        facts[pid] = has
    return patients, key


def stand_in_llm(rules):
    """Stands in for the LLM call that turns rules into questions."""
    return [{"text": q["text"], "kind": q["kind"]} for q in QUESTIONS]


def stand_in_decide(text, document, options):
    """Stands in for the decision model: it knows the different ways a chart says each fact."""
    fact = next(q["fact"] for q in QUESTIONS if q["text"] == text)
    phrases = PHRASES[fact]
    if any(ph in document for ph in phrases[:2]):
        return {"yes": 0.93, "no": 0.04, "not documented": 0.03}
    if phrases[2] in document:          # slang it is less sure about
        return {"yes": 0.55, "no": 0.15, "not documented": 0.30}
    return {"yes": 0.02, "no": 0.08, "not documented": 0.90}
