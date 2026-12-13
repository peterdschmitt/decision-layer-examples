"""Compare three ways to run the made-up requests. Expected, not measured."""

from agent_loop import run_agent, cost, shortest_path
from made_up import (REQUESTS, PRICES, SMALL_LLM_PRICES, strong_llm_choose,
                     small_llm_choose, decision_model, write)


def compare(cap=80, bar=0.80):
    setups = {
        "LLM decides everything": (None, strong_llm_choose, PRICES),
        "Small LLM decides": (None, small_llm_choose, SMALL_LLM_PRICES),
        "Decision model decides": (decision_model, strong_llm_choose, PRICES),
    }
    out = {}
    for label, (decide, choose, prices) in setups.items():
        runs = [run_agent(r, decide, write, choose, bar=bar, cap=cap) for r in REQUESTS]
        out[label] = {
            "cost": sum(cost(r, prices) for r in runs),
            "requests": sum(r.requests() for r in runs),
            "shortest": sum(shortest_path(r) for r in runs),
            "llm_picks": sum(r.calls["llm_choose"] for r in runs),
            "runs": len(runs),
        }
    return out


if __name__ == "__main__":
    res = compare()
    base = res["LLM decides everything"]["cost"]
    print(f"{'Setup':26} {'cost vs LLM alone':>18} {'requests':>9} {'shortest path':>14} {'LLM picks':>10}")
    for label, r in res.items():
        change = (r["cost"] - base) / base * 100
        print(f"{label:26} {change:+17.0f}% {r['requests']:9d} {r['shortest']:>7d} of {r['runs']:<4d} {r['llm_picks']:10d}")
    print("\nMade-up data and relative prices. Expected, not measured.")
