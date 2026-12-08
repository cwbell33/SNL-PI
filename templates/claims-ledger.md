# Claims ledger

One row per factual claim in this work. Any member can check a claim; you don't need to be the owner or a reviewer. Rows come from the `## Sources` table, added by `python tools/snl.py claims <folder>`; add rows by hand for claims in other files, such as notes or an estimate.

**To check a claim:**

1. Open the source yourself, at the page, table or field given.
2. Compare it with the claim. For numbers, check every digit.
3. Fill in your GitHub handle in "Checked by", the result, a short note saying where you found it, and the date (YYYY-MM-DD). Quote at most about 40 words.

**Results:**
- `supported`: the source says what the claim says.
- `partly`: some of it holds; say what doesn't.
- `unsupported`: the source doesn't say it.
- `unreachable`: you couldn't open the source; say why.

Anything other than `supported` goes back to the owner to fix the text or the source. Then the owner sets that row's "Checked by", "Result" and "Date" back to `TODO`, so someone checks it again.

A second check of the same claim is listed under "Other checks", below the table. A problem always stays on the claim's own row, so a later check can't clear it.

**Must check:**
- `key`: a claim in the bottom line or the key numbers. The owner marks these.
- `sample`: drawn at random when the claims review starts.

A claims review can pass only when every must-check claim is `supported`.

**Assistant pre-check:** an AI assistant may note where it thinks the source supports the claim, to help you find the place. It is not a check: open the source yourself. Assistants never fill "Checked by", "Result" or "Date".

## Claims

| ID | Claim | Where | Source | Page, table or field | Must check | Assistant pre-check | Checked by | Result | Note | Date |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

## Sample

No sample drawn yet.
