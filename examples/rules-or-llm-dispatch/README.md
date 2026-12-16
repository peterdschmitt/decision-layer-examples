# Let a decision model decide which pages an LLM reads

**Area:** any process that pulls details such as names and prices from web pages, documents or emails. **Model:** cheap fixed rules for the common layouts, a decision model that rates each result, and an LLM for the pages the rules got wrong. **Status:** checked offline with made-up pages. Model calls not run by us (expected, not measured).

The pattern is based on the paper [Scraping with Jev](https://arxiv.org/abs/2612.23053) (Harshee Jignesh Shah, Vaibhav Mishra and Jiya Jignesh Shah, Nov. 10, 2026). On 8,000 web pages with a public answer key, the coupled setup scored 0.710, against 0.608 for rules alone and 0.556 for gpt-4o-mini reading every page, and the LLM read 38% of pages. This is our own code, not the authors'. Their code is public at [github.com/Helephants/jevscrape](https://github.com/Helephants/jevscrape). Decision Layer is independent and is not affiliated with the authors, TypeSafe or OpenAI.

## In plain words

**What the rules do.** They read every page. They are right on the layouts they were built for and leave a field empty when the layout changes. They never invent a value.

**What the decision model does.** It rates each result healthy, degraded or broken. It never writes.

**What the LLM does.** It reads only the pages rated degraded or broken. On the rest, the rules' answer stands.

**When something fails.** If the decision model gives no usable rating, errors or times out, the page keeps the rules' answer, as in the paper.

## What to expect

Expected, not measured. With the ten made-up product pages in `made_up.py` (shop B changed its layout on four pages, and the stand-in LLM returns "N/A" as a price on shop A):

| Setup | Score out of 100 | Pages the LLM read |
| --- | --- | --- |
| Rules alone | 80 | 0 |
| LLM alone | 75 | 10 |
| Coupled | 100 | 4 |

These numbers come from data we wrote to show the arithmetic. They say nothing about how any model performs. Test all three setups on your own pages with known answers.

## For builders

Python 3.10 or newer, standard library only.

```bash
python3 -m unittest test_dispatch   # 12 offline tests, from this folder
python3 run.py                      # compare the three setups on the made-up pages
```

### Files

- `dispatch.py`: `extract`, `score`, `run_all`, `cost_ratio`.
- `made_up.py`: ten made-up pages, made-up rules, a made-up decision model and a stand-in LLM.
- `run.py`: prints each setup's score and which pages reached the LLM.
- `test_dispatch.py`: 12 tests.
