# PA2: A Search Engine for the KSU Web

CS 4422, Kennesaw State University, Fall 2026.

A from-scratch search engine over a 1,965-page crawl of KSU web pages: a positional inverted index, three ranking models (BM25, TF-IDF, query likelihood), phrase queries, snippets, interactive search, batch runs in TREC format, and evaluation against the course qrels. No IR or search libraries are used in `src/`.

## Team

| Name | NetID | GitHub | Contribution |
|---|---|---|---|
| Jonathan Stone | jstone70 | jonathanwstone | Entire project (solo): preprocessing, index, ranking models, phrase queries, snippets, interactive search, evaluation, tuning, analysis |

AI assistance (Claude) was used as a tutor for concepts, debugging and review. Every use is logged in [`docs/ai_log.md`](docs/ai_log.md).

## Setup

- Python 3.12. Install dependencies with `pip install -r requirements.txt` (`nltk`, `numpy`, `matplotlib`). [CHECK: if your tokenizer needs the NLTK stopword data, add `python -m nltk.downloader stopwords`.]
- Put the course data in `data/` (not committed): `corpus.jsonl`, `topics.jsonl`, `qrels.train.txt`, `qrels.test.txt`.
- Run every command from the repository root. Commands below are PowerShell; on other shells, replace the `foreach` loops with the equivalent.

## Repository layout

| Path | Contents |
|---|---|
| `src/preprocess.py` | Tokenizer |
| `src/indexer.py` | Builds and loads the positional index |
| `src/search.py` | BM25, TF-IDF, query likelihood; phrase queries; snippets; batch runs; interactive search; optional title bonus |
| `src/evaluate.py` | P@10, AP@100, nDCG@10, RR, judged@10; tuning log |
| `src/make_figures.py` | Tuning and Heaps' law figures |
| `src/compare_models.py` | Paired permutation tests and per-topic difference plot |
| `runs/` | TREC run files cited in the analysis |
| `artifacts/` | `index_stats.json`, `eval.json`, `tuning.csv` (train scores only), `q1_extra.json`, `figures/` |
| `docs/analysis.md` | Written analysis (Q1 to Q5) |
| `docs/ai_log.md` | Log of AI assistance |

`data/`, `index/` and `runs/tuning/` (scratch tuning runs) are not committed.

## Build the index

```
python src/indexer.py
```

Writes `index/` and `artifacts/index_stats.json`. On the development machine the build takes about 4 seconds and the index is about 23 MiB. [CHECK: add any flags your indexer takes.]

## Search

Batch runs over all topics write a TREC run file (`qid Q0 doc_id rank score tag`) to `--out-dir` (default `runs`):

```
python src/search.py --model bm25 --k1 1.5 --b 0.75
python src/search.py --model tfidf
python src/search.py --model ql --mu 300
python src/search.py --model ql --mu 300 --title-weight 0.05
```

Options: `--model {bm25,tfidf,ql}`, `--k1`, `--b`, `--idf-mode {plus1,floor,raw}`, `--mu`, `--title-weight` (default 0 = off), `--k` (results per topic, default 100), `--topics` (default `data/topics.jsonl`), `--index-dir`, `--out-dir`, `--tag`. Default run names: `bm25_k{k1}_b{b}_{idf_mode}`, `tfidf_lnc.ltc` and `ql_dir_mu{mu}`, with `_title{w}` appended when the title bonus is on.

**Interactive search** prompts for queries and prints the top 10 with snippets (query terms are highlighted with `**`). Use quotes for a phrase:

```
python src/search.py --model ql --mu 300 --interactive
> "academic calendar"
```

## Reproduce every file in `runs/`

| File | Command |
|---|---|
| `runs/bm25_k1.2_b0.75_plus1.run` (default settings) | `python src/search.py --model bm25` |
| `runs/bm25_k1.5_b0.75_plus1.run` (tuned) | `python src/search.py --model bm25 --k1 1.5 --b 0.75` |
| `runs/tfidf_lnc.ltc.run` | `python src/search.py --model tfidf` |
| `runs/ql_dir_mu2000.run` (default settings) | `python src/search.py --model ql --mu 2000` |
| `runs/ql_dir_mu300.run` (tuned) | `python src/search.py --model ql --mu 300` |
| `runs/ql_dir_mu300_title0.05.run` (fix, Q5.b) | `python src/search.py --model ql --mu 300 --title-weight 0.05` |

## Evaluate

```
python src/evaluate.py --run runs/ql_dir_mu300.run --qrels data/qrels.train.txt --out artifacts/eval.json
python src/evaluate.py --run runs/ql_dir_mu300.run --qrels data/qrels.test.txt  --out artifacts/eval.json
```

Results accumulate in `artifacts/eval.json` under the key `tag::qrels-file`, each with `mean` and `per_query`. To rebuild the whole file, repeat for each of the six run files above on both qrels files:

```
foreach ($t in "bm25_k1.2_b0.75_plus1","bm25_k1.5_b0.75_plus1","tfidf_lnc.ltc","ql_dir_mu2000","ql_dir_mu300","ql_dir_mu300_title0.05") {
  foreach ($s in "train","test") {
    python src/evaluate.py --run runs/$t.run --qrels data/qrels.$s.txt --out artifacts/eval.json
  }
}
```

## Tuning (train topics only)

Every tuning run was evaluated against `data/qrels.train.txt` with `--log artifacts/tuning.csv`; the script refuses to log test qrels. Grids:

- **BM25:** k1 in {0.6, 0.9, 1.2, 1.5, 1.8, 2.1} x b in {0.2, 0.4, 0.6, 0.75, 0.9}, IDF mode plus1 (30 runs).
- **IDF mode:** `floor` and `raw` at k1 = 1.5, b = 0.75.
- **Query likelihood:** mu in {100, 300, 500, 1000, 2000, 3000, 5000}.
- **Title bonus:** w in {0.02, 0.05, 0.1, 0.2, 0.3, 0.5} with mu = 300.

Tuning runs go to `runs/tuning/` (not tracked). `--log` appends, so delete `artifacts/tuning.csv` before regenerating it:

```
foreach ($k in 0.6,0.9,1.2,1.5,1.8,2.1) { foreach ($b in 0.2,0.4,0.6,0.75,0.9) {
  python src/search.py --model bm25 --k1 $k --b $b --out-dir runs/tuning
  python src/evaluate.py --run runs/tuning/bm25_k${k}_b${b}_plus1.run --qrels data/qrels.train.txt --out runs/tuning/scratch_eval.json --log artifacts/tuning.csv
} }

foreach ($m in "floor","raw") {
  python src/search.py --model bm25 --k1 1.5 --b 0.75 --idf-mode $m --out-dir runs/tuning
  python src/evaluate.py --run runs/tuning/bm25_k1.5_b0.75_$m.run --qrels data/qrels.train.txt --out runs/tuning/scratch_eval.json --log artifacts/tuning.csv
}

foreach ($mu in 100,300,500,1000,2000,3000,5000) {
  python src/search.py --model ql --mu $mu --out-dir runs/tuning
  python src/evaluate.py --run runs/tuning/ql_dir_mu$mu.run --qrels data/qrels.train.txt --out runs/tuning/scratch_eval.json --log artifacts/tuning.csv
}

foreach ($w in 0.02,0.05,0.1,0.2,0.3,0.5) {
  python src/search.py --model ql --mu 300 --title-weight $w --out-dir runs/tuning
  python src/evaluate.py --run runs/tuning/ql_dir_mu300_title$w.run --qrels data/qrels.train.txt --out runs/tuning/scratch_eval.json --log artifacts/tuning.csv
}
```

The test qrels were used only for final reporting, once per reported configuration.

## Figures and comparisons

```
python src/make_figures.py      # artifacts/figures/{bm25_heatmap,ql_mu,heaps}.png (prints the Heaps' law fit)
python src/compare_models.py    # permutation tests; artifacts/figures/diff_ql_bm25_test.png
```

## Preprocessing choices

Lowercasing, whitespace split, stripping edge punctuation, splitting letter-hyphen-letter words, NLTK English stopwords removed, no stemming. Titles and bodies are indexed together with a 100-position gap between them, so phrase queries never span the two. A line-frequency boilerplate filter was tried and found nothing to remove (pages are single-line text), so the index is not stripped of navigation text. Queries use the same tokenizer.

## Models

- **BM25** with k1 = 1.5 and b = 0.75 (tuned). IDF is `ln(1 + (N - df + 0.5) / (df + 0.5))` ("plus1"); `floor` and `raw` variants are available with `--idf-mode`.
- **TF-IDF**, SMART lnc.ltc: documents use 1 + ln(tf), no idf, cosine normalization; queries use (1 + ln(qtf)) x ln(N/df), cosine normalization.
- **Query likelihood** with Dirichlet smoothing, mu = 300 (tuned): score = sum over query terms of qtf x ln((tf + mu x cf/T) / (dl + mu)).
- **Ties** are broken by lower document index.
- **Phrase queries:** quoted phrases are matched with positional postings and the result list is filtered to documents containing the exact phrase.
- **Title bonus** (optional): per-query min-max normalization of the model's scores plus `w` times the fraction of query terms found in the page title.

## Metric definitions

- P@10; AP@100 (average precision over the top 100, divided by the number of relevant documents, reported as "MAP"); nDCG@10 with gain 2^rel - 1; RR (averaged over topics, reported as "MRR"); judged@10 (share of the top 10 that appears in the qrels).
- Unjudged documents count as non-relevant. Means are taken over the topics in the given qrels file.

## Results at a glance (test topics, nDCG@10)

| Run | nDCG@10 |
|---|---|
| QL, mu = 300 | 0.7675 |
| QL + title bonus, w = 0.05 | 0.7664 |
| BM25, k1 = 1.5, b = 0.75 | 0.7407 |
| TF-IDF (lnc.ltc) | 0.6145 |

Full metrics, significance tests and failure analysis are in [`docs/analysis.md`](docs/analysis.md).

## Validation

`evaluate.py` was cross-checked against the `ir_measures` library in an untracked scratch script (not part of the submission; no IR library is used in `src/`). [CHECK: confirm that this check was run after the run-file rank-parsing fix, and state that per-topic values matched.]

## Known limitations

No stemming (singular/plural mismatches hurt some topics, see Q5), no handling of navigational intent, navigation text is indexed and affects term statistics, and all results depend on one set of judgments with unjudged pages counted as non-relevant. See `docs/analysis.md`.