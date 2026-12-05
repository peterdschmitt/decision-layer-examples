# Investigate a website step by step: the LLM plans and writes, a decision model makes every pick

**Area:** any investigation done one step at a time, such as checking whether a website is a scam. **Model:** an LLM plans each step as a question with a fixed list of options, and writes the final report. A decision model picks one option every time: what to click or open, whether to keep going, and the verdict. Plain code runs each pick and stops the run at a time limit. People check what it flags before anything is reported. **Status:** checked offline with made-up sites. Model calls not yet run by us (expected, not measured).

The pattern follows a study by researchers at Louisiana State University, version posted Nov. 19, 2026 ([ReDence, arXiv 2610.30963](https://arxiv.org/abs/2610.30963)). In it, a small LLM coupled with a decision model got 96% of its test-site verdicts right, against 82% for a larger LLM working alone. This is our own code, not theirs. Their code is not yet released. Decision Layer is independent and is not affiliated with the researchers or with any company named.

## In plain words

**What the LLM does.** It looks at the evidence so far and writes the next question, such as "What should we do next?", with the options: the next things to test, plus "scam", "not a scam" and "not enough evidence". At the end it writes the report, with every step as evidence.

**What the decision model does.** It picks one option. It cannot add a new one. If the picker answers outside the list, the loop stops and acts on nothing.

**What plain code does.** It clicks, searches or opens what was picked, keeps the evidence, and stops the run after 120 seconds.

**What it is compared with.** The same loop with the LLM making the picks itself.

## What to expect

Expected, not measured. On the made-up data in `made_up_sites.py` (66 sites, 33 scams by the answer key we wrote), `run.py` gives:

| setup | judged right | did not finish | median seconds |
| --- | --- | --- | --- |
| LLM plans, decision model picks | 91% | 0 | 24 |
| LLM alone | 76% | 4 | 56 |

The stand-ins are written to show two failure modes the study reports for an LLM working alone. It stops once the surface looks clean, so it clears a fake giveaway before clicking the winners' names. And it spends most of its time deciding, so long investigations run out of time. The pretend timings put deciding at about 14% of the pair's time and 70% of the LLM-alone time, close to the study's 14% and 71%.

Both setups miss the same hard cases on purpose, as in the study: a scam that moves the chat to a messaging app the investigator cannot join, and a new small shop with no reviews yet, which is wrongly flagged.

These numbers come from data we made up to show the arithmetic. They say nothing about how any model performs. Build your own answer key from past cases, checked by people, before you rely on a verdict.

## For builders

Python 3.10 or newer, standard library only, no key needed.

```bash
python3 -m unittest test_investigate   # 22 offline tests, from this folder
python3 run.py                         # both setups on the made-up sites
```

To go live, replace the stand-ins with your own calls:

- `llm.next_step(url, ledger) -> {"question": str, "options": [str, ...]}`. Put the evidence the picker needs into the question. Include the three verdicts as options when a verdict is allowed.
- `decide(question, options) -> str`, exactly one of the options. Anything else stops the run.
- `tools.run(url, pick) -> str`, which clicks, searches or opens in a sandboxed browser, and returns what it saw.
- `llm.write_report(url, ledger, verdict) -> str`.

Keys, if your models need them, are read from your environment by your own code. Nothing here prints or logs them. Run any real browsing in an isolated sandbox, never with real card details.

### Files

- **`investigate.py`**: `check_step`, `investigate` (the whole pattern) and `score`.
- **`made_up_sites.py`**: made-up sites and answer key, a pretend clock, and stand-ins for the LLM, the decision model, the LLM picking alone, and the tools.
- **`test_investigate.py`**: offline tests of the step checks, refusing invented options, the time limit, the stand-ins, and the scores.
- **`run.py`**: both setups on the made-up sites.
