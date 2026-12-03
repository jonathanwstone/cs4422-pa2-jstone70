import sys
sys.path.insert(0, "src")
from indexer import load_index
from search import search, bm25

idx = load_index("index")
scorer = lambda terms: bm25(idx, terms)
for q in ['financial aid office', '"financial aid office"', '"aid financial"']:
    results = search(idx, q, scorer, 5)
    print(q, [idx["docs"][d]["doc_id"] for d, s in results])