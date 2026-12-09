# Rank, don't cut

Matches the Decision Layer post on Beetl, a software company whose AI agent answers questions from a business's data. In Beetl's own test, a decision model ranked every table before the LLM agent searched, and the agent searched less with the same answers.

This example shows the pattern on a made-up catalog full of lookalike tables (`orders`, `orders_copy_eu`, `tmp_orders`, `orders_old` and so on).

## What it does

- **One request, top five.** The decision model gets one yes-or-no question per table, all in one request, so it can compare them side by side. Code keeps the top five. The LLM agent does the rest.
- **One at a time.** The approach Beetl dropped. Each table is judged alone, so a copy looks as good as the original.
- **Cut at 50%.** The approach Beetl advises against. Tables below a percentage are dropped, and some needed tables go with them.
- **Two rounds for big catalogs.** When the catalog is larger than one request holds, each batch is scored, and each batch's best ten are scored again together.

## Run it

```
python3 run.py
python3 -m unittest -q test_rank
```

Standard library only. No key or network needed.

On this made-up catalog, the one-request ranking keeps every needed table and shows the agent 4 lookalike copies across six questions. One at a time shows 12. A 50% cut keeps only 75% of the needed tables.

## Swap in a real decision model

`toy_decider.decide` is a stand-in, not Jev or any real product. It scores word overlap and mimics two behaviors Beetl reported. Replace it with a function that sends `{table_name: question}` to your decision model and returns `{table_name: chance of yes}`. Then run the same comparison on your own questions with known answers: searches, text read and right answers, with and without ranking.

Results here are expected, not measured.
