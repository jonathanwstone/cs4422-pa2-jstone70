import argparse
import csv
import json
import math
import os


def load_qrels(path):
    qrels = {}
    with open(path, encoding="utf-8") as file:
        for line in file:
            if not line.strip():
                continue
            parts = line.split()
            qid = parts[0]
            doc_id =parts[2]
            rel = int(parts[3])
            qrels.setdefault(qid, {})[doc_id] = rel
    return qrels

def load_run(path):
    pairs = {}
    with open(path, encoding="utf-8") as file:
        for line in file:
            if not line.strip():
                continue
            parts = line.split()
            qid = parts[0]
            doc_id = parts[2]
            rank_no = int(parts[3])
            pairs.setdefault(qid, []).append((rank_no, doc_id))

    run = {}
    for qid, items in pairs.items():
        items.sort()
        run[qid] = [doc_id for rank_no, doc_id in items]
    return run

def precision_at_10(ranking, rels):
    top = ranking[:10]
    hits = 0
    for doc_id in top:
        if rels.get(doc_id,0)>=1:
            hits +=1

    return hits/10

def judged_at_10(ranking, rels):
    top = ranking[:10]
    hits = 0
    for doc_id in top:
        if doc_id in rels:
            hits += 1

    return hits / 10

def reciprocal_rank(ranking, rels):
    for rank_no, doc_id in enumerate(ranking, start=1):
        if rels.get(doc_id,0)>=1:
            return 1/rank_no
    return 0.0

def average_precision(ranking, rels, depth=100):
    R = sum(1 for r in rels.values() if r >= 1)
    if R == 0:
        return 0.0
    hits = 0
    total = 0.0
    for rank_no, doc_id in enumerate(ranking[:depth], start=1):
        if rels.get(doc_id,0)>=1:                    # relevant?
            hits += 1
            total += hits/rank_no
    return total / R

def dcg(grades):
    total = 0.0
    for rank_no, rel in enumerate(grades, start=1):
        total += (2 ** rel - 1) / math.log2(rank_no + 1)
    return total

def ndcg_at_10(ranking, rels):
    grades = [rels.get(doc_id, 0) for doc_id in ranking[:10]]     # what the run got
    ideal = sorted(rels.values(), reverse=True)[:10]               # the best possible
    best = dcg(ideal)
    if best == 0:
        return 0.0
    return dcg(grades) / best

def evaluate_run(run, qrels):
    per_query = {}
    for qid in sorted(qrels):
        ranking = run.get(qid, [])               # a topic with no results scores 0
        rels = qrels[qid]
        per_query[qid] = {
            "P@10": precision_at_10(ranking, rels),
            "AP@100": average_precision(ranking,rels),
            "nDCG@10": ndcg_at_10(ranking,rels),
            "RR": reciprocal_rank(ranking,rels),
            "judged@10": judged_at_10(ranking,rels),
        }

    means = {}
    for name in ["P@10", "AP@100", "nDCG@10", "RR", "judged@10"]:
        means[name] = sum(per_query[qid][name] for qid in per_query) / len(per_query)                        # the average of this metric over per_query
    return per_query, means


def main():
    parser = argparse.ArgumentParser(description="Evaluate a run file")
    parser.add_argument("--run", required=True, help="run file to score")
    parser.add_argument("--qrels", required=True, help="qrels file (train while developing)")
    parser.add_argument("--out", default="artifacts/eval.json", help="results file")
    parser.add_argument("--log", default=None, help="csv file to append the mean scores to (tuning, train only)")
    args = parser.parse_args()

    tag = os.path.splitext(os.path.basename(args.run))[0]
    run = load_run(args.run)
    qrels = load_qrels(args.qrels)
    per_query, means = evaluate_run(run, qrels)

    if args.log:
        if "test" in os.path.basename(args.qrels):
            print("test qrels are never logged")

        else:
            os.makedirs(os.path.dirname(args.log), exist_ok=True)
            new_file = not os.path.exists(args.log) or os.path.getsize(args.log) == 0
            with open(args.log, "a", newline = "", encoding= "utf-8") as f:
                writer = csv.writer(f)
                names = ["P@10", "AP@100", "nDCG@10", "RR", "judged@10"]
                header = ["tag", "qrels"] + names
                row = [tag, os.path.basename(args.qrels)] + [means[n] for n in names]
                if new_file:
                    writer.writerow(header)
                writer.writerow(row)
    entry = {
        "tag": tag,
        "qrels": args.qrels,
        "mean": means,
        "per_query": per_query,
    }

    results = {}
    if os.path.exists(args.out):
        with open(args.out, encoding="utf-8") as f:
            results = json.load(f)
    results[f"{tag}::{os.path.basename(args.qrels)}"] = entry

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    print(tag, means)


if __name__ == "__main__":
    main()
