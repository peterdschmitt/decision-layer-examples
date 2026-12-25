from layer import first_call, compare, judge_disagreements
from made_up import messages, decide, llm_router

if __name__ == "__main__":
    msgs = messages()
    report = compare(msgs, decide, llm_router)
    for k, v in report.items():
        if k != "disagreements":
            print(f"{k}: {v:.2f}" if isinstance(v, float) else f"{k}: {v}")
    truth = {m["text"]: m["path"] for m in msgs}
    print("who was right in the disagreements:", judge_disagreements(report["disagreements"], truth))
    who = [first_call(m, decide, llm_router)[1] for m in msgs]
    print("first call made by the decision model:", who.count("decision model"), "of", len(who))
