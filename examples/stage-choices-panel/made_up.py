"""Made-up cases and stand-in models. No real patients, no real data."""
from stages import Stage

STAGES = [
    Stage("department", "Which department?", ["cardiology", "neurology", "orthopedics"]),
    Stage("tests", "Which test first?", ["ECG", "MRI", "X-ray"]),
    Stage("report", "Write the imaging report."),
    Stage("treatment", "Which treatment?", ["medication", "surgery", "physical therapy"]),
]

# Each case: facts the stand-in decision model reads, and the marked answers.
CASES = [
    {"id": "A", "facts": {"symptom": "chest pain"},
     "answer": {"department": "cardiology", "tests": "ECG", "treatment": "medication"}},
    {"id": "B", "facts": {"symptom": "numb arm"},
     "answer": {"department": "neurology", "tests": "MRI", "treatment": "medication"}},
    {"id": "C", "facts": {"symptom": "knee injury"},
     "answer": {"department": "orthopedics", "tests": "X-ray", "treatment": "physical therapy"}},
    {"id": "D", "facts": {"symptom": "dizzy spells"},          # decision model unsure
     "answer": {"department": "neurology", "tests": "MRI", "treatment": "medication"}},
    {"id": "E", "facts": {"symptom": "garbled notes"},         # never ready to move on
     "answer": {"department": "cardiology", "tests": "ECG", "treatment": "medication"}},
]

KNOWN = {
    "chest pain": {"department": "cardiology", "tests": "ECG", "treatment": "medication"},
    "numb arm": {"department": "neurology", "tests": "MRI", "treatment": "medication"},
    "knee injury": {"department": "orthopedics", "tests": "X-ray", "treatment": "physical therapy"},
}
PANEL = {"dizzy spells": {"department": "neurology", "tests": "MRI", "treatment": "medication"},
         "garbled notes": {"department": "cardiology", "tests": "ECG", "treatment": "medication"}}


def decide(case, question, options):
    """Stand-in decision model: options ranked best first with a percentage."""
    symptom = case["symptom"]
    if question.startswith("Move on"):
        return [("no", 0.80), ("yes", 0.20)] if symptom == "garbled notes" else [("yes", 0.95), ("no", 0.05)]
    stage = {"Which department?": "department", "Which test first?": "tests",
             "Which treatment?": "treatment"}[question]
    if symptom in KNOWN:
        best = KNOWN[symptom][stage]
        return [(best, 0.92)] + [(o, 0.04) for o in options if o != best]
    return [(options[0], 0.40)] + [(o, 0.30) for o in options[1:]]


def llm_panel(case, stage):
    return PANEL[case["symptom"]][stage.name]


def llm_write(case, stage):
    return f"Imaging report for {case['symptom']}"
