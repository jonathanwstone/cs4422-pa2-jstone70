import sys
sys.path.insert(0, "src")
from make_figures import read_tuning, heatmap_bm25, mu_curve, heaps
from indexer import load_index

rows = read_tuning("artifacts/tuning.csv")
heatmap_bm25(rows, "artifacts/figures/bm25_heatmap.png")
mu_curve(rows, "artifacts/figures/ql_mu.png")
heaps(load_index("index"), "artifacts/figures/heaps.png")
print(len(rows))
print(rows[0])