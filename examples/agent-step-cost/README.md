# Let the LLM write and a decision model pick the agent's next step

**Area:** any AI agent that works through a fixed set of steps: drafting documents, building a claim file, answering a support chat with tools. **Model:** a decision model that picks the next step from a fixed list, plus the LLM that does the writing. **Status:** checked offline with made-up requests. Model calls not run by us (expected, not measured).

The pattern is based on the preprint [The Control-Flow Tax](https://arxiv.org/abs/2611.32365) (Zhikai Cheng, Shuanghu Wang and Li Jiang, Talkdesk, Nov. 24, 2026). In their lab test, the deciding took 42.5% of the cost on the first task when one LLM did everything. A decision model choosing each step cut full-run cost by more than 40% on all four tasks. Cheaper LLMs making the choices did worse. This is our own code, not theirs. Decision Layer is independent and is not affiliated with Talkdesk, the authors or TypeSafe.

## In plain words

**What the LLM does.** It writes. In this example each request needs three documents: a plan, a task list and a check that the two agree.

**What the decision model does.** After each document, it picks the next step from a fixed list: write the plan, write the task list, write the check, or stop. It gives every step a percentage and never writes a word.

**The bar.** A bar is the percentage the decision model's top step must reach before its pick stands. Below the bar, the LLM picks the step, as it did before. This fallback is our addition: the study had none.

**The hard rules, in code.** A run cannot stop while a document is missing. A run cannot make more than 80 requests. An answer that names no known step is treated as a stop request, so the missing-document rule still applies.

**Why compare three setups.** The obvious way to save money is a cheaper LLM for the deciding. The study found that a cheap choice is only cheap if it is right: each wrong pick makes the strong LLM write again. `run.py` shows that arithmetic.

## What to expect

Expected, not measured. With the made-up requests and relative prices in `made_up.py` (6 requests):

| Setup | Cost vs LLM alone | Requests | Shortest path |
| --- | --- | --- | --- |
| LLM decides everything | 0% | 42 | 6 of 6 |
| Small LLM decides | +65% | 102 | 0 of 6 |
| Decision model decides | -40% | 44 | 6 of 6 |

The decision model was unsure on two requests, so the LLM picked those two steps. These numbers come from data we wrote to show the arithmetic. They say nothing about how any model performs. Log your own agent's picks and costs before you rely on a bar.

## For builders

Python 3.10 or newer, standard library only.

```bash
python3 -m unittest test_agent_loop   # 12 offline tests, from this folder
python3 run.py                        # compare the three setups on the made-up requests
```

### Files

- `agent_loop.py`: `run_agent` (the loop, the bar and the hard rules), `cost` and `shortest_path`.
- `made_up.py`: made-up requests, relative prices, a strong LLM, a small LLM that keeps asking for rewrites, and a made-up decision model.
- `run.py`: the three-way comparison.
- `test_agent_loop.py`: the tests.

To use real models, pass your own `decide`, `write` and `llm_choose` functions. `decide` must return a percentage for every step in `STEPS`.
