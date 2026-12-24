# An advice package for an AI agent

A worked example for the Decision Layer post on Amazon's EMA research. An AI
agent that repeats work builds up a history of attempts, with test results.
Some of that history comes from unrelated jobs, and some of it misleads. Here, an LLM proposes
advice from the history, and a decision model decides what the agent is told:

1. `related_runs()`: the decision model decides which past runs are related
   to the new task, against a bar (80% here).
2. The LLM proposes advice, each piece citing past runs.
3. `build_package()`: the decision model decides whether the cited runs
   support each piece. A rule that also fails across unrelated work (like a
   server timeout) is treated as a general fault and left out.
4. Every decision is logged, and each kept piece carries its citations and a
   label.

`run.py` compares what the agent would be told three ways: the raw history,
the two most similar runs by word overlap, and the package. It counts how many
of the task's hidden rules each one teaches, and how many misleading rules
come along.

Everything is made up and seeded, so runs repeat. What it would change in a
real system is expected, not measured.

## Run it

```
python3 run.py
python3 -m unittest test_layer
```

Python 3 standard library only. 15 tests.

## Files

- `layer.py`: `related_runs`, `build_package`, `similar_runs`, `rules_known`, `misleading`.
- `made_up.py`: a made-up history of 60 runs in three task families, a stand-in LLM and a stand-in decision model.
- `run.py`: the three-way comparison and the decision log.
- `test_layer.py`: the tests.
