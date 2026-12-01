"""A small made-up website for a plumbing firm, with caller questions and an answer key.
Written by us to show the arithmetic only. It says nothing about how any model performs."""

PAGES = [
    {"id": "home", "title": "Home", "path": "/", "summary": "Plumbing and heating firm serving the town, opening hours, phone number.",
     "text": "We are a family plumbing and heating firm. Open Monday to Saturday, eight till six."},
    {"id": "boiler", "title": "Boiler servicing", "path": "/boiler-servicing", "summary": "Annual boiler service, gas safety certificate, booking a service visit.",
     "text": "Book an annual boiler service. Every visit includes a gas safety check and certificate."},
    {"id": "leaks", "title": "Leak repairs", "path": "/leak-repairs", "summary": "Emergency leak repairs, a burst pipe, how fast we arrive.",
     "text": "Burst pipe or leak? We aim to reach emergency leaks within two hours."},
    {"id": "aftercare", "title": "Complaints and aftercare", "path": "/aftercare", "summary": "Problem with a repair we did, guarantee on our work, who to contact about a complaint.",
     "text": "If something is wrong with work we did, contact our office manager. All repairs carry a twelve month guarantee."},
    {"id": "prices", "title": "Prices", "path": "/prices", "summary": "Call-out charge, hourly rate, free quotes for installations.",
     "text": "Our call-out charge covers the first hour. Quotes for installations are free."},
    {"id": "install", "title": "Plumbing installation", "path": "/installation", "summary": "New bathrooms, kitchen sinks, outside taps.",
     "text": "We fit new bathrooms, kitchen sinks, outside taps and water softeners."},
    {"id": "guide", "title": "How to find a reliable plumber", "path": "/blog/reliable-plumber", "summary": "Blog guide: questions to ask any plumber before you hire one.",
     "text": "A long guide. Ask any plumber about their repair guarantee, who to contact if a leak repair still leaks, "
             "a complaint process, prices, call-out charges, boiler work and certificates before you hire them."},
]

# Caller questions and the pages that answer them. An empty set means the site can't answer.
QUESTIONS = {
    "q1": "A plumber came last week and the repair is still leaking. Who do I contact about that?",
    "q2": "How much is your call-out charge?",
    "q3": "Can you service my boiler and give me the gas certificate?",
    "q4": "I have a burst pipe, how fast can you get here?",
    "q5": "Do you fit water softeners?",
    "q6": "Do you clear blocked drains with a camera survey?",
    "q7": "Do you do landlord heating contracts for rental flats?",
}

KEY = {
    "q1": {"aftercare"},
    "q2": {"prices"},
    "q3": {"boiler"},
    "q4": {"leaks"},
    "q5": {"install"},  # the page text says it, but its summary does not
    "q6": set(),
    "q7": set(),
}
