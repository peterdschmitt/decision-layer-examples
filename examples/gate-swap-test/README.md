# Test a new decision model behind the same bar before you switch

**Area:** any process where an AI model makes many small matching calls, such as matching a receipt to a supplier. **Model:** a decision model that gives each option a percentage, plus a slower reasoning LLM that reads the source document when the decision model is unsure. **Status:** checked offline with made-up receipts and two made-up decision models. Model calls not run by us (expected, not measured).

The pattern is based on Everyday AI's post [Jev-enomics](https://witheveryday.ai/field-notes/jev-enomics) (Tom Edwards, Dec. 10, 2026). Everyday trained its own decision model for supplier matching. It got 96% of first picks right against 89% for Jev, but under Everyday's production rules it let through 1.6% of requests as wrong matches against 0.4% for Jev. This is our own code, not Everyday's. Decision Layer is independent and is not affiliated with Everyday AI or TypeSafe.

## In plain words

**What the decision model does.** For each receipt, it gives a percentage to every supplier on the list, and to "no match." It never writes.

**The bar and the lead.** A pick goes straight through only when it reaches the bar (80%) and beats the second pick by the lead (15 points). Otherwise the receipt goes to the reasoning LLM.

**What the LLM does.** It reads the source document and picks the supplier. It only sees the receipts the decision model was unsure about.

**When something fails.** A percentage outside 0 to 100%, or an answer with fewer than two options, sends the receipt to the LLM.

**The three numbers.** `gate_report` counts useful matches (right and straight through), wrong matches let through, and load on the LLM. `safe_to_switch` says no if wrong matches rise, whatever the accuracy.

## What to expect

Expected, not measured. With the 20 made-up receipts in `made_up.py`:

| Made-up model | First picks right | Useful matches | Wrong matches let through | Sent to the LLM |
| --- | --- | --- | --- | --- |
| Steady (unsure when wrong) | 85% | 15 | 0 | 5 |
| Bold (sure when wrong) | 90% | 18 | 2 | 0 |

The bold model is more accurate and sends nothing to the LLM, yet its two mistakes go straight into the books. These numbers come from data we wrote to show the arithmetic. They say nothing about how any real model performs. Check your bar on your own past receipts before you rely on it.

## For builders

Python 3.10 or newer, standard library only.

```bash
python3 -m unittest test_gate   # 12 offline tests, from this folder
python3 run.py                  # compare the two made-up models behind the same bar
```

### Files

- `gate.py`: `match_supplier`, `first_pick_accuracy`, `gate_report`, `safe_to_switch`, and the `BAR` and `LEAD` settings.
- `made_up.py`: 20 made-up receipts, two made-up decision models and a stand-in reasoning LLM.
- `run.py`: prints the three numbers for each model.
- `test_gate.py`: 12 tests.
