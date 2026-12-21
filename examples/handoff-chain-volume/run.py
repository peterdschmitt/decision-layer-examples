"""Run the made-up conversations, then the volume check with example inputs."""
from chain import break_even_volume, monthly_cost, pick_desk, tally
from made_up import CONVOS, decide, llm_pick, rules

# Example inputs only. Put in your own prices.
SERVER_PER_MONTH = 600.0
LLM_PER_CALL = 0.001


def main():
    for c in CONVOS:
        desk, how = pick_desk(c["text"], rules, decide, llm_pick)
        mark = "right" if desk == c["desk"] else "WRONG"
        print(f"{how:15s} {mark:6s} {desk:13s} {c['text']}")
    who, right = tally(CONVOS, rules, decide, llm_pick)
    share = who["llm"] / len(CONVOS)
    print(f"\n{len(CONVOS)} conversations: {who}, right {right}")
    be = break_even_volume(SERVER_PER_MONTH, LLM_PER_CALL, share)
    print(f"Share sent to the LLM: {share:.0%}. Break-even: {be:,} a month with these example prices.")
    for vol in (1_000, be, 2_000_000):
        dm, llm = monthly_cost(vol, SERVER_PER_MONTH, LLM_PER_CALL, share)
        print(f"  {vol:>9,} a month: chain {dm:10.2f}  LLM only {llm:10.2f}")


if __name__ == "__main__":
    main()
