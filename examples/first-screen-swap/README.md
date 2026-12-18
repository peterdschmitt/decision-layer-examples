# First-screen swap: a decision model in front of the LLM stages

Matches the Decision Layer post on CyberAgent's Pigg Party voice-chat screen (Dec. 18, 2026).

A moderation flow has three AI stages and people at the end. The first stage used
to be an LLM that wrote a verdict and a reason for every remark. Here a decision
model takes that first stage instead. It answers two fixed questions about each
remark and decides what happens next: stop here, or move on to the later LLM
stages, which re-read the remark and write the reason. People make the final call.

What the example does:

1. **Tests the swap first.** `compare` runs the old and new first screens on
   remarks people already marked. `ready` refuses the swap if the new screen
   misses more real violations than the old one.
2. **Screens remarks.** `first_screen` sends a remark on if the answer is "yes",
   if it names any type of harm, or if a "no" is below the bar (unsure). If the decision model fails or gives an
   answer outside the lists, the old LLM answers instead.
3. **Shows the bill.** `bill_after` turns per-stage cost changes into shares of the
   old bill, so a rise in the later stages is visible next to the drop in the first.

Everything is made up: the remarks, the stand-in models and the bill shape (rounded
to the shape CyberAgent reported). The bar is my addition: CyberAgent did not
describe one. Results are expected, not measured.

```
python3 run.py
python3 -m unittest -q
```

Standard library only.
