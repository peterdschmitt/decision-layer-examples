"""Compare one-at-a-time, one-request ranking and a 50% cut on a made-up catalog."""

from made_up_catalog import QUESTIONS, TABLES, big_catalog
from rank import cut_at_bar, rank_one_at_a_time, rank_tables, recall
from toy_decider import decide


def is_copy(name):
    return "_copy" in name or name.startswith("tmp_") or name.endswith("_old")


def main():
    rows = {"one at a time, top 5": [], "one request, top 5": [], "cut at 50%": []}
    copies = {"one at a time, top 5": 0, "one request, top 5": 0}
    for q in QUESTIONS:
        alone = rank_one_at_a_time(q["text"], TABLES, decide)
        together = rank_tables(q["text"], TABLES, decide)
        cut = cut_at_bar(q["text"], TABLES, decide)
        rows["one at a time, top 5"].append(recall(alone, q["needed"]))
        rows["one request, top 5"].append(recall(together, q["needed"]))
        rows["cut at 50%"].append(recall(cut, q["needed"]))
        copies["one at a time, top 5"] += sum(is_copy(n) for n in alone)
        copies["one request, top 5"] += sum(is_copy(n) for n in together)
        print(f"- {q['text']}\n    one request: {together}\n    cut at 50%: {cut}")
    print()
    for name, values in rows.items():
        print(f"{name:22s} needed tables kept: {sum(values) / len(values):.0%}")
    for name, count in copies.items():
        print(f"{name:22s} lookalike copies shown to the agent: {count}")
    big = big_catalog()
    picked = rank_tables(QUESTIONS[0]["text"], big, decide)
    print(f"\nCatalog of {len(big)} tables, two rounds: top pick {picked[0]}")


if __name__ == "__main__":
    main()
