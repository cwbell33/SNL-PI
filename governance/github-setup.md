# GitHub setup

Prices and plan limits below were checked on 2026-12-04 against github.com/pricing and docs.github.com. Check them again before paying.

## Stage 1: free, before members join

No subscription needed.

1. Create a **private** repository on GitHub Free. Put it under a free organization if the institute may later want the Team plan; otherwise your personal account is fine. A repository can be moved to an organization later with its history.
2. Push `main`. The `checks` workflow runs on every pull request (Free includes 2,000 Actions minutes a month for private repositories; one run takes under a minute).
3. `.github/CODEOWNERS` names `@cwbell33`. Add a second maintainer's username when there is one.
4. In Settings > Actions, allow only actions made by GitHub (this repository uses `actions/checkout` and `actions/setup-python`) and keep the workflow token read-only.

**Limit of this stage:** GitHub Free does not enforce branch protection or code owners on private repositories. Checks run, but nothing stops someone with write access from pushing straight to `main`. Give access only to maintainers and one or two trusted testers until Stage 2.

## Stage 2: paid, before inviting members

Pick one:

| Plan | Cost | Notes |
| --- | --- | --- |
| GitHub Pro (personal account) | about $4 a month in total | Protected branches and code owners on private repositories. Every collaborator gets write access; one admin. |
| GitHub Team (organization) | $4 per member per month | Adds rulesets, several admins and roles from Read to Admin. |
| Team for nonprofits | free | Only for a registered 501(c)(3) or equivalent that GitHub judges "non-political". |

Then:

1. Protect `main` (Settings > Branches, or Rulesets on Team): require a pull request with 1 approval, dismiss stale approvals, require review from code owners, require the `checks` status, and block force pushes and deletion.
2. Test with two throwaway pull requests: one that should fail `check` (for example a CSV with a `voter_id` column), and one that edits `.github/workflows/checks.yml`, which must wait for a code owner.
3. Invite members, and put the repository address in `README.md`.

Secret scanning for private repositories is a Team add-on (GitHub Secret Protection, $19 per active committer per month). The checker and `.gitignore` cover the basics without it.

## Welcoming a new member

1. **Invite them.** Ask for their GitHub username on Discord. Then go to the repository's **Settings > Collaborators > Add people** (on Team: the organization's **People** page) and invite them.
2. **Send this welcome message:**

   > Welcome! GitHub just emailed you an invitation to our research repository; accept it first. Then open the repository's README (https://github.com/cwbell33/SNL-PI#readme), copy the prompt under "Easiest setup", and paste it into Claude Code or another coding assistant. It sets up your computer, adds you as a member, and shows you the library. Ask here if you get stuck.

3. **Approve their "Add … as a member" pull request** when they post it. It changes only `governance/contributors.json` and gives them the `member` level. Raising a level, such as to reviewer, is a separate change a maintainer makes by hand.

## Known limits

- The `checks` workflow runs from the pull request's own copy of `.github/workflows/`, so a pull request could weaken it. Code owner review on `/.github/` is what stops that. Forcing a specific workflow to pass appears to need GitHub Enterprise.
- GitHub does not let anyone approve their own pull request. With a single maintainer, either let admins bypass protection (GitHub logs each bypass) or name a second maintainer.
- Review names inside files are a record, not proof. A maintainer should confirm each reviewer also approved the pull request.
