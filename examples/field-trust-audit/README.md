# Field trust audit: decision model first, LLM for the rest

A decision model answers every field of a report with a percentage. Answers that clear the bar
stand. The rest go to an LLM. Before you rely on the bar, check each field on its own: a field
where the decision model sounds sure but is often wrong goes to the LLM every time.

The pooled numbers can look fine while one field is badly off. This example has one such field,
"bone invaded", and shows the audit finding it on past reports and the fix holding on new ones.

Everything here is made up: no real reports, patients, hospitals or models.
`made_up_reports.py` stands in for both the decision model and the LLM. Results are expected,
not measured.

## Run it

    python3 run.py
    python3 -m unittest test_reading

## What it shows

- On 300 made-up past reports, the audit flags only "bone invaded".
- On 500 new reports, the bar alone lets that field's wrong answers through.
- Adding the audit sends that field to the LLM every time. Accuracy rises, and a bit more goes to the LLM.
- Any error from the decision model sends the field to the LLM, as before.

## Files

- `reading.py`: `read_report`, `fields_to_distrust` and `accuracy`.
- `made_up_reports.py`: made-up reports plus stand-ins for the decision model and the LLM.
- `run.py`: prints the results above.
- `test_reading.py`: 12 tests, standard library only.
