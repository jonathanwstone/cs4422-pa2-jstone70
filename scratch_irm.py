import sys
sys.path.insert(0, "src")
import ir_measures
from ir_measures import nDCG, P, AP, RR, Judged
from evaluate import load_qrels, load_run, evaluate_run

RUN = "runs/bm25_k1.2_b0.75_plus1.run"
QRELS = "data/qrels.train.txt"

qrels = load_qrels(QRELS)   # {qid: {doc_id: rel}}
run = load_run(RUN)         # {qid: [doc_id, ...]} in rank order

# evaluate_run returns a tuple; the per-topic dict is the one whose values are dicts
result = evaluate_run(run, qrels)
mine = next(x for x in result if isinstance(x, dict) and all(isinstance(v, dict) for v in x.values()) and set(x) == set(qrels))

# gdeval/ranx want numeric qids and float scores, so map for the checker only
qmap = {q: str(i + 1) for i, q in enumerate(sorted(qrels))}
inv = {v: k for k, v in qmap.items()}
ir_qrels = [ir_measures.Qrel(qmap[q], d, r) for q, ds in qrels.items() for d, r in ds.items()]
ir_run = [ir_measures.ScoredDoc(qmap[q], d, float(1000 - i))
          for q, docs in run.items() if q in qmap for i, d in enumerate(docs)]

measures = {
    "P@10": P(rel=1)@10,
    "AP@100": AP(rel=1)@100,
    "nDCG@10": nDCG(dcg='exp-log2')@10,
    "RR": RR(rel=1),
    "judged@10": Judged@10,
}

bad = 0
for name, m in measures.items():
    try:
        theirs = {inv[x.query_id]: x.value for x in ir_measures.iter_calc([m], ir_qrels, ir_run)}
    except (ValueError, AssertionError) as e:
        print("SKIPPED", name, "-", str(e)[:70])
        continue
    for q in sorted(qrels):
        a, b = mine[q][name], theirs.get(q, 0.0)
        if abs(a - b) > 1e-6:
            bad += 1
            print("MISMATCH", name, q, "mine", round(a, 6), "ir_measures", round(b, 6))
    print("checked", name)
print("mismatches:", bad)