# Supporting analyses — findings (2026-12-05)

Data: every item listed by nature.com under the article type "Matters Arising" in nine journals (Nature, Nature
Communications, Nature Medicine, Nature Machine Intelligence, npj Digital Medicine, Nature Human Behaviour, Nature
Methods, Nature Biomedical Engineering, Scientific Reports), 2016–2026, read on 2026-12-05:
820 items = 468 comments + 352 replies (`data/nature_family_matters_arising_listing.csv`, enriched in
`data/ma_enriched.csv` from the public Crossref API; OpenAlex types from the public OpenAlex API).

## A1 — how the items are registered

- **Crossref:** 820 of 820 items (100 %), comments and replies alike, are registered as `journal-article`, the type
  used for original research (`data/summary_types.csv`). Crossref carries no subtype for them.
- **OpenAlex** types the same items inconsistently: of 468 comments, 196 (42 %) are `article`, 268 `letter`,
  2 `erratum`, 1 `review`; of 352 replies, 347 are `letter` and 4 `article` (`data/summary_openalex_types.csv`).
- Consequence: a system that imports from Crossref (e.g. ORCID's Crossref import) sees a Matters Arising in
  Nature as a Nature journal article; in OpenAlex, four in ten comments are indistinguishable from research
  articles.

## A2 — trend in the published, peer-reviewed format

- Published Matters Arising comments in the Nature family do **not** show a broad surge after 2023
  (`data/summary_comments_by_year.csv`). Nature: 12, 19, 19, 25, 22, 8, 24, 9 comments in 2019–2026; Nature
  Communications 13–35 per year.
- Exceptions in 2026 (to 5 Dec): npj Digital Medicine 8 comments (0–3 in every earlier year), Nature Medicine 6
  (2–3 before). Small numbers; not tested.
- Repeat authors are rare: only 6 first authors have two comments across the nine journals 2016–2026, none more
  (`data/summary_repeat_first_authors.csv`).
- The median lag between the commented paper and the comment does not shrink (Nature 329–637 days).

## Interpretation for the Perspective

The peer-reviewed Matters Arising channel at Nature-family journals shows no mass pattern in what is **published**.
That is consistent with the argument: editorial screening and peer review filter what appears; the cost of the
letter-mill strategy falls on what is **not** visible — approaches to authors, rejected submissions and the hours
spent answering them. The incentive side, by contrast, is fully visible: every published item carries the
research-article type in Crossref. The measurable gap is therefore on the target side, which is what the planned
cost-asymmetry study addresses.

## Limits

- The nature.com type listing is taken as ground truth; items not typed "Matters Arising" on the site are missed.
- Comment/reply classification is by title pattern.
- The commented paper is identified as the first reference in the same journal; lags are missing where none
  was found. Two references had malformed DOIs.
- Counts are not normalised by the number of research articles per journal and year.
