# Let a decision model pick the page an LLM answers from

**Area:** any LLM that answers customers from your own pages, documents or records: a phone receptionist, a support chat, a help desk. **Model:** a decision model picks which page or two the LLM may read, or "none of these". The LLM does all the talking. **Status:** checked offline with a small made-up website. Model calls not yet run by us (expected, not measured).

The pattern follows a test published by Sayora, an AI phone receptionist for small businesses, on its blog on Oct. 12, 2026 ([Jev handed our LLM the wrong page a tenth as often as our embeddings](https://sayora.ai/many-hands/jev-vs-embeddings/)). This is our own code, not Sayora's. Decision Layer is independent and is not affiliated with Sayora or TypeSafe.

## In plain words

**The problem.** An LLM answers from whatever page it is handed. If search hands it a long guide instead of the business's own page, it may build an answer from the guide. Nothing on the call shows that.

**What the decision model decides.** For each caller question, it answers one question: "Which of these pages answers what the caller just said?" The options are a short description of every page, plus "none of these". It returns a percentage for each option and never writes a word.

**What happens next.** The top page or two go to the LLM, which answers the caller from those pages only. If "none of these" comes first, no page is handed over. The question is passed on to the business and logged as a gap the owner can fill.

**When something fails.** If the decision model is down, or returns percentages that make no sense, no page is handed over and the question is passed on. A failure never hands the LLM a guess.

**Big sites.** One choice question takes up to 255 options. For bigger sites, your search makes a shortlist first (40 pages by default) and the decision model picks from that.

**The descriptions do the work.** The decision model knows only what each description says. In the made-up site, the installation page mentions water softeners in its text but not in its summary, so the softener question is passed on. Name the things customers actually ask about.

## What to expect

Expected, not measured. On the made-up site in `websites.py` (7 pages, 7 questions, 2 of them not answerable from the site), the stand-ins in `run.py` give:

| setup | right page first | wrong page handed over | "not on the website" caught |
| --- | --- | --- | --- |
| Search hands over its top two | 4 of 5 | 2 of 7 | 0 of 2 |
| Decision model picks | 4 of 5 | 0 of 7 | 2 of 2 |

The search puts the blog guide first on the leak complaint, and hands over pages for both questions the site can't answer. These numbers come from data we wrote ourselves to show the arithmetic. They say nothing about how any model performs. Score your own setup on questions with known answers, including questions your pages can't answer.

## For builders

Python 3.10 or newer, standard library only, no key needed.

```bash
python3 -m unittest test_pick   # 27 offline tests, from this folder
python3 run.py                  # both setups on the made-up site, plus the gaps for the owner
```

To go live, replace `stand_in_decide` in `run.py` with your own call, and `stand_in_search` with your search if you have big sites:

- `decide(question, caller_words, labels) -> {label: probability}`, where `labels` ends with `"none of these"`. The percentages must cover every label and add up to about 1.
- `rank(caller_words, pages) -> pages`, best first, used only to shortlist big sites.
- `llm_answer(caller_words, pages) -> reply`, your LLM, given only the picked pages.

Keys, if your models need them, are read from your environment by your own code. Nothing here prints or logs them.

### How to test it

1. Write questions the way your customers ask them, from your own pages. Include questions your pages can't answer.
2. Mark which pages answer each one. An empty set means none do.
3. Run each setup and count with `score`: right page first, wrong pages handed over, and unanswerable questions caught.
4. Read every wrong page. If the description left out what the customer asked about, fix the description first.

### Files

- **`pick.py`**: `describe` (the option text for each page), `read_answers` (checks the percentages), `shortlist` (search narrows big sites), `pick_pages` (the decision), `answer_call` (one lookup on a call, with the gap log), `score` (against an answer key).
- **`websites.py`**: one made-up plumbing firm's website, caller questions and an answer key.
- **`test_pick.py`**: offline tests of the percentages check, picking, "none of these", failures, big sites, the call, scoring and the made-up site.
- **`run.py`**: both setups on the made-up site with stand-in models.
