Next revision of the synopsis (round 5). Start from your last version (v5); the author order is now Soroosh Tayebi Arasteh first, then as before. Two co-authors sent comments. Andreas: "implement the comments by Patrick", and for Paula: "I agree with your proposal, please implement as well." Deliver the full revised synopsis, ready to paste.

## 1. Patrick Krauss (verbatim)

"What I find most striking is that a critic can get attention and a publication with very little effort, while the original authors have to do the hard work of checking whether the objection holds up. I'd open with a concrete example and keep the PubMed results brief, so there's room to discuss what editors should expect critics to check before asking the authors to respond."

How we implement it (agreed with Andreas):
- Open with this asymmetry: cheap attention and publication for the critic, the hard checking work for the original authors.
- Open with a concrete, published example. Not our own npj case (a Matters Arising on it is pending). Andreas: the CORR editorial and the "letter-bombing" article "are published and fine". The most striking published case is Retraction Watch, 2 December 2026 ("An author has published 137 letters this year. Now two journals are investigating", https://retractionwatch.com/2026/12/02/journals-investigating-letters-to-editor-vijayasimha/): one author, 137 letters in 108 journals in the first nine months of 2026; an Elsevier journal's AI-detection tools rated four of his letters as AI-generated although they declared no AI use; Elsevier and Springer Nature journals are investigating; a Springer Nature editor says his journal is "currently being flooded" by letters. Use the case without naming the author. The CORR editorial (Leopold) shows the editors' response: authors of flagged letters must provide verifiable quotes from the cited sources.
- Keep the PubMed results brief in the text: one headline result; the journal-group series moves into the evidence-map display.
- Give explicit room to what editors should expect critics to check before asking the authors to respond: a minimum substantiation standard (the contested claim, the evidence, why it applies to this study, and what follows if the objection is right). Make this a named element of the Perspective, with more words; take them from the evidence section and from the safeguards-testing section, which mostly describes hypotheses of a study not yet done.

## 2. Paula Pérez-Toro (her comments, with the passage she highlighted)

1. "2005–December 2026": "Could we give the exact download date and compare the same months across years? The incomplete 2026 data may affect the trends."
2. "excluding letters with ten or more authors": "why exclude letters with 10 or more authors? Does the trend hold without this exclusion?"
3. "at least five letters in their first observed letter year": "Is five based on the Robot pen pals study? Maybe mention this and check a few other thresholds?"
4. "Under ORCID matching,": "Could we report ORCID coverage per year? Changes in who has an ORCID may also affect this result."
5. "the article offers a framework relevant across": "I think the transfer of verification work is the strongest novelty. Could we make clearer how this goes beyond existing work? Is there anything like this done before?"
6. "Such observations cannot establish that screening caused the differences ...": "I like that we make clear what the publication data can and cannot tell us."
7. "Reform must preserve consequential criticism, including challenges from outsiders.": "This is a super important point, since we should make sure the proposed measures do not discourage legitimate criticism."
8. "the prospective cost study will be reported separately.": "Will we have the results of the cost study before submitting the full Perspective? If not, how much can we discuss the proposed solutions?"
9. "PubMed's Letter type includes more than critical correspondence.": "Could this be checked, for example a small sample per journal group to see how many letters are actually critiques?"
10. "2019–2026 PubMed series": "Why the reporting starts in 2019, and whether 2005 is used as a baseline for identifying new authors?"
11. "Synthesize Robot pen pals,": "Is the 2026 paper the updated version of the 2025 preprint? If so, maybe clarify why we cite both."
12. "Rejection does not recover time already spent.": "Totally agree here, even rejected letters can create a lot of work, which is not captured in publication counts."
13. "(H3)": "Are H3, H5 and H6 from a separate protocol? Maybe remove the numbering here."
14. "topics distant from the critic's own research": "How do we avoid flagging them unfairly? For example, early-career researchers, having no previous work in a field or journal is not unusual."
15. "inexpensive LLM verification is accurate enough": "In practice, we should compare this against independent expert assessments. A second LLM may make similar applicability errors."
16. "reasoned stopping point": "what is the stopping rule?"
17. "Traceability must therefore be distinguished from applicability.": "This is especially relevant with LLMs, which can provide very convincing but irrelevant evidence."
18. Process diagram: "I like the idea of this figure because it could explain the main argument very clearly."

How we implement it (agreed with Andreas):
- Make the transfer of verification work the named novelty and say how it goes beyond existing work: existing studies count letters or detect AI-generated text; none measures the verification work displaced onto authors and editors.
- The cost study will not have results before the full Perspective: present the safeguards as proposals with their limits, drop the numbering H3/H5/H6 (it belongs to the separate protocol), and shorten that section.
- Fairness: newcomer status alone never flags anyone (early-career researchers are often new to a field or journal); indicators count only in combination, and they prompt editorial attention, not sanctions.
- LLM verification must be validated against independent expert assessment, not against a second LLM, which may make similar applicability errors; LLMs can produce very convincing but irrelevant evidence.
- Define the stopping rule: for example one round of clarification; if the critic still cannot state the contested claim, the evidence and the supported consequence, the editor closes the exchange with reasons; new evidence reopens it.
- Answer the data questions with the results below. Announce the hand-checked sample of how many letters are critiques per journal group as planned validation (not done yet).
- Clarify the two Robot pen pals citations: the 2025 preprint (Chaccour et al.) and the 2026 article (Cancellario et al.) report the same project with different cohorts; we cite the preprint for its pre-LLM five-letter baseline (0.20%).

## 3. Results of the sensitivity checks (computed 6 December 2026, `replication/results/sensitivity.csv`)

- Download: every PubMed record of type Letter, January 2005 to December 2026, downloaded on 5 December 2026 (1,280,312 records). Newcomers are identified against all letters since 2005; the journal-group window 2019–2026 is only the reporting window.
- The five-letter threshold follows Robot pen pals. Same months in every year (January–November only): share of newcomers with at least five letters in their first letter year 2.17% (2025) and 2.65% (2026), against 0.63–0.82% in 2015–2019; risk ratio 2023–2026 vs 2006–2022: 2.67 (95% CI 2.57–2.78) for at least five letters, 1.62 (1.59–1.65) for at least three, 4.43 (4.01–4.90) for at least ten.
- Without the exclusion of letters with ten or more authors (the exclusion follows Robot pen pals): risk ratio 2.31 (2.23–2.39) for at least five letters; 2.27% in 2026.
- ORCID coverage of author records: 10.9% (2019), 20.5% (2022), 19.6% (2023), 19.0% (2024), 21.0% (2025), 24.8% (2026). Coverage was flat from 2022 to 2025 while the ORCID-matched share rose to 2.21% in 2025, so the 2025 rise is not explained by ORCID coverage; 2026 coverage is higher.
- Hyper-prolific correspondents (name matching): authors with at least 50 letters in one year rose from 12–18 per year (2015–2019) to 102 in 2026.

## 4. Andreas's additions

- A new driver: Valerio Capraro (University of Milano-Bicocca) recruits contributors for "Fixing humanity's scientific knowledge" (https://unimib.qualtrics.com/jfe/form/SV_4I6IGj2cgm5d99I): "AI agents will review each article and produce a revised version that corrects the errors they find. The goal is to do this for every scientific paper ever published, across all scientific disciplines." It states that the aim "is not to shame authors or seek retractions". Andreas: "we have data that this trend is increasing dramatically"; the project "entirely misses that the primary data is often not even available; Agents also make mistakes". It "could be a project that is borderline between letter milling and positive cases of using agents."
- Positive cases of using agents: Nature's collection "Science in the age of agentic AI" (https://www.nature.com/collections/dgghddeiag), e.g. Paper2Agent, which turns a paper into an agent that helps researchers reproduce it, and AI co-scientists. The Perspective is not against agents; it is about who verifies and who gets the credit.
