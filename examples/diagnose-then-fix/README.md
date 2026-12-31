# A decision model names the fault; an LLM writes the fix

A worked example for the Decision Layer post on splitting a repair job. The
same pattern fits software bugs, IT tickets and data errors.

1. `gather_clues` (stand-in for your plain tools: error messages, logs, rules)
   collects what you already know about the broken item.
2. `decide` (stand-in for a decision model) picks the most likely fault from a
   fixed list, `FAULTS`, and says how sure it is. Below `BAR`, a level you
   pick before testing, no fault is passed on and the LLM fixes from the
   clues alone.
3. `write_fix` (stand-in for an LLM) writes only the fix.
4. `passes` runs a real check. A failed fix goes round again with the error,
   up to five tries, then to a person.
5. `compare()` runs the split and the LLM doing both jobs over the same items
   and reports fixes, cost and time, counting every failed try.

Everything in `made_up.py`, including prices, times and how often each model
names the right fault, is invented. Replace the stand-ins with your own calls.
Any gain in your work is expected, not measured.

- `layer.py`: the pattern.
- `made_up.py`: stand-ins.
- `run.py`: one run's numbers.
- `test_layer.py`: run with `python3 -m unittest test_layer`.

Standard library only, Python 3.9 or later.
