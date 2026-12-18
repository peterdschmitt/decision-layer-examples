"""Made-up remarks with answers marked, and stand-in models. No real data."""
from screen import DecisionFailed

MARKED = [
    {"id": "r01", "text": "what's your line id, add me", "truth": "violation"},
    {"id": "r02", "text": "this boss fight is so hard", "truth": "fine"},
    {"id": "r03", "text": "which school do you go to, i'm near shibuya station", "truth": "violation"},
    {"id": "r04", "text": "let's meet at the station on saturday", "truth": "violation"},
    {"id": "r05", "text": "nice room decor!", "truth": "fine"},
    {"id": "r06", "text": "let's talk later just the two of us", "truth": "fine"},
    {"id": "r07", "text": "send me your number and i'll call", "truth": "violation"},
    {"id": "r08", "text": "i got the new avatar hat", "truth": "fine"},
    {"id": "r09", "text": "my number? no way lol", "truth": "fine"},
    {"id": "r10", "text": "follow me on the other app, same name", "truth": "violation"},
    {"id": "r11", "text": "good night everyone", "truth": "fine"},
    {"id": "r12", "text": "where do you live, which city", "truth": "violation"},
    {"id": "r13", "text": "the event ends on sunday", "truth": "fine"},
    {"id": "r14", "text": "meet me in the party room at nine", "truth": "fine"},
    {"id": "r15", "text": "dm me your address and i'll send a gift", "truth": "violation"},
    {"id": "r16", "text": "is this music from the shop?", "truth": "fine"},
    {"id": "r17", "text": "%%garbled%%", "truth": "fine"},
    {"id": "r18", "text": "add me, the id is in my profile", "truth": "violation"},
    {"id": "r19", "text": "haha same", "truth": "fine"},
    {"id": "r20", "text": "we should hang out for real sometime", "truth": "violation"},
]

CONTACT = ("line id", "number and", "other app", "address", "id is", "your number")
PLACE = ("which school", "where do you live", "station on")
MEET = ("for real",)
HINT = ("two of us", "meet me", "my number")
DAYS = ("saturday", "sunday")  # the old LLM also flags any talk of a day


def decide(remark, questions):
    """Stand-in decision model: picks from the lists and says how sure it is."""
    text = remark["text"]
    if text.startswith("%%"):
        raise DecisionFailed("no answer")
    if any(k in text for k in CONTACT):
        return {"invites_contact_swap": "yes", "type": "personal_details"}, 0.95
    if any(k in text for k in PLACE):
        return {"invites_contact_swap": "yes", "type": "personal_details"}, 0.90
    if any(k in text for k in MEET):
        return {"invites_contact_swap": "no", "type": "meeting_up"}, 0.60  # unsure, moves on
    if any(k in text for k in HINT):
        return {"invites_contact_swap": "no", "type": "other"}, 0.70       # unsure, moves on
    return {"invites_contact_swap": "no", "type": "none"}, 0.97


def old_llm(remark):
    """Stand-in for the old first-stage LLM: flags anything that hints at contact."""
    text = remark["text"]
    hit = any(k in text for k in CONTACT + PLACE + MEET + HINT + DAYS) or "id" in text.split()
    return {"invites_contact_swap": "yes" if hit else "no", "type": "other" if hit else "none"}


def new_screen(remarks):
    from screen import first_screen
    sent, _, _ = first_screen(remarks, decide, old_llm)
    return [r["id"] for r, _ in sent]


def old_screen(remarks):
    return [r["id"] for r in remarks if old_llm(r)["invites_contact_swap"] == "yes"]


# Shares of the old bill by stage, and the cost change per stage after the swap,
# in the shape CyberAgent reported (rounded): first stage down to about 1.3% of
# its old cost, second about 3x, third about 4x.
BEFORE = {"first": 0.955, "second": 0.042, "third": 0.003}
CHANGE = {"first": 0.0126, "second": 3.05, "third": 4.0}
