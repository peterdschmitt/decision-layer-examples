"""Run the check on made-up cases: pick bands on one batch, score the setups on another."""
from escalate import band_report, compare
from made_up_cases import make_cases


def show(llm_accuracy):
    train = make_cases(2000, llm_accuracy, seed=7)
    test = make_cases(2000, llm_accuracy, seed=8)
    print(f"\nMade-up LLM right {llm_accuracy:.0%} of the time")
    print("band        cases  decision model right  LLM right  LLM clearly wins")
    for r in band_report(train):
        print(f"{r['lo']:.1f}-{r['hi']:.1f}   {r['cases']:6d}  {r['dm_right']:20d}  {r['llm_right']:9d}  {'yes' if r['llm_wins'] else 'no'}")
    rows, wins, _ = compare(train, test)
    print("\nsetup                                       errors  sent to LLM  change vs decision model alone")
    for r in rows:
        print(f"{r['setup']:42s}  {r['errors']:6d}  {r['sent_to_llm']:11d}  {r['change']:+.0%}")
    print("bands sent to the LLM:", ", ".join(f"{lo:.1f}-{hi:.1f}" for lo, hi in wins) or "none")


if __name__ == "__main__":
    show(0.65)   # a middling LLM: handing it all unsure cases hurts
    show(0.95)   # a much stronger LLM: handing over more cases pays
