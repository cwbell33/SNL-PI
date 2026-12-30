# Contributing

Step-by-step commands for a first contribution are in `README.md`. The ways to help, from checking a fact to writing a brief or improving the tools, are in `GET-INVOLVED.md`.

**This repository is public.** Everything you save and push can be read by anyone, and stays in the history even if it's deleted later. That includes your GitHub username, the name you show, your words, and your comments on GitHub. Never commit contact details: no emails, phone numbers or Discord usernames, yours or anyone else's. Your contributions are shared under the licenses in `LICENSE.md`. What may be shared, including other people's data and quotations, is set out in `governance/data-policy.md`.

## Words used here

| Word | Meaning |
| --- | --- |
| handle | Your GitHub username. It goes in `owner`, `human_cleaned_by` and `Opened by`. |
| slug | A short folder name: lowercase words joined by hyphens, like `permit-timelines`. |
| owner | The member who answers for the work. |
| clean | You read every sentence yourself and removed or rewrote anything you cannot stand behind, including agent-written text. Then you put your handle in `human_cleaned_by`. |
| Opened by | The handle of the person who actually opened and read that source. |
| priority | The mission goal it serves: `housing`, `mobility`, `technology`, `markets` or `institutions`. |
| queue | For questions: `urgent` (a live bill or ordinance), `upcoming` (a known decision ahead) or `foundational` (no deadline). Urgent questions are pinned on the website. |
| topic | Optional. Where the work is listed when browsing: `housing`, `transportation`, `public-safety`, `technology`, `economy`, `government` or `other`. Left empty, it follows the priority (mobility becomes transportation). |
| level | Optional. Which government decides: `city`, `county`, `regional` (including transit agencies), `state` or `federal`. Big topics are split by level. |
| pinned | Set by maintainers only: `pinned: yes` keeps work at the top of the website. |
| data review | A check of the numbers, files and scripts by a data reviewer who did not write the work: values match the source, the script reruns, the dictionary is complete, reuse terms are known. Recorded in `reviews/data.md`. |
| claims review | A check of what the text says by a claims reviewer who did not write the work: every claim is sourced, each source says what the text says, numbers match, uncertainty and counterevidence are stated. Recorded in `reviews/claims.md`. |
| review tags | Labels the checker adds from your `TODO`s: "Owner hasn't checked" (`human_cleaned_by` is TODO), "Sources not opened" (an `Opened by` is TODO), "Claims not checked" (must-check claims in the claims ledger still unchecked), "Has TODOs" (anything else) and "Checked by owner" (nothing left). They show in `INDEX.md` and on the website. |
| claims ledger | `reviews/claims-ledger.md`: one row per factual claim, which any member can check against its source. See "Checking claims". |
| branch | Your own copy of the work in Git. Every change goes on a branch and reaches `main` through a pull request. |

## Filling in a contribution

- The block between the `---` lines at the top holds fields written `key: value`. Lists go in square brackets: `layers: [roads, parcels]`. Lines starting with `#` are hints.
- Dates are written `YYYY-MM-DD`, like `2026-12-04`.
- Leave `TODO` wherever something is missing. Never fill a gap with a guess.
- Work with `TODO`s can still merge into `main`: it is tagged as not yet reviewed instead of blocked. A blank field or a stand-in like `tbd` or `?` does block, so write `TODO` for a known gap.
- After changing a title or adding work, run `python tools/snl.py index`.
- **Bottom line:** questions and analyses start with an optional `## Bottom line` section: four short lines (question, answer so far, how sure we are, still open). The website shows it first, and cards show the answer. Keep it current, and say plainly when the answer is rough.
- **Corrections:** when a change fixes an error, start its commit message with `Correct:`, for example `Correct: rent total used the wrong year`. The website's "What's new" page marks it as a correction.
- **Terms:** if you use a term a non-specialist might not know, add it to `glossary.md`. The website then defines it on every project page that uses it.

## What counts as a source

- Every factual claim traces to something a member opened. Your memory is not a source.
- **Meetings and hearings:** cite the official record, such as the Seattle Channel video or the Legistar minutes, with a timestamp or page.
- **Discord, email and private conversations are never sources.** Use them as leads, then find and cite the public record.
- **PDFs:** link to them in `## Sources`; don't commit them. That keeps paywalled documents out.
- **Catalog every dataset you use.**
  - **Search first:** run `python tools/snl.py search` before downloading anything; someone may already have it.
  - **If it's new:** create it with `python tools/snl.py new dataset <slug>` and add the CSV, a `dictionary.md` explaining each column, and a script that downloads it again, or checks it if you typed it in from a report.
  - **In analyses:** link to the dataset's folder rather than copying the file. For examples, see `library/datasets/seattle-housing-permits-bps`.
- **Data:** commit CSV. From Excel, use **File > Save As > CSV UTF-8 (Comma delimited)**. No names, addresses of people, emails, phone numbers, birth dates or voter IDs.
- **Disclosure:** if the owner testified, lobbied, works for a party or funds a side on the topic, say so in the optional `## Disclosure` section.

## Large data

The repository should stay small, ideally under 1 GB in total, so it is quick to download and works on GitHub's free plan. Git keeps every version of every file forever, so a big file that changes often grows the repository each time.

| Size of one file | What to do |
| --- | --- |
| Under 5 MB | Commit it as usual. Most city-level tables are far smaller. |
| 5 to 20 MB | Allowed, but `check` notes it. Commit it only if it rarely changes; otherwise commit the cleaned subset or summary the analysis uses, and let the fetch script download the rest. |
| Over 20 MB | Blocked. Don't commit it. Use one of the options below. |

**Options for big data, best first:**

1. **Leave it at its source.** Commit the fetch script and the link. Put the downloaded file in a folder named `raw/` inside the dataset folder: Git ignores any folder called `raw/`, so it stays on your computer.
2. **Commit only what the analysis needs:** filter to Seattle, drop unused columns, or summarize, and say in `dictionary.md` how it was cut down.
3. **Archive it elsewhere** when the source may change or disappear and we need the exact copy, such as a City file the analysis depends on. Ask a maintainer first. Our choice is [Zenodo](https://zenodo.org), a free research archive that gives each upload a permanent citation link (a DOI). Put that link in `## Sources` and in the fetch script.

`check` adds a size note when any file is over 5 MB or the repository passes 500 MB. Notes never block merging; they are a signal to move data out of Git before GitHub's limits matter. Those limits are 100 MB for one file, and a recommended size under 5 GB for the whole repository.

## Post to the internal library

1. Search first, then create from a template with `python tools/snl.py new`.
2. Fill it in. Every contribution needs a mission priority and at least one source row.
3. Run `python tools/snl.py index` and `python tools/snl.py check`, push a branch and open a pull request. It can merge once "Things to fix" is empty; leftover `TODO`s are shown as review tags.
4. Read and clean it yourself, now or later. Put your handle in `human_cleaned_by`, and in `Opened by` for sources you opened. The tags then change to "Checked by owner".

## Checking claims (any member)

Every question, analysis, visualization and map can have a **claims ledger**: `reviews/claims-ledger.md`, one row per factual claim, with its source and the page, table or field. Checking claims is how most members help: you don't need to be the owner or a reviewer, only to open the source yourself.

1. **Start the ledger:** `python tools/snl.py claims library/<type>/<slug>`. It adds a row for every row in `## Sources`. Add rows by hand for claims in other files, such as notes or an estimate, with "Where" saying which file and section.
2. **The owner marks key claims:** write `key` in "Must check" for each claim in the bottom line or key numbers.
3. **Check a claim,** the easy way: on the website's **Check claims** page, open the source, answer there, then tap **Send my check** and create it on GitHub. It records your handle and the date, adds you to the member list if needed, and waits for a maintainer to merge.
   By hand, if you'd rather: pick an unchecked row, must-check ones first, and fill it in as below.
   - Open the source yourself at the page, table or field given. For numbers, check every digit.
   - Fill in your handle in "Checked by", the result, a short note on where you found it (quote at most about 40 words), and the date.
   - Results: `supported`, `partly` (say what doesn't hold), `unsupported` (the source doesn't say it) or `unreachable` (you couldn't open it; say why).
4. **Anything but `supported`** goes back to the owner, who fixes the text or the source, then sets that row's "Checked by", "Result" and "Date" back to `TODO` so someone checks it again. Commit a fix to the text with a message starting `Correct:`.
5. **Two people, one claim:** both checks are kept. The row shows the weightier one (a problem outranks `supported`, and anything outranks `unreachable`); the other goes under "Other checks".

**The "Assistant pre-check" column** is for an AI assistant's reading: where it thinks the source supports the claim, to help you find the place. It is not a check. An assistant never fills "Checked by", "Result" or "Date": a person does, after opening the source themselves.

`check` makes sure every recorded check has a registered member, a valid result and a date. Until all must-check claims are checked, the work is tagged "Claims not checked".

## Data and claims reviews

Data and claims are reviewed separately, by different checklists and, ideally, different people. A member's `reviews` entry in `governance/contributors.json` says which they may do: `data`, `claims` or both. Nobody reviews their own work.

| Type | Data review | Claims review |
| --- | --- | --- |
| dataset | yes | no |
| question | no (its datasets are reviewed instead) | yes |
| analysis, visualization, map | yes | yes |

1. Start a review with `python tools/snl.py review library/<type>/<slug> data`, or `claims`. It creates `reviews/data.md` or `reviews/claims.md` from the template. For a claims review it also starts or extends the claims ledger, and draws a random sample of the claims not marked key: 20% of them, and at least 5 (or all, if fewer). The sample is chosen by the tool, not the reviewer, so nobody picks the easy ones.
2. **A claims review checks key numbers plus a sample.** It can pass only when every `key` and `sample` claim in the ledger is `supported`; `check` refuses a passing verdict before then. Anyone may check those claims, but the reviewer reads the ledger, re-opens any source that looks doubtful, and judges the other checks (numbers, uncertainty, counterevidence, plain words) across the whole piece.
3. The reviewer fills it in: their handle, each check (`pass`, `fail` or `n/a`), the verdict (`pass` or `return`) and the date. An unfinished review is just a TODO; it doesn't block anything.
4. On the website and in `INDEX.md`, the work then shows "Data reviewed" or "Claims reviewed", or "asked for changes". Its citation says which halves were reviewed, and by whom.
5. A review covers the version it was done on. If the work changes a lot afterwards, start a fresh review.

On GitHub, `.github/CODEOWNERS` follows the same split: data reviewers approve changes to `library/datasets/`, and claims reviewers approve `library/questions/`. The checker makes sure each code owner is a registered reviewer of the right kind.

## Promote

1. `python tools/snl.py promote library/<type>/<slug>`. It refuses until every `TODO` is filled and the work is tagged "Checked by owner".
2. Complete `methodology.md` and list `datasets`.
3. A subject reviewer (domain reviewer or higher, in that priority) and a different skeptic (trusted or higher) each complete a file in `reviews/`. Authors cannot review.
4. All nine tenets must pass.
5. **Data review:** analyses, visualizations, maps and datasets need a passing `reviews/data.md`. A question needs a passing data review on each dataset in this repository that it lists in `datasets`.

## Publish

1. An editor who is not the main author runs `python tools/snl.py publish <slug> --editor <handle>`.
2. Rewrite as a brief of about two pages. Re-verify numbers and sources.
3. A release approver (editor or maintainer) adds their handle in their own commit.

This repository is public, so `publications/` is readable as soon as a brief merges. A brief counts as released only once a release approver has signed it.
