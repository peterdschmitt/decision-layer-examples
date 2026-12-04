# Shortlist records against a rulebook: the LLM writes the questions, a decision model answers them

**Area:** finding the few records that meet a set of rules in a large pile, such as patients for a clinical trial. **Model:** an LLM reads only the rules, once, and turns each into a narrow question with fixed answers. A decision model answers every question for every document, with a percentage. Code ranks the records by the chance they meet every rule. People decide who to contact. **Status:** checked offline with a made-up trial and made-up patients. Model calls not yet run by us (expected, not measured).

The pattern follows a study by researchers at Mass General Brigham, Harvard Medical School and MIT, posted Oct. 19, 2026 ([A general-purpose System One decision model for clinical records](https://arxiv.org/abs/2610.27099)). This is our own code, not theirs. Decision Layer is independent and is not affiliated with any of them.

## In plain words

**What the LLM does.** It reads the trial's rules and writes one question per rule, such as "Is the patient getting drugs to raise blood pressure?" It never sees a record.

**What the decision model does.** For each question and each document, it gives a percentage for "yes", "no" and "not documented". The highest "yes" across a patient's documents counts.

**How the ranking works.** Code multiplies the chances: "yes" for each rule that must hold, "not yes" for each rule that excludes. A rule with no record counts against the patient, as in the study.

**What it is compared with.** Keyword search, which counts the rules' own words in each record. Charts often say the same thing in other words, such as "levophed drip" for vasopressor therapy, so keyword search misses them.

## What to expect

Expected, not measured. On the made-up data in `made_up_trial.py` (200 patients, 27 eligible by the answer key we wrote), `run.py` gives:

| method | eligible in a shortlist of 20 | ranking score, 0 to 1 |
| --- | --- | --- |
| LLM questions + decision model | 20 | 1.00 |
| Keyword search | 14 | 0.70 |

The stand-in decision model knows the different ways a chart says each fact, which is the point of the pattern. These numbers come from data we made up to show the arithmetic. They say nothing about how any model performs. Build your own answer key from past records, graded by people, before you rely on a ranking.

## For builders

Python 3.10 or newer, standard library only, no key needed.

```bash
python3 -m unittest test_screen   # 23 offline tests, from this folder
python3 run.py                    # both methods on the made-up trial
```

To go live, replace `stand_in_llm` and `stand_in_decide` with your own calls:

- `llm_write_questions(rules) -> [{"text": ..., "kind": "include" | "exclude"}]`. Write each rule plainly, one condition per rule, before the first run.
- `decide(question, document, ["yes", "no", "not documented"]) -> {option: probability}`, adding up to about 1. Anything else is refused.

Keys, if your models need them, are read from your environment by your own code. Nothing here prints or logs them. Patient records should stay on your own machines.

### Files

- **`screen.py`**: `check_questions`, `read_answer`, `chance_eligible`, `rank`, `screen` (the whole pattern), `keyword_rank` (the baseline), `eligible_in` and `ndcg` (scoring).
- **`made_up_trial.py`**: made-up rules, questions, patients and answer key, with stand-ins for both models.
- **`test_screen.py`**: offline tests of the checks, the chance arithmetic, missing records, ranking, that the LLM sees only the rules, and the scoring.
- **`run.py`**: both methods on the made-up trial.
