# Who teaches the decision model?

A worked example for the Decision Layer post on an AI that watched a live
conference network. There, a decision model was meant to judge each new kind
of log line, with an LLM deciding only when it was unsure. The LLM's answers
also taught the decision model. The LLM changed its answer on about a third of
the log types it was asked about again, so the decision model learned that too.

This example shows the other way to do it:

1. The decision model decides when it is sure enough (the bar, 80% here).
2. Below the bar, the LLM decides that one call.
3. The LLM's answer is held. Only an outcome, such as a confirmed fault or a
   person's call, teaches the decision model.
4. `wobble()` asks the LLM the same question twice and counts how often the
   answer changes.
5. `shadow_report()` says how often the decision model would have been sure,
   and right, before you let it decide alone.

Everything is made up and seeded, so runs repeat. What it would change in a
real system is expected, not measured.

## Run it

```
python3 run.py
python3 -m unittest test_layer
```

Python 3 standard library only. 14 tests.

## Files

- `layer.py`: the decision model stand-in, `judge`, the two ways to teach,
  `wobble`, `agreement`, `shadow_report`.
- `made_up.py`: 90 made-up log types and a wavering stand-in LLM.
- `run.py`: teaches once from the LLM and once from outcomes, and compares.
- `test_layer.py`: the tests.
