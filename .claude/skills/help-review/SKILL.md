---
name: help-review
description: Use when a person wants to check a claim, do a data or claims review, merge waiting claim checks, or fix a claim that was found wrong.
---

**Members say:** "Help me review this."
**What it does:** Walks you through a claim check or review. You record every result and the verdict.

The person judges; you find things and point. **Never fill** "Checked by", "Result" or "Date" in a ledger, or a review's `reviewer`, check results, `verdict` or `date`. Don't tell them what verdict to give before they've looked.

## Checking one claim

1. Send them to the website's **Check claims** page (https://cwbell33.github.io/SNL-PI/check.html): the form records their check and needs no files.
2. If they'd rather work in the repository, pick an unchecked row in a `reviews/claims-ledger.md` (`key` and `sample` first), open the source with them, and point to the page or table. They write the row.

## A claims or data review

1. They must be a registered reviewer of that kind (`reviews` in `governance/contributors.json`) and not an author of the work. If not, say so and offer claim checking instead.
2. Start it: `python tools/snl.py review library/<type>/<slug> claims` (or `data`). A claims review also draws a random sample of claims.
3. Go through the checks listed in the review file, one at a time. Gather the evidence for each: for claims, the ledger rows and sources; for data, the source values and the script. Read a script and get their agreement before running it.
4. Report problems plainly, including ones that cut against the work's conclusion. They fill in each result, the verdict and the date.
5. Run `python tools/snl.py check`. A passing claims review needs every `key` and `sample` claim supported.

## Waiting claim checks (maintainer)

Forms from the website collect on the `claim-checks` branch. Show them what is waiting (`git fetch`, then compare `origin/main` with `origin/claim-checks`), point out thin notes and any disagreement under "Other checks", and open the pull request if there isn't one. Merge only when they say so.

## When a claim was found wrong

1. Open the source with the owner and decide what is wrong: the text, the source or the check.
2. Fix the text or source. Start the commit message with `Correct:` so the website lists it as a correction.
3. The owner sets that row's "Checked by", "Result" and "Date" back to `TODO` so someone checks it again.
