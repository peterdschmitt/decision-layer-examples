# Form filing with a bar set on one group and tested on another

An LLM fills in every field of a form, or says "not on this form". A decision model is asked one
yes-or-no question per value: is this right? Values it is sure enough about are filed. The rest
go to a person, with the LLM's guess already filled in.

"Sure enough" is the bar. `set_bar` picks the lowest bar whose filed values met your target on
past forms with known answers. Then you lock it and test it on forms it has never seen.

Everything here is made up: no real forms, people, companies or models. `made_up_forms.py`
stands in for both the LLM and the decision model. Results are expected, not measured.

## Run it

    python3 run.py
    python3 -m unittest test_filing

## What it shows

- A bar set on 300 made-up forms for 95% right lands near 95% on 500 unseen ones.
- Asking for 98% files far fewer values.
- Field by field, one hard field ("foreign client") misses the target even when the total meets it.
  Check each field on its own before you trust the total.
- Blanks ("not on this form") are filed less often than values.
- Any error from the decision model sends the value to a person.

## Files

- `filing.py`: `file_form`, `set_bar`, and per-field and blank-versus-value scores.
- `made_up_forms.py`: made-up forms, plus stand-ins for the LLM and the decision model.
- `run.py`: prints the results above.
- `test_filing.py`: 12 tests, standard library only.
