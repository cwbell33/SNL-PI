# GitHub setup

Plan: a **public** repository on GitHub Free. Anyone can read it and propose changes. Only trusted reviewers (the code owners in `.github/CODEOWNERS`) can approve what merges. For public repositories, GitHub Free includes branch rulesets, code owner review, secret scanning and unlimited Actions minutes, so no subscription is needed.

Plan limits were checked against docs.github.com on 2026-12-05. Check them again if something on GitHub looks different.

**Status:** done on 2026-12-07. The public copy was made, the flip and the rule test were done, and the website is live on GitHub Pages. On 2026-12-08 the owner lifted the members-only interaction limit, so anyone with a GitHub account can comment and propose changes. The old repository, with Discord usernames in its history, is the private `SNL-PI-ARCHIVE`. The steps below are kept as the record, and for setting up a new repository, such as under an organization.

## Who can do what

| Who | Can |
| --- | --- |
| Anyone | Read everything, fork it, open issues, comment and open pull requests from their fork. Nothing merges without a code owner's approval. |
| Members (collaborators with write access) | Push their own branches to this repository and open pull requests. They can't merge into `main` without a code owner's approval. |
| Data reviewers (code owners of `library/datasets/`) | Approve changes to datasets, and record data reviews (`reviews/data.md`). |
| Claims reviewers (code owners of `library/questions/`) | Approve changes to research questions, and record claims reviews (`reviews/claims.md`). |
| Admin (the owner) | Settings, rulesets and membership. Merges their own pull requests without a second approval (the ruleset bypass). A repository on a personal account has only this one admin; other maintainers are reviewers of both kinds. |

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
3. **Make the public copy, without Discord usernames in its history.** Older versions of `governance/contributors.json` hold the maintainer's Discord username. The public repository is therefore a fresh copy whose history has that field removed from every version. Every change, date and author stays the same. See "Making the public copy" below. Every saved change still carries its author's name.
4. **Delete merged branches** on GitHub (**Code > Branches**), so only `main` and work in progress are public.

## Making the public copy

Do this after every open pull request is merged. An AI assistant can do steps 1 to 3 on your computer. Steps 4 to 6 change GitHub, so do them yourself, or let the assistant do them once you've said yes.

1. **Fresh copy of `main`, in a scratch folder:** `git clone --no-local <this folder> public-copy`.
2. **Rewrite its history.** In `public-copy`, save the script below as `strip_discord.py` (outside the repository), then run, in Git Bash:

       FILTER_BRANCH_SQUELCH_WARNING=1 git filter-branch --tree-filter 'python -I /path/to/strip_discord.py' main

   ```python
   import re
   from pathlib import Path
   path = Path("governance/contributors.json")
   if path.is_file():
       text = path.read_bytes().decode("utf-8")
       new = re.sub(r'\n[ \t]*"_discord":[^\n]*', "", text)
       new = re.sub(r'"discord":\s*"[^"]*",\s*', "", new)
       new = re.sub(r',\s*"discord":\s*"[^"]*"', "", new)
       if new != text:
           path.write_bytes(new.encode("utf-8"))
   ```

3. **Check it.** No version may contain the username (`git grep` over `git rev-list main`). Every version of `contributors.json` must still read as JSON. `git diff <old main> main` must be empty, meaning today's files are identical. A trial run on 2026-12-05 passed all three, on 40 versions.
4. **Rename this repository** to `SNL-PI-archive` (**Settings > General > Repository name**). It stays private, with its issues and pull requests.
5. **Create a new, empty, private repository** named `SNL-PI`, with no README or license, so the website's links still work. Then push the rewritten `main` to it.
6. **Do "The flip" on the new repository.** Rulesets and settings belong to each repository, so none carry over. On every computer with the old copy, download the new one fresh: the history has new commit IDs.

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
5. **Moderation options > Interaction limits: Limit to repository collaborators**, for 6 months. While it's on, only collaborators can open issues, comment or open pull requests, including pull requests from forks, so the website's comment and report buttons don't work for anyone else. It was lifted on 2026-12-08. Turn it back on if spam or abuse appears; nothing can merge without a code owner's approval either way.
6. **General > Features:** keep **Issues** on, because the website's comment and report forms use them. Turn **Wikis** off.

## After the flip

1. **Check access from a private browser window,** signed out. You should be able to read the repository, but not change anything.
2. **Test the rules with a throwaway pull request:** for example, a CSV with a `voter_id` column. It must fail `checks` and wait for a code owner.
3. **Free website hosting:** in **Settings > Pages**, set **Source** to **GitHub Actions**. The `website` workflow (`.github/workflows/pages.yml`) then runs `python tools/snl.py site` and publishes it at https://cwbell33.github.io/SNL-PI/ each time `main` changes. To rebuild by hand, open **Actions > website > Run workflow**. The site shows nothing that isn't already public in the repository.

## Claim check forms

The website's "Check claims" page opens the `claim-check.yml` issue form. The `claim check` workflow (`tools/claim_form.py`) writes each one into its claims ledger on the `claim-checks` branch, replies to the sender, and starts the usual checks. Nothing reaches `main` until the maintainer merges that branch.

- **Label:** create a `claim-check` label once (**Issues > Labels**).
- **Merging:** open the link in the form's reply, **Create pull request**, review, merge with the bypass. Delete the branch afterwards or leave it; either works.
- **Review the entries:** the form shows who sent it, but can't prove they opened the source. Look at notes that seem thin, and spot-check.
- **Two checks of one claim:** both are kept. If they disagree, the problem stays on the claim's row and the other is under "Other checks"; open the source and decide.
- **No extra setting is needed.** The workflow saves to a branch; it doesn't open or approve pull requests.
- **If spam appears:** the handler stops at 50 waiting checks. Turn the `claim check` workflow off under **Actions**, and delete the branch.

## Join forms

The website's "Get involved" page opens a filled-in GitHub issue titled `[Join] …` (or the `join.yml` form). The `join form` workflow (`tools/join_form.py`) adds the sender to `governance/contributors.json` with their profile, or updates it, on the `new-members` branch, and replies with where to start for the ways they ticked. It works like the claim forms:

- **Label:** create a `join` label once (**Issues > Labels**).
- **Merging:** open the link in the reply, **Create pull request**, read each entry, merge. The checker has already refused contact details, links and anything that isn't a plain profile; look for anything else that shouldn't be public.
- **Levels, topics and reviews** are never set by the form. Change them by hand.
- **If spam appears:** turn the `join form` workflow off under **Actions**, and delete the branch.

## Monitoring

- **Watch the repository** (**Watch > All Activity**), so GitHub tells you about forms and pull requests.
- **Instant alerts in Discord (optional):** make a webhook in a private maintainers' channel, then add it under **Settings > Webhooks** with `/github` on the end, content type `application/json`, for issues, issue comments, pull requests and pushes. The webhook address works like a password: keep it out of the repository and out of chats.
- **A daily summary from an agent:** give it `governance/monitoring-brief.md`. It reads public pages only, with no token. Keep it read-only: strangers write what it reads.

## Maintaining from a phone or browser

Everything a maintainer does works without their own computer switched on.

1. **Set up Claude Code in the cloud once:** at https://claude.ai/code, connect GitHub and allow the repository. Under the environment's settings:
   - **Network access:** the default allows package installs but blocks most government sites. To download data, choose a custom list (the agencies' domains, such as `census.gov`, `psrc.org`, `soundtransit.org`, `seattle.gov`, `kingcounty.gov`, `wsdot.wa.gov`) or full access.
   - **Keys,** never in a file. Two places:
     - **Network secrets** (the safer one): the key is added to matching requests after they leave the session, so it never enters it. Give the API's host under **Allowed websites** and the header that carries the key. A script then has to work without seeing the key.
     - **Environment variables:** the session can read the key. The CTPP scripts need this one for now: they stop unless `CTPP_API_KEY` is set.
2. **Each session** starts from GitHub on a fresh cloud computer: 4 processors, 16 GB of memory and 30 GB of disk, with Python, Java 21, git and `gh` installed. `.claude/settings.json` runs `tools/cloud_setup.py` there, which installs `requirements.txt` and tells the assistant what the cloud lacks. Only what is pushed to GitHub exists there, and the ignored `raw/` folders are empty. Each model's README says where it stands.
3. **Running the big models in the cloud (owner only):** the full-day model and the Ballard Link cases need about 1 GB of inputs that can't be published: travel times derived from the agencies' feeds, road times, and the base transit tables. They are in the private repository `cwbell33/SNL-PI-data`. Allow that repository for the Claude GitHub app, and `services6.arcgis.com` in the environment's network list. Then ask the session to follow that repository's README: it clones it, runs `restore.py`, and downloads the PSRC survey again (about 20 minutes), which is never cached because it states no license.
   - **Keep the cache current:** when transit feeds, travel times or the base transit tables change, run its `refresh.py` from a computer that has the new files, then commit and push it.
   - **Long steps** (`jurisdiction_fit.py`, `commute_by_vehicles.py` and `fullday.py` take 8 to 16 minutes each on a 16-thread computer, so longer in the cloud) must run in the background with the session kept busy; a quiet session pauses and can lose them. Never rebuild the r5py travel times in the cloud.
4. **Merging:** the cloud session pushes a branch; open the pull request on GitHub (the website or the GitHub app). Merge your own with **Merge without waiting for requirements to be met (bypass rules)**; that box appears only for the admin. Another code owner can approve the rest.
5. **Forms, labels, issues and the waiting `claim-checks` and `new-members` branches** are all on GitHub's pages, and work the same from a phone.
6. **Before switching your computer off,** push every branch you want to keep. Unpushed commits and ignored data stay on that computer.

## Welcoming a new member

1. **Invite them.** Ask for their GitHub username and the name they want shown. Go to the repository's **Settings > Collaborators > Add people** and invite them, with the **Write** role. Add them to `governance/contributors.json` too, so they can record claim checks right away. The invitation is optional for outside contributors; the member entry is what claim checks need.
2. **Send this welcome message:**

   > Welcome! GitHub just emailed you an invitation to our research repository; accept it first. Then open https://github.com/cwbell33/SNL-PI/blob/main/START-HERE.md and pick your way in. The quickest, checking a claim, is free and needs nothing installed. The repository is public, so your contact details stay off it. Ask here if you get stuck.

3. **If they added themselves,** approve their "Add … as a member" pull request when they post it. It changes only `governance/contributors.json` and gives them the `member` level.
4. **To make someone a reviewer,** use two pull requests, in this order:
   - first, in `governance/contributors.json`, set their `reviews` to `["data"]`, `["claims"]` or both (and their `level`, if it changes), and merge it
   - then, in `.github/CODEOWNERS`, add their username to the matching lines: `library/datasets/` for data, `library/questions/` for claims, and both for analysis, visualizations and maps

   The checker refuses a code owner who isn't a registered reviewer of that kind. On GitHub it reads reviewers from `main`, not from the pull request, so that no pull request can make its own reviewers: the code owners change fails until the first one has merged.

## Later: an organization

A free GitHub organization puts the repository under the institute's name instead of a personal account. It also adds finer roles, such as Triage for members who moderate comments without changing files, and reviewer teams like `@org/housing-reviewers` in `CODEOWNERS`. To move, use **Settings > General > Danger Zone > Transfer**. The history, issues and pull requests move with it, and the old address redirects. The website moves to `<org>.github.io/SNL-PI/`, and the old website address does not redirect, so update the links in `README.md`.

## Known limits

- The `checks` workflow runs from the pull request's own copy of `.github/workflows/`, so a pull request could weaken it. Code owner review on `/.github/` is what stops that.
- The workflow reads only, has no secrets and runs on `pull_request`, never `pull_request_target`. A fork's pull request therefore can't reach anything private. Keep it that way.
- Review names inside files are a record, not proof. A maintainer should confirm each reviewer also approved the pull request.
- On a path that needs both kinds of review (analysis, visualizations, maps), GitHub accepts an approval from either kind of code owner. The `reviews/data.md` and `reviews/claims.md` records, and the tags on the website, show which halves were actually reviewed.
- Anything that becomes public can be copied before it's removed. Treat every push as published.
