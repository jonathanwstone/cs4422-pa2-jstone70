# PA2 Analysis: A Search Engine for the KSU Web

## Q1. Index statistics and Heaps' law

## Q1.A
Facts(from index_stats.json()
| Quantity | Value |
|---|---|
| Documents | 1,965 |
| Tokens (after stopword removal) | 1,333,777 |
| Distinct terms (vocabulary) | 37,177 |
| Postings | 643,611 |
| Size on disk | 24,207,134 bytes (about 23.1 MiB) |
| Build time | 3.97 s |
| Document length (median / min / max) | 550 / 45 / 12,844 (ksu-1957) |

## Q1.B
Vocabulary growth in the corpus approximately follows Heaps' law. The log-log fit gives K ≈ 3.84 and β ≈ 0.65, and as a 
check the fitted curve predicts about 37,000 distinct terms at 1.33 million tokens, close to the 37,177 observed. The 
fitted β of 0.65 is higher than the typical range of about 0.4 to 0.6 given in the course materials (for example 
β ≈ 0.49 for Reuters-RCV1), which means vocabulary keeps growing faster here than in newswire text. Because K and 
β trade off against each other in a fit, K should not be interpreted on its own; our K is far below the typical 
30 to 100, which is consistent with β being higher. Terms that occur exactly once make up 16,336 of the 37,177 terms 
(43.9%), and 7,476 terms (20.1%) contain a digit, which points to dates, IDs and numeric strings as a large source of 
new vocabulary.

![heaps.png](../artifacts/figures/heaps.png)

The fit is good overall but imperfect locally, because the growth curve follows the corpus's document order and a few 
vocabulary-heavy pages produce visible steps. The jump near 7×10⁵ tokens comes from two pages: ksu-1091 (a VHPC software index)
adds 2,724 new terms and ksu-0921 (a faculty web page directory) adds 1,177, together about 10.5% of the whole vocabulary. 
The jump near 2×10⁴ tokens is ksu-0019, the A-Z Index, which adds 300 new terms in 846 tokens. Early points lie above the 
fit because the first documents (ksu-0001 and ksu-0002) contribute 636 and 448 new terms in their first 3,012 tokens, so 
almost every early word is new

## Q2. Tuning and generalization (train vs test)
Facts (train nDCG@10):

BM25 grid: b matters most (about 0.65 to 0.71 across the b range), k1 shifts it only about 0.01, best is k1 = 1.5, b = 0.75 at 0.7165, which is about 0.004 above the default. It's a plateau, not a sharp peak.
IDF handling: plus1 0.7165, floor 0.6385, raw 0.5268. 131 terms have df > N/2, which is why raw and floor hurt (negative or zero weights on common terms).
QL Dirichlet: best μ = 300 at 0.7534. At default settings BM25 beat QL, but tuned QL beats tuned BM25.
Tuning used train only (34 topics); test (21 topics) was used only for final reporting.
Test: QL 0.7675, BM25 0.7407, TF-IDF 0.6145. Train: 0.7534, 0.7165, 0.6570.
## Q3. Model comparison

## Q4. Pool bias and hand judgments
Q4A.
| Model | Split | Fraction of top 10 judged (judged@10) | Unjudged share |
|---|---|---|---|
| BM25 | test | 1.000 | 0.0% |
| QL | test | 0.929 | 7.1% (15 of 210 slots) |
| TF-IDF | test | 0.890 | 11.0% (23 of 210 slots) |
| BM25 | train | 0.988 | 1.2% |
| QL | train | 0.941 | 5.9% |
| TF-IDF | train | 0.918 | 8.2% |
BM25 is at 100% on the test amd the others are lower. This is expected if the pool came mostly from BM25 ranking. Unjudged
pages are concentrated QL's 15 come from 6 topics, and t40 alone has 5. TF-IDF's 23 come from 10 topics, with t42 contributing 7.
Unjudged pages are counted as non-relevancy so the report scores for both QL and TF-IDF are lower bounds relative to BM25s.
Difference is modest overall (7.1% and 11.0%) which limits how much it moves the means, but is larger on specified topics

Rule used to select hand judged pages: 
These are selected from test topics with at least 3 unjudged pages within its top 10. I chose the highest ranked unjudged pages.
Three from t42 and t40 and two from t43 and t06. Latter being unjudged pages that appear within both QL and TF-IDF's top 10

| qid | doc_id | Page | In top 10 of | Judgment (0/1/2) | Reason                                                                                                   |
|---|---|---|---|------------------|----------------------------------------------------------------------------------------------------------|
| t42 | ksu-0984 | Exhibits tagged "Holocaust" (Georgia Journeys) | TF-IDF (rank 1) | 2                | The page contains links to varying pages of the holocaust museum                                         |
| t42 | ksu-0985 | Stories of the Holocaust (Georgia Journeys) | TF-IDF (rank 2) | 2                | This is another page containing links leading to holocaust museum pages, but seemingly no actual content |
| t42 | ksu-0983 | All Exhibits (Georgia Journeys) | TF-IDF (rank 3) | 0                | Contains one link but no information                                                                     |
| t40 | ksu-1874 | KSU joins Georgia Research Alliance (news) | QL (rank 3) | 1                | Mentions the president but has no relevant info                                                          |
| t40 | ksu-1898 | Annual Report, Office of the President | QL (rank 4) | 1                | Talks about the office of the president and mentions her                                                 |
| t40 | ksu-1906 | Strategic Plan, Office of the President | QL (rank 8) | 1                | Talks about the strategic information but is only tangential                                             |
| t43 | ksu-1321 | Alumni Resources (About Us) | QL (3), TF-IDF (8) | 2                | Tangential information and contains links to benefits                                                    |
| t43 | ksu-1335 | Forever Owl Fest | QL (4), TF-IDF (7) | 0                | Alumni event, does not help with the need                                                                |
| t06 | ksu-0281 | Academic Advising | QL (6), TF-IDF (9) | 0                | Not the calendar is just student advising page                                                           |
| t06 | ksu-0285 | Student Advising Resources | QL (9), TF-IDF (6) | 0                | Student advising resources not a calendar                                                                |

For the 10 ungraded papers 6 were above 0. for BM25 the top 10 were fully judged and missing judgements would not interfere with its score.
All ten official relevant pages for t42 are at ranks 22 to 46 in TF-IDF's ranking, so even if some of its unjudged top-10 
pages are relevant, they don't change the fact that the best pages are missing from the top 10. With QL within our 10 we found a relevant and partially
relevant page, those are misses that could impact. If the unjudged pages were judged then They could change the ideal ranking
I think the gap would be smaller but not to the point where it would affect rankings, with the exception of QL.
QL may have caught up and equaled BM25. 10 pages is a small sample of the 38 and my grades are only my judgement.
## Q5. Failure analysis and fix
1. Which topics, and why
Model analyzed: QL, μ = 300 (best on train), on the test qrels.
Selection rule: the three lowest per-topic nDCG@10 among the 21 test topics. [look up] t53, t40 and t06 and their scores. So far you know t53 = 0.274 (same for BM25 and QL) and QL t40 ≈ 0.304. Verify these are the three lowest before you write the sentence.
With 21 topics and 1–7 relevant pages each, one page can swing a topic's score a lot.

2. Per-topic diagnosis

t53, "veterans" (test, QL)
Top-ranked pages:
ksu-0866: Digital Histories, tag-browse "Veterans" (rel=0)
ksu-1303: Veterans and Military-Connected Requirements, Admissions (rel=1)
ksu-1951: Military and Veterans, Tuition Classification (rel=1)
ksu-0867: Digital Histories, tag "World War II" (rel=0)
ksu-0646: research news on a VA-funded suicide-prevention partnership (rel=0)
ksu-0990: Georgia Journeys "Explore" (rel=0)

Ranks 7–10 are also rel=0.

Relevant pages: 3 in total. Two are at ranks 2 and 3. Rerun scratch_topic.py on t53 to get the third one's rank. It's in the top 100, since nothing is missing.
Cause (evidence): the winners are short (ksu-0866 is 3,140 chars with 12 mentions, ksu-0990 is 1,759 chars with 3 mentions). The relevant pages are about 16.5k characters with 26 and 20 mentions, and most of that length is shared navigation. All top-10 pages are judged, so it isn't pool bias.
t40, "who is the president of Kennesaw State" (test, QL)
Top-ranked pages:
ksu-1862: Alumni Association announces 2026–2027 officers (rel=0)
ksu-1904: President Schwaig Introduction (rel=2)
ksu-1874: research-alliance news (unjudged)
ksu-1898: Annual Report, Office of the President (unjudged)
ksu-1082: "Citing the HPC" (unjudged)
ksu-1899: President's Cabinet (rel=0)
ksu-1900: Community Advisory Board (rel=0)
ksu-1906: Strategic Plan (unjudged)
ksu-1658: Trustees (rel=1)
ksu-1267: About KSU (unjudged)
Relevant pages: ksu-1904 at rank 2 (rel=2), ksu-1658 at 9 (rel=1), ksu-1897 "Office of the President" at 15 (rel=2), ksu-1905 "President Kathy S. Schwaig" at 31 (rel=2). One relevant page, ksu-1367, isn't in the top 100.
Cause (hypothesis, partly supported): the question has filler words and two ubiquitous ones ("Kennesaw", "State"), so the only discriminating term is "president". Check stopwords in preprocess.py. The best page (Schwaig's own page) is at rank 31. Five of the top 10 are unjudged, so the score is understated. QL's nDCG@10 for this topic is about 0.304 (look up exact value).
t06, "academic calendar" (test, QL)
Top-ranked pages:
ksu-1602: eCore (rel=0)
ksu-1926: See Something, Say Something (rel=0)
ksu-1358: University Calendars (rel=2)
ksu-1713: Calendar of Events, Interactive Research Methods Lab (rel=0)
ksu-1928: Summer Term Advising (rel=0)
ksu-0281: Academic Advising (unjudged)

Ranks 7–10 include two more rel=0 pages and one unjudged (ksu-0285).

Relevant pages: only one, ksu-1358 at rank 3.
Cause (hypothesis, not yet verified): the relevant page is titled "University Calendars" (plural) and no stemming is used. The winners probably mention "academic" and "calendar" separately or in passing. Count the terms in ksu-1602 and ksu-1358 with scratch_doc.py (change 'veteran' to 'calendar') before you state this as the cause.


3. Pattern across topics

Cause: Length and boilerplate. Short dense pages beat long pages whose text is mostly shared navigation.
Topics(from test and train): t53 (test); t55's ksu-1957 is a 12,844-char outlier (train)

Cause: No field weighting. A match in the title counts the same as a match in the body, so topical hub pages don't rise.
Topics(from train): t49 (train, clearest: relevant titles all say "Venue", rel=2 pages at ranks 19 and 36); t40 (test, "President" in /president/ titles, but the non-relevant ones too)

Cause: 	Navigational intent. The query asks for a home page, but lexical scoring rewards pages that repeat the term most.
Topics(from train): t07 (train: ksu-0094 at rank 11 behind ten other CCSE pages)

Cause:Vocabulary and query form. No stemming ("Calendars" vs "calendar") and filler or ubiquitous words in natural-language queries.
Topics(from test and train): t06, t40 (test); t49's "a" and "on" (train)


4. Proposed fix (not implemented)
This was not run and no before/after numbers are reported.
The idea: add a title-match bonus to each query's min-max-normalized scores, with the weight chosen on train only, then evaluated on test once.
Why normalize: QL scores are negative and their scale differs per query.
Train evidence for it: t49. Train evidence against or limiting it: t07 (every title says CCSE), t55 (relevant titles lack "Marietta"), and t06 (plural "Calendars", so stemming would be needed too).
How you would evaluate it: the weight grid on train, logged to tuning.csv, then one test run.


5. Limitations
Navigational intent (t07) isn't solvable by lexical scoring.
Small topic counts.
