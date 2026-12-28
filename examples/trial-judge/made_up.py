"""Made-up people and programs, plus stand-in LLM, search and judges with made-up costs."""
import random

CONDITIONS = ["asthma", "diabetes", "arthritis", "migraine", "anaemia", "eczema"]


def programs(n=200, seed=1):
    rng = random.Random(seed)
    return [{"id": f"p{i}", "condition": rng.choice(CONDITIONS),
             "min_age": rng.choice([18, 18, 30, 50]), "max_age": rng.choice([65, 80, 99])} for i in range(n)]


def people(n=30, seed=2):
    rng = random.Random(seed)
    out = []
    for i in range(n):
        cond, age = rng.choice(CONDITIONS), rng.randint(18, 90)
        out.append({"id": i, "condition": cond, "age": age,
                    "note": f"Patient, {age}, long history of {cond}. Lives alone. Prefers mornings."})
    return out


PROGRAMS = programs()


def truth_for(person):
    t = {}
    for p in PROGRAMS:
        if p["condition"] != person["condition"]:
            t[p["id"]] = "not_relevant"
        elif p["min_age"] <= person["age"] <= p["max_age"]:
            t[p["id"]] = "eligible"
        else:
            t[p["id"]] = "excluded"
    return t


def llm_terms(note):
    """Stand-in LLM: pull the condition out of the note."""
    return [c for c in CONDITIONS if c in note] or ["unknown"]


def search(terms):
    """Stand-in search: matching programs first, then a few others."""
    hits = [p for p in PROGRAMS if p["condition"] in terms]
    rest = [p for p in PROGRAMS if p["condition"] not in terms]
    return hits[:15] + rest[:10]


def _age(note):
    return int(note.split(",")[1])


def make_judge(noise, seed):
    """A judge that knows the rules but is sometimes unsure."""
    def decide(note, opt):
        rng = random.Random(f"{seed}-{note}-{opt['id']}")
        age, cond = _age(note), llm_terms(note)[0]
        right = ("not_relevant" if opt["condition"] != cond else
                 "eligible" if opt["min_age"] <= age <= opt["max_age"] else "excluded")
        top = max(0.34, 1 - noise * rng.random())
        p = {a: (1 - top) / 2 for a in ("eligible", "excluded", "not_relevant")}
        p[right] = top
        return p
    return decide


decision_model = make_judge(noise=0.5, seed="dm")
llm_judge = make_judge(noise=0.45, seed="llm")
