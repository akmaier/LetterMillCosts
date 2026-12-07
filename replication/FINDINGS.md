# Replication and 2026 update of the "Robot pen pals" debut analysis (2026-12-05)

Original: Cancellario T. et al., Research Integrity and Peer Review 2026, doi:10.1186/s41073-026-00259-2 (preprint
doi:10.21203/rs.3.rs-7992675/v1). Their public dataset: 776,771 PubMed Letter records 2005–2025-09-13, letters with
>=10 authors removed. Their main analysis script is listed in their README but is not in the shared folder; the
analysis is reimplemented from their Methods in `debut_analysis.py`. All outputs are aggregates; cells with fewer
than 5 authors are suppressed. Raw data with names stays local (gitignored).

## 1. Replication on their dataset (2005 – Sept 2025)

| Letters in debut year | 2005–2022 | 2023–2025 | RR (95% CI) | published RR |
|---|---|---|---|---|
| >=3 | 1.31% | 1.86% | 1.42 (1.36–1.47) | 1.58 |
| >=5 | 0.20% | 0.42% | 2.16 (1.98–2.34) | 2.46 |
| >=10 | 0.02% | 0.07% | 3.27 (2.65–4.05) | 3.76 |

Direction reproduced, magnitude slightly lower (we count 1.20 M debutants vs their 1.08 M: author matching differs).
The preprint's >=5 baseline is 0.20%, as here; the 0.24% quoted in our blog post is not supported by the preprint.
**Left-censoring in their design:** every author active before 2005 counts as a 2005 debutant (2005: 0.53% vs
0.10–0.19% in 2006–2019). Excluding 2005 raises the RR for >=5 to 2.41 (2.21–2.62) and for >=10 to 3.86.

## 2. Independent dataset, extended to December 2026

Our own PubMed download (`pubmed_letters.py`): every record with publication type Letter, 2005-01 to 2026-12, by
month via E-utilities, downloaded 5 December 2026, with author ORCIDs where PubMed has them.

**Correction (2026-12-07): each letter is now counted once.** The download queries PubMed month by month, and a
record matches every month its dates fall in, so the files hold 1,240,152 rows for **845,661 distinct letters
(PMIDs)**; 394,491 letters appeared twice. Found by Soroosh Tayebi Arasteh. The share of second copies grows over time
(rows per letter 1.05 in 2005, 1.3–1.5 in 2010–2019, about 1.6 from 2020), so the first version of this file
overstated letters per author, most of all in recent years. All analyses now read the data through
`debut_analysis.letters()`, which keeps each PMID once; the numbers below replace those of 5–6 December. The trend is
stronger after the correction, and the pre-2023 baseline now agrees with the original study (0.185% vs 0.20%).

Same exclusion (>=10 authors). Name matching = normalised "forename surname"; older records often carry initials
only, so name matching merges more people than in the original. Trends and ratios are the quantities of interest.

Share of debutants with >=5 letters in their debut year (name matching):

| 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.20% | 0.16% | 0.12% | 0.13% | 0.19% | 0.38% | 0.27% | 0.33% | 0.31% | 0.59% | 0.77% | **0.98%** |

Period comparison 2006–2022 vs 2023–2026: >=3 RR 2.09 (2.02–2.16); >=5 RR **3.64 (3.40–3.90)** (0.185% vs 0.673%);
>=10 RR 7.03 (5.88–8.40). Before the correction: 2.79 for >=5. 2026 is the highest year on record (2020 is the COVID
peak).

ORCID matching (only authors with an ORCID in PubMed): >=5 letters in debut year 0.19–0.46% in 2017–2024, **0.79% in
2025 and 1.22% in 2026**; >=10: 0.00–0.08% in 2016–2024, 0.22% in 2025, 0.27% in 2026. Period RR >=5 2.49
(2.12–2.91), but ORCIDs appear in PubMed mostly after 2016, so ORCID "debuts" before that are misdated and the
yearly series is the meaningful one. The rise in 2025–26 holds with person identifiers, so it is not a
name-merging artefact.

Sensitivity checks (`sensitivity.py`, `results/sensitivity.csv`):
- January–November only in every year (incomplete December 2026): >=5 share 0.14–0.20% in 2015–2019, 0.63% in 2025,
  1.01% in 2026; RR 2023–26 vs 2006–22: 2.15 (2.08–2.22) for >=3, **3.62 (3.35–3.90)** for >=5, 8.45 (6.93–10.30)
  for >=10.
- Without the >=10-author exclusion: RR 3.01 (2.81–3.21) for >=5.
- ORCID coverage of author records: 10.0% (2019), 20.0% (2022), 19.4% (2023), 18.8% (2024), 21.2% (2025), 25.6% (2026).
  Coverage was flat from 2022 to 2025 while the ORCID-matched share rose.

Journal groups (`publisher_split.py`, `results/publisher_split.csv`): share of letters with at least one author
first seen since 2023 with >=5 debut-year letters, 2023/2024/2025/2026: Nature Portfolio 0.2/1.9/0.8/1.3%, NEJM
0.9/0.8/1.5/1.2%, Lancet family 0.7/1.6/3.3/1.9%, BMJ 1.2/1.4/0.0/2.6%, all other journals 2.6/6.6/10.1/12.7%.
JAMA Network is not comparable (almost none of its correspondence is indexed as Letter from 2025).

## 3. Hyper-prolific letter writers (aggregated, name matching)

Authors with at least N letters in one year:

| Year | >=20 | >=50 | >=100 | >=200 |
|---|---|---|---|---|
| 2015–2019 | 27–38 | <5–8 | <5 | 0 |
| 2022 | 45 | 9 | <5 | <5 |
| 2023 | 37 | <5 | <5 | <5 |
| 2024 | 73 | 11 | 5 | <5 |
| 2025 | 107 | 17 | 5 | <5 |
| 2026 | **216** | **34** | <5 | 0 |

Authors writing >=50 letters a year rose from fewer than 5–8 per year (2015–2019) to 34 in 2026; >=20 letters from
27–38 to 216. Before reporting these as persons, the top author-years must be checked against ORCID/affiliation
(common names merge people); that check is internal and not published.

## Limits

- PubMed's Letter type includes more than critical correspondence (e.g. research letters, replies).
- 2026 is nearly complete (to early December; indexing lag possible); 186 records dated 2027 (ahead of print) ignored.
- Name matching merges namesakes; ORCID matching covers a subset and is left-censored.
- Association in time with the availability of LLMs; no causal attribution.
