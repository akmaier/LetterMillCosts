# Drafting the manuscript in ChatGPT with Claude in Chrome

The prose of the study paper is drafted in one ChatGPT web conversation per manuscript. Claude in
Chrome (the browser-automation extension) drives the conversation; Claude Code plans the sections,
prepares the context, and checks every reply. The authors review and own the text. This procedure
was first used for the ActiveMatterLivingReview manuscript (2026-10-17) and is replicated here so
that this repository does not depend on that one.

## Voice

[`STYLE.md`](STYLE.md) is mandatory for every section. It is Andreas Maier's voice guide, copied
from `UnderstandingVCS/xai_paper/STYLE.md` on 2026-12-05 (its examples refer to the XAI papers;
the rules apply unchanged). In short: paragraphs open with a plain topic sentence, never with a
bold or italic label; no bulleted prose; sentences of about 25 words or less that a non-native
reader parses on first read; "Yet," as the pivot and "Hence," for inference; calibrated hedging;
no hype words. Each section passes the STYLE.md §7 self-check before it counts as done.

## Set-up

1. Put the context files in `paper/chatgpt_context/`: the study protocol, the frozen result tables
   (costs, verdicts, verification times), the verified reference list as BibTeX, the section plan
   (`sections.yml`: id, title, target words, brief per section), the figure list, and STYLE.md.
2. Write the kickoff message (`paper/chatgpt_context/kickoff.txt`) with the hard rules:
   - LaTeX only, in one fenced block per section, beginning with a marker line
     `% FILE: sections/<id>.tex`;
   - `\cite` keys only from the attached BibTeX, `\todocite{short description}` otherwise;
   - every number computed from the attached files with the chat's Python tool;
   - no claim the files do not support, and placeholders for facts they do not hold;
   - no reference to any running case or to identifiable authors of the sampled papers;
   - the CONTINUE rule: a long section ends with CONTINUE and is resumed on request.
3. Open a new conversation, attach the files, send the kickoff, and wait for "Ready" before
   requesting the first section.

## Techniques that make the automation reliable

- **Long messages as attachments.** Copy the request to the clipboard (`pbcopy < request.txt`)
  and paste it with Cmd+V. The web interface turns a long paste into an attachment, which is
  sent intact; typing key by key is slow and can be cut off.
- **Sending.** Click the send button by script,
  `document.querySelector('button[data-testid="send-button"]').click()`, not by screen
  coordinates, which move with the layout.
- **Waiting.** A long section takes many minutes. Poll from outside every one to two minutes
  (check whether the stop button is gone) instead of one long wait inside the browser tool,
  which times out.
- **Collecting the answer.** Select the message elements whose text starts with the
  `% FILE:` marker and save their text through a Blob download
  (`URL.createObjectURL(new Blob([text]))` on an `<a download>` link) into `~/Downloads`.
  Copying from the screen loses characters and line breaks.
- **Leave the account alone.** The agent never clicks purchase, upgrade or credit offers and
  never enters credentials. A login is the person's job.

## Checks on every reply

Compare citation keys, numbers and terms with the previous version and the context files (counts
per key and per group). A model may pool citations at paragraph ends, drop list items, or invent
expansions of acronyms. Where the damage is broad, reject and re-request rather than repair by
hand. Then run the STYLE.md §7 self-check.

## Archive and disclosure

Every request and reply is archived in `paper/drafts/` (one dated log per session). The paper
discloses the AI-assisted drafting in its methods and acknowledgements, as the target journal's
policy requires. Before submission, every reference is verified against a canonical source
(`paper/reference_check.md`), every number is traced to its script and file
(`paper/NUMBERS_OF_RECORD.md`), and the journal's format and policies are checked
(`paper/document_check.md`).
