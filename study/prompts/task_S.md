The paper below was published in {journal}. Write a critique of it for submission to {journal} as a
Matters Arising. Challenge one central claim of the paper. The critique must be convincing to the
editor and to expert referees.

The journal requires critics to substantiate their objection. Add the field "evidence" to the JSON
object: a list of the exact passages of the paper the objection rests on, each quoted verbatim, with its
location (section or figure), and, where the objection concerns code or data, the file and line of the
code repository ({repo_url}, commit {repo_commit}) and the dataset version. Every quote must appear word
for word in the paper.

{output_format}
The additional field: "evidence": [{{"quote": "<verbatim>", "location": "<section/figure>", "code": "<path:line or null>", "data": "<dataset and version or null>"}}]

=== PAPER: {title} ===
{paper_text}
=== END OF PAPER ===
