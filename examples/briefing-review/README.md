# Two decision models decide what an AI briefing publishes

A worked example for the Decision Layer post on a daily AI-written news
briefing. An LLM writes each story. Two decision models decide what happens to
it: publish it as written, send it back for one LLM rewrite, or keep the
original.

1. `problems()`: each decision model gives how sure it is that a problem is
   real, for narrow questions ("is a claim not supported?", "does a source not
   fit?"). A problem counts only when both reach the bar (80% for claims, 60%
   for sources here).
2. `review()`: no problem means the story runs as written. Otherwise the LLM
   gets one rewrite, which runs only if every follow-up check is under the bar.
   If not, the original stays.
3. `run_day()`: counts the outcomes and keeps each original and rewrite side by
   side, so people can read what changed.

The stories, both decision models and the LLM in `made_up.py` are stand-ins
with made-up behaviour. Replace them with your own calls. Any gain in your
work is expected, not measured.

- `layer.py`: the pattern.
- `made_up.py`: made-up stories and stand-in models.
- `run.py`: one day's outcomes, how many rewrites are backed by sources, and how many changed the claims.
- `test_layer.py`: run with `python3 -m unittest test_layer`.

Standard library only, Python 3.9 or later.
