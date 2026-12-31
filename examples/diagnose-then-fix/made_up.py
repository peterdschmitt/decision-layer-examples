"""Invented stand-ins. Every number here is made up."""
import random

from layer import FAULTS

PRICES = {"decision": 0.0002, "llm_diagnose": 0.004, "llm_fix": 0.006}
SECONDS = {"decision": 0.4, "llm_diagnose": 6.0, "llm_fix": 8.0}


class Meter:
    """Adds up made-up cost and time for one setup's calls."""

    def __init__(self):
        self.cost = 0.0
        self.secs = 0.0

    def add(self, kind):
        self.cost += PRICES[kind]
        self.secs += SECONDS[kind]

    def __call__(self):
        return self.cost, self.secs


def items(n=200, seed=7):
    rng = random.Random(seed)
    return [{"id": i, "truth": rng.choice(FAULTS[:-1]), "hard": rng.random() < 0.25} for i in range(n)]


def gather_clues(item):
    return ["hint:unclear" if item["hard"] else "hint:" + item["truth"]]


def _rng(item, clues, who):
    return random.Random(f"{item['id']}-{len(clues)}-{who}")


def make_decision_model(meter, accuracy=0.85):
    def decide(item, clues, faults):
        meter.add("decision")
        rng = _rng(item, clues, "dm")
        hit = rng.random() < (accuracy if not item["hard"] else accuracy / 2)
        return (item["truth"], 0.9) if hit else (rng.choice(faults), 0.4)
    return decide


def make_llm_diagnose(meter, accuracy=0.8):
    def decide(item, clues, faults):
        meter.add("llm_diagnose")
        rng = _rng(item, clues, "llm")
        hit = rng.random() < (accuracy if not item["hard"] else accuracy / 2)
        # The LLM answers in prose: no number for how sure it is.
        return (item["truth"], None) if hit else (rng.choice(faults), None)
    return decide


def make_write_fix(meter):
    def write_fix(item, clues, fault):
        meter.add("llm_fix")
        if fault is None:  # no fault named: the LLM fixes from the clues alone
            rng = random.Random(f"{item['id']}-{len(clues)}-fix")
            good = (not item["hard"]) and rng.random() < 0.6
            return {"id": item["id"], "fault_fixed": "from clues", "good": good}
        return {"id": item["id"], "fault_fixed": fault, "good": fault == item["truth"]}
    return write_fix


def passes(item, fix):
    if fix["good"]:
        return True, None
    return False, "error: still wrong after fixing " + fix["fault_fixed"]


def setups():
    split, both = Meter(), Meter()
    return {
        "split": (make_decision_model(split), make_write_fix(split), split),
        "llm_both": (make_llm_diagnose(both), make_write_fix(both), both),
    }
