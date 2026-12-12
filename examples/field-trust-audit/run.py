from made_up_reports import QUESTIONS, ask_llm, decide, make_reports, past_rows
from reading import accuracy, fields_to_distrust, read_report

past = make_reports(300, seed=1)
new = make_reports(500, seed=2)

rows = past_rows(past)
pooled = [x for r in rows.values() for x in r]
print(f"Pooled on past reports: average chance {sum(p for p, _ in pooled)/len(pooled):.1%}, "
      f"right {sum(ok for _, ok in pooled)/len(pooled):.1%}")
for field, r in rows.items():
    print(f"  {field:16s} sure {sum(p for p, _ in r)/len(r):6.1%}  right {sum(ok for _, ok in r)/len(r):6.1%}")

distrust = fields_to_distrust(rows)
print("Fields to send to the LLM every time:", distrust)


def run(always_ask):
    results, sent = [], 0
    for rep in new:
        answers, who = read_report(rep, QUESTIONS, decide, ask_llm, bar=0.94, always_ask=always_ask)
        results.append((answers, rep["key"]))
        sent += sum(w == "llm" for w in who.values())
    return accuracy(results), sent / (len(new) * len(QUESTIONS))


for label, always in (("bar only", ()), ("bar + audit", tuple(distrust))):
    acc, share = run(always)
    print(f"New reports, {label:11s}: {acc:.1%} right, {share:.1%} of answers sent to the LLM")
