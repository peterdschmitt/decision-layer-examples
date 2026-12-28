from layer import compare
from made_up import people, llm_terms, search, truth_for, decision_model, llm_judge

if __name__ == "__main__":
    folks = people()
    truth = {p["id"]: truth_for(p) for p in folks}
    judges = {"LLM judge": (llm_judge, 0.0002, 2.4), "decision model": (decision_model, 0.00004, 0.11)}
    res = compare(folks, llm_terms, search, judges, truth)
    for name, r in res.items():
        print(f"{name}: {r['eligible_in_top']:.0%} of top 10 eligible, "
              f"cost {r['cost_per_person']:.4f}, {r['seconds_per_person']:.1f} s per person (made-up prices)")
    a, b = res["LLM judge"], res["decision model"]
    print(f"decision model judging cost: {1 - b['cost_per_person'] / a['cost_per_person']:.0%} lower (made up)")
