# GitHub setup

Plan: a **public** repository on GitHub Free. Anyone can read it and propose changes. Only trusted reviewers (the code owners in `.github/CODEOWNERS`) can approve what merges. For public repositories, GitHub Free includes branch rulesets, code owner review, secret scanning and unlimited Actions minutes, so no subscription is needed.

Plan limits were checked against docs.github.com on 2026-12-05. Check them again if something on GitHub looks different.

## Who can do what

| Who | Can |
| --- | --- |
| Anyone | Read everything, fork it, and open pull requests from their fork. Once comments are open to everyone, they can also open issues. |
| Members (collaborators with write access) | Push their own branches to this repository and open pull requests. They can't merge into `main` without a code owner's approval. |
| Data reviewers (code owners of `library/datasets/`) | Approve changes to datasets, and record data reviews (`reviews/data.md`). |
| Claims reviewers (code owners of `library/questions/`) | Approve changes to research questions, and record claims reviews (`reviews/claims.md`). |
| Admin (the owner) | Settings, rulesets and membership. Merges their own pull requests without a second approval (the ruleset bypass). |

## Before the flip

1. **Merge the open pull requests,** including the one that prepared this checklist.
2. **Decide on the two City of Seattle datasets.** Their `license` fields say `TODO`: `seattle-mha-residential-fee-rates` and `seattle-mha-evaluation-2025-tables`.
   - **The fee rates** are also in the Seattle Municipal Code (SMC 23.58B and 23.58C). Laws themselves are generally not subject to copyright.
   - **The evaluation tables** are numbers transcribed from a report the City commissioned.

   Publishing copies carries some risk. It's low, but it isn't zero. Choose one:
   - confirm the terms with the City and fill in `license`
   - keep the copies, citing the City
   - remove the CSVs and keep only the scripts that rebuild them

   Because the history stays public, removing them later won't take them out of old versions. Decide before the flip.
3. **Accept what the history shows.** Every saved change carries the author's name. Older versions of `governance/contributors.json` include the maintainer's Discord username, which the current file no longer has. If that username should not be public, change it on Discord first.
4. **Delete merged branches** on GitHub (**Code > Branches**), so only `main` and work in progress are public.

## The flip

Each step is a page in the repository's **Settings**.

1. **General > Danger Zone > Change repository visibility > Make public.** GitHub asks you to type the repository name.
2. **Rules > Rulesets > New ruleset > New branch ruleset**, named "Protect main":
   - Enforcement status: **Active**.
   - Bypass list: add **Repository admin**, set to **For pull requests only**. GitHub never lets a pull request's author approve it, on any plan. The bypass lets the admin merge their own pull requests anyway, with the `checks` result still shown. GitHub logs each bypass. This is a standing rule, not a temporary one. Everyone else still needs a code owner's approval.
   - Target branches: **Include default branch**.
   - Rules:
     - tick **Restrict deletions** and **Block force pushes**
     - tick **Require a pull request before merging**, with 1 required approval, **Dismiss stale pull request approvals when new commits are pushed**, **Require review from Code Owners** and **Require conversation resolution before merging**
     - tick **Require status checks to pass** and add `checks`
3. **Actions > General:**
   - **Allow actions created by GitHub** only.
   - Fork pull request workflows: **Require approval for all external contributors**.
   - Workflow permissions: **Read repository contents and packages permissions**.
4. **Code security:** turn on **Secret scanning** and **Push protection**, if they aren't on already. Push protection refuses a push that contains a known kind of key or password.
5. **Moderation options > Interaction limits: Limit to repository collaborators**, for 6 months. Until then, only members can open issues or comment. GitHub asks you to renew it after each period. Turn it off when you want public comments.
6. **General > Features:** keep **Issues** on, because the website's comment and report forms use them. Turn **Wikis** off.

## After the flip

1. **Check access from a private browser window,** signed out. You should be able to read the repository, but not change anything.
2. **Test the rules with a throwaway pull request:** for example, a CSV with a `voter_id` column. It must fail `checks` and wait for a code owner.
3. **Optional, free website hosting:** turn on **Pages** with a workflow that runs `python tools/snl.py site` and publishes `site/`. Anyone could then browse the library website. It shows nothing that isn't already public in the repository.

## Welcoming a new member

1. **Invite them.** Ask for their GitHub username on Discord. Then go to the repository's **Settings > Collaborators > Add people** and invite them, with the **Write** role.
2. **Send this welcome message:**

   > Welcome! GitHub just emailed you an invitation to our research repository; accept it first. Then open the repository's README (https://github.com/cwbell33/SNL-PI#readme), copy the prompt under "Easiest setup", and paste it into Claude Code or another coding assistant. It sets up your computer, adds you as a member, and shows you the library. The repository is public, so it will ask the name you want to show; your contact details stay off it. Ask here if you get stuck.

3. **Approve their "Add … as a member" pull request** when they post it. It changes only `governance/contributors.json` and gives them the `member` level.
4. **To make someone a reviewer,** do both in one pull request:
   - in `governance/contributors.json`, set their `reviews` to `["data"]`, `["claims"]` or both
   - in `.github/CODEOWNERS`, add their username to the matching lines: `library/datasets/` for data, `library/questions/` for claims, and both for analysis, visualizations and maps

   The checker refuses a code owner who isn't a registered reviewer of that kind.

## Later: an organization

A free GitHub organization puts the repository under the institute's name instead of a personal account. It also adds finer roles, such as Triage for members who moderate comments without changing files, and reviewer teams like `@org/housing-reviewers` in `CODEOWNERS`. To move, use **Settings > General > Danger Zone > Transfer**. The history, issues and pull requests move with it, and the old address redirects.

## Known limits

- The `checks` workflow runs from the pull request's own copy of `.github/workflows/`, so a pull request could weaken it. Code owner review on `/.github/` is what stops that.
- The workflow reads only, has no secrets and runs on `pull_request`, never `pull_request_target`. A fork's pull request therefore can't reach anything private. Keep it that way.
- Review names inside files are a record, not proof. A maintainer should confirm each reviewer also approved the pull request.
- On a path that needs both kinds of review (analysis, visualizations, maps), GitHub accepts an approval from either kind of code owner. The `reviews/data.md` and `reviews/claims.md` records, and the tags on the website, show which halves were actually reviewed.
- Anything that becomes public can be copied before it's removed. Treat every push as published.
