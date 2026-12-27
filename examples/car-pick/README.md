# A decision model picks; a large LLM only for unsure cases

A worked example for the Decision Layer post on a car-matching website. A
decision model scores every option and names a top pick. Code removes options
that break hard limits. A large LLM is asked only when the decision model is
unsure.

1. `allowed()`: plain code drops cars over budget, with too few seats or too
   tall for the parking space.
2. `averaged_scores()`: the decision model gives a percentage for each car. The
   same question is asked in several shuffled orders and averaged, because the
   order of options can sway the answer.
3. `pick()`: if the top car clears the bar (50% here), it stands. Otherwise the
   large LLM picks from the top five.
4. `run()`: counts who made each pick, checks no pick broke a limit, and shows
   the cost compared with asking the large LLM every time.

The cars, buyers, decision model and LLM in `made_up.py` are stand-ins with
made-up behaviour and made-up costs. Replace them with your own calls. Any gain
in your work is expected, not measured.

- `layer.py`: the pattern.
- `made_up.py`: stand-ins.
- `run.py`: one run's numbers.
- `test_layer.py`: run with `python3 -m unittest test_layer`.

Standard library only, Python 3.9 or later.
