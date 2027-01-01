"""A decision model answers yes or no on each piece; code joins the answers;
an LLM checks each finding and fixes its edges."""

BAR = 0.80  # your bar: how sure is sure enough, picked before testing
GAP = 2     # how many "no" pieces may sit inside one finding


def find_spans(pieces, is_match, bar=BAR, gap=GAP):
    """Join pieces the decision model marks yes into (start, end) spans."""
    spans, start, last = [], None, None
    for i, piece in enumerate(pieces):
        if is_match(piece) >= bar:
            if start is None or i - last > gap + 1:
                if start is not None:
                    spans.append((start, last))
                start = i
            last = i
        elif start is not None and i - last > gap:
            spans.append((start, last))
            start = None
    if start is not None:
        spans.append((start, last))
    return spans


def check_spans(pieces, spans, review):
    """LLM keeps, drops or moves the edges of each span. review returns a span or None."""
    out = []
    for s, e in spans:
        r = review(pieces, s, e)
        if r:
            out.append(r)
    return out


def overlap(a, b):
    inter = max(0, min(a[1], b[1]) - max(a[0], b[0]) + 1)
    union = (a[1] - a[0] + 1) + (b[1] - b[0] + 1) - inter
    return inter / union if union else 0.0


def score(found, truth, match=0.5):
    """Precision, recall and wasted pieces (show content cut) against a person's marks."""
    used, hits = set(), 0
    for f in found:
        for j, t in enumerate(truth):
            if j not in used and overlap(f, t) >= match:
                used.add(j)
                hits += 1
                break
    truth_pieces = {i for s, e in truth for i in range(s, e + 1)}
    cut = {i for s, e in found for i in range(s, e + 1)}
    return {
        "precision": round(hits / len(found), 3) if found else 1.0,
        "recall": round(hits / len(truth), 3) if truth else 1.0,
        "show_cut": len(cut - truth_pieces),
        "ads_left": len(truth_pieces - cut),
    }
