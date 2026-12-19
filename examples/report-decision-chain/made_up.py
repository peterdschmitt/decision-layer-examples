"""Made-up requests with the right query marked, and stand-in models. No real data."""
from chain import Step

DATASETS = ["spend", "bills", "travel"]
DEPARTMENTS = ["all", "engineering", "sales", "accounting"]
MEASURES = ["total_amount", "count"]
PERIODS = ["last_month", "q1", "march_to_may", "year_to_date"]

STEPS = [
    Step("dataset", "Which dataset?", lambda plan: DATASETS),
    Step("department", "Which department?", lambda plan: DEPARTMENTS),
    Step("measure", "Which measure?", lambda plan: MEASURES),
    Step("period", "Which period?", lambda plan: PERIODS),
]

KEYWORDS = {
    "dataset": {"card spend": "spend", "spend": "spend", "bills": "bills", "invoices": "bills", "trips": "travel"},
    "department": {"engineering": "engineering", "sales": "sales", "accounting": "accounting"},
    "measure": {"how many": "count", "number of": "count", "total": "total_amount"},
    "period": {"last month": "last_month", "q1": "q1", "march to may": "march_to_may", "this year": "year_to_date"},
}


def decide(request, question, options):
    """Stand-in decision model: scores every option for one question."""
    text = request.lower()
    if question.startswith("Does this query"):
        return {"yes": 0.97, "no": 0.03} if "weird" not in text else {"yes": 0.40, "no": 0.60}
    key = {"Which dataset?": "dataset", "Which department?": "department",
           "Which measure?": "measure", "Which period?": "period"}[question]
    if key == "department" and "acc" in text and "accounting" not in text:
        return {"accounting": 0.93, "engineering": 0.91, "all": 0.01, "sales": 0.01}  # near tie
    hits = [v for k, v in KEYWORDS[key].items() if k in text]
    if not hits:
        if key == "department":
            return {o: (0.95 if o == "all" else 0.05 / 3) for o in options}
        return {o: 1 / len(options) for o in options}          # unsure: falls below the bar
    pick = hits[0]
    return {o: (0.96 if o == pick else 0.04 / (len(options) - 1)) for o in options}


def ask_user(question, choices):
    return choices[0]   # the made-up user always means the first choice


def run(query):
    return query


def llm_build(request):
    return {"built_by": "LLM", "request": request}


REQUESTS = [
    {"text": "Total card spend for Engineering from March to May",
     "answer": {"dataset": "spend", "measure": "total_amount", "period": "march_to_may",
                "filter": {"department": "engineering"}}},
    {"text": "How many bills last month",
     "answer": {"dataset": "bills", "measure": "count", "period": "last_month"}},
    {"text": "Total trips for Sales in Q1",
     "answer": {"dataset": "travel", "measure": "total_amount", "period": "q1",
                "filter": {"department": "sales"}}},
    {"text": "Total spend this year for acc team",
     "answer": {"dataset": "spend", "measure": "total_amount", "period": "year_to_date",
                "filter": {"department": "accounting"}}},
    {"text": "Show me something about vendors",
     "answer": {"built_by": "LLM", "request": "Show me something about vendors"}},
    {"text": "Total spend last month but weird",
     "answer": {"built_by": "LLM", "request": "Total spend last month but weird"}},
]
