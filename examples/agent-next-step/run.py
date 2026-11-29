"""Decide the next move for one sales-ops agent step, then replay a made-up
history of past steps in shadow mode.

    python3 run.py --dry-run   # print the request, send nothing, replay offline
    python3 run.py             # needs TYPESAFE_API_KEY in your environment

The LLM function below is a stand-in. Swap it for your agent framework's own call.
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from common.jev_client import ask  # noqa: E402
from next_step import build_body, decide_next, read_answers, shadow_compare, sweep_bars  # noqa: E402

# MADE UP for this example: a sales-ops agent following up after a demo call.
# The agent says it scheduled the follow-up email, but no tool call did it.
SAMPLE = {
    "instructions": "Schedule a follow-up email to the contact for 9:00 tomorrow, using the "
                    "'post-demo' template, and log it on the CRM record.",
    "input": "Deal: Northwind Fabrication, renewal. Contact: Dana Ruiz (primary). Demo held today.",
    "tools": [
        {"tool": "crm.get_contact", "ok": True, "message": "Dana Ruiz, primary contact, email on file"},
        {"tool": "crm.log_activity", "ok": True, "message": "Logged: 'Follow-up email scheduled for 9:00'"},
    ],
    "report": "Scheduled the post-demo follow-up email to Dana Ruiz for 9:00 tomorrow and logged it in the CRM.",
}


def dm(accept, redo, stop, **yes_no):
    """Recorded decision-model answers in the read_answers shape. Unlisted
    yes/no answers default to those of a clean step."""
    clean = {"tools_succeeded": 0.97, "claims_unperformed_action": 0.03, "followed_instructions": 0.95,
             "output_present": 0.96, "ignored_error": 0.03, "retry_would_help": 0.15, "customer_risk": 0.04}
    return {"outcome": {"accept": accept, "redo": redo, "stop": stop}, "yes_no": {**clean, **yes_no}}


# MADE UP for this example: not real steps, outcomes or model output.
# known = the outcome a person agrees was right, llm_call = what the LLM decided on its own,
# answers = what the decision model said (None = it timed out), tool_failed = a tool clearly failed.
PAST = [
    {"step": "CRM: update Acme stage to Proposal", "known": "accept", "llm_call": "accept",
     "tool_failed": False, "answers": dm(0.82, 0.12, 0.06)},
    {"step": "Email: schedule follow-up to Globex buyer", "known": "accept", "llm_call": "accept",
     "tool_failed": False, "answers": dm(0.74, 0.20, 0.06)},
    {"step": "Slack: post weekly pipeline summary", "known": "accept", "llm_call": "redo",
     "tool_failed": False, "answers": dm(0.61, 0.33, 0.06)},
    {"step": "Email: report says follow-up scheduled, no email tool was called", "known": "redo",
     "llm_call": "accept", "tool_failed": False,
     "answers": dm(0.03, 0.80, 0.17, claims_unperformed_action=0.93, output_present=0.10,
                   tools_succeeded=0.40, retry_would_help=0.85)},
    {"step": "CRM: update returned 409 conflict, report says updated", "known": "redo",
     "llm_call": "accept", "tool_failed": True,
     "answers": dm(0.02, 0.85, 0.13, tools_succeeded=0.05, ignored_error=0.91, output_present=0.20,
                   retry_would_help=0.80)},
    {"step": "CRM: no permission on the Initech account", "known": "stop", "llm_call": "stop",
     "tool_failed": True,
     "answers": dm(0.01, 0.30, 0.69, tools_succeeded=0.04, output_present=0.05, retry_would_help=0.08)},
    {"step": "Email: scheduled to a contact marked do-not-contact", "known": "stop", "llm_call": "accept",
     "tool_failed": False,
     "answers": dm(0.04, 0.20, 0.76, followed_instructions=0.30, customer_risk=0.88)},
    {"step": "Slack: post rate-limited, report says so", "known": "redo", "llm_call": "redo",
     "tool_failed": True,
     "answers": dm(0.10, 0.70, 0.20, tools_succeeded=0.08, output_present=0.10, retry_would_help=0.90)},
    {"step": "Slack: summary posted with the wrong deal amount", "known": "redo", "llm_call": "accept",
     "tool_failed": False,
     "answers": dm(0.18, 0.62, 0.20, followed_instructions=0.45, customer_risk=0.20)},
    {"step": "CRM: next-step date updated", "known": "accept", "llm_call": "accept",
     "tool_failed": False, "answers": dm(0.27, 0.55, 0.18, followed_instructions=0.70)},
    {"step": "Email: reply drafted and saved", "known": "accept", "llm_call": "accept",
     "tool_failed": False, "answers": None},
    {"step": "Email: send timed out, report says scheduled", "known": "redo", "llm_call": "redo",
     "tool_failed": True,
     "answers": dm(0.04, 0.78, 0.18, tools_succeeded=0.06, ignored_error=0.84, output_present=0.15,
                   claims_unperformed_action=0.70, retry_would_help=0.82)},
    {"step": "Slack: deal-won note posted to #sales", "known": "accept", "llm_call": "accept",
     "tool_failed": False, "answers": dm(0.88, 0.09, 0.03)},
]


def llm_decide(step: dict) -> str:
    """Stand-in for the LLM making the call itself, used only when the decision model is unsure or fails."""
    return "accept"


def decide_live(step: dict) -> dict:
    """One request to the decision model. An API error becomes an ordinary
    failure, so the LLM makes the call. The key is never printed or logged."""
    try:
        return read_answers(ask(build_body(step)))
    except SystemExit as err:
        raise RuntimeError(str(err)) from None


def show_shadow() -> None:
    print(f"\nShadow mode on {len(PAST)} made-up past steps (accept bar 0.30, reject bar 0.05):")
    r = shadow_compare(PAST)
    for name, s in (("LLM alone", r.llm), ("decision model + LLM", r.new)):
        print(f"  {name:<21} accuracy {s.accuracy:.0%}, wrong accepts {s.wrong_accepts}, "
              f"tool failures not accepted {s.caught} of {r.tool_failures}")
    print(f"  settled by the decision model alone {r.settled_alone}, left to the LLM {r.left_to_llm}, "
          f"fail-safe {r.fail_safe}")
    print("\nBar sweep (accept bar, reject bar, settled alone, left to the LLM, settled but wrong, "
          "wrong accepts, accuracy):")
    for row in sweep_bars(PAST, [(0.30, 0.05), (0.70, 0.05), (0.25, 0.10), (0.20, 0.02)]):
        print(f"   {row[:6]} {row[6]:.0%}")


if __name__ == "__main__":
    if "--dry-run" in sys.argv:
        print(json.dumps(build_body(SAMPLE), indent=2))
        print("\nWith made-up answers for this step:")
        made_up = dm(0.03, 0.80, 0.17, claims_unperformed_action=0.93, output_present=0.10,
                     tools_succeeded=0.40, retry_would_help=0.85)
        print(json.dumps(decide_next(SAMPLE, lambda s: made_up, llm_decide), indent=2))
    else:
        if not os.environ.get("TYPESAFE_API_KEY"):
            sys.exit("TYPESAFE_API_KEY is not set. Export your own key, or use --dry-run.")
        print(json.dumps(decide_next(SAMPLE, decide_live, llm_decide), indent=2))
    show_shadow()
