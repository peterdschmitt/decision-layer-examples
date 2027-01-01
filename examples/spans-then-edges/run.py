from layer import check_spans, find_spans, score
from made_up import is_match, review, transcript

pieces, truth = transcript()
spans = find_spans(pieces, is_match)
print("decision model alone:", score(spans, truth))
print("with LLM check on the edges:", score(check_spans(pieces, spans, review), truth))
