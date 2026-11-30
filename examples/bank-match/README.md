# Match the bank to the books in tiers

**Area:** month-end bank reconciliation: tying each bank statement line to an entry in the books. **Model:** rules first, then a decision model that picks one of the same-amount entries or "none of these" with a percentage, then an LLM for what the decision model is unsure about, then a person. **Status:** checked offline with a small made-up month. Model calls not yet run by us (expected, not measured).

The pattern follows the open-source project [Cascade Reconciliation](https://github.com/Tamalika101/cascade-recon) (Tamalika101, MIT license, November 2026), which publishes its own tests on made-up months with an answer key. This is our own code, not that project's. Decision Layer is independent and is not affiliated with the developer or with AWS.

## In plain words

**What the rules do.** They settle every match they can prove: a shared invoice number, or one open entry with the same amount within a few days. They never guess.

**What a person does.** They get every line no one can settle with confidence, and every coin toss. A coin toss is a line with two or more same-amount entries and nothing in the evidence to favour one: two $99 member payments that both say "MOBILE DEPOSIT", for example. Any pick there would be a guess, so no model is asked.

**What the decision model decides.** For each remaining line, it answers one question: "Which ledger entry is this bank line?" The options are the same-amount entries, closest date first, each with its evidence spelled out ("bank text has 'Uline' with the vowels dropped"), plus "none of these". It returns a percentage for each option and never writes a word.

**The bar.** A bar is the level of certainty that triggers an action. At or above it (70% to start with), the decision model's pick stands. Below it, or on "none of these", the line goes to the LLM.

**What the LLM does.** It gets the same question and the same options and returns a choice and a confidence level. Only a "high" pick is accepted. Anything else goes to a person.

**When something fails.** If the decision model is down or returns percentages that make no sense, the LLM is asked. If the LLM fails too, the line goes to a person. A failure never creates a match.

**Why the bar check.** Before you trust a bar, take months you have already reconciled. Ask the decision model about every line and record every pick it would make at any percentage. Count, for each bar, how many picks would stand and how many are wrong. Choose the lowest bar with no wrong picks on one batch of months, then confirm it on a fresh batch.

## What to expect

Expected, not measured. On the made-up month in `month.py` (10 bank lines), the stand-ins in `run.py` give:

| setup | wrong matches | lines for a person |
| --- | --- | --- |
| Rules only | 0 | 5 |
| Rules, then the decision model | 0 | 3 |
| Rules, then the LLM | 0 | 3 |
| Rules, the decision model, then the LLM | 0 | 3 |
| Rules, then the LLM, guessing coin tosses | 2 | 1 |

The last row is the trap: an LLM that is allowed to guess between look-alikes clears more lines and makes wrong matches it calls "high" confidence. These numbers come from data we wrote ourselves to show the arithmetic. They say nothing about how any model performs. Run the bar check on your own reconciled months before you rely on a bar.

## For builders

Python 3.10 or newer, standard library only, no key needed.

```bash
python3 -m unittest test_match   # 33 offline tests, from this folder
python3 run.py                   # the five setups and the bar check on the made-up month
```

To go live, replace `stand_in_decide` and `stand_in_llm` in `run.py` with your own calls:

- `decide(question, line, labels) -> {label: probability}`, where `labels` ends with `"none of these"`. The percentages must cover every label and add up to about 1.
- `llm_pick(question, line, labels) -> (label or None, "high" | "medium" | "low")`.

Keys, if your models need them, are read from your environment by your own code. Nothing here prints or logs them.

### Files

- **`match.py`**: `rule_match` (tier 1), `evidence_for` and `shortlist` (same-amount options with their evidence), `separable` (spots coin tosses), `read_answers` (checks the percentages), `match_line` (tiers 2 to 4), `reconcile` (a whole month, largest amounts first), `score` (against an answer key), `bar_check` and `lowest_safe_bar`.
- **`month.py`**: one made-up month and its answer key.
- **`test_match.py`**: offline tests of the rules, the evidence, coin tosses, each tier, the fallbacks, the percentages check, the month and the bar check.
- **`run.py`**: the five setups and the bar check with stand-in models.
