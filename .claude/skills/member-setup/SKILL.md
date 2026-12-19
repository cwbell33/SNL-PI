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

The repository is already downloaded. Do not install anything or sign in again.

- Check whether their GitHub username is in `governance/contributors.json`. If not, make a branch and run `python tools/snl.py join --handle <username> --name "<name>"`, then `index` and `check`, and commit.
- Show them the library: https://cwbell33.github.io/SNL-PI/. Ask what they want to do.
- To send work for review, push the branch and ask them to click **Create PR**. `gh pr create` may be refused in a browser session.
- The session may not reach outside websites. Say so plainly; never fill in what you couldn't open.
- The Python packages in `requirements.txt` install by themselves when the session starts (`tools/cloud_setup.py`). The ignored `raw/` folders are empty here: don't rerun the big models, and say they need a computer.

## Setting up a computer

Follow `JOIN.md` at the top of the repository, step by step: it has the full instructions, the common snags and the tour. Since the repository is already downloaded if you are reading this from it, its steps will find parts already done. If you don't have the repository yet, read https://github.com/cwbell33/SNL-PI/blob/main/JOIN.md.
