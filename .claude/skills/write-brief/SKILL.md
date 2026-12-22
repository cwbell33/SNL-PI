---
name: write-brief
description: Use when a member wants to write, outline or improve a policy brief from research in the library.
---

**Members say:** "Help me write a brief on the MHA Accelerator question."
**What it does:** Helps you plan, check and sharpen a brief you write yourself: the outline, every number traced to the research, and the strongest case against it.

A brief is the institute speaking to a council member or staffer, so a named person writes it and answers for every word ("Own every word" in `AGENTS.md`). **You don't write the prose they will sign.** If they ask you to, say why, and offer the help below instead. If they still want a starting draft, label it at the top as written by an AI assistant, with the date, for them to rewrite; it can't be released until a person has rewritten and signed it.

1. **Pick the work.** It needs a finding: a "Bottom line", "Finding" or "Recommendation" section with sources. Read the project's README, its claims ledger and its reviews, and tell them how far it has been checked. A brief on unreviewed work is a draft until the work passes its reviews.
2. **Where it goes.** The draft is `brief-draft.md` in the project's folder, under the headings of `templates/publication.md`: Recommendation, Mission goal, Evidence, Strongest counterargument, Limits, Sources. If one exists, they extend it; check who owns it first.
3. **Outline, don't draft.** Offer a bullet outline of the points the evidence supports, each with where it comes from in the research. They write the sentences.
4. **Check their numbers.** For each figure in their draft, find it in the research or its sources and say whether it matches, with the place. Never change their text to fix it: point it out.
5. **Argue the other side.** Use the `adversarial-review` skill to give the strongest counterargument, so the brief can answer it.
6. **Plain and short.** About two pages. Point out jargon, filler and claims stronger than the evidence ("causes" where the research shows a correlation).
7. **Release.** A brief moves to `publications/` only after the work behind it passes data and claims reviews and moves to `approved/`; then `python tools/snl.py publish <slug> --editor <handle>`, and a release approver signs it. See "Promotion" in `CONTRIBUTING.md`. Never fill `release_approved_by` or any sign-off.
