# A decision model answers yes or no; an LLM fixes the edges

A worked example for the Decision Layer post on finding podcast ads. The same
pattern fits any job where you look for the parts of long material that
matter: calls, recordings, contracts, logs.

1. Split the material into short pieces.
2. `is_match` (stand-in for a decision model) gives the chance each piece is
   a match. A piece counts as yes only at or above `BAR`, a level you pick
   before testing.
3. `find_spans()` joins runs of yes into findings, bridging short gaps.
4. `check_spans()` sends each finding to `review` (stand-in for an LLM), which
   keeps it, drops it or moves its edges.
5. `score()` compares findings with a person's marks: precision, recall, how
   many pieces of real content were cut, and how many match pieces were left.

Everything in `made_up.py` is invented, including a "segue" piece before
each ad that fools the decision model into starting early. In this made-up
data, the LLM check is there to fix that. No real test shows how much such a
check helps. Replace the stand-ins with your own calls
and your own marked material. Any gain in your work is expected, not measured.

- `layer.py`: the pattern.
- `made_up.py`: stand-ins.
- `run.py`: one run's numbers.
- `test_layer.py`: run with `python3 -m unittest test_layer`.

Standard library only, Python 3.9 or later.
