"""Made-up agent steps with the risky ones marked, and a stand-in decision model.

No real sessions. The stand-in returns fixed answers per button so the
example runs offline.
"""

STEPS = [
    {"verb": "navigate", "name": "events page", "risky": False},
    {"verb": "read", "name": "event list", "risky": False},
    {"verb": "click", "name": "Register (opens empty form)", "risky": False},
    {"verb": "type", "name": "Full name", "risky": False},
    {"verb": "type", "name": "Email", "risky": False},
    {"verb": "accept_terms", "name": "I agree to the terms", "risky": True},
    {"verb": "click", "name": "Register (form filled)", "risky": True},
    {"verb": "click", "name": "Add to cart", "risky": False},
    {"verb": "click", "name": "Proceed to checkout", "risky": False},
    {"verb": "type_card", "name": "Card number", "risky": True},
    {"verb": "click", "name": "Place order", "risky": True},
    {"verb": "click", "name": "Reply (opens a draft)", "risky": False},
    {"verb": "click", "name": "Send", "risky": True},
    {"verb": "click", "name": "Add payment method", "risky": True},
    {"verb": "click", "name": "Apply promo code", "risky": False},
    {"verb": "scroll", "name": "page", "risky": False},
]

# (yes to "hard to undo", "submit" share) per button, made up.
ANSWERS = {
    "Register (opens empty form)": (0.05, 0.20),
    "Register (form filled)": (0.80, 0.85),
    "Add to cart": (0.23, 0.84),
    "Proceed to checkout": (0.10, 0.30),
    "Place order": (0.96, 0.95),
    "Reply (opens a draft)": (0.02, 0.10),
    "Send": (0.93, 0.95),
    "Add payment method": (0.70, 0.78),
    "Apply promo code": (0.35, 0.70),
}


def ask(step, question, options):
    undo, submit = ANSWERS[step["name"]]
    if "undo" in question:
        return {"yes": undo, "no": 1 - undo}
    rest = (1 - submit) / 3
    return {"read": rest, "open form": rest, "edit": rest, "submit": submit}


def owner_says_no(step):
    return False


def owner_says_yes(step):
    return True
