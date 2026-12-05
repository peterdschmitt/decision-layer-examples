"""Investigate made-up sites two ways and score both against the answer key."""
from investigate import investigate, score
from made_up_sites import (Clock, StandInLLM, StandInTools, make_sites,
                           stand_in_decide, stand_in_llm_pick)


def run_all(picker):
    """picker is "pair" (a decision model picks) or "llm alone" (the LLM picks)."""
    sites, key = make_sites()
    results = {}
    for url in sites:
        clock = Clock()
        llm, tools = StandInLLM(sites, clock), StandInTools(sites, clock)
        if picker == "pair":
            decide = lambda q, o: stand_in_decide(q, o, clock)
        else:
            decide = lambda q, o: stand_in_llm_pick(q, o, clock)
        result = investigate(url, llm, decide, tools, limit_s=120, clock=clock)
        result["seconds"] = clock()
        results[url] = result
    return results, key


def main():
    sites, key = make_sites()
    scams = sum(v == "scam" for v in key.values())
    print(f"{len(sites)} made-up sites, {scams} scams by the answer key. Time limit 120 pretend seconds.\n")
    print("setup                               judged right   did not finish   median seconds")
    for name, picker in (("LLM plans, decision model picks", "pair"), ("LLM alone", "llm alone")):
        s = score(*run_all(picker))
        print(f"{name:35} {s['right']:>11.0%}   {s['unfinished']:>14d}   {s['median_s']:>14.0f}")
    results, _ = run_all("pair")
    print("\nThe pair's report on the first giveaway site:\n")
    print(results["giveaway-01.example"]["report"])


if __name__ == "__main__":
    main()
