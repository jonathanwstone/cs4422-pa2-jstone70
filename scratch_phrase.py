import sys

sys.path.insert(0, "src")

from indexer import load_index
from preprocess import tokenize
from search import phrase_docs
idx = load_index("index")
for phrase in ["financial aid", "financial aid office", "aid financial"]:
    print(phrase, len(phrase_docs(idx, tokenize(phrase))))