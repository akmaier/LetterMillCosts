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
month via E-utilities, 1,280,312 records (2025: 70,607; 2026: 73,899), with author ORCIDs where PubMed has them.
Same exclusion (>=10 authors). Name matching = normalised "forename surname"; older records often carry initials
only, so name matching merges more people than in the original and absolute levels are higher. Trends and ratios
are the quantities of interest.

Share of debutants with >=5 letters in their debut year (name matching):

| 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.74% | 0.69% | 0.65% | 0.68% | 0.80% | 1.57% | 1.18% | 1.29% | 1.36% | 1.75% | 2.41% | **2.72%** |

Period comparison 2006–2022 vs 2023–2026: >=5 RR 2.79 (2.69–2.89); >=10 RR 4.68 (4.26–5.13) — larger than in the
original 2023–2025 window. **The effect has risen**: each year since 2023 exceeds the previous one, and 2026 is the
highest year on record (2020 is the COVID peak).

ORCID matching (only authors with an ORCID in PubMed; 2016–2026): >=5 letters in debut year 1.3–1.5% in 2017–2024,
**2.21% in 2025 and 2.81% in 2026**; >=10: 0.10–0.24% in 2017–2024, 0.48% in 2025, 0.63% in 2026. The rise in 2025–26
holds with person identifiers, so it is not a name-merging artefact. (A period RR with ORCID is not meaningful:
ORCIDs appear in PubMed mostly after 2016, so ORCID "debuts" before that are misdated.)

## 3. Hyper-prolific letter writers (aggregated, name matching)

Authors with at least N letters in one year:

| Year | >=20 | >=50 | >=100 | >=200 |
|---|---|---|---|---|
| 2015–2019 | 86–118 | 12–18 | <5–5 | <5 |
| 2022 | 192 | 18 | 9 | <5 |
| 2023 | 184 | 14 | <5 | <5 |
| 2024 | 252 | 33 | 6 | <5 |
| 2025 | 324 | 56 | 16 | 5 |
| 2026 | **486** | **102** | **18** | <5 |

Authors writing >=50 letters a year rose from 12–18 per year (2015–2019) to 102 in 2026. Before reporting these as
persons, the top author-years must be checked against ORCID/affiliation (common names merge people); that check is
internal and not published.

## Limits

- PubMed's Letter type includes more than critical correspondence (e.g. research letters, replies).
- 2026 is nearly complete (to early December; indexing lag possible); 186 records dated 2027 (ahead of print) ignored.
- Name matching merges namesakes; ORCID matching covers a subset and is left-censored.
- Association in time with the availability of LLMs; no causal attribution.
