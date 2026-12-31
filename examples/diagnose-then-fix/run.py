from layer import compare, share
from made_up import gather_clues, items, passes, setups

r = compare(items(), setups(), gather_clues, passes)
for name, row in r.items():
    print(name, row)
print("split cost as share of LLM doing both:", share(r["split"], r["llm_both"], "cost"))
print("split time as share of LLM doing both:", share(r["split"], r["llm_both"], "seconds"))
