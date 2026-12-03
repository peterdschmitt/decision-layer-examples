# Which unsure cases should go to an LLM? Check band by band first

**Area:** any yes or no decision where a decision model answers first and its unsure cases can go to an LLM, such as "does this complaint describe a fire?" **Model:** a decision model gives a percentage for "yes". In some bands of that percentage, the LLM's answer is used instead, or added as one more piece of evidence. **Status:** checked offline with made-up cases. Model calls not yet run by us (expected, not measured).

The pattern follows a study by IBM researchers, posted Dec. 1, 2026 ([Do Semantic Query Engines Need LLMs?](https://arxiv.org/abs/2612.00949)). In their tests, taking the LLM's answer as final on the cases that mattered most made errors rise in 17 of 26 combinations of LLM and data. Sending only the coin flips never made things worse. This is our own code, not IBM's. Decision Layer is independent and is not affiliated with IBM or any model maker.

## In plain words

**What you need.** A few hundred past cases with the right answer, from the answer key you trust: the record people filed, or a careful reading of the text. Pick one before you test, and don't mix them. For each case, record the decision model's percentage and the LLM's answer.

**The band check.** Split the cases by the decision model's percentage, for example 0 to 10%, 10 to 30%, 30 to 50% and so on. In each band, count how often each model was right. The LLM "clearly wins" a band only when it wins more of the cases where just one model was right, by a margin too big to be chance, on at least 30 cases.

**The setups compared.** The decision model alone. The LLM final on all unsure cases (10% to 90%). The LLM final on coin flips only (30% to 70%). The LLM final only in the bands where it clearly wins. The LLM's answer as one more piece of evidence, weighted by a small fit on past cases. Bands and weights are chosen on one batch and scored on another.

## What to expect

Expected, not measured. On the made-up cases in `made_up_cases.py`, `run.py` gives:

| setup | middling LLM, right 65% | strong LLM, right 95% |
| --- | --- | --- |
| Decision model alone | 276 errors | 276 errors |
| LLM final on all unsure cases | 21% more errors | 73% fewer |
| LLM final on coin flips only | 7% fewer | 41% fewer |
| LLM final only where it clearly wins | no change, no band qualifies | 73% fewer |
| LLM answer as one more piece of evidence | 7% fewer | 73% fewer |

With a middling LLM, handing it every unsure case hurts, as in IBM's tests. The coin flips and the evidence setup are safe. With a strong LLM, more of the unsure cases should go to it, as in Trustle's test. The band check finds the difference from your own past cases. These numbers come from data we made up to show the arithmetic. They say nothing about how any model performs.

## For builders

Python 3.10 or newer, standard library only, no key needed.

```bash
python3 -m unittest test_escalate   # 30 offline tests, from this folder
python3 run.py                      # the band check and five setups on made-up cases
```

To use your own data, build a list of dicts `{"p": 0.42, "llm": True, "truth": False}` from your past cases, split it into two batches, and call `compare(train, test)`. Then use `bands_where_llm_wins(train)` to decide which live cases to send to the LLM. Keys, if your models need them, are read from your environment by your own code. Nothing here prints or logs them.

### Files

- **`escalate.py`**: `check_case`, `bands`, `sign_test`, `band_report`, `bands_where_llm_wins`, the five setups, `fit_evidence`, `errors` and `compare`.
- **`made_up_cases.py`**: made-up cases with honest percentages and an LLM that is right a fixed share of the time.
- **`test_escalate.py`**: offline tests of the input checks, bands, the sign test, the band report, each setup, the evidence fit and the comparison.
- **`run.py`**: the band check and the setups for a middling and a strong made-up LLM.
