# Handoff chain and volume: rules, a decision model, then an LLM

Matches the Decision Layer post on an NTT East engineer's call-center handoff
test (Dec. 21, 2026).

When an automated help desk passes a customer to a person, it must pick the
right desk. Rules settle the clear-cut cases. A decision model picks the desk
when it is sure enough to clear the bar. The LLM picks only what is left.

The test in the post found that a decision model on a rented server cost more
than the LLM at small volume. `break_even_volume` finds the monthly volume
where the chain starts to cost less than sending everything to the LLM, using
your own prices.

- `chain.py`: `pick_desk`, `tally`, `monthly_cost`, `decision_model_pays`,
  `break_even_volume`.
- `made_up.py`: six made-up conversations with the right desk marked, and
  stand-in models. No real customers.
- `run.py`: shows who picked each desk, then the cost at three volumes with
  example prices. The prices are placeholders, not anyone's real prices.
- `test_chain.py`: 13 tests.

The bar and the cost model are my sketch, not NTT East's code. Results are
expected, not measured.

```
python3 run.py
python3 -m unittest -q
```

Standard library only.
