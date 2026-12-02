# Pick the narrowest access role: decision model first, LLM only when unsure

**Area:** access requests: someone asks for access in plain words, and a tool must pick the narrowest role that does the job. **Model:** a decision model picks one of the candidate roles or "none of these", with a percentage for each. At or above the bar, its pick stands. Below it, an LLM picks from the same list. **Status:** checked offline with a small made-up set of requests. Model calls not yet run by us (expected, not measured).

The pattern follows a test published by Trustle on its engineering blog on Oct. 30, 2026 ([Testing Jev on Least-Privilege Access Decisions](https://www.trustle.com/post/jev-least-privilege)). This is our own code, not Trustle's. Decision Layer is independent and is not affiliated with Trustle or TypeSafe.

## In plain words

**What the decision model decides.** For each request it answers one question: "Pick the role that lets the user do exactly what they asked, with the least extra access." The options are the candidate roles, each with what it does and how many permissions it carries, plus "none of these". It returns a percentage for each option and never writes a word.

**The bar.** A bar is the level of certainty that triggers an action. At or above it (90% to start with), the decision model's pick stands. If that pick is "none of these", the tool asks the user what they need.

**What the LLM does.** It gets only the requests the decision model is unsure about, with the same question and the same list. Its pick must be one of the listed options. A role it invents is never granted: the request goes to a person.

**When something fails.** If the decision model is down or returns percentages that make no sense, the LLM is asked. If the LLM fails too, a person decides. A failure never grants a role.

**Why the bar check.** Before you trust a bar, take requests you have already decided. Ask the decision model about each one and record its pick at any percentage. Count, for each bar, how many picks would stand, how many are wrong and how many are over-broad. Choose the lowest bar with no wrong picks on one batch, then confirm it on a fresh batch.

## What to expect

Expected, not measured. On the made-up requests in `access_requests.py` (8 requests, answers written first), the stand-ins in `run.py` give:

| setup | right | over-broad | sent to the LLM | to a person |
| --- | --- | --- | --- | --- |
| Old search ranking | 2 of 8 | 4 | 0 | 0 |
| The LLM alone | 7 of 8 | 0 | 6 | 1 |
| The decision model alone | 6 of 8 | 2 | 0 | 0 |
| Decision model first, the LLM if unsure | 7 of 8 | 0 | 2 | 0 |

The stand-in decision model alone grants two over-broad roles on requests it is unsure about. With the bar, those go to the LLM instead. The stand-in LLM invents a role on one request, and the code refuses it. These numbers come from data we wrote ourselves to show the arithmetic. They say nothing about how any model performs. Run the same count on your own past requests.

## For builders

Python 3.10 or newer, standard library only, no key needed.

```bash
python3 -m unittest test_role   # 29 offline tests, from this folder
python3 run.py                  # the four setups and the bar check on the made-up requests
```

To go live, replace `stand_in_decide` and `stand_in_llm` in `run.py` with your own calls:

- `decide(question, request, labels) -> {label: probability}`, where `labels` ends with `"none of these"`. The percentages must cover every label and add up to about 1.
- `llm_pick(question, request, labels) -> label`. Anything not on the list is refused.

Keys, if your models need them, are read from your environment by your own code. Nothing here prints or logs them.

### Files

- **`role.py`**: `label` (the option text), `read_answers` (checks the percentages), `pick_role` (decision model, bar, LLM, person), `score` (right, over-broad, sent to the LLM, to a person), `bar_check` and `lowest_safe_bar`.
- **`access_requests.py`**: made-up roles, requests and an answer key that marks the over-broad roles for each request.
- **`test_role.py`**: offline tests of the percentages check, every path through `pick_role`, scoring, the bar check and the made-up requests.
- **`run.py`**: the four setups and the bar check with stand-in models.
