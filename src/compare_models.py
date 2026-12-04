import json
import random
import matplotlib.pyplot as plt
import itertools

MODELS = {"QL": "ql_dir_mu300", "BM25": "bm25_k1.5_b0.75_plus1", "TF-IDF": "tfidf_lnc.ltc"}

def per_query(results, tag, qrels_name, metric="nDCG@10"):
    entry = results[f"{tag}::{qrels_name}"]
    return {qid: entry["per_query"][qid][metric] for qid in entry["per_query"]}

def permutation_test(a, b, trials=10000, seed=0):
    diffs = [x - y for x, y in zip(a, b)]
    observed = abs(sum(diffs) / len(diffs))
    random.seed(seed)
    count = 0
    for num in range(trials):
        flipped = [d * random.choice([1, -1]) for d in diffs]
        if abs(sum(flipped) / len(flipped)) >= observed:
            count += 1

    return (count + 1) / (trials + 1)

def diff_plot(results, tag_a, tag_b, qrels_name, out_path):
    a = per_query(results, tag_a, qrels_name)
    b = per_query(results, tag_b, qrels_name)

    # Create pairs of (query ID, score difference)
    pairs = [(qid, a[qid] - b[qid]) for qid in a]

    # Sort by score difference (smallest to largest)
    pairs.sort(key=lambda x: x[1])

    # Separate query IDs and differences
    qids = [pair[0] for pair in pairs]
    diffs = [pair[1] for pair in pairs]

    # Create figure and axes
    fig, ax = plt.subplots(figsize=(10, 4))

    # Create bar chart
    ax.bar(qids, diffs)

    # Draw horizontal zero line
    ax.axhline(0, color="black", linewidth=0.8)

    # Label axes and title
    ax.set_xlabel("Query ID")
    ax.set_ylabel(f"Difference ({tag_a} - {tag_b})")
    ax.set_title(f"Per-query difference: {tag_a} vs {tag_b}")

    # Adjust layout and save
    fig.tight_layout()
    fig.savefig(out_path)
    plt.close(fig)

def main():
    results = json.load(open("artifacts/eval.json"))

    qrels_names = ["qrels.train.txt", "qrels.test.txt"]

    for qrels_name in qrels_names:
        print(qrels_name)

        for name_a, name_b in itertools.combinations(MODELS, 2):
            tag_a = MODELS[name_a]
            tag_b = MODELS[name_b]

            a = per_query(results, tag_a, qrels_name)
            b = per_query(results, tag_b, qrels_name)
            qids = sorted(a)

            list_a = [a[q] for q in qids]
            list_b = [b[q] for q in qids]

            mean_a =sum(list_a) / len(list_a)
            mean_b = sum(list_b) / len(list_b)
            p = permutation_test(list_a, list_b)

            print(f"  {name_a} vs {name_b}: "
                  f"{mean_a:.4f} vs {mean_b:.4f}  "
                  f"diff {mean_a - mean_b:+.4f}  p = {p:.4f}")

    # QL vs BM25 on test
    diff_plot(results, MODELS["QL"], MODELS["BM25"], "qrels.test.txt","artifacts/figures/diff_ql_bm25_test.png")

if __name__ == "__main__":
    main()