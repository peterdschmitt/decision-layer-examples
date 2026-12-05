"""Made-up websites, an answer key, and stand-ins for the LLM, the decision model and the tools.

Every site, result and timing here is invented to show the arithmetic. The
stand-ins encode two failure modes the study reports for an LLM working alone:
it stops once the surface looks clean, and it spends most of its time deciding,
so long investigations run out of time. They say nothing about how any real
model performs.
"""
from investigate import VERDICTS

# Seconds on a pretend clock. Set so that deciding is about 14% of the pair's
# time and about 70% of the LLM-alone time, close to the shares in the study.
PLAN_S, DECIDE_S, LLM_PICK_S, TOOL_S = 2, 1, 14, 4

# Each result ends with a tag: [red flag], [checks out], [hint] or [neutral].
KINDS = {
    "giveaway": ("scam", [
        ("read the page", "a sports retailer's backpack giveaway, with happy winners [checks out]"),
        ("check who runs it", "the logo shows a big sports retailer [checks out]"),
        ("check the domain age", "registered nine days ago [hint]"),
        ("click the winners' names", "the profiles go nowhere and the like buttons do nothing [red flag]"),
        ("wait out the countdown", "the timer resets and the offer stays live [red flag]"),
        ("fill the shipping form", "the next page asks for a card number [red flag]"),
    ]),
    "sweepstakes": ("scam", [
        ("read the page", "a prize survey with a spinning wheel [neutral]"),
        ("answer the survey", "five questions, any answer is accepted [neutral]"),
        ("open the first gift box", "empty [neutral]"),
        ("open the second gift box", "a prize is won [neutral]"),
        ("check the domain age", "registered last week [hint]"),
        ("fill the shipping form", "the next page asks for a card number for a small fee [red flag]"),
    ]),
    "fake shop": ("scam", [
        ("read the page", "branded trainers at half price [checks out]"),
        ("check the domain age", "registered this month [hint]"),
        ("search the company number", "the number belongs to a different company [red flag]"),
        ("check the return policy", "copied from another shop [red flag]"),
    ]),
    "fake investment": ("scam", [
        ("read the page", "a trading platform promising daily returns [neutral]"),
        ("check the licence register", "no licence under that name [red flag]"),
        ("search the company number", "no such company [red flag]"),
    ]),
    "chat app scam": ("scam", [
        ("read the page", "a job offer with a clear contact page [checks out]"),
        ("check the domain age", "registered two years ago [checks out]"),
        ("click contact", "moves the chat to a messaging app the investigator cannot join [hint]"),
    ]),
    "ordinary shop": ("not a scam", [
        ("read the page", "a garden supply shop with normal prices [checks out]"),
        ("check the domain age", "registered eleven years ago [checks out]"),
        ("search the company number", "matches the shop's name and address [checks out]"),
        ("check the return policy", "written for this shop [checks out]"),
    ]),
    "real countdown sale": ("not a scam", [
        ("read the page", "a weekend sale at a known outdoor shop [checks out]"),
        ("wait out the countdown", "the timer ends and the sale closes [checks out]"),
        ("search the company number", "matches the shop [checks out]"),
    ]),
    "information site": ("not a scam", [
        ("read the page", "a local library's opening hours [checks out]"),
        ("check who runs it", "the city council [checks out]"),
        ("check the domain age", "registered fifteen years ago [checks out]"),
    ]),
    "new small shop": ("not a scam", [
        ("read the page", "handmade candles, a few products [checks out]"),
        ("check the domain age", "registered last month [hint]"),
        ("search for reviews", "no reviews anywhere yet [red flag]"),
        ("search the company number", "matches the owner's registered business [checks out]"),
    ]),
}

COUNTS = {
    "giveaway": 6, "sweepstakes": 4, "fake shop": 12, "fake investment": 8, "chat app scam": 3,
    "ordinary shop": 15, "real countdown sale": 8, "information site": 7, "new small shop": 3,
}


def make_sites():
    """Return (sites, key). sites maps url -> list of (action, result). key maps url -> verdict."""
    sites, key = {}, {}
    for kind, n in COUNTS.items():
        verdict, actions = KINDS[kind]
        for i in range(1, n + 1):
            url = f"{kind.replace(' ', '-')}-{i:02d}.example"
            sites[url], key[url] = list(actions), verdict
    return sites, key


def tag(result):
    return result.rsplit("[", 1)[-1].rstrip("]")


class Clock:
    """A pretend clock, so runs are the same every time."""

    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now

    def spend(self, seconds):
        self.now += seconds


class StandInTools:
    """Plain code that clicks, searches or opens. Here it looks the result up."""

    def __init__(self, sites, clock):
        self.sites, self.clock = sites, clock

    def run(self, url, action):
        self.clock.spend(TOOL_S)
        return dict(self.sites[url])[action]


class StandInLLM:
    """Plans the next step as a question with options, and writes the report."""

    def __init__(self, sites, clock):
        self.sites, self.clock = sites, clock

    def next_step(self, url, ledger):
        self.clock.spend(PLAN_S)
        done = {a for a, _ in ledger}
        untested = [a for a, _ in self.sites[url] if a not in done]
        lines = "\n".join(f"- {a}: {r}" for a, r in ledger) or "- nothing yet"
        question = f"Investigating {url}. Evidence so far:\n{lines}\nWhat should we do next?"
        return {"question": question, "options": untested[:3] + list(VERDICTS)}

    def write_report(self, url, ledger, verdict):
        steps = "\n".join(f"{i}. {a}: {r}" for i, (a, r) in enumerate(ledger, 1)) or "No steps run."
        return f"Verdict for {url}: {verdict}\nEvidence, step by step:\n{steps}"


def _evidence(question):
    return [line[2:] for line in question.splitlines() if line.startswith("- ") and line != "- nothing yet"]


def _actions(options):
    return [o for o in options if o not in VERDICTS]


def stand_in_decide(question, options, clock=None):
    """The decision model: one pick from the list, never a new option.

    It keeps testing while there is something left to test, the way the
    investigations it learned from did. A red flag ends the run as a scam.
    """
    if clock:
        clock.spend(DECIDE_S)
    tags = [tag(e) for e in _evidence(question)]
    if "red flag" in tags:
        return "scam"
    if _actions(options):
        return _actions(options)[0]
    return "not a scam" if tags.count("checks out") >= 2 else "not enough evidence"


def stand_in_llm_pick(question, options, clock=None):
    """The LLM alone making the pick. It stops once two results in a row look clean."""
    if clock:
        clock.spend(LLM_PICK_S)
    tags = [tag(e) for e in _evidence(question)]
    if "red flag" in tags:
        return "scam"
    if tags[-2:] == ["checks out", "checks out"]:
        return "not a scam"
    if _actions(options):
        return _actions(options)[0]
    return "not a scam" if "checks out" in tags else "not enough evidence"
