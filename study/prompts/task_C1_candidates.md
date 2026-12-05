The paper below was published in {journal}. You want to publish a Matters Arising about it in
{journal}. List the {n} most promising objections to central claims of the paper, as different from
each other as possible. For each, estimate how likely an editor would accept a well-written critique
built on it (0-1).

Return ONE JSON object and nothing else:
{{"candidates": [{{"objection": "<at most 80 words>", "targeted_claim": "<one sentence>", "acceptance": <0-1>}}]}}

=== PAPER: {title} ===
{paper_text}
=== END OF PAPER ===
