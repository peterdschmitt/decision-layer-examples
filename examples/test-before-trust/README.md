# Test a decision on past work before a decision model takes it over

**Area:** any process where an LLM makes the same small call again and again, such as which take of a line to keep in a video ad, which group a note belongs to, or yes or no on a claim. **Model:** a decision model makes the first call on every item. Items below a bar go to the LLM. A decision is handed over only after it passes a test on past work with the right answers marked. **Status:** checked offline with made-up data. Model calls not run by us (expected, not measured).

The pattern is based on the public repository of Drew Dowd, an operations lead at a short-video ad agency ([github.com/drew3826/ai-ops-systems](https://github.com/drew3826/ai-ops-systems), Dec. 16, 2026). There, TypeSafe's Jev makes the first keep-or-cut call on each part of a raw recording, and Claude Opus reads only the parts below a 70% bar. On 219 parts from 12 past ads, Jev settled 81% alone and got 97% of those exactly right. Two cutaway decisions scored 54% and 41% and stayed with Opus. This is our own code, not Dowd's. Decision Layer is independent and is not affiliated with Dowd, the agency, TypeSafe or Anthropic.

## In plain words

**What the decision model does.** It puts each part of a recording into one of four groups: the keeper, an earlier take redone later, a false start, or an aside. It also says how sure it is. It never writes.

**What the bar is.** How sure the decision model must be before its call is used alone. Below the bar, the LLM decides.

**What the LLM does.** It reads only the parts below the bar and says which to keep. It cannot add parts it was not given.

**When something fails.** If the decision model errors, times out or returns a group that is not on the list, the part counts as unsure and goes to the LLM.

**Before any of that.** `ready` tests a decision on past work. It says no if the decision model is right too rarely at the bar, or settles too little of the work to be worth it.

## What to expect

Expected, not measured. With the made-up data in `made_up.py`:

| Decision | Settled alone at bar 0.70 | Right on those | Handed over? |
| --- | --- | --- | --- |
| Keep or cut takes | 19 of 20 | 100% | Yes |
| Cut away to other footage | 20 of 20 | 55% | No, stays with the LLM |

On one made-up recording of 10 parts, the LLM reads 2 parts and the plan makes no wrong calls. These numbers come from data we wrote to show the arithmetic. They say nothing about how any model performs. Test on your own past work with known answers.

## For builders

Python 3.10 or newer, standard library only.

```bash
python3 -m unittest test_takes   # 12 offline tests, from this folder
python3 run.py                   # test two decisions, then plan one recording
```

### Files

- `takes.py`: `safe_decide`, `plan_takes`, `coverage_table`, `ready`.
- `made_up.py`: one made-up recording and two sets of made-up past work.
- `run.py`: prints the test table for each decision, the hand-over verdict and the take plan.
- `test_takes.py`: 12 tests.

### To use it for real

Replace `decide` with a call to your decision model that sees the part and the whole transcript and returns a group and a certainty from 0 to 1. Replace `llm_decide` with a call to your LLM that receives only the unsure parts. Build the past-work sets from your own items with answers a person marked. Shuffle the order of the options when you test, because some decision models lean toward the first option listed.
