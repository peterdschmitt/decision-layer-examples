"""Run both made-up decision models through the same bar and print the three numbers."""
from gate import first_pick_accuracy, gate_report, safe_to_switch
from made_up import RECEIPTS, SUPPLIERS, steady, bold, reasoning_llm


def main():
    reports = {}
    for label, model in (("steady", steady), ("bold", bold)):
        acc = first_pick_accuracy(RECEIPTS, SUPPLIERS, model)
        rep = gate_report(RECEIPTS, SUPPLIERS, model, reasoning_llm)
        reports[label] = rep
        print(f"{label:7s} first picks right {acc:.0%} | useful {rep['useful']} | "
              f"wrong let through {rep['wrong']} | sent to the LLM {rep['llm_load']} of {rep['total']}")
    verdict = "yes" if safe_to_switch(reports["steady"], reports["bold"]) else "no"
    print(f"Safe to switch from steady to bold? {verdict}")


if __name__ == "__main__":
    main()
