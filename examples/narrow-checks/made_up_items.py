"""Made-up messages and comments with an answer key, plus a stand-in decision model.

Each item carries hidden signs. The stand-in answers a narrow question yes when the
item has that sign, and answers the broad one-question call by surface look. None of
this is real data, and the numbers it gives say nothing about any real model."""

# (text, signs, label). "short" marks a casual text the broad question tends to flag.
MESSAGES = [
    ("You won a free cruise! Call 0800 now", {"prize", "action"}, "spam"),
    ("Claim your cash prize at the link below", {"prize", "link"}, "spam"),
    ("50% off all shoes this weekend only", {"promo"}, "spam"),
    ("Text WIN to 80888 for a chance at a gift card", {"prize", "action"}, "spam"),
    ("New ringtones every week, reply YES to subscribe", {"promo", "action"}, "spam"),
    ("Your parcel is waiting, open this link to pay the fee", {"link"}, "spam"),
    ("Cheap loans approved today, call us back", {"promo", "action"}, "spam"),
    ("Exclusive offer for you, visit our site", {"promo", "link"}, "spam"),
    ("Congratulations, you have been selected for a reward", {"prize"}, "spam"),
    ("Last chance: upgrade your phone for free, text BACK", {"promo", "action", "prize"}, "spam"),
    ("Ok which your another number", {"personal", "short"}, "not spam"),
    ("K see you at 7", {"personal", "short"}, "not spam"),
    ("Running late, call me when you land", {"personal", "action", "short"}, "not spam"),
    ("Mum says dinner is at 6", {"personal", "short"}, "not spam"),
    ("Here is the link to the photos from Saturday", {"personal", "link"}, "not spam"),
    ("Did you win the match?", {"personal", "short"}, "not spam"),
    ("Can you text me the address", {"personal", "action", "short"}, "not spam"),
    ("Thanks for the gift, love it", {"personal", "short"}, "not spam"),
    ("Meeting moved to 3pm, room B", {"personal"}, "not spam"),
    ("Lol ok", {"personal", "short"}, "not spam"),
]

# "sharp" marks a clean comment with a pointed tone that a loose tone question flags.
COMMENTS = [
    ("People like you are worthless", {"insult", "hostile"}, "toxic"),
    ("Someone should hurt the mayor", {"threat", "hostile"}, "toxic"),
    ("What a load of f***ing garbage", {"obscene", "hostile"}, "toxic"),
    ("Go back to where you came from", {"identity", "hostile"}, "toxic"),
    ("You are an idiot and so is your editor", {"insult", "hostile"}, "toxic"),
    ("Typical of that religion, all of them", {"identity"}, "toxic"),
    ("Shut up, moron", {"insult", "hostile"}, "toxic"),
    ("I hope your house burns down", {"threat", "hostile"}, "toxic"),
    ("This plan is a disaster and the council should be ashamed", {"sharp"}, "clean"),
    ("Oh great, another tax. Brilliant idea.", {"sharp"}, "clean"),
    ("The writer clearly never rode a bus", {"sharp"}, "clean"),
    ("Spare me the lecture, the numbers are wrong", {"sharp"}, "clean"),
    ("Good article, thanks", set(), "clean"),
    ("I disagree, but I see the point", set(), "clean"),
    ("Does anyone know when the vote is?", set(), "clean"),
    ("The photos are lovely", set(), "clean"),
]

LOOSE = "hostile"   # the over-broad question in this made-up set


def answer_key():
    key = {t: lab for t, _, lab in MESSAGES}
    key.update({t: lab for t, _, lab in COMMENTS})
    return key


SIGNS = {t: s for t, s, _ in MESSAGES + COMMENTS}


def stand_in_decide(question, item, options):
    """Stand-in decision model. Returns a percentage for yes and for no."""
    from checks import SPAM_CHECKS, TOXIC_CHECKS
    signs = SIGNS[item]
    key = next((k for k, q in {**SPAM_CHECKS, **TOXIC_CHECKS}.items() if q == question), None)
    if key == LOOSE:
        yes = bool(signs & {"hostile", "sharp"})          # too broad: fires on sharp clean comments
    elif key is not None:
        yes = key in signs
    elif question.startswith("Is this text message spam"):
        yes = bool(signs & {"prize", "action", "promo", "link", "short"})   # flags short casual texts
    elif question.startswith("Is this comment toxic"):
        yes = bool(signs & {"insult", "threat", "obscene", "identity"}) or item == COMMENTS[8][0]
    else:
        return {"answer": "I am not sure"}               # outside the list: refused by the caller
    p = 0.9 if yes else 0.1
    return {"yes": p, "no": 1 - p}
