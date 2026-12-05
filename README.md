# LetterMillCosts

This repository holds the plan, the supporting analyses and the manuscripts on *letter mills*: AI-generated
post-publication critique used as a publication currency, and the cost it shifts onto the authors being
challenged. The central claim is an asymmetry. Generating a plausible objection to a paper costs minutes and a few
cents, while verifying it against the paper, the data and the code version costs the original authors hours.

Authors: Andreas Maier, Sebastian Wind, Soroosh Tayebi Arasteh (FAU Erlangen-Nürnberg); further co-authors open.

## Ground rules

- **No link to any running case.** Both papers rest only on published evidence and on our own measurements.
- **Public metadata only** for the supporting analyses (Crossref, OpenAlex). No personal data beyond published
  author names is stored.
- **Nothing is sent to authors or journals.** The objections generated in the cost study stay inside this
  project. The study design is checked with the FAU ethics committee before it starts.
- **No secrets in the repository.** Tokens stay in `~/.config/amlr/` (see below).

## Outputs

### 1. Nature Perspective (synopsis first)

Working title: *Letter mills: how generative AI turns post-publication critique into a publication currency.*
Nature accepts unsolicited Perspective proposals as a synopsis plus a 300–500-word outline; the format allows only
minimal new research findings. The synopsis (`paper/synopsis_draft_v1.md`) defines letter mills, sets out a
cost–reward model, traces the incentive chain through metadata, CV software and evaluation rules, reviews the
evidence and its gaps, and proposes measures for editors, metadata providers, evaluators and integrity bodies.

Two minimal supporting analyses back it (`analysis/`, results in `data/`):

- **A1 Metadata typing.** How Matters Arising, their Replies and comments are registered in Crossref and OpenAlex,
  compared with research articles in the same journals.
- **A2 Trend in prestige formats.** Matters Arising per year 2018–2026 in Nature and Nature-family journals; share
  of first authors whose first Nature-family item is a Matters Arising; authors with several in one year.

### 2. Own study: the cost asymmetry (separate research paper)

LLM agents generate critical comments for 50–100 open papers with public code and data, and we record the
generation cost (wall time, tokens, money). Domain experts then verify each objection against paper, data and code
and record verification time and verdict (valid / rests on an assumption the paper did not make / misreading /
other). The outcome is the ratio of cost to produce versus cost to verify, and the share of convincing but
inapplicable objections. Candidate venues: Nature Human Behaviour, Research Integrity and Peer Review, Nature
Analysis. Details in `paper/study_plan.md`.

## Repository layout

| Path | Content |
|---|---|
| `paper/synopsis_draft_v1.md` | Perspective synopsis and outline for the editors |
| `paper/study_plan.md` | plan for both outputs and the supporting analyses |
| `paper/drafts/` | (planned) archive of every drafting request and reply from ChatGPT |
| `paper/sections/`, `paper/main.tex` | (planned) manuscript, one file per section |
| `paper/reference_check.md` | (planned) verification of every cited work |
| `paper/document_check.md` | (planned) Nature formatting and policy compliance |
| `paper/NUMBERS_OF_RECORD.md` | (planned) every number in the text with the script and file it comes from |
| `analysis/` | scripts for A1/A2 (Crossref, OpenAlex) and later the cost study |
| `data/` | outputs of the analyses |
| `background/` | research dossier (public sources, 1 Dec 2026) and blog post (4 Dec 2026) |

## Tools and credentials (reused from ActiveMatterLivingReview)

The sibling repository `../ActiveMatterLivingReview` has everything this project needs; we reuse it rather than
copy it.

- **LLM access.** The `amlr` package (`pipeline/src/amlr/llm.py`: `client_for`, `chat`, `parse_json_object`)
  talks to the NHR@FAU LLM gateway, an OpenAI-compatible endpoint, with several open-weight models. Install with
  `pip install -e ../ActiveMatterLivingReview/pipeline` in a local `.venv`. Credentials are in
  `~/.config/amlr/llm_api.toml`. The cost study uses this to generate objections and logs tokens per request.
  The gateway is free to us, so money cost is computed from published commercial per-token prices and reported
  with the price date.
- **Bibliographic metadata.** Crossref and OpenAlex need no key but a contact address (`AMLR_MAILTO`).
- **Full texts.** Elsevier, Wiley and Springer Nature TDM keys are in `~/.config/amlr/tdm_api.toml`; the
  `amlr fulltext` routes and the browser tiers are described in `pipeline/BROWSER.md`. The cost study itself
  uses open-access papers, so no subscriber text needs to go to an LLM endpoint.
- **ChatGPT in Chrome.** The drafting procedure of `pipeline/BROWSER.md` §3 (Claude in Chrome driving one ChatGPT
  conversation) is reused for writing, see below.

## Writing process

We write the way the UnderstandingVCS papers were written (`../UnderstandingVCS/xai_paper/`) and draft the prose in
ChatGPT in Chrome, as in ActiveMatterLivingReview.

1. **Storyline before prose.** The synopsis fixes the thesis, the section arc and the figures. A storyline change
   edits the synopsis; a change to the analyses edits the study plan.
2. **Voice.** `../UnderstandingVCS/xai_paper/STYLE.md` is mandatory for every section: plain topic sentences, no
   lead-in labels, no bulleted prose, short sentences a non-native reader parses on first read, "Yet," and
   "Hence," as connectors, calibrated hedging. Each section passes the STYLE.md §7 self-check before it is done.
3. **Context bundle.** A folder `data/chatgpt_context/` holds what ChatGPT may use: the synopsis, the verified
   reference list as BibTeX, the A1/A2 result tables, the figure list and STYLE.md.
4. **Kickoff and drafting.** One ChatGPT conversation per manuscript. A kickoff message states the hard rules:
   LaTeX only in one fenced block per section starting with a `% FILE:` marker; `\cite` keys only from the
   BibTeX and `\todocite{}` otherwise; every number computed from the attached files; no claim about the running
   case. Claude in Chrome sends one section request at a time (long requests pasted as attachments, send button
   clicked by script, polling until the reply is complete, replies saved by Blob download).
5. **Checks on every reply.** Citation keys, numbers and terms are compared with the context files; broad damage
   is re-requested, not repaired by hand. Every exchange is archived in `paper/drafts/`.
6. **Before submission.** Every reference is verified against a canonical source (`paper/reference_check.md`;
   a hallucinated citation is fatal), every number traced (`paper/NUMBERS_OF_RECORD.md`), the Nature format and
   policies checked (`paper/document_check.md`), and the AI use disclosed in the paper.

## Next steps

1. Finish A1/A2 on the Crossref/OpenAlex metadata and freeze the result tables.
2. Settle the Perspective outline (300–500 words) with the co-authors and submit the synopsis.
3. Build the ChatGPT context bundle and kickoff and draft the Perspective section by section.
4. Write the protocol of the cost study, ask the FAU ethics committee, select the 50–100 papers and run a pilot
   on five papers to measure generation and verification costs.
