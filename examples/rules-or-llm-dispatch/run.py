"""Compare rules alone, the LLM alone, and the coupled setup on the made-up pages."""
from dispatch import cost_ratio, extract, run_all, score
from made_up import FIELDS, PAGES, llm, rate, rules


def main():
    rules_only = round(sum(score(rules(p, FIELDS), p["truth"]) for p in PAGES) / len(PAGES))
    llm_only = round(sum(score(llm(p, FIELDS), p["truth"]) for p in PAGES) / len(PAGES))
    coupled = run_all(PAGES, FIELDS, rules, rate, llm)
    print(f"rules alone: {rules_only} | LLM alone: {llm_only} | coupled: {coupled['score']}")
    print(f"pages sent to the LLM: {coupled['llm_pages']} of {len(PAGES)}")
    print(f"coupled cost vs LLM on every page: {cost_ratio(coupled['llm_pages'], len(PAGES)):.0%} (made-up prices)")
    for p in PAGES:
        _, path, rating = extract(p, FIELDS, rules, rate, llm)
        print(f"  {p['id']} shop {p['shop']}: rated {rating:8s} -> {path}")


if __name__ == "__main__":
    main()
