"""A made-up catalog full of lookalike tables. No real company data."""

TABLES = [
    {"name": "orders", "columns": ["order_id", "region", "order_date", "total"]},
    {"name": "orders_copy_eu", "columns": ["order_id", "region", "order_date", "total"]},
    {"name": "tmp_orders", "columns": ["order_id", "region", "total"]},
    {"name": "orders_old", "columns": ["order_id", "region", "order_date"]},
    {"name": "customers", "columns": ["customer_id", "name", "region", "signup_date"]},
    {"name": "customers_copy", "columns": ["customer_id", "name", "region"]},
    {"name": "invoices", "columns": ["invoice_id", "customer_id", "amount", "due_date", "paid"]},
    {"name": "invoices_old", "columns": ["invoice_id", "customer_id", "amount", "paid"]},
    {"name": "shipments", "columns": ["shipment_id", "order_id", "carrier", "shipped_date"]},
    {"name": "tmp_shipments", "columns": ["shipment_id", "order_id", "carrier"]},
    {"name": "refunds", "columns": ["refund_id", "order_id", "amount", "refund_date"]},
    {"name": "helper_fx_rates", "columns": ["currency", "rate_date", "eur_rate"]},
    {"name": "helper_calendar", "columns": ["day", "week", "month", "quarter"]},
    {"name": "products", "columns": ["product_id", "title", "price", "stock"]},
    {"name": "products_copy", "columns": ["product_id", "title", "price"]},
]

# Each question lists the tables the agent really needs.
QUESTIONS = [
    {"text": "How many orders are in the EU region by order date?", "needed": ["orders"]},
    {"text": "Which customers in each region have unpaid invoice amount due?", "needed": ["customers", "invoices"]},
    {"text": "Which carrier shipped each order, by shipped date?", "needed": ["shipments", "orders"]},
    {"text": "What is the refund amount per order in EUR using the eur rate?", "needed": ["refunds", "helper_fx_rates"]},
    {"text": "What were order totals per quarter by month and week?", "needed": ["orders", "helper_calendar"]},
    {"text": "Which product title has price above stock value?", "needed": ["products"]},
]


def big_catalog(copies=150):
    """The same catalog padded with many unrelated tables, to test the second round."""
    filler = [{"name": f"log_table_{i}", "columns": ["event", "ts", "payload"]} for i in range(copies * 10)]
    return TABLES + filler
