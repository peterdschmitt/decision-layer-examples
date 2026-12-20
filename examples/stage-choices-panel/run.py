"""Run the made-up cases and show who made each choice."""
from made_up import CASES, STAGES, decide, llm_panel, llm_write
from stages import Counter, run_case, tally


def main():
    for c in CASES:
        work, count = dict(c["facts"]), Counter()
        outcome, path = run_case(work, STAGES, decide, llm_panel, llm_write, count)
        hows = ", ".join(f"{name}:{how}" for name, how in path)
        print(f"case {c['id']} {outcome:9s} LLM calls {count.llm:2d}  {hows}")
    t = tally(CASES, STAGES, decide, llm_panel, llm_write)
    print(f"\n{len(CASES)} cases: {t['outcomes']}, right {t['right']}")
    print(f"LLM calls {t['llm_calls']} vs {t['llm_only_calls']} for the all-LLM workflow; "
          f"decision-model calls {t['decision_calls']} (count their cost too)")


if __name__ == "__main__":
    main()
