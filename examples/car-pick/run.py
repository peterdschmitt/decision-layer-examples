from layer import run, agreement, allowed
from made_up import cars, buyers, decide, llm_pick, true_best

if __name__ == "__main__":
    car_list, buyer_list = cars(), buyers()
    result = run(buyer_list, car_list, decide, llm_pick)
    for who, n in result["who"].items():
        print(f"picked by {who}: {n} of {len(buyer_list)}")
    print("picks that broke a budget, seat or parking limit:", result["broken_limits"])
    print(f"cost compared with asking the large LLM every time: {result['cost_vs_llm_only']:.0%}")
    reference = {b["id"]: true_best(b, allowed(b, car_list)) for b in buyer_list if allowed(b, car_list)}
    print(f"picks matching the made-up right answer: {agreement(result['picks'], reference):.0%}")
