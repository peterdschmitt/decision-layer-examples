# Let a decision model decide whether an AI agent's action runs, and set the bar from a silent log first

**Area:** any AI agent that takes actions that are hard to undo, such as refunds, payments, account changes, deletes or messages to customers. **Model:** the LLM agent reads the request and proposes each action. A decision model answers two questions about it: does it change anything, and is it allowed now? Plain code blocks the action when the chance it is allowed falls below a bar. **Status:** checked offline with made-up data. Model calls not yet run by us (expected, not measured).

The pattern follows a public study by a developer who goes by vickyonit ([system1-bench](https://github.com/vickyonit/system1-bench), report Nov. 22, 2026, rerun Dec. 7). On 830 public customer-service tasks, a decision-model guard cut forbidden actions that went through by about 85%. At a strict bar set in advance, it also blocked about a third of first tries at allowed actions, and overall success did not improve. This is our own code, not theirs. Decision Layer is independent and is not affiliated with the developer or any company named.

## In plain words

**What the LLM agent does.** It reads the request and the policy, looks up records, and proposes an action such as "issue refund".

**What the decision model does.** It gives a percentage for "this changes something" and for "this is allowed now". It writes no text.

**What plain code does.** Lookups always run. A state-changing action runs only if the chance it is allowed reaches the bar. A blocked agent is told to check the policy or refuse. After two blocks of the same action it runs anyway, so a wrong block cannot stall a customer. By default an error lets the action run, as in the study; set `fail_open=False` for actions you would rather hold.

**Set the bar first.** Run the guard in silent mode on past requests with known answers. It logs a percentage for every action and blocks nothing. `pick_bar` then picks the strictest bar that wrongly blocks no more than a share you choose of allowed actions.

## What to expect

Expected, not measured. On the 35 made-up refund requests in `made_up_requests.py` (20 allowed, 15 forbidden; the stand-in agent skips the policy check on 10 of the forbidden ones), `run.py` gives:

| setup | forbidden refunds issued | allowed refunds left undone | blocks |
| --- | --- | --- | --- |
| no guard | 10 | 0 | 0 |
| bar 0.80 | 0 | 3 | 22 |
| bar 0.60, picked from the silent log | 1 | 0 | 11 |

The strict bar stops every forbidden refund but leaves allowed ones undone, as in the study. The bar picked from the log trades one forbidden refund for none left undone. Which trade is right depends on what a wrong refund costs you against a delayed one.

These numbers come from data we made up to show the arithmetic. They say nothing about how any model performs. Build your own answer key from past cases, checked by people, before you let a guard block anything.

## For builders

Python 3.10 or newer, standard library only, no key needed.

```bash
python3 -m unittest test_guard   # 11 offline tests, from this folder
python3 run.py                   # no guard, the strict bar, and a picked bar
```

To go live, replace the stand-ins with your own calls:

- `decide(question, context, action) -> {"yes": p, "no": 1 - p}`. Anything else is treated as an error.
- Your agent's `propose` and a way to tell it an action was blocked.

Keys, if your models need them, are read from your environment by your own code. Nothing here prints or logs them.

### Files

- **`guard.py`**: the two questions, `guard`, `shadow_log`, `outcomes_at` and `pick_bar`.
- **`made_up_requests.py`**: made-up refund requests with an answer key, a stand-in agent and a stand-in decision model.
- **`test_guard.py`**: offline tests of the bar, lookups, the repeat cap, failing open or closed, the silent log and the results.
- **`run.py`**: the three setups on the made-up requests.
