# Report decision chain: small choices instead of one long LLM answer

Matches the Decision Layer post on Ramp’s AI spending reports (Dec. 19, 2026).

A user asks for a report in plain words. Instead of an LLM writing the whole
query, a decision model answers one fixed-choice question at a time: which
dataset, which department, which measure, which period. Each answer must clear
the bar. When two choices nearly tie, the user is asked. Plain code assembles
the query. A last yes-or-no answer decides whether the query runs or the request
goes to the LLM, which also takes any step the decision model is unsure about.

- `chain.py`: `build_report` (the chain), `assemble` (plain code), `tally`
  (how many requests each path handled and how many came out right).
- `made_up.py`: six made-up requests with the right query marked, and stand-in
  models. No real data.
- `run.py`: builds each request and prints who handled it.
- `test_chain.py`: 12 tests.

Sending an unsure step straight to the LLM is my reading of the pattern, not
Ramp’s published code. Results are expected, not measured.

```
python3 run.py
python3 -m unittest -q
```

Standard library only.
