# The first call on every help desk message

A worked example for the Decision Layer post on IBM's AskIBM test. IBM's help
assistant asks a large LLM to make one routine choice on every message: run a
quick action, answer from search, or hand the question to specialist agents.
Here a decision model makes that first call, and close calls go to the LLM.

1. `first_call()`: the decision model gives a percentage for each path. If the
   top one clears the bar (80% here), it stands. Otherwise the LLM decides.
2. `compare()`: on held-back messages, how often the decision model agrees
   with the LLM, how long each takes, how many fall below the bar, and a list
   of every disagreement.
3. `judge_disagreements()`: once a person reads the disagreements, count who
   was right. Agreement with the LLM is not the same as being right.

Everything is made up and seeded, so runs repeat. What it would change in a
real system is expected, not measured.

## Run it

```
python3 run.py
python3 -m unittest test_layer
```

Python 3 standard library only. 13 tests.

## Files

- `layer.py`: `first_call`, `compare`, `judge_disagreements`.
- `made_up.py`: 200 made-up help desk messages, a stand-in decision model and a stand-in LLM.
- `run.py`: the comparison, the disagreement tally and how many first calls the decision model makes.
- `test_layer.py`: the tests.
