"""An agent loop where the LLM writes and a decision model picks the next step.

The LLM writes each document. A decision model picks the next step from a fixed
list, including "stop". Plain code enforces the hard rules: a request cap and no
stopping while a document is missing. When the decision model is unsure (its top
step is below the bar), the LLM picks the step, as it did before.

Standard library only. The model functions are passed in, so this runs offline.
"""

STEPS = ["write_plan", "write_tasks", "write_check", "stop"]
NEEDED = ("plan", "tasks", "check")


class RunResult:
    def __init__(self):
        self.files = {}
        self.history = []
        self.calls = {"decide": 0, "llm_choose": 0, "write": 0}
        self.ended = None  # "done" or "cap"

    def requests(self):
        return sum(self.calls.values())


def run_agent(request, decide, write, llm_choose, bar=0.80, cap=80):
    """Run one request. decide may be None, meaning the LLM picks every step."""
    run = RunResult()
    while run.requests() < cap:
        if decide is not None:
            chances = decide(request, run.files, run.history, STEPS)
            run.calls["decide"] += 1
            step = max(chances, key=chances.get)
            if chances[step] < bar:
                step = llm_choose(request, run.files, run.history, STEPS)
                run.calls["llm_choose"] += 1
        else:
            step = llm_choose(request, run.files, run.history, STEPS)
            run.calls["llm_choose"] += 1
        if step not in STEPS:
            step = "stop"  # an answer that makes no sense is treated as a stop request
        run.history.append(step)
        if step == "stop":
            if all(name in run.files for name in NEEDED):
                run.ended = "done"
                return run
            continue  # hard rule: no stop with work missing
        if run.requests() >= cap:
            break
        name = step.removeprefix("write_")
        run.files[name] = write(name, request, run.files)
        run.calls["write"] += 1
    run.ended = "cap"
    return run


def cost(run, prices):
    """Total cost of a run in whatever units the prices use."""
    return sum(run.calls[kind] * prices[kind] for kind in run.calls)


def shortest_path(run):
    """True when the run wrote each needed document once and then stopped."""
    return run.ended == "done" and run.history == [f"write_{n}" for n in NEEDED] + ["stop"]
