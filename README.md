# Seattle New Liberal Policy Institute (working name)

Open research on housing, transportation and public institutions in the Puget Sound area. Anyone can read everything here. Members write the research, and trusted reviewers approve what goes into the library. There is no server or database: the "back end" is this Git repository, a small Python checker and review on GitHub.

## Reading this repository

- **The easiest way in is the website:** https://cwbell33.github.io/SNL-PI/
- **On GitHub, start with `INDEX.md`.** It lists every project by topic. Each title opens its folder, and GitHub shows the files as readable pages.
- **Most of `library/` is research in progress.** Tags show how far each piece has been checked: "Owner hasn't checked", "Sources not opened" and "Has TODOs" mean no person has verified it yet. Work in `approved/` passed two reviews; `publications/` holds released briefs. Nothing here is a position of the institute unless it is in `publications/`.
- **Reuse:** the research is CC BY 4.0 and the code is MIT. Data and quotations from others keep their own terms. See `LICENSE.md`.

## Taking part without joining

- **Comment or report an error:** use the buttons on any website page, or **Issues > New issue**.
- **Propose a change:** fork the repository, make your change and open a pull request. A trusted reviewer checks it before anything merges.

## Joining as a member

New here? Start with **[START-HERE.md](START-HERE.md)**: your AI assistant sets everything up. To see how you can help, open the website's [Get involved](https://cwbell33.github.io/SNL-PI/join.html) page or [GET-INVOLVED.md](GET-INVOLVED.md). Otherwise do **Setup by hand** once, then follow **Your first contribution**. Ask on Discord if you get stuck. Words like *handle*, *slug* and *clean* are explained in `CONTRIBUTING.md`.

**Everything you commit is public,** including your GitHub username, the name you choose to show, and your words. Use GitHub's private "noreply" email (the setup does this for you).

## Easiest setup: let your AI assistant do it

Follow **[START-HERE.md](START-HERE.md)**: one page with what you need, a prompt to paste into Claude Code or another coding assistant, and what to ask it afterwards. It's also the page to send someone you're inviting, member or reviewer. To hand someone a file for their assistant instead, send [JOIN.md](JOIN.md).

## Setup by hand (once)

1. **GitHub account.** Create one at github.com if you don't have one. Your GitHub username is your *handle* here. To join as a member, send it to a maintainer on Discord and ask for an invitation.
2. **Git and Python.**
   - Windows: install Git from git-scm.com (the default choices are fine) and Python from python.org. In the Python installer, tick **Add python.exe to PATH**.
   - Mac: open Terminal and type `xcode-select --install`. That installs Git and Python.
3. **An AI coding tool (optional).** Use your own Claude Code or Codex account; either may need a paid plan. Never share logins or keys.
4. **Download the repository.** The easiest way is GitHub Desktop (desktop.github.com): sign in, accept the invitation GitHub emailed you, then **File > Clone repository** and pick `cwbell33/SNL-PI`. Or, in a terminal with the GitHub CLI: `gh auth login`, then `gh repo clone cwbell33/SNL-PI`. Without an invitation, fork it instead: `gh repo fork cwbell33/SNL-PI --clone`. The repository page is https://github.com/cwbell33/SNL-PI.
5. **Open a terminal in the repository folder.** Every command below is typed there. In GitHub Desktop: **Repository > Open in Command Prompt** (Windows) or **Open in Terminal** (Mac).
6. **Tell Git who you are.** GitHub shows a private "noreply" email under **Settings > Emails**; use it so your personal email stays out of the history:

       git config --global user.name "Your Name"
       git config --global user.email "your-noreply-address"

7. **Check your setup:**

       python tools/snl.py doctor

   It says `OK`, `NOTE` or `FIX` for each item and how to fix it. If `python` is not found, use `py` on Windows or `python3` on Mac, in this command and all the others.

## Your first contribution

Type these one at a time, changing `permit-timelines` and the other example words to your own:

    git switch main
    git pull
    git switch -c question/permit-timelines
    python tools/snl.py search permit timelines
    python tools/snl.py join --handle yourgithubname --name "Your Name"
    python tools/snl.py new question permit-timelines --owner yourgithubname --priority housing --title "How long do Seattle building permits take?"

- Run `join` only the first time. It adds you to `governance/contributors.json` as a member, with your GitHub username and the name you choose to show. That file is public, so it holds no contact details.
- If you work from a fork, `git pull` becomes `git pull upstream main`.
- `new` creates `library/questions/permit-timelines/README.md`. Open it in any text editor and replace each `TODO` with real material. See "Filling in a contribution" in `CONTRIBUTING.md`.

When you have filled it in:

    python tools/snl.py index
    python tools/snl.py check

`check` has two lists, both grouped by folder:

- **Things to fix** block merging. Fix them first, such as a blank field, a personal-data column or a file in the wrong place.
- **Not yet reviewed** is every `TODO` you left, including your own sign-offs. These don't block merging. They show as tags in `INDEX.md` and on the website, like "Owner hasn't checked", so readers know the work is unverified. Fill them in whenever you're ready.

When it says "All checks passed.", save your work to GitHub, even with TODOs left:

    git add .
    git commit -m "Add question: permit timelines"
    git push -u origin question/permit-timelines

The push prints a link. Open it to create a pull request, then post the link on Discord. A reviewer will comment there.

Or ask your agent: "help me add a new contribution". See `CONTRIBUTING.md`.

## Browse the library

- **On GitHub, nothing to install:** open `INDEX.md` in the repository. It lists pinned work first, then every topic, and each title links to the project.
- **As a website:** https://cwbell33.github.io/SNL-PI/ has search, topic and type filters, project pages with charts, data previews and downloads. It is rebuilt from `main` a minute or two after each change merges.
- **The website on your own computer,** for example to preview your work before it merges: run `python tools/snl.py serve` and open http://127.0.0.1:8765. It rebuilds a few seconds after any file is saved, and open pages reload themselves, so it works well beside an AI assistant. `python tools/snl.py site` builds it once into `site/` instead. The `site/` folder is never committed.
- **On a phone:** the website works like an app. Its **More** page says how to add it to the home screen. Pages you've opened can be read without a connection.
- **Website pages:**
  - **Home:** one claim to check, other quick ways to help, the next council decisions once dates are set (each with an "Add to calendar" file), and what we're working on.
  - **Library:** everything, split by kind: questions, research, briefs, maps, charts and tools, and datasets. Tap a kind to see only that, or pick a topic. Pinned work comes first in its kind. Search covers the full text.
  - **Check claims:** one claim at a time, with its source and a short form to record what you found.
  - **Skills:** what you can ask an AI assistant to do, with a sentence to copy.
  - **Data:** every dataset, with years, source, terms, review status and what uses it.
  - **To do:** everything open, and who can do it.
  - **What's new:** recent changes, with corrections marked.
- **On each project page:**
  - A "Bottom line" box at the top.
  - Plain-word definitions: tap a dotted-underlined term.
  - "Print handout": a one-page version for meetings and testimony.
- **Taking part from the website:**
  - Each project page has buttons to comment, report an error, suggest a source or suggest an edit. They open short forms on GitHub, under **Issues**, so the owner sees them and they stay on record.
  - Data tables can be searched, sorted and charted.
  - "Save for later", "Mark as read" and "Copy citation" work in your browser only.
  - "Ask your AI assistant" copies a ready-made request about the page.

Topics, in order: Housing, Transportation, Public safety & justice, Technology, Economy & markets, Government & institutions, Other. Urgent questions on live bills are pinned to the top automatically.

## Commands

    python tools/snl.py doctor     check your setup
    python tools/snl.py join       add yourself as a member, or update your profile (--expertise, --ways ...)
    python tools/snl.py search     look for existing work first
    python tools/snl.py queue      open questions, most urgent first
    python tools/snl.py new        start a question, dataset, analysis, visualization or map
    python tools/snl.py index      rebuild INDEX.md after adding or renaming work
    python tools/snl.py site       build the website into site/ and print where to open it
    python tools/snl.py serve      run the website at http://127.0.0.1:8765; it rebuilds as you save
    python tools/snl.py check      list what is missing before a pull request
    python tools/snl.py claims     start a claims ledger, so any member can check claims against sources
    python tools/snl.py review     start a data or claims review of someone else's work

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

## License

Research and our own data: CC BY 4.0. Code: MIT. Material from others keeps its own terms. Details in `LICENSE.md`.
