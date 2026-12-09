"""Rank every option in one request, keep the top few, never cut on a percentage.

`decide(asks)` is your decision model. It takes {option_name: yes-or-no question}
and returns {option_name: chance of "yes"} between 0 and 1.
"""


def build_asks(question, tables):
    return {
        t["name"]: f"Does the agent need the table `{t['name']}` ({', '.join(t['columns'])}) to answer: {question}"
        for t in tables
    }


def top_names(chances, top):
    return sorted(chances, key=lambda k: (-chances[k], k))[:top]


def rank_tables(question, tables, decide, top=5, batch=190, keep_per_batch=10):
    """One request when the catalog fits. Otherwise two rounds: each batch, then each batch's best together."""
    asks = build_asks(question, tables)
    if len(asks) <= batch:
        return top_names(decide(asks), top)
    items = list(asks.items())
    best = {}
    for i in range(0, len(items), batch):
        part = dict(items[i:i + batch])
        for name in top_names(decide(part), keep_per_batch):
            best[name] = part[name]
    if len(best) > batch:
        raise ValueError("Second round is larger than one request; lower keep_per_batch or add a third round.")
    return top_names(decide(best), top)


def rank_one_at_a_time(question, tables, decide, top=5):
    """The approach Beetl dropped: each table judged alone, with nothing to compare it to."""
    chances = {}
    for name, ask in build_asks(question, tables).items():
        chances.update(decide({name: ask}))
    return top_names(chances, top)


def cut_at_bar(question, tables, decide, bar=0.5):
    """The approach Beetl advises against: drop every table below a percentage."""
    chances = decide(build_asks(question, tables))
    return [k for k in top_names(chances, len(chances)) if chances[k] >= bar]


def recall(picked, needed):
    """Share of the tables the agent needed that made it into the list."""
    return sum(1 for n in needed if n in picked) / len(needed)
