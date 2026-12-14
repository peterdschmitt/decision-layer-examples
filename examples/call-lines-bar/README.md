# A decision model picks the calls and lines, an LLM writes from them

**Area:** any AI feature that asks small questions about recorded calls, emails or documents, then writes a summary or answer. **Model:** a decision model that answers each question with a percentage and the supporting lines, plus the LLM that writes. **Status:** checked offline with made-up calls. Model calls not run by us (expected, not measured).

The pattern is based on Gong's blog post [GongCue](https://www.gong.io/blog/gongcue-fast-decision-model-sales-conversations) (Guy Netser Eyal, Dec. 4, 2026). In Gong's test on 702 real production questions, its decision model beat the hosted LLM Gong uses today on 4 of 8 tasks, and Gong uses it to choose which calls and lines its LLM reads. This is our own code, not Gong's. Decision Layer is independent and is not affiliated with Gong.

## In plain words

**What the decision model does.** For each call, it answers one question, such as "Does the buyer mention a competitor?", with a percentage. It also returns the lines that support the answer. It never writes.

**The bar, one per feature.** A bar is the percentage the decision model must reach before a call counts. A competitor alert pings a sales manager, so a false alarm is costly: its bar is strict (90%). A pain-point summary is better with a few extra calls than with a missed one: its bar is loose (60%).

**What the LLM does.** It writes the alert or the summary, from the chosen lines only. It never sees the rest of the call. When no call clears the bar, the LLM is not asked at all.

**When something fails.** A percentage outside 0 to 100% is ignored, so the call is not used.

## What to expect

Expected, not measured. With the five made-up calls in `made_up.py`:

| Feature | Bar | Calls sent to the LLM | Share of call text the LLM saw |
| --- | --- | --- | --- |
| Competitor alert | 90% | 1 (C4 at 74% is held back) | 5% |
| Pain-point summary | 60% | 3 | 26% |

These numbers come from data we wrote to show the arithmetic. They say nothing about how any model performs. Check each bar on your own past calls before you rely on it.

## For builders

Python 3.10 or newer, standard library only.

```bash
python3 -m unittest test_calls   # 12 offline tests, from this folder
python3 run.py                   # run both features on the made-up calls
```

### Files

- `calls.py`: `pick_calls`, `answer_from_calls`, `share_of_text_sent` and the per-feature `BARS`.
- `made_up.py`: five made-up calls, a made-up decision model and a stand-in LLM.
- `run.py`: both features end to end.
- `test_calls.py`: the tests.

To use real models, pass your own `decide(text, question) -> (chance, lines)` and `write(question, excerpts)` functions.
