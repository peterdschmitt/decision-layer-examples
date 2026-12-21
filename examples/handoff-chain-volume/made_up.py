"""Made-up handoff conversations and stand-in models. No real customers."""

CONVOS = [
    {"text": "Calling the billing hotline about my invoice", "desk": "billing"},
    {"text": "Package arrived but my card was charged twice", "desk": "billing"},
    {"text": "My parcel never came and tracking is stuck", "desk": "delivery"},
    {"text": "The router keeps dropping the connection", "desk": "tech support"},
    {"text": "I want to talk about several things at once", "desk": "front desk"},
    {"text": "Charged again after I cancelled, and the box is late", "desk": "billing"},
]


def rules(text):
    """Clear-cut cases only, like a dedicated line."""
    if "billing hotline" in text:
        return "billing"
    return None


SURE = {
    "charged twice": ("billing", 0.93),
    "never came": ("delivery", 0.95),
    "router": ("tech support", 0.91),
}


def decide(text, desks):
    """Stand-in decision model: desks ranked best first with a percentage."""
    for phrase, (desk, sure) in SURE.items():
        if phrase in text:
            rest = [(d, round((1 - sure) / 3, 3)) for d in desks if d != desk]
            return [(desk, sure)] + rest
    return [(desks[0], 0.40), (desks[1], 0.35)] + [(d, 0.125) for d in desks[2:]]


def llm_pick(text, desks):
    """Stand-in LLM: right on the made-up unclear cases."""
    if "cancelled" in text:
        return "billing"
    return "front desk"
