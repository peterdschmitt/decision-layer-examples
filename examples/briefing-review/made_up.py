"""Made-up stories, two stand-in decision models and a stand-in LLM rewriter."""
import random

TOPICS = ["rates", "chips", "storms", "elections", "a merger", "a recall", "a court ruling"]


def stories(n=120, seed=3):
    rng = random.Random(seed)
    out = []
    for i in range(n):
        claims = [{"text": f"claim {i}.{k} about {rng.choice(TOPICS)}",
                   "supported": rng.random() > 0.08} for k in range(rng.randint(2, 4))]
        sources = [{"id": f"s{i}.{k}", "fits": rng.random() > 0.06} for k in range(rng.randint(1, 3))]
        out.append({"id": i, "version": 0, "claims": claims, "sources": sources})
    return out


def _truth(question, story):
    if question == "claim_not_supported":
        return any(not c["supported"] for c in story["claims"])
    return any(not s["fits"] for s in story["sources"])


def _judge(question, story, seed, miss, false_alarm):
    rng = random.Random(f"{seed}-{question}-{story['id']}-{story['version']}")
    if _truth(question, story):
        return rng.uniform(0.3, 0.7) if rng.random() < miss else rng.uniform(0.82, 0.99)
    return rng.uniform(0.81, 0.95) if rng.random() < false_alarm else rng.uniform(0.01, 0.4)


def jev(question, story):
    return _judge(question, story, seed=11, miss=0.15, false_alarm=0.03)


def decider(question, story):
    return _judge(question, story, seed=23, miss=0.2, false_alarm=0.05)


def llm_rewrite(story, found, seed=31):
    """Fixes most problems, sometimes fails, and often adds a new claim."""
    rng = random.Random(f"{seed}-{story['id']}")
    if rng.random() < 0.1:
        return None
    claims = [dict(c) for c in story["claims"]]
    sources = [dict(s) for s in story["sources"]]
    if "claim_not_supported" in found:
        claims = [c for c in claims if c["supported"] or rng.random() < 0.1]
    if "source_does_not_fit" in found:
        sources = [s for s in sources if s["fits"]] or sources[:1]
    if rng.random() < 0.7:
        claims.append({"text": f"new claim in story {story['id']}", "supported": rng.random() > 0.15})
    return {"id": story["id"], "version": story["version"] + 1, "claims": claims, "sources": sources}
