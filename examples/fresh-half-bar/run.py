"""Compare a bar set on all the documents with bars set on one half and scored on the other."""

from bar import accuracy, fresh_half_test, lowest_clean_bar, share_settled, sure_mistakes
from made_up_documents import make


def main():
    items, llm_right = make()
    bar = lowest_clean_bar(items)
    print(f"Bar {bar:.0%} chosen and scored on the same {len(items)} documents:")
    print(f"  settled by the decision model: {share_settled(items, bar):.0%}")
    print(f"  sure mistakes: {sure_mistakes(items, bar)}")
    print(f"  pair accuracy {accuracy(items, bar, llm_right):.1%} vs LLM alone {sum(llm_right) / len(llm_right):.1%}")
    result = fresh_half_test(items, llm_right, rounds=500)
    bars = sorted(result["bars"])
    print("\nBar set on one random half, scored on the other, 500 times:")
    print(f"  rounds where a sure mistake got through: {result['rounds_with_a_sure_mistake']:.0%}")
    print(f"  rounds where the pair fell short of the LLM: {result['rounds_short_of_llm']:.0%}")
    print(f"  middle bar chosen: {bars[len(bars) // 2]:.2f}")


if __name__ == "__main__":
    main()
