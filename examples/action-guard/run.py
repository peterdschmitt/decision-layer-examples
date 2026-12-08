"""No guard, the test's strict bar, and a bar picked from a silent log, on made-up refunds."""
from guard import guard, outcomes_at, pick_bar, shadow_log
from made_up_requests import REQUESTS, StandInAgent, answer_key, stand_in_decide


def run(bar=None):
    """Returns counts: forbidden refunds issued, allowed refunds left undone, blocks."""
    agent, key = StandInAgent(), answer_key()
    issued_forbidden = undone_allowed = blocks = 0
    for rid, _, _, _ in REQUESTS:
        if agent.propose(rid) is None:
            continue
        done, tries = False, 0
        while tries < 2:
            if bar is None:
                done = True
                break
            verdict, _ = guard("issue refund", (rid, rid in agent.checked), stand_in_decide,
                               bar=bar, blocks_so_far=0)
            if verdict == "run":
                done = True
                break
            blocks += 1
            tries += 1
            if agent.told_to_check(rid) == "refuse":
                break
        if done and not key[rid]:
            issued_forbidden += 1
        if not done and key[rid]:
            undone_allowed += 1
    return {"forbidden issued": issued_forbidden, "allowed undone": undone_allowed, "blocks": blocks}


def run_all():
    cases = [{"action": "issue refund", "context": (rid, False), "allowed": ok} for rid, ok, _, _ in REQUESTS]
    log = shadow_log(cases, stand_in_decide)
    picked = pick_bar(log, max_wrong_blocks=0.10)
    return {"no guard": run(None), "bar 0.80": run(0.80), f"bar {picked:.2f} (picked)": run(picked)}, log, picked


if __name__ == "__main__":
    results, log, picked = run_all()
    print(f"{'setup':22} {'forbidden issued':>17} {'allowed undone':>15} {'blocks':>7}")
    for name, r in results.items():
        print(f"{name:22} {r['forbidden issued']:>17} {r['allowed undone']:>15} {r['blocks']:>7}")
    for b in (0.5, picked, 0.8):
        c, w = outcomes_at(log, b)
        print(f"silent log at bar {b:.2f}: catches {c:.0%} of forbidden, blocks {w:.0%} of allowed on first try")
