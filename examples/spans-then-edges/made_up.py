"""Invented stand-ins. Every number here is made up."""
import random

PRICES = {"decision": 0.00001, "llm_review": 0.0004, "llm_find": 0.02}


def transcript(n=400, seed=3):
    """Pieces of a made-up show, with ads marked by 'a person'."""
    rng = random.Random(seed)
    pieces, truth, i = [], [], 0
    while i < n:
        if rng.random() < 0.06:
            length = rng.randint(4, 9)
            truth.append((i, min(n, i + length) - 1))
            for k in range(length):
                if i < n:
                    pieces.append({"i": i, "ad": True, "lead_in": k == 0})
                    i += 1
        else:
            pieces.append({"i": i, "ad": False, "lead_in": False})
            i += 1
    # Mark the piece just before each ad as a "segue": it sounds like an ad but is show.
    for s, _ in truth:
        if s > 0:
            pieces[s - 1]["segue"] = True
    return pieces, truth


def is_match(piece):
    """Decision model stand-in: sure on ads, fooled by segues just before them."""
    rng = random.Random(f"dm-{piece['i']}")
    if piece["ad"]:
        return 0.95 if rng.random() < 0.93 else 0.5
    if piece.get("segue"):
        return 0.9  # starts the ad early: the weak spot
    return 0.02 if rng.random() < 0.99 else 0.85


def review(pieces, s, e):
    """LLM stand-in: drops spans with no real ad, trims segue pieces off the start."""
    while s <= e and not pieces[s]["ad"]:
        s += 1
    while e >= s and not pieces[e]["ad"]:
        e -= 1
    return (s, e) if s <= e else None
