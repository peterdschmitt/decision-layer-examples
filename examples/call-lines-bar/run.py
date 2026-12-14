"""Run two features over the made-up calls. Expected, not measured."""

from calls import answer_from_calls, share_of_text_sent
from made_up import CALLS, decision_model, llm_write

JOBS = [
    ("competitor_alert", "Does the buyer mention a competitor?"),
    ("pain_point_summary", "Does the buyer describe a pain point?"),
]

if __name__ == "__main__":
    for feature, question in JOBS:
        out = answer_from_calls(CALLS, question, decision_model, llm_write, feature)
        print(f"== {feature}")
        print("   calls sent to the LLM:", ", ".join(out["sent"]) or "none")
        print(f"   share of call text the LLM saw: {share_of_text_sent(CALLS, out['sent']):.0%}")
        print("   LLM wrote:", out["answer"])
    print("\nMade-up calls and percentages. Expected, not measured.")
