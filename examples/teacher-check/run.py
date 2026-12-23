"""Compare teaching from the LLM with teaching from outcomes."""
from layer import (DecisionModel, judge, teach_from_llm, teach_from_outcomes,
                   wobble, agreement, shadow_report)
from made_up import log_types, wavering_llm


def simulate(teach, rounds=6):
    types, truth = log_types()
    llm = wavering_llm(truth)
    model = DecisionModel()
    who = {"decision model": 0, "llm": 0}
    for _ in range(rounds):
        pending = {}
        for t in types:
            _, by = judge(t, model, llm, pending)
            who[by] += 1
        if teach == "llm":
            teach_from_llm(pending, model)
        else:
            teach_from_outcomes(pending, lambda t: truth[t], model)
    return model, types, truth, llm, who


if __name__ == "__main__":
    for teach in ("llm", "outcomes"):
        model, types, truth, llm, who = simulate(teach)
        print(f"Taught from {teach}:")
        print(f"  calls decided by decision model / llm: {who['decision model']} / {who['llm']}")
        print(f"  decision model agrees with the truth: {agreement(model, truth, types):.0%}")
        print(f"  shadow report: {shadow_report(model, truth, types)}")
    _, types, truth, llm, _ = simulate("outcomes", rounds=0)
    print(f"LLM wobble when asked twice: {wobble(llm, types):.0%}")
