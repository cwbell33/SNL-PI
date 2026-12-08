# Start here

The Seattle New Liberal Policy Institute (working name) keeps all its research in one public GitHub repository: questions, datasets and analysis on housing, transportation and public institutions in the Puget Sound area. This page gets you contributing in about 15 minutes, most of it installing. You won't need to learn Git: an AI assistant does those steps for you.

- **The library website:** https://cwbell33.github.io/SNL-PI/
- **The repository:** https://github.com/cwbell33/SNL-PI

## 1. What you need

- **A GitHub account.** Create one at https://github.com/signup if you don't have one. Your username is public.
- **An AI coding assistant on your computer:** Claude Code (in the Claude desktop app's **Code** tab, or in a terminal) or OpenAI's Codex. Use your own account; either may need a paid plan. Never share logins or keys.
- **To join as a member:** send your GitHub username to the person who sent you this page, then accept the invitation GitHub emails you (also at https://github.com/cwbell33/SNL-PI/invitations). Not invited yet? Start anyway: your assistant makes your own copy (a fork), and your work reaches the library the same way.

## 2. Paste this into your assistant

```
I want to contribute to the Seattle New Liberal Policy Institute research repository on GitHub
(cwbell33/SNL-PI, public). I'm not a software developer.
Please set up my computer for it. Do the steps yourself and explain them in plain words:
1. Make sure Git, Python 3 and the GitHub CLI (gh) are installed. Ask me before installing anything.
2. Sign me in with "gh auth login --web". I will enter the code on GitHub myself.
   Then run "gh auth setup-git".
3. Download the repository into my Documents folder: "gh repo clone cwbell33/SNL-PI" if I have
   accepted a member invitation, otherwise "gh repo fork cwbell33/SNL-PI --clone".
4. In the downloaded folder, open .claude/skills/member-setup/SKILL.md
   (or .agents/skills/member-setup/SKILL.md) and follow it to finish.
```

It asks before installing anything, and has you approve the sign-in on GitHub's own page. It asks the name you want to show publicly, adds you as a member, and opens the library.

## 3. Then ask in plain words

| Say | It does |
| --- | --- |
| "Show me the library." | Opens the website. |
| "What needs doing?" | Lists open work: sources to find, sign-offs, reviews. |
| "Start a new question about bus lane speeds." | Searches for existing work first, then creates the question from the template. |
| "Add the dataset at this link: …" | Downloads it, catalogs it with a data dictionary and a script that downloads it again. |
| "Save my work." | Saves your draft and uploads it to GitHub. |
| "Send it for review." | Runs the checks and opens a pull request. Post the link it gives you on Discord. |
| "Find me a claim to check." | Picks an unchecked claim from a claims ledger and shows you the source to open. You record what you found. |
| "Get the latest version." | Brings your copy up to date. |
| "Something's wrong." | Runs the setup check and explains the fix. |

## The rules that matter

- **Everything you save is public,** and stays in the history even if deleted later. No emails, phone numbers, Discord usernames, personal data, voter files or paywalled PDFs.
- **Every factual claim needs a source a person opened.** The assistant must never invent one: it leaves `TODO` instead.
- **You answer for the work, not the assistant.** `human_cleaned_by` and `Opened by` are yours to fill, after you've read every sentence and opened every source yourself.
- **Checking claims is open to every member.** Each project's claims ledger lists its claims and sources. Open a source yourself, then record what you found; the assistant can point you to the page but never records a check for you.
- **Leftover `TODO`s don't block.** Work can merge with gaps; it is tagged "not yet reviewed" on the website until they're filled.
- **Discord, email and private chats are leads, never sources.** Find and cite the public record.
- **Evidence decides.** Inconvenient findings stay in.

The details are in `CONTRIBUTING.md` and `governance/data-policy.md`.

## How work gets into the library

1. You work on your own draft copy (a branch).
2. "Send it for review" opens a pull request. Automatic checks run in about a minute.
3. A reviewer reads it and approves it, or asks for changes in the pull request's comments.
4. Once approved, it merges. The website updates a minute or two later.

## For admins and reviewers

Do steps 1 to 3 first. Then the owner (cwbell33) opens a pull request that makes you a reviewer: **data** (numbers, files, scripts), **claims** (what the text says against its sources), or both. Maintainers usually do both.

- **What you can do:** approve and merge other people's pull requests in your area once checks pass. Your own pull requests need another reviewer. Nobody reviews their own work.
- **What only the owner can do:** change settings, invite people, and approve changes to members, rules and tools. The repository is on a personal account, which has one admin. A free GitHub organization would allow more (see `governance/github-setup.md`).
- **Where the work is:** the website's **To do** page, and the repository's **Pull requests** tab. GitHub asks you to review anything in your area.
- **Ask your assistant:**
  - "Show me the pull requests waiting for my review."
  - "Walk me through pull request 12."
  - "Start a data review of the permits dataset." It prepares the checklist; you fill in each check and the verdict yourself.
- **Claims reviews check key numbers plus a sample.** `python tools/snl.py review <folder> claims` draws the sample at random. The review can pass only when every key and sampled claim in the claims ledger is supported.
- **Before you approve:** re-open any source whose check looks doubtful. Data and claims reviews are separate. The checklists are in `templates/data-review.md` and `templates/claims-review.md`; the process is under "Data and claims reviews" in `CONTRIBUTING.md`.

## Stuck?

Ask your assistant "run the setup check". If that doesn't fix it, ask on Discord or the person who sent you this page.
