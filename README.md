# Seattle New Liberal Policy Institute (working name)

A member research repository. The "back end" is this Git repository, a small Python checker and pull request review. There is no server or database to run.

## Setup

1. Ask a maintainer for repository access and add yourself (handle, name and Discord username) to `governance/contributors.json` in your first pull request.
2. Install Git and Python 3.8 or newer. Use your own Claude Code or Codex account; never share logins or keys.
3. Open this folder in Claude Code or Codex. Both read `AGENTS.md`.
4. Run `python tools/snl.py check`.

## Contribute

    python tools/snl.py search zoning permits
    python tools/snl.py new question permit-timelines --owner yourhandle --priority housing
    python tools/snl.py index
    python tools/snl.py check

Or ask your agent: "help me add a new contribution". See `CONTRIBUTING.md`.

## Layout

| Folder | Stage |
| --- | --- |
| `library/` | Internal repository: questions, datasets, analysis, visualizations, maps |
| `approved/` | Promoted work with methodology and two reviews |
| `publications/` | Selected public briefs |
| `templates/` | Starting files for each type |
| `governance/` | Contributor levels and GitHub setup |
| `.claude/skills/` | Agent playbooks (copied to `.agents/skills/` for Codex) |

## What the checker does and does not do

It checks required fields, mission priority, source rows (dates and registered "Opened by" handles), listed files, review roles and an up-to-date `INDEX.md`. Across every file in the repository it looks for keys and passwords, personal data columns in CSV files, files over 20 MB, file names Windows cannot use, and files it cannot look inside. PDFs, spreadsheets, archives and database files are refused: link to PDFs and save data as CSV.

In GitHub, member levels come from `main`, so a pull request cannot promote its own reviewers.

It does not open links, judge whether a source supports a claim, rerun scripts, or prove who typed a name. People review those. Real access control comes from GitHub (see `governance/github-setup.md`).
