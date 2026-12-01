"""Let a decision model pick which pages an LLM answers from, with "none of these" as an option.

The LLM still does all the talking. It only ever sees the page or two the decision model picked.
When the decision model says "none of these", or fails, no page is handed over and the question
is passed on to the business and logged as a gap.
"""

import re

QUESTION = "Which of these pages answers what the caller just said?"
NONE = "none of these"
MAX_OPTIONS = 255  # options allowed in one choice question, "none of these" included


def describe(page):
    """The option the decision model reads: title, path and a short summary of what the page covers."""
    return f"{page['title']}, {page['path']}: {page['summary']}"


def read_answers(p, labels):
    """Check the decision model's percentages. Raise ValueError if they make no sense."""
    if not isinstance(p, dict) or set(p) != set(labels):
        raise ValueError("percentages must cover every option and nothing else")
    if any(not isinstance(v, (int, float)) or v < 0 or v > 1 for v in p.values()):
        raise ValueError("each percentage must be between 0 and 1")
    if abs(sum(p.values()) - 1) > 0.02:
        raise ValueError("percentages must add up to about 1")
    return p


def words(text):
    return {w for w in re.findall(r"[a-z]+", text.lower()) if len(w) >= 4}


def shortlist(caller_words, pages, rank, size):
    """For very large sites: let search narrow the list before the decision model picks."""
    return rank(caller_words, pages)[:size]


def pick_pages(caller_words, pages, decide, hand_over=2, rank=None, shortlist_size=40):
    """Return (pages to hand the LLM, action, percentages). Action is "answer" or "pass on"."""
    if len(pages) >= MAX_OPTIONS:
        if rank is None:
            raise ValueError("too many pages for one question: pass a search to shortlist them")
        pages = shortlist(caller_words, pages, rank, min(shortlist_size, MAX_OPTIONS - 1))
    labels = [describe(p) for p in pages] + [NONE]
    if len(set(labels)) != len(labels):
        raise ValueError("two pages have the same description: make each one say what is different")
    try:
        p = read_answers(decide(QUESTION, caller_words, labels), labels)
    except Exception:
        return [], "pass on", None  # decision model down or nonsense: never hand over a guess
    order = sorted(range(len(labels)), key=lambda i: p[labels[i]], reverse=True)
    if labels[order[0]] == NONE:
        return [], "pass on", p  # not on the website: a gap for the owner
    picked = [pages[i] for i in order[:hand_over] if labels[i] != NONE]
    return picked, "answer", p


def answer_call(caller_words, pages, decide, llm_answer, gaps, **kw):
    """One lookup on a call. The LLM answers from the picked pages, or the question is passed on."""
    picked, action, p = pick_pages(caller_words, pages, decide, **kw)
    if action == "answer":
        return {"action": "answer", "pages": [x["id"] for x in picked], "reply": llm_answer(caller_words, picked)}
    gaps.append(caller_words)
    return {"action": "pass on", "pages": [], "reply": "I don't have that to hand. I'll pass your question on."}


def score(handed, key):
    """Score picks against an answer key.

    handed: {question id: [page ids handed over, in order]} with [] for "pass on".
    key: {question id: set of page ids that answer it}, with an empty set when the site can't answer.
    """
    answerable = [q for q in key if key[q]]
    unanswerable = [q for q in key if not key[q]]
    right_first = sum(1 for q in answerable if handed[q] and handed[q][0] in key[q])
    wrong_page = sum(1 for q in key if handed[q] and not set(handed[q][:2]) & key[q])
    caught = sum(1 for q in unanswerable if not handed[q])
    return {
        "right_first": right_first, "answerable": len(answerable),
        "wrong_page": wrong_page, "questions": len(key),
        "caught": caught, "unanswerable": len(unanswerable),
    }
