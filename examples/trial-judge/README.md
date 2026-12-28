# An LLM reads; a decision model decides how well each option fits

A worked example for the Decision Layer post on matching patients to clinical
trials. The same pattern fits any job where one person is checked against many
options, such as programs, plans or offers.

1. `llm_terms` (stand-in for an LLM) turns a messy description into search terms.
2. `search` pulls the likely options.
3. `decide` (stand-in for a decision model) answers one fixed question per
   option: eligible, excluded, or not relevant, with a percentage for each.
4. `rank()` orders the options by those percentages. `close_call()` flags the
   ones where no answer is clearly ahead.
5. `compare()` runs an LLM judge and a decision-model judge through the same
   steps and reports quality, cost and time per person.

Everything in `made_up.py`, including prices and timings, is invented. Replace
the stand-ins with your own calls. Any gain in your work is expected, not measured.

- `layer.py`: the pattern.
- `made_up.py`: stand-ins.
- `run.py`: one run's numbers.
- `test_layer.py`: run with `python3 -m unittest test_layer`.

Standard library only, Python 3.9 or later.
