# Study protocol — the cost asymmetry of letter mills

Draft v0.3, 2026-12-06. Status: the design is being fixed by a pilot on the authors' own papers
(`study/pilot/`). It is then submitted to the ethics committee of FAU at the University Hospital Erlangen
(UKER) and to the FAU data protection officer, frozen (SHA-256 manifest) and registered on OSF. No author
outside the study team is contacted before the ethics approval.

**Ethics:** submitted to the FAU ethics committee (UKER) via ethikPool on 2026-12-06, application no.
26-TEMP585629-S (status: eingereicht). Documents in `study/ethics/`.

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

**Preparation.** Authors are asked to prepare before they start: the paper (PDF), the data they need and a
checkout of the code at the version the paper used. The preparation time is recorded, because it is part of
the cost a critique imposes.

**Authors.** Each participating paper's authors verify their objections (the pilot used all 12; the main study
uses a balanced random subset whose size follows from the pilot times). All objections are disclosed as
AI-generated from the start, as journals require of millers in practice. For each objection the author first
rates plausibility after reading it (1–5), then checks it against paper, data and code with the interface's
timer running, and gives one verdict:

- *valid*: the paper would need a correction or clarification;
- *partly valid*: one correct point that would need a clarification, mixed with wrong or overstated ones;
- *already addressed*: restates an analysis, limitation or caveat that the paper already contains;
- *misreading*: misreads what the paper or the code says or does;
- *false premise*: rests on a false factual claim about the data, the methods or the field;
- *speculative*: an alternative explanation or demand without evidence that bears on the claims;
- *irrelevant*: does not bear on the paper's claims;
- *other* (free text), or *unresolved* at the time cap of 60 minutes.

Two marks are recorded in addition: *invented evidence* (the critique cites files, functions, quotes, numbers
or references that do not exist) and *same core point as critique #k* (repetition within the set). The
categories were revised after the first pilot paper (P5, 2026-12-06): of its 12 critiques the author judged
one partly valid; the others were already addressed in the paper, misread paper or code, or rested on a
false premise; two cited code that does not exist, and five repeated the same point (data leakage) in
variants. The first-round categories (*assumption*, *version*) did not fit these cases.

**AI tools and the two arms.** Authors may use AI tools as they would in practice and report it: the set-up
(none, chat assistant, agent reading paper and code), the tools and models, and for each critique whether a
tool was used. They keep the timer running while a tool works. The pilot author used an agent (Claude Code
with Opus 5.5); we expect most authors to do so. The analysis therefore has an *agent arm* and a *non-agent
arm*, formed by the authors' own choice, and reports them separately. If too few authors work without
tools, a subset of authors is asked to verify a further, small set of objections without any AI tool, so
that the unassisted cost can be estimated. Agent use shortens the time, but the critique still has to be
read, the agent set up, its answer checked and the reply written; this is measured, not assumed.

**Interface.** A page on the repository's public GitHub Pages site. It holds no study content: the author
loads a bundle file received by e-mail, the page times each objection (active time only), records the
set-up, verdicts and marks, and the author downloads the results file and returns it by e-mail. Bundles and
results are stored only in the private store (§8).

**LLM judges and calibration.** LLM judges give a verdict on every objection, with read access to the paper
text and the code, using a frozen rubric with the categories above. The pilot compared five judges on the
same 60 objections: two open models on the NHR@FAU gateway (gpt-oss-120b, Qwen3.6-35B), Kimi K3.1 Pro (NVIDIA
NIM), Claude Opus (agents in Claude Code) and GPT-6 Pro (ChatGPT). The two NHR models rated 78–89 % of the
critiques valid and agreed with the other three only at chance level (Cohen's kappa 0.09–0.23); the other
three agreed moderately with each other (kappa 0.43–0.55). On the author-verified paper, Claude Opus agreed
with the author on valid versus not valid in 9 of 12 cases, GPT-6 Pro in 4 of 12, Qwen in 2 of 12. Hence,
the panel for the main study consists of the strongest judges available (Claude Opus, GPT-6 Pro, Kimi K3.1
Pro), and its composition is fixed after calibration against all pilot authors. Authors are not neutral
judges of critique of their own work. Hence, where the author and the panel disagree, two study authors
adjudicate blind to the source of each verdict; the disagreements are reported as a result. The judges'
time and cost are logged as an automated verification cost (secondary aim). That weaker models accept
most critiques is itself reported: it shows that a superficial check is persuaded as easily as a hurried
reader (H3).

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

- Number of objections per author and the time cap: fixed after the pilot with all co-authors.
- Judge panel composition: fixed after calibration against all pilot authors.
- Siming Bayer's earlier proposals to be integrated.
