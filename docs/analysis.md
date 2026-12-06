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

### Q5.a Failure analysis

**Topics analyzed.** I analyze QL (μ = 300), the best model on train, on the 21 test topics. The three lowest nDCG@10 
values are t53 (0.274), t40 (0.304) and t06 (0.500). With 21 topics and as few as one relevant page for some of them
, a single misplaced page can move a topic's score a lot.

**t53, "veterans".** The relevant pages are ksu-1303 (rank 2, rel=1), ksu-1951 (rank 3, rel=1) and ksu-0355, 
"Military and Veteran Services" (rank 17, rel=2). The nDCG of 0.274 comes almost entirely from the rel=2 page being outside
the top 10: the actual DCG is 1/log2(3) + 1/log2(4) = 1.131, and the ideal DCG, with the rel=2 page first, is 3 + 0.631 + 0.5 = 4.131.
The cause is vocabulary mismatch without stemming. The query term is "veterans", but ksu-0355 uses "veterans" twice and 
"veteran" ten times in 565 tokens. For a one-term query the QL score is approximately ln(tf / (length + μ)), 
which gives ln(2/865) ≈ -6.07 for ksu-0355 against about -4.53 for the rank-1 page. That page, ksu-0866 
(a Digital Histories tag page), has five occurrences in 169 tokens, so its ratio is higher than ksu-1303's ten occurrences in 898 tokens;

the formula reproduces the observed top-6 order. All ten of the top-10 pages are judged, so pool bias is not involved.

**t40, "who is the president of Kennesaw State".** After stopword removal the query is "president kennesaw state". The 
best pages are ranked low: ksu-1904 is at rank 2, but ksu-1897 "Office of the President" (rel=2) is at rank 15, ksu-1905
"President Kathy S. Schwaig" (rel=2) is at rank 31, and one relevant page, ksu-1367, is not in the top 100. Above them 
are an alumni officers announcement, a research-alliance news story and a page about citing the HPC. Because "kennesaw"
and "state" appear on almost every page, only "president" discriminates, so pages that merely mention the president 
compete with the president's own pages. Five of the top-10 pages are unjudged, so this topic's score is also understated
by missing judgments (see Q4).

**t06, "academic calendar".** The only relevant page, ksu-1358 "University Calendars" (rel=2), is at rank 3, which gives 
nDCG = (3/log2(4))/3 = 0.5. The QL formula reproduces the ranking from term frequencies and lengths: ksu-1358 has the most
occurrences of "calendar" (20) but fewer of "academic" per token (8 in 910 tokens) than ksu-1926 (10 in 368 tokens) and 
eCore (9 in 514 tokens). The ten occurrences of "academic" in the 368-token page ksu-1926, a page about reporting concerns,
most likely come from the site-wide menu, so a short, menu-heavy page outranks the real calendar. The scoring treats "academic"
and "calendar" independently and gives no credit for adjacency, even though ksu-1358 has the most occurrences of the phrase "academic calendar"
(6, against 5, 2 and 2 for the pages above it). The plural title is a minor factor: pooling "calendars" with "calendar" 
would move ksu-1358 only from rank 3 to about rank 2.

### Pattern across topics

1. **Vocabulary mismatch without stemming.** t53 (veterans/veteran, the main cause), t06 (calendar/calendars, minor), and
on train t23 ("admission" vs "Admissions", where a relevant page fell to rank 14 under the title bonus).
2. **Length normalization with short, menu-heavy pages.** t53's rank-1 page and t06's rank-2 page: tf / (length + μ) 
rewards density, and short pages gain.
3. **No reward for adjacency.** t06.
4. **Ubiquitous query terms.** t40 ("kennesaw" and "state").
5. **No signal from titles or page type.** On train, t49 (every relevant title says "Venue", rel=2 pages at ranks 19 and 36)
and t07 (the home page ksu-0094 at rank 11 behind ten other CCSE pages; a navigational query).

Failures 1 and 2 appear on both train and test topics, so they are not artifacts of the test set.

### Q5.b Fix: title-match bonus

**Motivation.** In the train topic t49 ("rent a venue on campus"), all seven relevant pages belong to the Department of
Event and Venue Management and have "Venue" in their titles, yet two rel=2 pages ranked 19th and 36th below unrelated
pages that matched on body text. My index counts a title token exactly like a body token, so I tested giving title matches
extra weight.

**Implementation.** `title_boost` in `src/search.py` wraps the scorer. For each query it min-max normalizes the QL scores
of the candidate pages to [0, 1] (QL scores are negative and their scale differs per query) and adds 
`w × (fraction of the query's distinct terms found in the page's title)`, using the index's own tokenizer.
The weight is set with `--title-weight`, and the default of 0 leaves every other run unchanged.

**Weight chosen on train only** (QL, μ = 300; 34 topics):

| w | P@10 | AP@100 | nDCG@10 | RR | judged@10 |
|---|---|---|---|---|---|
| 0 (baseline) | 0.4029 | 0.7137 | 0.7534 | 0.8971 | 0.9412 |
| 0.02 | 0.4000 | 0.7081 | 0.7527 | 0.8971 | 0.9353 |
| **0.05** | 0.3971 | 0.7096 | **0.7602** | 0.9167 | 0.9265 |
| 0.1 | 0.3971 | 0.7061 | 0.7533 | 0.9176 | 0.9206 |
| 0.2 | 0.3824 | 0.6840 | 0.7342 | 0.9029 | 0.8882 |
| 0.3 | 0.3706 | 0.6596 | 0.7061 | 0.8794 | 0.8529 |
| 0.5 | 0.3676 | 0.6516 | 0.7052 | 0.8745 | 0.8117 |

I chose w = 0.05, the best on train nDCG@10, but the gain over the baseline is only +0.0067 on 34 topics: the neighboring
weights (0.02 and 0.1) are indistinguishable from the baseline and larger weights are clearly worse. judged@10 falls 
steadily as w grows, so part of the decline at high weights comes from unjudged pages entering the top 10 and counting 
as non-relevant (see Q4). On t49, the motivating topic, the top 10 at w = 0.2 was unchanged, so nDCG@10 did not move there;
pages below rank 10 rose (ksu-1610 from 36 to 18, ksu-1616 from 22 to 14), while ksu-1629 (rel=2) fell from 19 to 21.

**Test result** (evaluated once, with the weight fixed from train):

| Run | P@10 | AP@100 | nDCG@10 | RR | judged@10 |
|---|---|---|---|---|---|
| QL (μ = 300) | 0.4619 | 0.7399 | 0.7675 | 0.8730 | 0.929 |
| QL + title bonus (w = 0.05) | 0.4571 | 0.7306 | 0.7664 | 0.8905 | 0.910 |

The mean nDCG@10 changed from 0.7675 to 0.7664. Six topics improved, nine were unchanged and six got worse; a paired permutation test 
gives p = 0.88, so there is no evidence of an effect. The train gain did not carry over, which is what one expects of a +0.007 bump chosen at its peak.

**Gain on the targeted queries.** The fix helps where the relevant pages state the topic literally in their titles. In t42 
("Holocaust museum", +0.127) the museum's own pages are titled "Museum of History and Holocaust Education", so ksu-1761 (rel=2)
moved from rank 2 to 1 and ksu-1762 (rel=2) from 4 to 3. It did nothing for t53 (0.0): the rel=2 page is titled 
"Military and Veteran Services" and the query term is "veterans", so the title cannot match without stemming. 
It changed t40 by only +0.004, because the titles of non-relevant pages in `/president/` also contain "President".

**Cost elsewhere.** The largest loss is t06 (-0.113): the relevant page, ksu-1358, is titled "University Calendars" 
and gets no bonus because "calendars" does not match "calendar", while pages whose titles contain the exact words 
("Calendar of Events", "Academic Advising") moved above it, pushing the relevant page from rank 3 to 5. t41 lost 0.042.
On train at higher weights the bonus acted as a section prior and favored literal matches over synonyms: in t23 
("honors college admission", -0.424 at w = 0.2) seven unjudged Honors College pages entered the top 10 and a 
relevant admissions page fell from rank 4 to 14, and in t44 ("make a donation", -0.243) the rel=2 "How to Give" 
page fell below "Campus Services Donation Requests".

**Conclusion.** The title bonus gains and loses about the same amount on test, and the net effect is not distinguishable 
from zero. Its strengths and weaknesses both come from matching titles literally, so the next fix I would try is singular/plural 
matching of query terms (which would also help t53, where the best page uses "veteran" ten times and "veterans" twice). 
I did not implement it.

### Limitations
Navigational intent (t07) cannot be solved by lexical term scoring. Test has only 21 topics, several with one or two relevant pages,
so topic-level results are noisy. All results depend on one set of judgments, with unjudged pages counted as non-relevant.