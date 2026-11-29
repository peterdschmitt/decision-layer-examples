# Decide each agent step's next move

**Area:** any multi-step work that LLM agents do across business tools: CRM updates, scheduled emails, Slack posts, tickets, orders. **Model:** a decision model that answers one choice question and seven yes/no questions in one request, plus the LLM agents that do all the work. **Status:** checked offline with made-up steps. Model calls not yet run by us (expected, not measured).

The pattern is based on ZoomInfo's talk [Your LLM Judge Is Hallucinating Too](https://www.youtube.com/watch?v=DQwcuXgAIA0) (Brian Kennedy, AI Engineer, November 2026), as reported in written recaps. This is our own code, not ZoomInfo's. Decision Layer is independent and is not affiliated with ZoomInfo or TypeSafe.

## In plain words

**What the LLM agents do.** They do the work, one step at a time. In this example a sales-ops agent follows up after a demo: it updates the CRM record, schedules a follow-up email and posts a summary to Slack. Each step leaves a trail of tool records (what the agent called, and whether it worked) and a short report from the agent saying what it did.

**What has to be decided after every step.** Should the work move on (accept), go back to the agent with feedback (redo), or stop? Until now an LLM made that call from the agent's report and the tool records. In ZoomInfo's test, as reported, that call was right 65% of the time. Agent reports can say things that the tool records do not back up, and an LLM reading them can believe them.

**What the decision model decides.** It decides what happens next with each step. In one request it answers "What should happen with this step?" with a percentage for accept, redo and stop. In the same request it answers seven yes/no questions that the tool records can settle, such as "Does the report claim an action that no tool call performed?" and "Is there a risk to a customer if this goes ahead?" It never writes a word. When a step goes back to the agent, the feedback is built by code from those yes/no answers.

**The two bars.** There is an accept bar (30% to start with) and a reject bar (5% to start with). When the chance of accept is at or above the accept bar, the step is accepted and the work moves on. When it is at or below the reject bar, the step is redone or stopped, whichever of the two is more likely. Both bars are dials. Raise the accept bar and fewer steps are accepted without the LLM. Lower the reject bar and fewer steps are sent back without it.

**When it's unsure.** Between the two bars, the LLM makes the call the way it did before. The decision model and the LLM each make the calls they are better placed to make.

**When something fails.** If the decision model is down or gives an answer that makes no sense, the LLM makes the call. If the LLM fails too, the work stops. A failure never lets a step through.

**Why shadow mode first.** Before you switch, take past steps where someone has marked the right outcome. Run the decision model beside the old way without letting it act, then compare: how often each one got the outcome right, how often each one accepted a step that should have gone back or stopped, and how many steps with a clearly failed tool each one let through. Then try several pairs of bars and see how many steps the decision model settles alone. The wrong accepts are the number to watch, because an accepted step is one nobody looks at again.

## What to expect

Expected, not measured. In the made-up history that ships with `run.py` (13 steps), the LLM alone gets 62% right with 4 wrong accepts. The decision model with the LLM for the unsure steps gets 92% right with 1 wrong accept, and settles 9 of the 13 steps alone. One of the made-up steps is an agent reporting that it scheduled an email when no tool call did it. The LLM accepted it and the decision model sent it back with the reason. Those numbers come from data we wrote ourselves to show the arithmetic. They say nothing about how any model performs. Run shadow mode on your own past steps before you rely on a bar.

## For builders

Python 3.10 or newer, standard library only.

```bash
python3 -m unittest test_next_step   # 28 offline tests, from this folder
python3 run.py --dry-run             # print the request, send nothing, replay the made-up history
TYPESAFE_API_KEY=... python3 run.py
```

The key is read from the environment when the request is sent and is never printed or logged.

### Files

- **`next_step.py`**: `build_body` (one choice question and seven yes/no questions), `read_answers`, `check`, `decide_next` (the rules), `feedback_reasons` and `feedback_text` (the redo feedback, built by code), `work_step` (the agent does a step, a redo goes back with feedback), `shadow_compare` and `sweep_bars`.
- **`test_next_step.py`**: offline tests of each band, the feedback, the fallbacks, invalid answers and the shadow arithmetic on a small hand-checked set.
- **`run.py`**: decides the next move for one sample step (the email that was never scheduled) and replays 13 made-up past steps. Its LLM function is a stand-in for your own call.

### What the decision model sees

`build_state(step)` lays out four things: the instructions for the step, its input, every tool call with SUCCESS or FAILURE and its message, and the agent's report. A step is `{"instructions", "input", "tools": [{"tool", "ok", "message"}], "report"}`.

The seven yes/no questions are in `YES_NO`. Each one names the answer that points to a problem. "Would retrying likely fix it?" points to none: it informs, it does not count against the step.

### The rules

`decide_next(step, decide, llm_decide, accept_bar=0.30, reject_bar=0.05)` returns `{"outcome", "by", "p_accept", "reasons", "feedback"}`, in this order:

1. The answers are checked. A missing or unknown option, a missing yes/no answer, a probability outside 0 to 1, or choice probabilities that do not add up to about 1 count as a failure.
2. P(accept) at or above `accept_bar`: `"accept"`, `"by": "decision model"`.
3. P(accept) at or below `reject_bar`: `"redo"` or `"stop"`, whichever is more likely (a tie stops), `"by": "decision model"`.
4. In between, or the decision model failed: the LLM's own call, `"by": "LLM"`.
5. The LLM failed or named an outcome that doesn't exist: `"stop"`, `"by": "fail-safe"`.

A redo carries `reasons`: every yes/no question answered in the problem direction with a probability of 0.5 or more, with a fixed note for each. `feedback` joins the notes into the message the agent gets. If the decision model failed, a redo carries no reasons.

`work_step(task, agent, decide, llm_decide, max_redos=2)` runs the loop: `agent(task, feedback)` does the step, the next move is decided, and a redo sends the agent back with the feedback. After `max_redos` redos the work stops with `"by": "redo limit"`.

### Shadow mode

Each past step needs the right outcome (`known`), the LLM's recorded call (`llm_call`), the decision model's answers (`answers`, or `None` if it failed) and a flag for a clearly failed tool (`tool_failed`). `shadow_compare(cases, accept_bar, reject_bar)` replays the new rules with the recorded answers and uses the recorded LLM call as the backup. That is exactly what the LLM would have said, since it already said it.

It returns, for the LLM alone and for the new way: accuracy, wrong accepts, and how many tool-failure steps were not accepted (`caught`). It also counts the steps the decision model settled alone, the ones left to the LLM, and any fail-safe stops.

`sweep_bars(cases, pairs)` returns `(accept_bar, reject_bar, settled alone, left to the LLM, settled but wrong, wrong accepts, accuracy)` for each pair. Pick the pair where wrong accepts are a number you can live with, and re-check it on fresh steps.

### Where it breaks

- The questions can only be answered from what is in the tool records. If a tool logs "OK" without saying what it did, add that detail to the record first.
- The `known` outcomes are only as good as the person who marked them. Have two people mark a sample and see how often they agree.
- A low accept bar settles many steps alone. Watch the wrong accepts in shadow mode before you lower it further.
- Adding or rewording a question changes the answers. Re-run shadow mode and the sweep before you rely on the old bars.
- Pin the model version and re-test before moving to a new one.
