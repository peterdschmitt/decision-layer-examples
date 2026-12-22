# Agent sign-off bar: rules, a decision model, then the owner

Matches the Decision Layer post on 49Agents' test of a layer in front of a
browser agent's clicks (Dec. 22, 2026).

An AI agent proposes each step on a website. Fixed rules let reading and
typing through and always ask before a card number, a terms box or an upload.
For the rest, a decision model answers two questions: would this commit
something hard to undo, and does it read, open a form, edit or submit? The
combined score must clear the bar before the step waits for the owner. If the
decision model fails, the step waits for the owner.

- `layer.py`: `rules`, `combined`, `verdict`, `next_step`, `tally`, `sweep`.
- `made_up.py`: 16 made-up steps with the risky ones marked, and a stand-in
  decision model with fixed answers. No real sessions.
- `run.py`: shows who decided each step, the asks against approving every
  step, then misses and needless asks as the bar moves.
- `test_layer.py`: 14 tests.

Swap `ask` for a real decision model and `STEPS` for your own agent's past
sessions, with a person marking the risky steps. The bar and the stand-in
answers are my sketch, not 49Agents' code. Results are expected, not measured.

```
python3 run.py
python3 -m unittest -q
```

Standard library only.
