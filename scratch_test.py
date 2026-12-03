import sys
sys.path.insert(0, "src")
from indexer import load_index
from preprocess import tokenize
from search import make_snippet
idx = load_index("index")
text = idx["docs"][308]["text"]
print(make_snippet(text, tokenize("financial aid office")))
print(make_snippet("nothing relevant in here at all", tokenize("financial aid")))
