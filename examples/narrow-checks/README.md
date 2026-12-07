# Split one yes-or-no call into narrow questions: a decision model answers, a plain rule decides

**Area:** any small yes-or-no call an AI agent makes many times, such as spam, refunds or escalations. **Model:** a decision model answers several narrow questions about each item. A plain rule in code combines the answers and makes the call. The LLM agent keeps the reading and the writing. **Status:** checked offline with made-up data. Model calls not yet run by us (expected, not measured).

The pattern follows a public test by Modelplane, published Dec. 4, 2026 ([blog post](https://modelplane.ai/blog/decision-models-on-modelplane)). There, a small decision model asked five narrow questions matched a top LLM on spam, for 96% less per call. On toxic comments the same split made it worse, and a count of each question's answers showed why. This is our own code, not theirs. Decision Layer is independent and is not affiliated with Modelplane, Upbound or any company named.

## In plain words

**What the decision model does.** It answers each narrow question with a percentage for yes. An answer at or above the bar (50% here) counts as yes.

**What plain code does.** A rule you can read makes the call. For spam: not personal, and any of prize, call-a-number, selling or link. For comments: any check says yes. Every answer is saved, so you can see why an item was flagged.

**What to check before you trust a rule.** On clean items, count how often each question was the only yes. A question that fires alone on many clean items is too broad. Drop it or rewrite it, then test on fresh data.

**What happens on a refusal.** If the decision model answers outside yes and no, the call flags nothing and says it was refused.

## What to expect

Expected, not measured. On the made-up items in `made_up_items.py` (20 messages, 16 comments), `run.py` gives:

| setup | right | false alarms | misses |
| --- | --- | --- | --- |
| spam, one question | 55% | 9 | 0 |
| spam, five questions | 100% | 0 | 0 |
| comments, one question | 94% | 1 | 0 |
| comments, five questions | 75% | 4 | 0 |

The count of lone answers on clean comments points straight at the loose tone question. Dropping it brings false alarms back to zero on this made-up set.

The stand-in is written to show the two behaviours the test reports: one broad spam question flags short, casual texts, and one loose tone question flags pointed but clean comments. These numbers say nothing about how any model performs. Build your own answer key from past cases, checked by people, before you rely on a rule.

## For builders

Python 3.10 or newer, standard library only, no key needed.

```bash
python3 -m unittest test_checks   # 14 offline tests, from this folder
python3 run.py                    # one question vs five, on the made-up items
```

To go live, replace `stand_in_decide` with your own call:

- `decide(question, item, ["yes", "no"]) -> {"yes": p, "no": 1 - p}`. Anything else is treated as a refusal.
- Put the item before the question in your prompt so the questions about one item can share cached text, and send the questions at the same time.

Keys, if your model needs one, are read from your environment by your own code. Nothing here prints or logs them.

### Files

- **`checks.py`**: the questions, `ask`, `run_checks`, the two rules, `call`, `lone_fires` and `score`.
- **`made_up_items.py`**: made-up messages and comments with an answer key, and a stand-in decision model.
- **`test_checks.py`**: offline tests of the bar, refusals, the rules, the lone-answer count and the results.
- **`run.py`**: one question vs five on the made-up items.
