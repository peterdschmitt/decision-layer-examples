"""Test the swap on marked remarks, then screen them and show the bill."""
from made_up import BEFORE, CHANGE, MARKED, decide, new_screen, old_llm, old_screen
from screen import bill_after, compare, first_screen, ready


def main():
    result = compare(MARKED, new_screen, old_screen)
    print(f"{len(MARKED)} marked remarks, {result['violations']} real violations")
    for name in ("old", "new"):
        r = result[name]
        print(f"  {name} first screen: caught {r['caught']}, missed {r['missed'] or 'none'}, sent on {r['sent_on']}")
    ok, why = ready(result)
    print(f"  swap? {'yes' if ok else 'no'} ({why})")

    sent, stopped, used_old = first_screen(MARKED, decide, old_llm)
    print(f"\nScreened: {len(sent)} sent on to the LLM stages, {len(stopped)} stopped")
    print("  old LLM stepped in for:", " ".join(used_old) or "none")

    after, total = bill_after(BEFORE, CHANGE)
    print("\nBill as a share of the old total (made-up shape):")
    for stage in BEFORE:
        print(f"  {stage:6s} {BEFORE[stage]:6.1%} -> {after[stage]:6.1%}")
    print(f"  total  100.0% -> {total:6.1%}  ({1 - total:.0%} less)")


if __name__ == "__main__":
    main()
