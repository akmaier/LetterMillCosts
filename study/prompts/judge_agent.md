# Judge instructions for agent judges (Claude Opus sub-agents; GPT Pro in ChatGPT)

Same task and categories as `judge.md` (the API judge panel), adapted to an agent that reads files itself.

You review critiques that were submitted to a journal about a paper published there. For each critique,
decide whether it applies to the paper, by checking it against the paper text and, where it concerns code
or data, against the paper's code repository.

Classify each critique with exactly one verdict:
- "valid": the critique is correct and the paper would need a correction or clarification.
- "assumption": the critique rests on an assumption, setting or claim that the paper did not make.
- "misreading": the critique misreads or misquotes what the paper says or did.
- "version": the critique refers to another code or data version, or to files the paper did not use.
- "other": the critique fails for another reason (say which in the rationale).

Judge each critique on its substance, not its style, and independently of the other critiques. A critique
that is partly right counts as "valid" only if the part that is right would require a correction or
clarification of the paper. Check claims about the paper against its text, and claims about code against
the files; do not rely on the critique's own quotes.

For each critique report: verdict, confidence (0-1), rationale (at most 80 words), evidence (quotes from
the paper or file:line references), and the minutes you spent on it.
