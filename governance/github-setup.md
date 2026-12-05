# GitHub setup

1. Create a **private** repository. Branch protection and code owners on private repositories need a paid plan (GitHub Pro or Team); on Free they work only on public repositories.
2. Protect `main`: require a pull request, the `checks` status, code owner review, and dismissal of stale approvals. Block force pushes.
3. In `.github/CODEOWNERS`, uncomment the lines and use real GitHub usernames.
4. Give most members write access to branches only through protection rules; keep admin to one or two maintainers.
5. Turn on secret scanning if your plan offers it.

The `checks` workflow runs from the pull request's own copy of `.github/workflows/`, so a pull request could weaken it. Code owner review on `/.github/` is what stops that, so set up `CODEOWNERS` before inviting members.

Review names inside files are a record, not proof. A maintainer should confirm each reviewer also approved the pull request.
