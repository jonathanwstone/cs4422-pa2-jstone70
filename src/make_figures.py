import csv, sys
import matplotlib.pyplot as plt
import os
import numpy as np
from indexer import load_index

def read_tuning(path):
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        for name in ["P@10", "AP@100", "nDCG@10", "RR", "judged@10"]:
            row[name] = float(row[name])
    return rows

def heatmap_bm25(rows, out_path):
    scores = {}                      # (k1, b) -> nDCG@10
    for row in rows:
        tag = row["tag"]
        if row["tag"].startswith("bm25_k") and row["tag"].endswith("_plus1"):
            parts = tag.split("_")
            k1 = float(parts[1][1:])
            b = float(parts[2][1:])
            scores[(k1, b)] = row["nDCG@10"]
        else:
            continue

    k1_values = sorted({k for k, b in scores})
    b_values = sorted({b for k, b in scores})
    grid = [[scores[(k, b)] for b in b_values] for k in k1_values]

    fig, ax = plt.subplots(figsize=(6, 4.5))

    image = ax.imshow(grid)
    fig.colorbar(image, ax=ax, label="nDCG@10")

    ax.set_xticks(range(len(b_values)))
    ax.set_xticklabels(b_values)
    ax.set_yticks(range(len(k1_values)))
    ax.set_yticklabels(k1_values)

    ax.set_xlabel("b")
    ax.set_ylabel("k1")
    ax.set_title("BM25 nDCG@10 (train topics)")


    for i in range(len(k1_values)):
        for j in range(len(b_values)):
            ax.text(j, i, f"{grid[i][j]:.3f}", ha = "center", va = "center", color = "white")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)

def mu_curve(rows, out_path):
    points = {}                        # mu -> (nDCG@10, AP@100)
    for row in rows:
        tag = row["tag"]
        if tag.startswith("ql_dir_mu"):
            mu = float(tag[len("ql_dir_mu"):])
            points[mu] = (row["nDCG@10"], row["AP@100"])

    mus = sorted(points)
    ndcg = [points[m][0] for m in mus]
    ap = [points[m][1] for m in mus]

    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot(mus, ndcg, marker="o", label="nDCG@10")
    ax.plot(mus, ap, marker="s", label="AP@100")
    ax.set_xscale("log")
    ax.set_xlabel("mu")
    ax.set_ylabel("score")
    ax.set_title("Query likelihood (Dirichlet) on train topics")
    ax.legend()

    best_mu = mus[ndcg.index(max(ndcg))]
    ax.axvline(best_mu, linestyle="--")

    os.makedirs(os.path.dirname(out_path), exist_ok=True)

    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)

def heaps(index, out_path):
    growth = index["stats"]["growth"]        # list of (tokens_so_far, vocab_size)
    T = [t for t, v in growth]
    V = [v for t, v in growth]
    logT = np.log10(T)
    logV = np.log10(V)
    beta, intercept = np.polyfit(logT, logV, 1)
    K = 10 ** intercept
    print(f"K = {K:.2f}, beta = {beta:.4f}")

    fig, ax = plt.subplots(figsize=(6, 4))
    ax.loglog(T, V, label="observed")
    ax.loglog(T, K * np.array(T) ** beta, linestyle="--", label=f"fit: V = {K:.1f} T^{beta:.3f}")
    ax.set_xlabel("tokens processed")
    ax.set_ylabel("vocabulary size (distinct terms)")
    ax.set_title("Heaps' law")
    ax.legend()

    os.makedirs(os.path.dirname(out_path), exist_ok=True)

    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)

def main():
    def main():
        rows = read_tuning("artifacts/tuning.csv")
        index = load_index("index")
        heatmap_bm25(rows, "artifacts/figures/bm25_heatmap.png")
        mu_curve(rows, "artifacts/figures/ql_mu.png")
        heaps(index, "artifacts/figures/heaps.png")
        print("Figures added to artifacts/figures")


if __name__ == "__main__":
    main()