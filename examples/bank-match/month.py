"""A small made-up month with an answer key. Written by us to show the arithmetic only."""

BANK = [
    {"id": "b1", "date": "2026-11-03", "amount": 1240.00, "text": "ACH CREDIT ACME CORP INV-1041"},
    {"id": "b2", "date": "2026-11-05", "amount": -312.48, "text": "ACH DEBIT ULN 4471"},
    {"id": "b3", "date": "2026-11-06", "amount": -500.00, "text": "PAYMENT GRNWY SVCS*7Q2"},
    {"id": "b4", "date": "2026-11-09", "amount": 99.00, "text": "MOBILE DEPOSIT"},
    {"id": "b5", "date": "2026-11-10", "amount": 99.00, "text": "MOBILE DEPOSIT"},
    {"id": "b6", "date": "2026-11-12", "amount": -500.00, "text": "PAYMENT PCFC GS ELCTRC WEB"},
    {"id": "b7", "date": "2026-11-14", "amount": 2150.00, "text": "WIRE IN NORTHWIND"},
    {"id": "b8", "date": "2026-11-18", "amount": -75.00, "text": "CARD STPLS 0912"},
    {"id": "b9", "date": "2026-11-20", "amount": -15.00, "text": "MONTHLY SVC FEE"},
    {"id": "b10", "date": "2026-11-21", "amount": 2150.00, "text": "WIRE IN NORTHWIND"},
]

LEDGER = [
    {"id": "l1", "date": "2026-11-01", "amount": 1240.00, "text": "Payment received Acme Corp", "ref": "INV-1041"},
    {"id": "l2", "date": "2026-11-04", "amount": -312.48, "text": "Bill payment Uline"},
    {"id": "l3", "date": "2026-11-04", "amount": -312.48, "text": "Bill payment Office Depot"},
    {"id": "l4", "date": "2026-11-05", "amount": -500.00, "text": "Greenway Facilities November"},
    {"id": "l5", "date": "2026-11-09", "amount": 99.00, "text": "Member dues"},
    {"id": "l6", "date": "2026-11-10", "amount": 99.00, "text": "Member dues"},
    {"id": "l7", "date": "2026-11-10", "amount": -500.00, "text": "Pacific Gas Electric"},
    {"id": "l8", "date": "2026-11-13", "amount": 2150.00, "text": "Northwind deposit 1 of 2"},
    {"id": "l9", "date": "2026-11-17", "amount": -75.00, "text": "Staples supplies"},
    {"id": "l10", "date": "2026-11-20", "amount": 2150.00, "text": "Northwind deposit 2 of 2"},
]

# The right ledger entry for each bank line, or None when nothing in the books matches.
# The two $99 member payments are look-alikes. Here the closest date is the wrong pairing,
# so anything that guesses by date gets both wrong. Nothing in the text can tell them apart.
TRUTH = {
    "b1": "l1", "b2": "l2", "b3": "l4", "b4": "l6", "b5": "l5",
    "b6": "l7", "b7": "l8", "b8": "l9", "b9": None, "b10": "l10",
}
