from layer import cost_share, evaluate, passes
from made_up import PRICES, ask_llm, check_one, check_two, items

data = items()
route, alone = evaluate(data, check_one, check_two, ask_llm, PRICES)
print("route:", route)
print("LLM alone:", alone)
print("route cost as share of LLM alone: %.0f%%" % (100 * cost_share(route, alone)))
print("limits:", passes(route, alone, 400, 300))
