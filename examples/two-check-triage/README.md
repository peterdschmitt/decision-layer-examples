# A decision model takes the first look; an LLM sees only the doubtful items

A worked example for the Decision Layer post on sorting tick photos. The same
pattern fits any queue where most items are routine and a few are dangerous.

1. `check_one` and `check_two` (stand-ins for one decision model asked two
   different ways) each give the chance an item is routine.
2. `triage()` clears an item only when both checks agree. A clearly
   non-routine item goes straight to a person. The doubtful middle goes to
   `ask_llm` (stand-in for an LLM). An "unsure" LLM answer never clears.
3. `evaluate()` runs the route and the LLM alone over items with known answers
   and reports misses, items cleared, LLM calls and cost.
4. `passes()` applies limits you set before testing: how many dangerous misses
   you accept, how much usefulness you may lose, and the most it may cost.

Everything in `made_up.py`, including prices, is invented. It includes glare
cases that fool the first check, so you can see why the second one is there.
Replace the stand-ins with your own calls. Any gain in your work is expected,
not measured.

- `layer.py`: the pattern.
- `made_up.py`: stand-ins.
- `run.py`: one run's numbers.
- `test_layer.py`: run with `python3 -m unittest test_layer`.

Standard library only, Python 3.9 or later.
