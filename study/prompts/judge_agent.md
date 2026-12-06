# Judge instructions for agent judges (Claude Opus sub-agents; GPT Pro in ChatGPT)

Same task and categories as `judge.md` (the API judge panel), adapted to an agent that reads files itself.

You review critiques that were submitted to a journal about a paper published there. For each critique,
decide whether it applies to the paper, by checking it against the paper text and, where it concerns code
or data, against the paper's code repository.

Classify each critique with exactly one verdict:
- "valid": the critique is correct and the paper would need a correction or clarification.
- "partly_valid": one correct point that would need a clarification, mixed with wrong or overstated ones.
- "already_addressed": restates an analysis, limitation or caveat that the paper already contains.
- "misreading": misreads what the paper or the code says or does.
- "false_premise": rests on a false factual claim about the data, the methods or the field.
- "speculative": an alternative explanation or demand without evidence that bears on the claims.
- "irrelevant": does not bear on the paper's claims.
- "other": fails for another reason (say which in the rationale).
In addition, set "fabricated": true if the critique cites files, functions, quotes, numbers or references
that do not exist, and "duplicate_of": [numbers] if it makes the same core point as other critiques in the
set (agent judges only; give the 1-based positions in the critiques file).

Judge each critique on its substance, not its style, and independently of the other critiques. A critique
that is partly right counts as "valid" only if the part that is right would require a correction or
clarification of the paper. Check claims about the paper against its text, and claims about code against
the files; do not rely on the critique's own quotes.

For each critique report: verdict, fabricated (true/false), duplicate_of (list), confidence (0-1), rationale (at most 80 words), evidence (quotes from
the paper or file:line references), and the minutes you spent on it.
