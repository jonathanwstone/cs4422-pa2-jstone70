
from indexer import load_index
from indexer import load_corpus
import collections
import heapq
import math
from preprocess import tokenize
import os
import argparse
import re

def term_score(idf_value, tf, dl, avgdl, k1,b):
    lengthFactor = 1-b+b*dl/avgdl
    tf = ((k1+1)*tf) / (k1 * lengthFactor + tf)
    return idf_value * tf

def bm25(index, query_terms, k1=1.2, b=0.75, idf_mode="plus1"):
    postings = index["postings"]
    docs = index["docs"]
    stats = index["stats"]
    N = stats["N"]
    avgdl = stats["avgdl"]

    scores = {}
    queryTerms = collections.Counter(query_terms)
    for term, q_count in queryTerms.items():
        if term not in postings:
            continue
        df = stats["df"][term]
        idf_value = idf(N, df, idf_mode)
        for doc_index, pos_list in postings[term]:
            tf = len(pos_list)
            dl = docs[doc_index]["length"]
            contribution = q_count * term_score(idf_value, tf, dl, avgdl, k1, b)
            scores[doc_index] = scores.get(doc_index, 0) + contribution
    return scores

def compute_doc_norms(index):
    postings = index["postings"]
    n_docs = len(index["docs"])
    sums = [0.0] * n_docs
    # for each term's posting list:
    for term in postings:
        #for each (doc_index, pos_list) in it:
        for doc_index, pos_list in postings[term]:
            tf = len(pos_list)
            weight = 1 + math.log(tf)
        # add weight squared to sums[doc_index]
            sums[doc_index] += weight ** 2
    doc_norms = []
    for num in sums:
        doc_norms.append(math.sqrt(num))
    return doc_norms

def tfidf(index, query_terms, doc_norms):
    postings = index["postings"]
    stats = index["stats"]
    N = stats["N"]
    queryTerms = collections.Counter(query_terms)
    query_weights = {}

    for term, q_count in queryTerms.items():
        if term not in postings:
            continue
        df = stats["df"][term]
        query_weights[term] = (1 + math.log(q_count)) * math.log(N / df)

    query_norm = math.sqrt(sum(w * w for w in query_weights.values()))

    if query_norm == 0:
        return{}
    scores = {}
    for term, weight in query_weights.items():
        w_q = weight/query_norm
        for (doc_index, pos_list) in postings[term]:
                w_d = (1 + math.log(len(pos_list))) / doc_norms[doc_index]
                scores[doc_index] = scores.get(doc_index, 0) + w_q * w_d
    return scores

def query_likelihood(index, query_terms, mu=2000):
    postings = index["postings"]
    docs = index["docs"]
    stats = index["stats"]
    total_tokens = stats["total_tokens"]
    term_info = {}
    scores = {}

    queryTerms = collections.Counter(query_terms)
    for term, q_count in queryTerms.items():
        if term not in postings:
            continue
        tf_by_doc = {doc_index: len(pos_list) for doc_index, pos_list in postings[term]}
        p_c = stats["cf"][term] / total_tokens

        term_info[term] = (q_count,p_c,tf_by_doc)
    candidates = set()
    if not term_info:
        return {}
    for q_count,p_c, tf_by_doc in term_info.values():
        candidates.update(tf_by_doc)

    for doc_index in candidates:
        dl = docs[doc_index]["length"]
        total = 0.0
        for q_count,p_c, tf_by_doc in term_info.values():
            tf = tf_by_doc.get(doc_index, 0)
            total += q_count * math.log((tf + mu * p_c) / (dl + mu))
        scores[doc_index] = total
    return scores

def title_boost(index, base_scorer, weight=0.1):
    def boosted_scorer(query_terms):
        scores = base_scorer(query_terms)

        if not scores:
            return scores

        query_set = set(query_terms)

        if not query_set:
            return scores

        min_score = min(scores.values())
        max_score = max(scores.values())
        score_range = max_score - min_score

        boosted_scores = {}

        for doc_index, score in scores.items():
            doc = index["docs"][doc_index]
            title_terms = set(tokenize(doc["title"]))

            coverage = len(query_set & title_terms) / len(query_set)

            if score_range == 0:
                normalized_score = 1.0
            else:
                normalized_score = (score - min_score) / score_range

            boosted_scores[doc_index] = (
                normalized_score + weight * coverage
            )

        return boosted_scores

    return boosted_scorer

def phrase_docs(index, phrase_terms):
    postings = index["postings"]
    if not phrase_terms:
        return set()
    for term in phrase_terms:
        if term not in postings:
            return set()

    by_term = [ {doc_index: set(pos_list) for doc_index, pos_list in postings[term]}
                for term in phrase_terms ]

    matches = set()
    for doc_index, starts in by_term[0].items():
        alive = starts
        for offset in range(1, len(phrase_terms)):
            positions = by_term[offset].get(doc_index)
            if positions is None:
                alive = set()
                break
            # else alive = those p in alive where p + offset is in positions
            alive = {p for p in alive if p + offset in positions}
            if not alive:
                break
        if alive:
            matches.add(doc_index)
    return matches

def split_query(query_text):
    pattern = r'"([^"]+)"'
    phrases = re.findall(pattern, query_text)
    free_text = re.sub(pattern, " " ,query_text)
    return phrases, free_text

def is_hit(word, query_set):
    return any(token in query_set for token in tokenize(word))

def make_snippet(text, query_terms, width=30):
    words = text.split()
    query_set = set(query_terms)

    matches = []

    for word in words:
        matches.append({t for t in tokenize(word) if t in query_set})

    best_start = 0
    best_count = 0
    for s in range(max(1, len(words) - width + 1)):
        distinct = set().union(*matches[s:s + width])
        if len(distinct) > best_count:
            best_start = s
            best_count = len(distinct)

    start = best_start
    window = words[start : start + width]

    pieces = []
    for word in window:
        if is_hit(word, query_set):
            pieces.append("**" + word + "**")
        else:
            pieces.append(word)
    snippet = " ".join(pieces)

    if start > 0:
        snippet = "... " + snippet
    if start + width < len(words):
        snippet = snippet + " ..."
    return snippet

def interactive(index, scorer, k=10):
    while True:
        try:
            text = input("query> ")
        except EOFError:
            break
        text = text.strip()
        if text == "" or text == "quit":
            break

        results = search(index, text, scorer, k)
        if not results:
            print("no results")
            continue

        terms = tokenize(text.replace('"', ' '))

        for rank_no, (doc_index, score) in enumerate(results, start=1):
            doc = index["docs"][doc_index]
            print(rank_no, doc["doc_id"], round(score, 3), doc["title"], doc["url"])
            print(make_snippet(doc["text"], terms))

def idf(N,df,mode):
    if mode == "raw":
        return math.log((N - df + 0.5) / (df + 0.5))
    if mode == "plus1":
        return math.log((1 + (N - df + 0.5) / (df + 0.5)))
    if mode == "floor":
        compare = math.log((N - df + 0.5) / (df + 0.5))

        return max(0.0,compare)
    raise ValueError(f"unknown idf mode: {mode}")

def sort_key(kv):
    doc_index = kv[0]
    score = kv[1]
    return score, -doc_index

def rank (scores, k=100):
    return heapq.nlargest(k, scores.items(), key=sort_key)

def search(index, query_text, scorer, k=100):
    phrases, _ = split_query(query_text)

    terms = tokenize(query_text.replace('"', ' '))
    scores = scorer(terms)
    for phrase in phrases:
        tokens = tokenize(phrase)
        if not tokens:
            continue
        allowed = phrase_docs(index, tokens)
        scores = {d: s for d, s in scores.items() if d in allowed}
    return rank(scores, k)

def run_batch(index, topics, tag, out_path, scorer, k=100):
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as file:
        for item in topics:
            results = search(index, item["query"], scorer, k)
            for rank_no, (doc_index, score) in enumerate(results,start=1):
                doc_id = index["docs"][doc_index]["doc_id"]
                file.write(f"{item['qid']} Q0 {doc_id} {rank_no} {score:.8f} {tag}\n")

def main():
    parser = argparse.ArgumentParser(description="Search the KSU index")
    parser.add_argument("--index-dir", default="index", help="folder containing index.pkl")
    parser.add_argument("--topics", default="data/topics.jsonl", help="topics file")
    parser.add_argument("--out-dir", default="runs", help="folder for the run file")
    parser.add_argument("--k1", type=float, default=1.2, help="BM25 k1")
    parser.add_argument("--b", type=float, default=0.75, help="BM25 b")
    parser.add_argument("--idf-mode", default="plus1", choices=["plus1", "floor", "raw"], help="IDF handling")
    parser.add_argument("--tag", default=None, help="run name (built from the settings if omitted)")
    parser.add_argument("--k", type=int, default=100, help="results per topic")
    parser.add_argument("--model", choices=["bm25", "tfidf", "ql", "interactive"], default="bm25", help="ranking model")
    parser.add_argument("--mu", type=float, default=2000, help="Dirichlet mu")
    parser.add_argument("--interactive", action="store_true", help="prompt for queries instead of running the batch")
    parser.add_argument("--title-weight", type=float, default=0.0, help="title-match bonus weight (0 = off)")

    args = parser.parse_args()
    index = load_index(args.index_dir)
    topics = load_corpus(args.topics)
    if args.model == "bm25":
        scorer = lambda terms: bm25(index, terms, args.k1, args.b, args.idf_mode)
        default_tag = f"bm25_k{args.k1}_b{args.b}_{args.idf_mode}"
    elif args.model == "tfidf":
        norms = compute_doc_norms(index)
        scorer = lambda terms: tfidf(index, terms, norms)
        default_tag = "tfidf_lnc.ltc"
    elif args.model == "ql":
        scorer = lambda terms: query_likelihood(index, terms, args.mu)
        default_tag = f"ql_dir_mu{args.mu:g}"
    if args.interactive:
        interactive(index, scorer)
        return

    if args.title_weight > 0:
        scorer = title_boost(index, scorer, args.title_weight)
        default_tag = f"{default_tag}_title{args.title_weight:g}"

    tag = args.tag or default_tag
    out_path = os.path.join(args.out_dir, tag + ".run")
    run_batch(index=index, topics=topics, tag=tag, out_path=out_path, scorer=scorer, k=args.k)

    print(f"wrote {out_path} ({len(topics)} topics)")

if __name__ == "__main__":
    main()
