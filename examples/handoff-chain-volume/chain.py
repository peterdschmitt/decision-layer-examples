"""Pick the right desk for a handoff: rules, then a decision model, then an LLM.

Also answers the money question from the post: at what monthly volume does a
decision model on a rented server cost less than sending every case to an LLM?
All prices are inputs. None are measured.
"""
BAR = 0.85
DESKS = ["billing", "delivery", "tech support", "front desk"]


def pick_desk(convo, rules, decide, llm_pick, desks=DESKS):
    desk = rules(convo)
    if desk:
        return desk, "rule"
    best, sure = decide(convo, desks)[0]
    if sure >= BAR:
        return best, "decision model"
    return llm_pick(convo, desks), "llm"


def tally(convos, rules, decide, llm_pick):
    """Count who picked each desk and how many picks were right."""
    who = {"rule": 0, "decision model": 0, "llm": 0}
    right = 0
    for c in convos:
        desk, how = pick_desk(c["text"], rules, decide, llm_pick)
        who[how] += 1
        right += desk == c["desk"]
    return who, right


def monthly_cost(per_month, server_per_month, llm_per_call, share_to_llm):
    """Cost of the chain: the server costs the same busy or idle."""
    with_dm = server_per_month + per_month * share_to_llm * llm_per_call
    llm_only = per_month * llm_per_call
    return with_dm, llm_only


def decision_model_pays(per_month, server_per_month, llm_per_call, share_to_llm):
    with_dm, llm_only = monthly_cost(per_month, server_per_month, llm_per_call, share_to_llm)
    return with_dm < llm_only


def break_even_volume(server_per_month, llm_per_call, share_to_llm):
    """Smallest monthly volume at which the chain costs less than LLM only.
    Returns None if the chain can never win (every case still goes to the LLM)."""
    saved_per_case = llm_per_call * (1 - share_to_llm)
    if saved_per_case <= 0:
        return None
    n = int(server_per_month // saved_per_case) + 1
    # Correct for floating-point rounding so the answer is exact.
    while not decision_model_pays(n, server_per_month, llm_per_call, share_to_llm):
        n += 1
    while n > 1 and decision_model_pays(n - 1, server_per_month, llm_per_call, share_to_llm):
        n -= 1
    return n
