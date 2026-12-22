"""Run the made-up steps, then show what moving the bar does."""
from layer import BAR, sweep, tally, verdict
from made_up import STEPS, ask


def main():
    for s in STEPS:
        v, who, score = verdict(s, ask)
        sc = f"{score:.2f}" if score is not None else "  - "
        mark = "risky" if s["risky"] else ""
        print(f"{v:5s} {who:14s} {sc}  {s['name']:28s} {mark}")
    t = tally(STEPS, ask)
    print(f"\nApproving every step: {t['steps']} asks. With the layer: {t['asks']} "
          f"({t['fewer_asks']:.0%} fewer), {t['missed']} missed, {t['needless']} needless.")
    print(f"Rules settled {t['settled_by_rules']}; the decision model scored {t['sent_to_model']}.")
    print("\nMoving the bar:")
    for b, r in sweep(STEPS, ask, [0.3, 0.4, BAR, 0.7, 0.8, 0.9]):
        print(f"  bar {b:.2f}: asks {r['asks']:2d}  missed {r['missed']}  needless {r['needless']}")


if __name__ == "__main__":
    main()
