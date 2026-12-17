"""Test two decisions on past work, then plan the takes of one made-up recording."""
from made_up import CUTAWAY, CUTAWAY_PAST, PARTS, TAKES_PAST, decide, llm_decide
from takes import GROUPS, coverage_table, plan_takes, ready


def show(name, labelled, groups):
    print(f"\n{name}: test on {len(labelled)} past items")
    for r in coverage_table(labelled, decide, groups=groups):
        acc = "-" if r["accuracy"] is None else f"{r['accuracy']:.0%}"
        print(f"  bar {r['bar']:.2f}: settles {r['settled']}/{r['of']}, right on {acc}")
    ok, why = ready(labelled, decide, bar=0.70, groups=groups)
    print(f"  hand it over at bar 0.70? {'yes' if ok else 'no'} ({why})")


def main():
    show("Keep or cut takes", TAKES_PAST, GROUPS)
    show("Cut away to other footage", CUTAWAY_PAST, CUTAWAY)
    keep, cut, unsure = plan_takes(PARTS, decide, llm_decide, bar=0.70)
    print(f"\nOne recording, {len(PARTS)} parts: the LLM read {len(unsure)} of them")
    print("  keep:", " ".join(p["id"] for p in keep))
    print("  cut: ", " ".join(p["id"] for p in cut))
    wrong = [p["id"] for p in keep if p["truth"] != "keeper"] + [p["id"] for p in cut if p["truth"] == "keeper"]
    print("  wrong calls:", " ".join(wrong) or "none")


if __name__ == "__main__":
    main()
