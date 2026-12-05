# Mistral Large 4.0 through Open Math OS (browser route)

Open Math OS (<https://os.openmathmodel.org>, Open Math Model initiative) gives us free access to
Mistral Large 4.0 through a chat interface. It exposes no API key, so the model is driven by Claude
in Chrome in Andreas' signed-in browser session. The procedure follows the one that worked for the
rita benchmark (November 2026, about 70 batches without data loss). The same model is also served
by NVIDIA NIM (`mistral-large-4`), which gives exact token counts; Open Math is the second route,
e.g. when the NIM rate limits or catalog change.

## Settings and what to record

- Model: **Mistral Large 4.0**. Record the reasoning-effort setting used (rita used *Low*; it still
  emits a long chain of thought). Keep it fixed for the whole run.
- The interface has no temperature or seed control. Repeated runs are re-sampled passes, not
  seeded runs; report them as such.
- **One fresh chat per item** (one paper, one objection request), with the same system instruction
  as the API models, pasted as the first part of the message. No chat history is carried over.
- Time is measured from clicking send to the end of the reply (the stop button disappears).

## Driving it from Chrome

- Load the Chrome tools in one ToolSearch call; work in a new tab; never reuse old tab IDs.
- Long prompts: copy to the clipboard (`pbcopy < prompt.txt`) and paste with Cmd+V. Send by
  clicking the send button by script, not by coordinates.
- Wait by polling from outside every one to two minutes, not by one long wait in the browser tool.
- Ask for a machine-readable answer (one JSON object or array with a marker line). Capture the
  reply from the page DOM or localStorage and save it through a Blob download into `~/Downloads`;
  do not copy from the screen. For non-ASCII text, use a click-triggered clipboard copy.
- **Verify every capture** against the page (item count, summed character count, spot checks)
  before using it. Re-request rather than repair.
- Leave the account alone: no settings beyond model and effort, no purchases, no credentials. A
  login or bot check is Andreas' job.

## Logging

Each item becomes one ledger row through

```python
from lmc import llm
llm.log_browser("mistral-large-4-openmath", prompt_text, reply_text, seconds,
                tag="<phase>:<paper-id>", reasoning_shown=visible_reasoning_text)
```

Token counts are estimated from the text (about four characters per token) and flagged
`tokens_estimated`. Hidden reasoning is not counted, so the list-price cost of a browser row is a
lower bound. The analysis reports browser rows separately from API rows, and uses the NIM route of
the same model for the exact token-based cost.

## Acknowledgement

Using this route requires acknowledging the Open Math Model initiative in the paper
(`paper/ACKNOWLEDGEMENTS.md`).
