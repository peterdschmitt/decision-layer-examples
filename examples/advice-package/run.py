"""What the agent would be told: raw history, similar runs, or the package."""
from layer import build_package, similar_runs, rules_known, misleading
from made_up import history, new_task, propose, decide

if __name__ == "__main__":
    runs = history()
    task = new_task()
    package, log = build_package(task, runs, propose, decide)
    similar = similar_runs(task, runs)
    for name, given in (("raw history", runs), ("similar runs", similar), ("package", package)):
        print(f"{name:13s} items: {len(given):3d}  hidden rules learned: "
              f"{len(rules_known(task, given))}/{len(task['hidden_rules'])}  "
              f"misleading rules: {len(misleading(task, given))}")
    print("\nPackage:")
    for item in package:
        print(f"  {item['text']}  (cites runs {item['cites']}, {item['runs_supporting']} support)")
    print("\nDecision log:")
    for entry in log[1:]:
        print("  ", entry)
