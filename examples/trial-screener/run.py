"""Shortlist made-up patients for a made-up trial, two ways, and score both against the answer key."""
from screen import eligible_in, keyword_rank, ndcg, screen
from made_up_trial import RULES, make_patients, stand_in_decide, stand_in_llm


def main():
    patients, key = make_patients()
    pair, questions = screen(RULES, patients, stand_in_llm, stand_in_decide, top=20)
    kw = keyword_rank(patients, RULES, top=20)
    total = sum(v == "eligible" for v in key.values())
    print(f"{len(patients)} made-up patients, {total} eligible by the answer key")
    print(f"The LLM wrote {len(questions)} questions from {len(RULES)} rules, once. It read no records.\n")
    print("method                          eligible in shortlist of 20   ranking score (0-1)")
    print(f"LLM questions + decision model  {eligible_in(pair, key):26d}   {ndcg(pair, key):.2f}")
    print(f"Keyword search                  {eligible_in(kw, key):26d}   {ndcg(kw, key):.2f}")


if __name__ == "__main__":
    main()
