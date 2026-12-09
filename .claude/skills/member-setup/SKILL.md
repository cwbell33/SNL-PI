---
name: member-setup
description: Use when someone is joining the institute and wants their computer set up, says they are a new member, or the repository is not on their computer yet.
---

**Members say:** "Set up my computer for the institute's library."
**What it does:** Installs what's needed, signs you in to GitHub, downloads the library and adds you as a member.

Most members are not software developers. Do every step yourself and never ask them to type a command. Say what you are doing in plain words, using the word list in `AGENTS.md`. Ask before installing anything. Leave anything that involves a password or a one-time code to them, on GitHub's own pages.

## Before you start

Ask them for:

- **A GitHub account.** If they don't have one, they create it themselves at github.com/signup.
- **Whether they are a member.** Members send their GitHub username to a maintainer on Discord, then accept the invitation GitHub emails them. It is also at https://github.com/cwbell33/SNL-PI/invitations. Anyone else can still contribute from their own copy (a fork).
- **The name they want to show.** The repository is public: their GitHub username, this name and everything they save can be seen by anyone. Never put their email, Discord username or other contact details in the repository.

## In the browser (claude.ai/code)

The repository is already downloaded, so skip steps 1 to 5 below. Do not install anything or sign in again.

- Check whether their GitHub username is in `governance/contributors.json`. If not, make a branch and run `python tools/snl.py join --handle <username> --name "<name>"`, then `index` and `check`, and commit.
- Show them the library: https://cwbell33.github.io/SNL-PI/. Ask what they want to do.
- To send work for review, push the branch and ask them to click **Create PR**. `gh pr create` may be refused in a browser session.
- The session may not reach outside websites. Say so plainly; never fill in what you couldn't open.

## Steps

1. **Tools.** Check for Git, Python 3.8 or newer, and the GitHub CLI (`gh`). Install what is missing, with their OK:
   - Windows: `winget install --id Git.Git -e`, `winget install --id Python.Python.3.12 -e`, `winget install --id GitHub.cli -e`. If the install pauses, Windows is asking them to allow it: tell them to click **Yes**. Afterwards, reload PATH or open a new terminal.
   - Mac: `xcode-select --install` gives Git and Python. For `gh`, use `brew install gh` if Homebrew is there, or the Mac installer from cli.github.com.
   - Linux: the system's package manager.
2. **Sign in to GitHub.** Run `gh auth login --hostname github.com --git-protocol https --web` in the background. Give them the one-time code and https://github.com/login/device, and wait while they approve it. Then run `gh auth setup-git`, so saving to GitHub uses this sign-in.
3. **Name and private email for their saved work.**
   - Get their GitHub username and number with `gh api user --jq ".login, .id"`.
   - Set `git config --global user.name` to their name.
   - Set `git config --global user.email` to `<number>+<username>@users.noreply.github.com`. This is GitHub's private address, so their personal email never appears in the history.
   - Tell them what you set.
4. **Download the repository.** Ask where, defaulting to their Documents folder.
   - **Members:** run `gh repo clone cwbell33/SNL-PI`.
   - **Everyone else, or members whose invitation isn't accepted yet:** run `gh repo fork cwbell33/SNL-PI --clone`. Their copy on GitHub becomes `origin`, and the institute's becomes `upstream`. Tell them it's their own copy, and that changes reach the library through review.
5. **Check the setup.** From the repository folder, run `python tools/snl.py doctor`. Fix every `FIX` and explain each `NOTE` in a sentence. On Windows `python` may be `py`; on Mac it may be `python3`.
6. **Add them as a member.**
   - Start from the latest library: `git switch main`, then `git pull` (with a fork: `git pull upstream main`).
   - Tell them this puts their username and chosen name on the public member list, and ask whether to go ahead.
   - Make a draft copy: `git switch -c join/<username>`.
   - Run `python tools/snl.py join --handle <username> --name "<name>"`, then `python tools/snl.py index` and `python tools/snl.py check`.
   - Save it with the commit message "Add <username> as a member", and push it to `origin`.
   - Open it for review: `gh pr create --repo cwbell33/SNL-PI --title "Add <username> as a member" --body "New member."`.
   - Give them the link and ask them to post it on Discord, so a maintainer can approve it.
7. **Show them the library.** Open https://cwbell33.github.io/SNL-PI/. To preview their own work before it merges, run `python tools/snl.py site` and open the `site/index.html` it prints.
8. **Finish.** Summarize what is set up in two or three sentences. Then tell them what they can ask you from now on:
   - "Show me the library."
   - "What needs doing?" (the website's To do page)
   - "Start a new question about bus lanes."
   - "Save my work."
   - "Send it for review."
   - "Get the latest version."

If a step fails, run `python tools/snl.py doctor` once the repository is downloaded. Explain the problem in plain words, and suggest asking on Discord if it can't be fixed.
