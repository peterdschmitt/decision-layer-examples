"""Build each made-up request and show who handled it."""
from chain import build_report, tally
from made_up import REQUESTS, STEPS, ask_user, decide, llm_build, run


def main():
    for r in REQUESTS:
        how, result = build_report(r["text"], STEPS, decide, ask_user, llm_build, run)
        mark = "right" if result == r["answer"] else "WRONG"
        print(f"{how:15s} {mark:6s} {r['text']}")
    counts, right = tally(REQUESTS, STEPS, decide, ask_user, llm_build, run)
    print(f"\n{len(REQUESTS)} requests: {counts}, right {right}")


if __name__ == "__main__":
    main()
