"""One question or five narrow ones, on made-up spam and made-up comments."""
from checks import SPAM_CHECKS, TOXIC_CHECKS, any_rule, call, lone_fires, score, spam_rule
from made_up_items import COMMENTS, MESSAGES, answer_key, stand_in_decide

ONE_SPAM = {"spam": "Is this text message spam?"}
ONE_TOXIC = {"toxic": "Is this comment toxic?"}


def run(items, checks, rule, label):
    key = answer_key()
    flags, records = {}, {}
    for text, _, _ in items:
        flags[text], records[text] = call(text, checks, rule, stand_in_decide)
    return score(flags, key, label), records


def run_all():
    one = lambda a: next(iter(a.values()))
    return {
        "spam, one question": run(MESSAGES, ONE_SPAM, one, "spam"),
        "spam, five questions": run(MESSAGES, SPAM_CHECKS, spam_rule, "spam"),
        "comments, one question": run(COMMENTS, ONE_TOXIC, one, "toxic"),
        "comments, five questions": run(COMMENTS, TOXIC_CHECKS, any_rule, "toxic"),
    }


if __name__ == "__main__":
    results = run_all()
    print(f"{'setup':28} {'right':>6} {'false alarms':>13} {'misses':>7}")
    for name, (s, _) in results.items():
        print(f"{name:28} {s['right']:>6.0%} {s['false_alarms']:>13} {s['misses']:>7}")
    _, records = results["comments, five questions"]
    print("\nOn clean comments, questions that were the only yes:", lone_fires(records, answer_key(), "toxic"))
