from layer import explore, run_stage
from made_up import App, bugs_seen, decision_model

app = App()
result, log = run_stage(app, decision_model, "log weight save", ["Saved weight"])
print("stage:", result, "in", len(log), "steps")

app = App()
pressed, log = explore(app, decision_model, 25)
print("explored", len(pressed), "buttons; bought anything:", app.bought)
print("screens to look at:", bugs_seen(app))
