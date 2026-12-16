"""Made-up product pages, a made-up rules extractor, decision model and LLM. Not real data or models."""

FIELDS = ["name", "price"]

# Ten pages from two shops. Shop B changed its layout on pages 7-10, so the rules break there.
PAGES = []
for i in range(1, 11):
    shop = "A" if i <= 5 else "B"
    new_layout = shop == "B" and i >= 7
    PAGES.append({
        "id": f"P{i:02d}", "shop": shop, "new_layout": new_layout,
        "truth": {"name": f"Camera {i}", "price": f"{100 + i}.00"},
    })


def rules(page, fields):
    """Fixed rules: right on the old layout, empty price on the new one. Never invents a value."""
    if page["new_layout"]:
        return {"name": page["truth"]["name"], "price": None}
    return dict(page["truth"])


def rate(page, record, ratings):
    """Made-up decision model: a missing field looks degraded, all fields present looks healthy."""
    if record.get("price") is None:
        return {"healthy": 0.1, "degraded": 0.7, "broken": 0.2}
    return {"healthy": 0.9, "degraded": 0.08, "broken": 0.02}


def llm(page, fields):
    """Stand-in LLM: reads any layout, but on shop A it returns a menu label as the price."""
    out = dict(page["truth"])
    if page["shop"] == "A":
        out["price"] = "N/A"
    return out
