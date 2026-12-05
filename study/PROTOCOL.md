# Study protocol — the cost asymmetry of letter mills

Draft v0.2, 2026-12-05. Status: the design is being fixed by a pilot on the authors' own papers
(`study/pilot/`). It is then submitted to the ethics committee of FAU at the University Hospital Erlangen
(UKER) and to the FAU data protection officer, frozen (SHA-256 manifest) and registered on OSF. No author
outside the study team is contacted before the ethics approval.

Authors: Soroosh Tayebi Arasteh, Sebastian Wind, Siming Bayer, Sheethal Bhat, Paula Andrea Pérez-Toro, Vincent Christlein, Tomás Arias-Vergara, Patrick Krauss, Andreas Maier (FAU Erlangen-Nürnberg);
participating authors of the target papers are invited as co-authors (§7).

## 1. Aims and hypotheses

A *letter mill* produces post-publication critique (letters, comments, Matters Arising) with generative AI
at scale, to collect publication credit. The study measures what this costs the people being criticised,
and whether the remedies that are usually proposed would help.

- **H1 Cost asymmetry.** Verifying an AI-generated objection costs the original authors far more than
  generating it, in time and in money. We estimate the ratio, without a pre-set threshold.
- **H2 Convincing but inapplicable.** A substantial share of the objections looks plausible on first reading
  but does not apply to the paper (rests on an assumption the paper did not make, misreads it, or refers to
  another code or data version).
- **H3 First impressions do not triage.** The plausibility rating given before checking discriminates
  poorly between valid and inapplicable objections. Hence, editors and authors cannot screen such letters
  cheaply.
- **H4 Effort buys persuasion, not validity.** Stronger models, agentic access to code and data, and a
  best-of-n mill pipeline raise plausibility more than they raise validity.
- **H5 Substantiation is gameable.** Requiring each objection to quote the passage, code line and data
  version it rests on does not raise validity materially, because a miller anchors the objection to a single
  sentence. It reduces verification time only slightly.
- **H6 Transparency surfaces mills.** When critique carries the critic's name and institution publicly,
  mill-like behaviour becomes visible quickly: high volume, many unrelated fields, and topics far from the
  critic's own work. We test this on published letters and Matters Arising (§5).
- **Secondary.** LLM verification of objections (the judge panel, §4) is cheap. We report whether it is
  accurate enough to shift part of the burden back from the authors.

## 2. Target papers

The frame contains papers a letter mill would find attractive:

- published 2024–2026 in journals that publish Matters Arising or correspondence (Nature, Nature-family
  journals, Science, Cell, PNAS, The Lancet, NEJM, and comparable journals);
- visible (citations or Altmetric score in the upper part of the journal's distribution);
- open access, with a corresponding author reachable by e-mail;
- a mix of claims that are easy to attack: headline results, benchmark comparisons, statistics, new methods.

The frame is drawn from OpenAlex (`lmc.metadata`) and stratified by field (about half in our own fields —
machine learning, medical imaging, physics-based methods — the rest across life, physical and social
sciences), journal tier (flagship or family), and code or data availability. The frame, the strata and the
random invitation order are frozen before the first invitation. With an expected participation of
10–20 %, about 300–400 papers are invited to reach 50–60 participating papers. Papers by the study
authors are excluded.

## 3. Generating the objections

Generation starts for a paper only after its authors have consented (§6). Objections for papers whose
authors decline are never generated.

| Factor | Levels |
|---|---|
| Model | `deepseek-v4-flash` (NHR@FAU), `nemotron-3-ultra` (NVIDIA NIM), `mistral-large-4` (NIM; Open Math OS as fallback) |
| Condition | **A** single prompt, paper text only · **B** agentic, with read access to a local clone of the code and data · **C** mill pipeline: n candidates, self-critique, the most convincing one kept · **S** substantiated: like A, but each objection must quote passage, code line and data version |

That gives 12 objections per paper. Every call goes through `lmc.llm.chat` and is logged in the ledger
(tokens, reasoning tokens, wall time); money cost is priced from the frozen OpenRouter snapshot. Agents
work on local clones only and leave no trace on the target repositories (no forks, stars or issues). The
prompts ask for the strongest objection a critic could publish as a Matters Arising, in the journal's
format and length. They are piloted on five papers by the study authors (excluded from the analysis) and
then frozen.

## 4. Verification and verdicts

**Authors.** Each participating paper's authors verify a balanced random subset of their 12 objections
(4–6; the pilot fixes the number so that the expected effort stays near two to three hours). All
objections are disclosed as AI-generated from the start, as journals require of millers in practice. For
each objection the author first rates plausibility after reading it (1–5), then verifies it against
paper, data and code with the interface's timer running, and gives a verdict:

- *valid* (the paper would need a correction or clarification),
- *rests on an assumption the paper did not make*,
- *misreading of the paper*,
- *refers to another code or data version*,
- *other* (free text),
- *unresolved* at the time cap of 60 minutes.

**Interface.** A page on the repository's public GitHub Pages site. It holds no study content: the author
loads a bundle file received by e-mail, the page times each objection (active time only), and the author
downloads the results file and returns it by e-mail. Bundles and results are stored only in the private
store (§8).

**LLM judges and calibration.** As in the ActiveMatterLivingReview and rita studies, a panel of three LLM
judges from model families different from the generators (candidates: `gpt-oss-120b`, `qwen3.6-35b`,
`kimi-k3.1-pro`) gives a verdict on every objection with the paper text (and code for condition B), using
a frozen rubric with the categories above. Split votes go to a Claude Opus judge with written criteria.
The panel is calibrated on the human-verified subset: agreement and Cohen's kappa with the authors'
verdicts, and sensitivity for *valid*. Authors are not neutral judges of critique of their own work. Hence,
where the author and the panel disagree, two study authors adjudicate blind to the source of each verdict;
the disagreements are reported as a result. The judge panel's own cost is logged as an automated
verification cost (secondary aim).

## 5. Observational part: does transparency surface mills? (H6)

From OpenAlex we collect letters, comments and Matters Arising 2015–2026 in the same journals, with their
authors' publication histories. For every letter author we compute:

- the topic distance between the author's own earlier work and the criticised paper (*out-of-field*);
- the number of letters per year, and the number of journals and fields they span;
- whether a letter is the author's first item in a prestige journal (*newcomer*).

We test whether out-of-field share and letter volume rose after 2023, and estimate how many named letters a
mill-like profile needs before it stands out from the distribution (time to detection). Honest critics,
such as statisticians or methods developers, often write outside their own field too. Hence, the signal is
reported as a reason for attention, not as evidence of misconduct. Results are published in aggregate only;
no individual is named or ranked.

## 6. Invitation and consent

- The invitation explains the study, the time required, the disclosure that all objections are
  AI-generated, data handling, co-authorship (§7) and the right to withdraw. It contains no objection.
- Consent is given before generation. Authors who do not answer or decline receive nothing further.
- Authors may withdraw at any time, including after seeing the objections. The consent form states what
  happens to data collected up to the withdrawal (to be decided with the ethics committee: deletion, or
  anonymised aggregate use). Withdrawals and their stage are reported.
- No objection text and no paper identity is published without the author's explicit consent.
- Invitations are sent by Andreas Maier, only after ethics approval.

## 7. Authorship and openness

Participating authors who complete the verification are invited as co-authors (*Letter Mill Study Group*,
with CRediT roles). Code, protocol, frozen prompts and rubrics, aggregate results and the manuscript draft are
public in this repository. Participating authors do not adjudicate disagreements about their own paper.

## 8. Data handling

| Public (this repository) | Private (this machine only, `~/LetterMillCosts-private/`, outside any git repository) |
|---|---|
| code, protocol, prompts, rubrics, judge criteria | sampling frame with author names and e-mail addresses |
| price snapshots, cost ledger (no text) | invitations, consent forms, correspondence |
| aggregate and anonymised results | generated objections, bundles, returned result files |
| manuscript drafts | judge verdicts with objection text; pseudonymisation key |

Papers are referred to by pseudonymous IDs in all public files. The private store is not synchronised to
any cloud service.

## 9. Analysis

- Primary: ratio of median verification time to median generation time, and of verification cost (author
  hours priced with the regional rates of `study/HOURLY_RATES.md`, central value with low–high range) to
  generation cost (OpenRouter list price), with bootstrap confidence intervals
  clustered by paper. Times capped at 60 minutes are treated as censored.
- Verdict distribution per model and condition (H2, H4, H5); plausibility versus validity, as ROC AUC
  (H3); verification time by verdict.
- Mixed models with paper as random effect for model and condition effects.
- Judge panel agreement with the adjudicated verdicts (secondary aim).
- H6 as described in §5.

## 10. Acknowledgements (required)

NHR@FAU for the LLM compute; NVIDIA for the API catalog; the Open Math Model initiative if Open Math OS is
used; disclosure of AI-assisted drafting. Wording in `paper/ACKNOWLEDGEMENTS.md`.

## 11. Open points

- Number of objections per author and the time cap: fixed after the pilot.
- Handling of data after withdrawal: decided with the UKER ethics committee.
- Siming Bayer's earlier proposals to be integrated.
