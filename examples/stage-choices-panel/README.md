# Stage choices: a decision model makes a workflow's fixed-list choices

Matches the Decision Layer post on a decision model in ten medical AI systems
(Dec. 20, 2026).

A case moves through stages: department, first test, imaging report, treatment.
The old workflow asked a panel of LLMs (three experts and a manager) at every
stage, plus an LLM that decided whether the work moved on. Here a decision
model makes each choice that comes from a fixed list. Below the bar, the old
panel makes it instead. Free text, like the imaging report, stays with the
LLM. The decision model also decides whether a stage moves on or runs again.
After three tries, the case goes to a person.

- `stages.py`: `run_stage`, `run_case`, `tally`. Counts LLM calls and
  decision-model calls separately, so the decision model's own cost is visible.
- `made_up.py`: five made-up cases with the right choices marked, and stand-in
  models. No real patients or data.
- `run.py`: runs each case and prints who made each choice.
- `test_stages.py`: 13 tests.

On these made-up cases: 4 done and right, 1 sent to a person, 28 LLM calls
against 100 for the all-LLM workflow, plus 34 decision-model calls. The bar,
retry limit and hand-off to a person are my sketch, not the researchers' code.
Results are expected, not measured.

```
python3 run.py
python3 -m unittest -q
```

Standard library only.
