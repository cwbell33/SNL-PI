---
name: source-check
description: Use to verify the claims and citations in a contribution before submission or review.
---

**Members say:** "Check the sources on this page."
**What it does:** Opens each source and notes where it thinks the support is. A person still has to check.

1. Make sure the work has a claims ledger: `python tools/snl.py claims <folder>`. Add rows for factual claims in other files (notes, estimates) that have a source, with "Where" naming the file and section. Leave "Checked by", "Result" and "Date" as `TODO`.
2. For each row, open the source and find the cited page, table or field.
3. Write what you found in the "Assistant pre-check" column only. Start with `Assistant:` and say where the support is (page, table, short quote of at most about 40 words), or why it looks partly supported, unsupported or unreachable. Never write a page you didn't see.
4. List factual claims in the text that have no source at all, for the owner.
5. Never fill "Checked by", "Result", "Date" or `Opened by`. Your reading helps a person find the place; it does not replace their check.
