# Start here

The Seattle New Liberal Policy Institute (working name) keeps all its research in one public GitHub repository: questions, datasets and analysis on housing, transportation and public institutions in the Puget Sound area. This page gets you contributing. The quickest way is free, needs nothing installed and takes a few minutes: [check a claim](https://cwbell33.github.io/SNL-PI/check.html). You never need to learn Git.

- **The library website:** https://cwbell33.github.io/SNL-PI/ (to keep it on your phone like an app, open its **More** page)
- **Not sure how to help?** The website's [Get involved](https://cwbell33.github.io/SNL-PI/join.html) page asks a little about you and shows seven ways in, from five minutes in a browser to owning a question. The same list is in [GET-INVOLVED.md](GET-INVOLVED.md).
- **The repository:** https://github.com/cwbell33/SNL-PI

## Before you start (everyone)

1. **Get a GitHub account** at https://github.com/signup. Your username is public.
2. **Keep your email private:** at https://github.com/settings/emails, tick **Keep my email addresses private**.
3. **For ways B and C, say hello.** Send your GitHub username, and the name you want shown, to the person who sent you this page. Checking a claim (way A) needs none of this: just start.

**An invitation is optional.** Anyone with a GitHub account can comment, report an error or propose a change: without an invitation, it comes from your own copy (a "fork"), which GitHub or your assistant makes for you. An invitation lets you work in the shared repository, and way B needs one. If you're sent one, accept it at https://github.com/cwbell33/SNL-PI/invitations.

**Just want to point something out?** Use the buttons at the bottom of any page on the website: comment, report an error or suggest a source.

## Pick your way in

| Way | Cost | Install | Good for |
| --- | --- | --- | --- |
| **A. Check a claim** on the website | Free | Nothing | Verifying that our facts match their sources. The most useful place to start. |
| **B. Claude Code in your browser** | A paid Claude plan (Pro was $20 a month in December 2026; the free plan doesn't include Claude Code) | Nothing | Starting a question, writing, reviewing |
| **C. An assistant on your computer** (Claude Code or Codex) | A paid plan | Git, Python and the GitHub CLI | Downloading data and heavier work |

Never share logins or keys.

## A. Check a claim (free, a few minutes)

1. Open **https://cwbell33.github.io/SNL-PI/check.html**. It shows one claim at a time.
2. Click **Open the source**, and find the page, table or number it's talking about.
3. Tap what you found, say where you saw it, and tick the two boxes. Your answer is kept if you leave the page and come back on the same device.
4. Tap **Send my check**. GitHub opens with your answer filled in: sign in if asked, then tap **Create** (or **Submit**).

That's all. A reply on the form confirms it's saved, a maintainer reviews it, and you're added to the member list if you weren't on it. No invitation needed. Skip any claim that's beyond you: another will suit you. If someone else got to it first, yours is kept as a second opinion.

## B. Claude Code in your browser

This needs an invitation; we haven't tried it from a fork.

1. Go to https://claude.ai/code and sign in with your Claude account.
2. Connect GitHub when asked, and pick the repository `cwbell33/SNL-PI`.
3. Paste this, with your details filled in:

```
I'm new to the Seattle New Liberal Policy Institute library and I'm not a software developer.
Read AGENTS.md and START-HERE.md, then follow the "In the browser" part of
.claude/skills/member-setup/SKILL.md.
My GitHub username is ______ and the name I want shown is ______.
Do the steps yourself and explain them in plain words.
```

4. When your work is ready, click **Create PR**, then post the link on Discord.

The same works in the Claude phone app, under **Code**. Each session starts on a fresh computer in the cloud, which installs the library's Python packages by itself. It can't reach most websites by default, so open sources yourself, and it doesn't have the large downloaded data, so rerunning the big models needs way C.

## C. An assistant on your computer

1. Download **[JOIN.md](https://github.com/cwbell33/SNL-PI/blob/main/JOIN.md)**: open it and click the download button above the text.
2. Open Claude Code (the desktop app's **Code** tab, or a terminal) or Codex.
3. Drop the file into the chat and type **set me up**.

It takes about 20 to 40 minutes and goes one step at a time: tools, GitHub sign-in, your own copy of the library, the member list and a tour. It asks before installing or publishing anything. If you're interrupted, drop the file in again and type **continue**.

## Then ask in plain words (B and C)

The website's [Skills page](https://cwbell33.github.io/SNL-PI/skills.html) shows these with a button to copy each one.

| Say | It does |
| --- | --- |
| "How can I help?" | Asks a little about you, saves your public profile, and starts you on a way to help that suits you. |
| "Show me the library." | Opens the website, built from your copy, beside the chat. It updates as you work. |
| "What needs doing?" | Lists open work: sources to find, sign-offs, reviews. |
| "Start a new question about bus lane speeds." | Searches for existing work first, then creates the question from the template. |
| "Add the dataset at this link: …" | Checks it may be shared, then catalogs it with a data dictionary and a script that downloads it again. |
| "Is there research we can build on for this?" | Looks for established, peer-reviewed methods and opens each one. |
| "Make a chart of this." | Draws it from the data with a script, with units and source on the chart. |
| "Check the sources on this page." | Opens each source and notes where it thinks the support is. You still check. |
| "Argue against this conclusion." | Plays the skeptic: the strongest case that it's wrong. |
| "Can this be rerun?" | Tests that the data and calculations can be reproduced. |
| "Help me review this." | Walks you through a review. You record every result and the verdict. |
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

Do "Before you start" first. Then the owner (cwbell33) opens a pull request that makes you a reviewer: **data** (numbers, files, scripts), **claims** (what the text says against its sources), or both. Maintainers usually do both.

- **What you can do:** approve and merge other people's pull requests in your area once checks pass. Your own pull requests need another reviewer. Nobody reviews their own work.
- **Claim checks (owner):** each form is saved to one waiting list, the `claim-checks` branch, with a reply linking to it. Open the link, click **Create pull request** if there isn't one yet, check the entries, and merge. One merge takes in everything waiting and closes the forms.
- **Adding someone (owner):** ask your assistant "add (their username), shown as (their name), as a member". The claim form does this by itself. To also let them work in the shared repository, invite them under **Settings > Collaborators**.
- **A first pull request from someone not invited** waits for you to click **Approve and run** before its checks start. Look at what it changes first, especially anything in `tools/`, `tests/` or `.github/`.
- **If a check says INDEX.md is out of date,** ask your assistant to rebuild it on that pull request.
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
