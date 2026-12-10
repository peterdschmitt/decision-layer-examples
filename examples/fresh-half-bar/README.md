# Fresh-half bar test

Matches the Decision Layer post on Mukharbek Organokov's test (Dec. 10, 2026). A decision model sorts each document first. Its answer stands when it clears a bar, a percentage it must reach. Everything else, and any error or delay, goes to the LLM, as before.

The lesson of that test: a bar chosen on the same documents it is scored on always looks perfect. Set it on one random half, score it on the other, and repeat. Count how often a sure mistake gets through.

## What it does

- **`sort_document`**: the coupling. A sure answer from the decision model stands. "Unknown", an unsure answer, or an error goes to the LLM.
- **`lowest_clean_bar`**: the lowest bar with no sure mistake on a set of past documents.
- **`fresh_half_test`**: sets that bar on one random half and scores it on the other, many times. It reports how often a sure mistake got through and how often the pair fell short of the LLM alone.

## Run it

```
python3 run.py
python3 -m unittest -q test_bar
```

Standard library only. No key or network needed.

On the made-up documents, a bar set on all 300 shows no sure mistakes. Set on fresh halves, a sure mistake gets through in about a quarter of the rounds. The numbers are made up, so the shares mean nothing about any real model. The method is the point.

## Use it on your data

Replace `made_up_documents.make` with your own past documents: the decision model's percentages for each, the right answer, and whether your LLM got it right. More documents give a truer picture. Half of a few hundred is often too few to hold every kind of sure mistake.

Results here are expected, not measured.
