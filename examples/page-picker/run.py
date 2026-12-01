"""Pick pages for each caller question two ways and score both against the answer key.

    python3 run.py

Offline only. The search and the decision model are stand-ins you replace with your own calls:
decide(question, caller_words, labels) -> {label: probability}, where labels end with "none of these".
"""

import pick as pk
from websites import PAGES, QUESTIONS, KEY


def stand_in_search(caller_words, pages):
    """Stand-in search: rank pages by words shared with the full page text. Long pages win often."""
    q = pk.words(caller_words)
    return sorted(pages, key=lambda p: -len(q & pk.words(p["title"] + " " + p["text"])))


def search_hand_over(caller_words, pages, cut_off=1):
    """Today's way: hand the top two search results to the LLM if they share enough words."""
    q = pk.words(caller_words)
    ranked = [p for p in stand_in_search(caller_words, pages) if len(q & pk.words(p["title"] + " " + p["text"])) >= cut_off]
    return [p["id"] for p in ranked[:2]]


def stand_in_decide(question, caller_words, labels):
    """Stand-in decision model: favours the description sharing the most words, says none when nothing fits."""
    q = pk.words(caller_words)
    options = [l for l in labels if l != pk.NONE]
    overlap = [len(q & pk.words(l)) for l in options]
    best = max(overlap)
    if best < 2:
        rest = 0.2 / len(options)
        return {l: (0.8 if l == pk.NONE else rest) for l in labels}
    top = options[overlap.index(best)]
    rest = 0.2 / (len(labels) - 1)
    return {l: (0.8 if l == top else rest) for l in labels}


def stand_in_llm(caller_words, pages):
    return f"(LLM reply written from: {', '.join(p['title'] for p in pages)})"


def main():
    by_search = {q: search_hand_over(text, PAGES) for q, text in QUESTIONS.items()}
    gaps, by_decider = [], {}
    for q, text in QUESTIONS.items():
        by_decider[q] = pk.answer_call(text, PAGES, stand_in_decide, stand_in_llm, gaps)["pages"]

    print(f"{'setup':34} {'right first':>11} {'wrong page':>10} {'none caught':>11}")
    for name, handed in [("Search hands over its top two", by_search), ("Decision model picks", by_decider)]:
        s = pk.score(handed, KEY)
        print(f"{name:34} {s['right_first']:>5} of {s['answerable']:<3} {s['wrong_page']:>4} of {s['questions']:<3}"
              f" {s['caught']:>5} of {s['unanswerable']}")

    print("\nquestion  search            decision model")
    for q in QUESTIONS:
        print(f"{q:9} {', '.join(by_search[q]) or 'pass on':17} {', '.join(by_decider[q]) or 'pass on'}")
    print("\nGaps for the owner:")
    for g in gaps:
        print(" -", g)


if __name__ == "__main__":
    main()
