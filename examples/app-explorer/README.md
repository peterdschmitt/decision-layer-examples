# A decision model chooses each tap; code holds the limits

A worked example for the Decision Layer post on an app team's bug hunt. The
same pattern fits any job made of many small choices in a row, such as tapping
through screens or filling in forms.

1. `decide` (stand-in for a decision model) answers fixed questions about one
   screen: what to do next and which button, with a percentage for each.
2. `choose()` turns those answers into one safe move. It never presses a button
   on the never-press list, only presses buttons on the current screen, refuses
   an unsure "back" below the bar, and takes the next-best button when a press
   changed nothing.
3. `run_stage()` runs one short stage. Done means the screen shows the expected
   words, not that the model says it is done.
4. `explore()` prefers buttons not pressed yet, so a run covers paths nobody
   planned. Hand its log to an LLM to explain what it found.

Everything in `made_up.py` is invented, including a model that is drawn to the
"Buy" button and a planted bug. Replace the stand-ins with your own calls. Any
gain in your work is expected, not measured.

- `layer.py`: the pattern.
- `made_up.py`: stand-ins.
- `run.py`: one run.
- `test_layer.py`: run with `python3 -m unittest test_layer`.

Standard library only, Python 3.9 or later.
