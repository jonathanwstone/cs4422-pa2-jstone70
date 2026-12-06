# AI Usage Log (docs/ai_log.md)

**Group:** solo
**Member:** Jon Stone (<netid: jstone70>, <GitHub username: jonathanwstone>)
**Assistant:** Claude (chat interface). Used as a tutor: concepts, planning, code review, and debugging help. All project code in `src/` was written by me; short snippets the assistant supplied are listed explicitly under "Snippets supplied by the assistant" below.

> Dates below are the days of the sessions. Edit any entry that does not match what you actually did.

---

## Session 1: Sun Nov 15 (planning, preprocessing decisions, index design)

**What I asked**
- Help understanding the PA2 instructions and how to plan the work.
- Estimated hours and a day-by-day schedule through the Nov 29 deadline (the instructor confirmed the 29th by email/in person).
- What to reuse from PA1 (I uploaded `analyze.py` and `crawler.py`).
- How to decide preprocessing and how to structure the indexer.

**What the assistant told me / what I learned**
- The AI policy (§0) means tutor, not co-author, so I write the code and log how I used help.
- Estimated 56-74 hours total; at my PA1 pace (1-2 hrs/day) that does not fit, so I committed to 3-4 hrs/day.
- From PA1 reuse: the stopword list (NLTK), the line-frequency boilerplate idea, `loadJson`, and argparse structure are reusable. `TfidfVectorizer` in PA1's `analyze.py` is banned in PA2 (Req 3), so it must not appear anywhere in this repo. Crawler code is not relevant. Estimated net saving was only 2-3 hours.
- Preprocessing choices have consequences: splitting only on whitespace leaves punctuation attached (`aid.` vs `aid`); hyphen splitting changes matching; any boilerplate threshold is a development decision and must be justified on the train topics only (Req 10).
- Index design concepts: positional postings, why tf can be `len(positions)`, why a title/body position gap stops phrases from matching across the boundary, and why document length must be the token count rather than the last position (otherwise the gap inflates every length and distorts BM25 and query likelihood).

**Decisions I made**
- Lowercase everything; NLTK stopwords (as in PA1); whitespace split with leading/trailing punctuation stripped; hyphens between two letters are split (`financial-aid` -> `financial`, `aid`), hyphens touching a digit are kept (`578-6000`).
- Index the title together with the text, no field weight for now.
- Store positions only (tf = `len(positions)`); stopwords are not stored, so positions are numbered after stopword removal; title and body are separated by a gap (100) so phrases cannot span them.
- Store the document text inside the index so search never reads the corpus.

**Hand exercise (3 made-up documents A, B, C)**
- I built token lists and positions by hand. Mistakes I made and corrected: I numbered a one-token title as position 1 (positions start at 0); I gave document C a "length" of 104 (last position + 1, gap-inflated) when the true length is 4 tokens.
- My totals matched: 18 total tokens, avgdl 6.0.
- 
**Assistant errors I noticed**
- It first labelled Nov 14 as "Saturday" and built the schedule from the wrong date; it re-based the schedule on Nov 15 once corrected.

---

## Session 2: Mon Nov 16 (building and testing the indexer)

For each function: I wrote it, pasted it, the assistant pointed out bugs without rewriting it, and I fixed them and re-tested.

**`load_corpus`**
- Bugs I had: `json.load` on the whole file instead of `json.loads` per line; hardcoded Windows path that ignored the `path` argument; the `ValueError` was created but never raised, so malformed lines would be skipped silently.
- Verified: `len(pages) == 1965`, first record has keys `doc_id, url, title, text, out_links`.

**Boilerplate (`normalize_line`, `find_boilerplate`)**
- Adapted from PA1. Bugs I had: `line.split` without parentheses; threshold argument ignored (hardcoded half of pages); no handling of `None`.
- I wrote a scratch script that counted on how many pages each line appears. Result: **0 lines flagged at thresholds 0.5, 0.3 and 0.1**, with every line count equal to 1. Cause found by checking: **0 of 1,965 pages contain more than one line**; each page's text is a single long line, so the PA1 line-frequency method cannot work on this corpus.
- Decision: the baseline index is built unstripped (threshold `None`). A phrase-level boilerplate filter (repeated runs of words, not lines) is a candidate Q5.b fix, to be developed on train topics only. The repeated headers I saw ("Skip to main content", repeated menu text, the "Fall Special - Save $450" banner) are the predicted failure evidence.

**`tokenize`**
- Bugs I had: a stray trailing backslash; editing the loop variable (`token = ""`) instead of building a new list; an `== "-"` check that never fires because stripping already turns a lone hyphen into an empty string; stopword set must be loaded once at module level, not per call.
- Verified on five test strings, all matching expected output, including the banner line `‹ Back to Kennesaw State Fall Special - Save $450. Enroll Today!` with no empty tokens.

**`index_document`**
- Bugs I had: `positions` keyed by position instead of by term (inverted); hardcoded 100 instead of `len(title_tokens) + gap`; length via `len(positions)` (counts distinct terms); `=` overwriting instead of appending to a list.
- Verified on the three hand pages: A `financial` = `[0, 103]`, B `registrar` = `[0, 101]`, C `parking` = `[100]`, lengths 7, 7, 4.

**`build_index`**
- Bugs I had: postings overwritten with `=` instead of appended; `docs.append` used a set instead of a dict and called `index_document` a second time; `totalTokens` never updated; `growth` pair recorded document length instead of vocabulary size (would have corrupted the Heaps' law fit); `df`/`cf` loop used a list as a dict key and `len([postings[term]])` (always 1); malformed return dictionary keys.
- Understood: `df` = number of documents containing the term, `cf` = total occurrences; checks `sum(lengths) == total_tokens` and `sum(cf) == total_tokens`.
- 
**`save_index` / `load_index`**
- Bugs I had: `with open` outside the function; `os.path.join` result unused; `encoding=` passed in binary mode; `return path.main()`; unnecessary `makedirs` in the loader.
- 
---

## Snippets supplied by the assistant (not written by me)

- `normalize_line`: `" ".join(line.split())`
- The hyphen rule regex: `re.sub(r"(?<=[a-z])-(?=[a-z])", " ", text)`
- The edge-character constant idea (`string.punctuation` plus `‹ › •`) and module-level stopword set
- The `dict.setdefault(...).append(...)` pattern (I used an explicit `if term not in` form)
- The shape of the doc-table dict and the `stats` dict keys
- Scratch test scripts for `load_corpus`, boilerplate counting, `tokenize`, `index_document`, and `build_index`

## How I verified results (not just trusting the assistant)

- Hand-built the 3-document example before coding and compared code output to it.
- Counted pages (1,965) and checked record keys after loading.
- Measured the boilerplate filter on the real corpus and inspected the output instead of assuming PA1's method would transfer.
- Ran `tokenize` on real banner text and asserted no empty tokens.
- Correctness checks to run on the full build: `sum(doc lengths) == total_tokens`, `sum(cf) == total_tokens`, save/load round trip equality.

## Still to do

- `main()` with argparse, `artifacts/index_stats.json`, full 1,965-page build
- BM25, evaluation, TF-IDF, query likelihood, tuning on train only, Q1-Q5

---

## Session 3: Tue Nov 17 (main(), index_stats.json, full corpus build)

As before: I wrote each piece, pasted it, the assistant pointed out bugs without rewriting my code, and I fixed and re-tested.

**What I asked**
- How to structure `main()` with argparse for the indexer stage, what goes into the saved config, and what goes into `artifacts/index_stats.json`.
- How to run the script from the PyCharm terminal, and how to fix path errors.
- The difference between the stats dict stored inside the index and the report dict written to JSON.

**Bugs I had and fixed**
- `config` was used in `build_index(pages, config)` before it was defined (NameError).
- `save_index` was called twice in a row.
- `os.makedirs(...)` line was missing a closing parenthesis (syntax error), and I assigned its result to a variable; `makedirs` returns `None`, so the following `open` would have failed.
- `num_postings` was `sum(idx["stats"]["avgdl"])`, which sums a single float and raises a TypeError; the correct value is the sum of the `df` values (number of term-document pairs).
- `min_doc_length` and `max_doc_length` used `median_low` / `median_high` (variants of the median) instead of `min` / `max`.
- Report key was `"N"` but the assignment names it `num_docs`.
- I first confused the two "stats" dicts: `idx["stats"]` (built by `build_index`, used for scoring: N, total_tokens, avgdl, df, cf, growth) versus the `report` dict (built in `main()`, written to `index_stats.json`, human-readable summary).

**Environment problems and how I found them**
- `python src/indexer.py` failed because `indexer.py` was in the project root, not `src/`. I moved `indexer.py` and `preprocess.py` into `src/` to match the required layout (§3.2).
- `FileNotFoundError: data/corpus.jsonl`: the corpus was at `artifacts/data/`, not `data/` at the repo root. I located it with `Get-ChildItem -Recurse -Filter corpus.jsonl` and moved the folder to `data/`. I checked that `data/` and `index/` are in `.gitignore` and not tracked (the assignment says not to commit them).

**Results**
- 20-page test run matched my earlier hand-built check: 20 docs, 21,462 tokens, avgdl 1073.1, 2,422 terms, 10,139 postings, 0 zero-length docs.
- Verified the `enroll` postings against the printed output: 16 documents (df) and position-list lengths summing to 106 (cf).
- Full build (`python src/indexer.py`): 1,965 docs, 1,333,777 tokens, avgdl 678.77, 37,177 terms, 643,611 postings, 24.2 MB on disk, 2.6 s build time, 0 zero-length docs. Document length: min 45, median 550, mean 679, max 12,844.
- Correctness checks on the full saved index (loaded from disk): `len(docs) == N`, `sum(doc lengths) == total_tokens`, and `sum(cf) == total_tokens`, all true.
- Longest page is `ksu-1957` (https://www.kennesaw.edu/visit/campus-tours/, 12,844 tokens, about 19x the average). Noted as a candidate for Q2 (length normalization) and Q5. [Edit: after I looked at what fills this page, what I found.]

**Observations to use in the analysis**
- On the first 20 pages, `enroll` appears at identical positions (118, 131, 139, 140) in several different cpe course pages (doc indexes 1, 7, 10, 11), including adjacent positions 139 and 140. This is the shared page template, which is direct evidence of boilerplate matching (candidate Q5 diagnosis).
- Vocabulary is inflated by my tokenizer choices (phone numbers, emails, and dollar amounts each become terms); this matters for the Heaps' law fit in Q1.b.
- The stored index includes the page text, so `index_bytes_on_disk` is larger than a postings-only index.

**Decisions**
- Saved config in the index: gap 100, NLTK English stopwords, boilerplate threshold `None` (baseline is unstripped), and a tokenizer description. `index_stats.json` includes the config as `preprocessing`, plus mean/median/min/max document length and zero-length count for Q2.
- `growth` (tokens seen, vocabulary size) stays inside the index and will be used for the Heaps' law fit; it is not written to `index_stats.json`.

**How I verified**
- Compared the 20-page output to my earlier hand checks and the `enroll` df/cf to the printed postings.
- Ran the three consistency checks on the full index after loading it from disk.
- Checked `git status` that `data/` and `index/` are not committed.

Session 4: Wed Nov 18 (BM25, ranking, batch run files)
Wrote idf, term_score, bm25 (term-at-a-time over postings), rank (heapq.nlargest), search, run_batch and main() in src/search.py. I wrote each function and pasted it; the assistant pointed out bugs without rewriting.
Bugs I had: is instead of == for the IDF mode; floor mode returned df; int() truncation; no ValueError for an unknown mode; term_score was missing the tf + k1 * length_factor denominator; tuple unpacking and the wrong container in the posting loop; a placeholder key=... in rank; run_batch called without the index, wrote the doc dict instead of doc_id, did not pass idf_mode/k, and used a tuple in the write; topics["qid"] instead of the record's field; a None tag concatenated with a string; passing a directory where a file path was expected.
Tie-breaking decision: sort key is (score, -doc_index) so equal scores go to the smaller doc index. I asked how to decide the key and understood it has to produce a total order for reproducible run files.
IDF decision (evidence, not a guess): I ran a script over the vocabulary and found 131 terms with df > N/2 (footer/navigation words such as information 87.5%, contact 81.2%, campus 78.7%, financial 78.3%, aid 76.0%, parking 71.6%). Raw BM25 IDF goes negative for these, so I chose plus1 (log(1 + (N - df + 0.5)/(df + 0.5))) as the default and kept raw and floor as options to compare on train.
Query campus tours vs campus tour: ksu-1957 (12,844 tokens, tour 616 times, tours 12) ranks 42 for tours and 2 for tour. The cause is no stemming plus a length factor of about 14.4 vs about 1.17 for ksu-1959 (835 tokens). This is evidence for Q5.
Several top-20 pages share a template (the word enroll at positions 118, 131, 139, 140 on different pages) which supports the boilerplate-failure story.
Acronym topics return few results (t07 CCSE 39, t27 UITS 70, t36 ESOL endorsement 86; test topics t04 44, t24 45, t34 64, t53 99).
Ran the batch: runs/bm25_k1.2_b0.75_plus1.run, 5,247 lines for 55 topics, checked format (6 columns, rank order, score descending).
The assistant shared scratch scripts for each check; I added scratch_*.py to .gitignore so they stay local.
The due date moved to Dec 6 (D2L screenshot).
Session 5: Tue Dec 1 (evaluation metrics and validation)
I got behind (other projects and a paper), so I re-planned the remaining time with the assistant: about five working days, Saturday Dec 5 as the target submit day, a checkpoint Thursday night (if evaluate.py, all three models and tuning are not finished, cut scope together).
Wrote src/evaluate.py myself: precision_at_10, judged_at_10, reciprocal_rank, average_precision (depth 100), dcg, ndcg_at_10, load_qrels, load_run, evaluate_run, and main() writing artifacts/eval.json.
Metric definitions I chose: relevant means rel >= 1; unjudged counts as 0; P@10 and judged@10 divide by a fixed 10; AP@100 divides by R, the number of relevant docs in the qrels (not hits found); nDCG gain is 2^rel - 1 with an ideal ranking from all judged docs; means are over every topic in the qrels file, so a topic missing from the run scores 0.
Bugs I had: judged_at_10 loop and >= 0 check; average_precision used the whole dict as R and added 1 per hit instead of precision at that rank; dcg operator precedence on 2 ** rel - 1; load_qrels read the wrong columns (off by one: qid=0, doc_id=2, rel=3); argparse error from running without the required --run and --qrels; the results line printed twice [Edit: say what the duplicate was and that you removed it].
Validation: I checked all five metrics per query on the 34 train topics against ir_measures 0.4.3 (the checker used only in scratch_irm.py, never imported in src/). All five matched within 1e-6, 0 mismatches. nDCG@10 used the ranx backend (nDCG(dcg='exp-log2')@10) because the default backend needs Perl. Problems I hit while checking: the gdeval backend rejects non-numeric query IDs (mapped t07-style IDs to numbers inside the checker only), ranx rejected pandas 3's string dtype (pinned pandas<3), and ranx needed float scores (the assistant's script used ints). The assistant's first script also guessed the shape of evaluate_run's return wrongly (it returns a tuple).
First BM25 result on train (k1 1.2, b 0.75, plus1): P@10 0.241, AP@100 0.412, nDCG@10 0.494, RR 0.852, judged@10 0.888. judged@10 below 1.0 means about 11% of our top 10 were never judged. That is relevant to Q4 (the pool came from the instructor's system, not mine).

## Session 6: Wed Dec 2 (query likelihood, phrase queries, snippets, tuning)

**Query likelihood (Dirichlet)**
- I wrote `query_likelihood` from a comment skeleton. Bugs I had: the scoring loops nested inside the candidate-building loop (so it returned after the first term); `tf = doc_index` instead of looking up the term's tf with a default of 0; a misspelled `tf_by_do`; `return scores` inside the doc loop (one result per query); `mu` not passed from the command line and a tag without `mu`, which would have overwritten run files during tuning.
- **IDE problem:** PyCharm auto-added `from examples.clirmatrix_example import query` at line 1 of `search.py` (an undefined name `query` made it offer an import from a demo script inside a site-packages package). Running `search.py` then downloaded a 2.12 GB dataset. I traced it from the traceback, deleted the line, and checked `src/` for `ir_datasets`/`examples` imports (Req 3). It came back once when I wrote the interactive loop. I turned off auto-import on the fly in PyCharm and deleted `C:\Users\jonat\.ir_datasets`.

**Phrase queries**
- `phrase_docs` (positions: a start survives only if the next word appears at p+1, p+2, ...), `split_query` (regex for quoted segments), and the filter inside `search`. Bugs I had: `alive not in positions` (a set tested against a set of numbers, always true, so nothing matched); `return {}` inside the loop ending the whole function on the first doc missing a word; an unfinished `alive =`; a regex without the quote marks; `re.sub` arguments in the wrong order; `tokens.isEmpty()` (not Python); `break` where `continue` was needed; an English sentence left in the code.
- Checks: `financial aid` matches 1,479 docs, `financial aid office` 11, `aid financial` 24. Unquoted queries give identical results to before (nDCG@10 0.7128).
- Observation for Q5: `financial aid` is in the site navigation of about 75% of pages, so a phrase filter on it removes almost nothing.

**Interactive search and snippets**
- `make_snippet` (first version centered on the first query word; second version picks the 30-word window with the most distinct query terms) and an `--interactive` loop. Bugs I had: a set of booleans in place of the first hit's position; looping over the query's words instead of the page's words; undefined `title`/`url`; printing `doc_index` instead of `doc_id`; `.replace` called on a list.
- I misunderstood the instructor's update and thought interactive search was cancelled. The written update cancels only the group presentation; interactive search is still listed under Implementation (§4), so I kept it.
- Observation for Q5: for pages that are mostly navigation (e.g. `campus parking`), every snippet is the menu; no window has better text.

**Evaluation logging and tuning (train only)**
- Added `--log` to `evaluate.py` (default off, appends a row to a csv, refuses any qrels file whose name contains `test`). Bugs I had: `os.makedirs` on the file path, which makes a folder named `tuning.csv`; the header and row built but never written.
- I ran `evaluate.py` on the test qrels once, only to check that the guard refuses to log. That printed test scores (BM25 default nDCG@10 0.743). I did not use them for any decision.
- BM25 grid (k1 0.6-2.1 × b 0.2-0.9, nDCG@10): `b` matters most (about 0.65 at b 0.2 to 0.71 at b 0.75-0.9), `k1` changes things by about 0.01. Best cell k1 1.5, b 0.75 (0.7165), only 0.004 above default, which is within noise.
- IDF mode (k1 1.5, b 0.75): plus1 0.7165, floor 0.6385, raw 0.5268 (raw judged@10 0.77). This confirms the Nov 18 decision from the 131 terms with df above N/2.
- QL mu sweep: peak at mu 300 (nDCG@10 0.7534), against 0.7100 for the default 2000. Tuned QL beats tuned BM25 on train (0.753 vs 0.717), although BM25 won at defaults. QL's judged@10 is 0.94 (BM25 0.99), which is Q4 evidence.
- Settings for the final test runs: BM25 k1 1.5, b 0.75, plus1; QL mu 300; TF-IDF lnc.ltc.

## Session 7: Thu Dec 3 (final runs, figures, Heaps' law)

**Final runs and evaluation**
- Settings fixed from the train tuning only: BM25 k1 1.5, b 0.75, plus1; QL mu 300; TF-IDF lnc.ltc. I deleted the old `artifacts/eval.json` and the default-setting runs in `runs/`, then ran the three final runs and scored each on both qrels files (tuning runs stay in `runs/tuning/`).
- Results (nDCG@10, train / test): QL 0.753 / 0.768, BM25 0.717 / 0.741, TF-IDF 0.657 / 0.614. The order is the same on both splits. The tuned models score as well on test as on train, so I see no overfitting; TF-IDF (no tunable parameters) drops on test. The test split has 21 topics against 34, so I treat test differences as noisy. judged@10 on test: BM25 1.000, QL 0.929, TF-IDF 0.890.
- Diagnosis notes only, no changes made from the test numbers: the worst topics are t53 (both BM25 and QL, nDCG 0.274), then QL t40 (0.304, half the top 10 unjudged) and t06 (0.500). On train the worst for both are t49 and t07. TF-IDF's top 10 for train t55 is 0% judged, and test t42 is 30% judged.

**Figures (`src/make_figures.py`)**
- First time using `csv.DictReader` and matplotlib. I wrote each function and pasted it for review. Bugs I had: passing a path string to `csv.reader`/`DictReader` instead of an open file; not wrapping the reader in `list(...)` (a reader can be consumed once); not converting the numeric columns from strings to floats; `float("k1.5")` on a tag part that still had its letter prefix; `tag[1:]` instead of removing the whole `ql_dir_mu` prefix; a note left uncommented after `set_xscale`, which is a syntax error that breaks the import; a `print` that joined strings and floats with `+`; `set_xlabel(...)` left as a literal `...`.
- Terminal mix-up: I typed Python (`from make_figures import ...`) into the PowerShell prompt instead of putting it in the scratch file, and had an import line that only named one of the two functions (NameError).
- Figures made: BM25 k1 x b heatmap of nDCG@10 (train), QL nDCG@10/AP@100 against mu (log axis), and a Heaps' law log-log fit.
- Heaps' law fit on the index growth data: K = 3.84, beta = 0.6515. beta is above the usual 0.4-0.6 for English. Possible causes to check with counts: no stemming, numbers/emails/phone numbers kept as whole tokens, names and course codes, and a small corpus. I sanity-checked the fit by hand (3.84 x 1,333,777^0.6515 is about 37,600, against an actual vocabulary of 37,177).