from layer import run_day, claims_changed, share_backed
from made_up import stories, jev, decider, llm_rewrite

if __name__ == "__main__":
    day = stories()
    result = run_day(day, jev, decider, llm_rewrite)
    for outcome, n in result["counts"].items():
        print(f"{outcome}: {n} of {len(day)}")
    pairs = result["pairs"]
    originals = [o for o, _ in pairs]
    rewrites = [r for _, r in pairs]
    print(f"rewrites backed by sources: {share_backed(rewrites):.0%} (originals {share_backed(originals):.0%})")
    print("rewrites that changed the claims:", sum(claims_changed(o, r) for o, r in pairs), "of", len(pairs))
    print(f"all stories backed, before: {share_backed(day):.0%}, after: {share_backed(result['published']):.0%}")
    print("Before you switch it on, have people read a sample of these pairs.")
