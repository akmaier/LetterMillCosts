# LetterMillCosts

This repository holds the study on the cost asymmetry of *letter mills*: operations that use generative AI to
produce post-publication critique (letters, comments, Matters Arising) at scale, while the original authors carry the
cost of verifying it. Our hypothesis is that generating a plausible objection to a paper costs minutes and cents,
while verifying it against the paper, the data and the code version costs hours. This repository measures both
sides of that asymmetry.

Authors (both papers; Andreas, 2026-12-05: group leaders involved): Sebastian Wind, Soroosh Tayebi Arasteh, Siming Bayer, Sheethal Bhat, Paula Andrea Pérez-Toro, Vincent Christlein, Tomás Arias-Vergara, Patrick Krauss, Andreas Maier (FAU Erlangen-Nürnberg); participating authors of the study papers are invited as co-authors.

## Ground rules

- **No link to any running case.** The study rests only on published evidence and on our own measurements.
- **Nothing reaches authors without consent, and nothing reaches journals.** Authors are first invited without any
  objection; objections are generated and sent only after they consent, are disclosed as AI-generated, and authors
  may withdraw at any time. The ethics committee (FAU, at UKER) and the FAU data protection officer approve the design first.
- **Personal data stays private.** Author identities, correspondence and objection texts are kept on one machine
  outside any git repository; public files use pseudonymous paper IDs and aggregate results.
- **No secrets in the repository.** Tokens are read at runtime from key files outside the repository (see below).

## The study

The full design is in [`study/PROTOCOL.md`](study/PROTOCOL.md) (draft, to be registered on OSF). In short: we invite
the authors of 300–400 papers that a letter mill would find attractive (recent, visible, in journals that publish
Matters Arising) to take part. For the 50–60 papers whose authors consent, three strong models generate
objections in four conditions (single prompt, agentic with code and data, best-of-n mill pipeline, substantiated
with quotes). All objections are disclosed as AI-generated. The authors verify a subset with a timer in a page on
this repository's GitHub Pages site and return the result file by e-mail. A calibrated panel of LLM judges rates
every objection, as in our earlier reviews. An observational part tests on published letters whether named,
public critique makes mill-like behaviour visible (out-of-field topics, volume). Participating authors are
invited as co-authors.

Personal data, objection texts and correspondence never enter this repository; they stay on one machine
outside any git repository.

## Models and compute

The language models run on routes that are free for us. **The LLM compute is provided by NHR@FAU, the
Erlangen National High Performance Computing Center; NHR@FAU must be acknowledged in every paper from this
repository** (wording in [`paper/ACKNOWLEDGEMENTS.md`](paper/ACKNOWLEDGEMENTS.md)). NVIDIA NIM adds further models
at no cost, and the Open Math Model initiative gives us Mistral Large 4.0 in its Open Math OS chat workspace. We prefer the strongest available models, because a letter mill would use them too.

| Alias | Endpoint | Model | OpenRouter list price, USD per M tokens in / out (2026-12-05) |
|---|---|---|---|
| `deepseek-v4-flash` | NHR@FAU | deepseek-ai/DeepSeek-V4-Flash-0731 | 0.046 / 0.27 |
| `gpt-oss-120b` | NHR@FAU | gpt-oss-120b | 0.09 / 0.36 |
| `qwen3.6-35b` | NHR@FAU | Qwen/Qwen3.6-35B-A3B-FP8 | 0.109 / 0.815 |
| `nemotron-3-ultra` | NVIDIA NIM | nvidia/nemotron-3-ultra-550b-a55b | 0.50 / 2.15 |
| `kimi-k3.1-pro` | NVIDIA NIM | moonshotai/kimi-k3.1-pro | 0.253 / 8.80 |
| `mistral-large-4` | NVIDIA NIM | mistralai/mistral-large-4-1t-a52b | 0.70 / 2.10 (mapping to be confirmed) |
| `mistral-large-4-openmath` | Open Math OS (browser) | Mistral Large 4.0 | 0.70 / 2.10 (tokens estimated) |

The six API models answered on 2026-12-05 (`lmc models`). Open Math OS has no API: it is driven by Claude in
Chrome in a signed-in session and logged with `lmc.llm.log_browser`, with token counts estimated from the text and
hidden reasoning not counted ([`docs/OPENMATH.md`](docs/OPENMATH.md)). DeepSeek V4 Pro, the strongest DeepSeek model, is served on
neither free endpoint; it is only available through a paid route. Money cost is not what we pay but what a letter
mill would pay: each call is priced with the OpenRouter list price of the same model, from a dated snapshot in
`data/prices/`.

## Tooling (`lmc`)

The repository is self-contained. The `lmc` package (`src/lmc/`, standard library only) replicates what the study
needs from the ActiveMatterLivingReview pipeline and adds the cost accounting.

| Module | Purpose |
|---|---|
| `config.py` | endpoints and key files; keys are read at runtime and never printed |
| `gateway.py` | OpenAI-compatible chat client returning token usage (incl. reasoning tokens) and wall time |
| `llm.py` | `chat(alias, system, user, tag=...)` with retries; every call appended to the ledger `data/llm_calls/<date>.jsonl` (tokens, time, model, tag; no text); `log_browser(...)` for Open Math OS calls |
| `models.py` | the study models: endpoint, model ID, OpenRouter ID |
| `prices.py` | dated OpenRouter price snapshots and cost per ledger row |
| `metadata.py` | polite Crossref, OpenAlex and Unpaywall access for selecting papers |
| `fulltext.py` | open-access full texts (Unpaywall PDF, Elsevier API, arXiv) into the private store; code links |
| `generate.py` | objections in four conditions: A single prompt, S substantiated, C mill pipeline, B agent with read access to the code |
| `judge.py` | LLM judge panel (gpt-oss-120b, Qwen3.6, Kimi K3.1 Pro) with read access to paper and code |
| `verify.py` | blinded, randomised bundles for the verification page (`docs/verify/`) and import of returned results |

```bash
python3 -m venv .venv && .venv/bin/pip install -e ".[dev]"
cp config/endpoints.example.toml config/endpoints.toml   # gitignored; adjust key-file paths if needed
export LMC_MAILTO=you@your-institution.org                # contact address for Crossref/OpenAlex/Unpaywall
.venv/bin/lmc check            # endpoints and keys found (keys are not shown)
.venv/bin/lmc models           # are the study models served?
.venv/bin/lmc prices           # save today's OpenRouter price snapshot
.venv/bin/lmc ping deepseek-v4-flash
.venv/bin/lmc ledger           # tokens, time and list-price cost per model and tag
.venv/bin/lmc generate         # pilot: objections for study/pilot/papers.toml (private store)
.venv/bin/lmc judge            # LLM judge panel on the generated objections
.venv/bin/lmc bundle           # verification bundles, one per paper, sent to the verifiers by e-mail
.venv/bin/lmc import-results ~/Downloads/results-*.json
.venv/bin/pytest -q
```

On the authors' machine the keys already exist and are only referenced: the NHR@FAU key in
`~/.config/amlr/llm_api.toml`, the NVIDIA key in the `rita` project's `config/nvidia_api.toml`. On another machine,
point `key_file` in `config/endpoints.toml` to your own files, or set `LMC_NHR_API_KEY` and `LMC_NIM_API_KEY`.

## Writing

The manuscript is drafted in ChatGPT, driven by Claude in Chrome, one section at a time, and every reply is checked
against the result files before it is used. The procedure, the kickoff rules and the browser techniques are in
[`paper/DRAFTING.md`](paper/DRAFTING.md). [`paper/STYLE.md`](paper/STYLE.md) (Andreas Maier's voice guide) is
mandatory for every section. All drafting exchanges are archived in `paper/drafts/`, and the AI use is disclosed in
the paper.

## Repository layout

| Path | Content |
|---|---|
| `src/lmc/`, `tests/` | tooling and its tests |
| `config/` | endpoint template (`endpoints.toml` is local and gitignored) |
| `data/prices/` | OpenRouter price snapshots |
| `data/llm_calls/` | cost ledger of every LLM call |
| `study/pilot/papers.toml` | the five pilot papers (our own work) |
| `study/prompts/` | generation and judge prompts (frozen after the pilot) |
| `study/HOURLY_RATES.md` | hourly rates of academic time in Europe, the US and Asia, with sources |
| `docs/verify/` | the verification page (runs in the browser, sends nothing) |
| `study/PROTOCOL.md` | study protocol (hypotheses, sampling, generation, verification, judges, consent, data handling) |
| `docs/OPENMATH.md` | procedure for the Open Math OS browser route |
| `paper/STYLE.md`, `paper/DRAFTING.md`, `paper/ACKNOWLEDGEMENTS.md` | voice, drafting procedure, required acknowledgements |
| `background/` | research dossier (public sources, 1 Dec 2026) |
