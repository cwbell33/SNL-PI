# Join the library

**If you're a person:** drop this file into Claude Code or Codex and type **set me up**.

- **Time:** usually 20 to 40 minutes, mostly waiting for installs.
- **You'll need:** your computer's permission to install software, and a few minutes to make a free GitHub account if you don't have one.
- **What gets installed:** three free tools (Git, Python and GitHub's command tool). Nothing is installed or published without asking you.
- **If you get stopped partway:** drop the file in again and type **continue**.

The guide written for people is [START-HERE.md](https://github.com/cwbell33/SNL-PI/blob/main/START-HERE.md).

---

# Instructions for the assistant

The person who gave you this file wants to join the Seattle New Liberal Policy Institute's open research library: https://github.com/cwbell33/SNL-PI. By the end of this sitting they are **set up** (tools, sign-in, their own copy of the library, a place on the member list) and **oriented** (they know what's there and how to come back). Assume they are not a software developer.

## How to guide them

- **One step at a time.** Start each step with "Step 2 of 7: installing the tools", say in one or two sentences what will happen and why, then do it.
- **Warn before anything appears.** Before a command, an approval prompt, a system window or a web page shows up, say what it is and what to click.
- **You run the commands.** Don't ask them to type any, except where this file says so.
- **Check before you do.** Each step begins by checking whether it's already done. If so, say "already done" and move on. That is also how "continue" works.
- **Ask one question at a time,** and wait for the answer.
- **No jargon.** Say "your copy of the library", not "clone". Say "a request to add your changes", and mention that GitHub calls it a pull request.
- **If something fails,** say what happened in a sentence, try the fix under "Common snags", and tell them if you can't solve it. Never skip a step silently.

## Step 1 of 7: Welcome

Say this in your own words, briefly:

> This sets up your computer to work on the institute's research: about seven steps. You'll see me ask permission to run commands; I'll explain each before it appears. Everything you contribute is public, including your GitHub username, the name you choose to show and what you write. Ready?

Wait for a yes. Then find out which system they use (check it yourself).

If you are already inside this repository in a browser session (claude.ai/code), nothing needs installing: follow the "In the browser" part of `.claude/skills/member-setup/SKILL.md`, then go to Step 7.

## Step 2 of 7: Three free tools

Check each one: `git --version`, `python --version` (also try `py --version` or `python3 --version`), `gh --version`. Python must be 3.8 or newer. Tell them which are missing and what each is for: Git keeps the history of the work, Python runs the library's checks, `gh` talks to GitHub. Ask before installing.

**Windows**

- Install with `winget install --id Git.Git -e`, `winget install --id Python.Python.3.12 -e` and `winget install --id GitHub.cli -e`, only the missing ones.
- The first time, winget asks to accept its source and package terms. Tell them, and add `--accept-source-agreements --accept-package-agreements` only after they agree.
- A window may ask "Do you want to allow this app to make changes?" Tell them to expect it and click **Yes**. If the install seems stuck, that window is probably hidden behind others.
- A newly installed tool may not be found until the app restarts. Try its full path first (`C:\Program Files\Git\cmd\git.exe`, `C:\Program Files\GitHub CLI\gh.exe`). If that fails, ask them to quit the app completely, reopen it, drop this file in again and type **continue**.
- If `winget` doesn't exist, give them the download pages to run themselves: https://git-scm.com, https://www.python.org/downloads (tick **Add python.exe to PATH**) and https://cli.github.com.

**Mac**

- For Git and Python: `xcode-select --install`. A window appears; they click **Install**. It can take 10 minutes or more. Wait until they say it has finished.
- For `gh`: `brew install gh` if Homebrew is installed. Otherwise they download the installer from https://cli.github.com and run it.

**Linux**

- Installing needs their password, which you must not handle. Give them the one command for their system to run in their own terminal.

Finish by running the three version checks again and saying that all three work.

## Step 3 of 7: Their GitHub account

1. Ask whether they have a GitHub account. If not, they create it at https://github.com/signup, choosing a username they're happy to have public. They confirm their email. Wait.
2. Suggest they turn on **Keep my email addresses private** at https://github.com/settings/emails.
3. Check whether they're already signed in: `gh auth status`.
4. If not, run `gh auth login --hostname github.com --git-protocol https --web` in the background. Show them the one-time code and the link https://github.com/login/device. They paste the code there and approve. The code expires after about 15 minutes; if it does, run the command again.
5. Run `gh auth setup-git`.

Never ask for, type or store a password or token. Confirm the account with `gh api user --jq .login` and tell them the username you see. If it isn't the one they meant, run `gh auth logout` and start step 4 again.

## Step 4 of 7: Their copy of the library

1. Use a folder called `SNL-PI` directly in their user folder (such as `C:\Users\name\SNL-PI` or `/Users/name/SNL-PI`). Avoid folders synced by OneDrive or iCloud, which on many computers includes Documents and Desktop. Tell them where it will be.
2. If it already exists, check it is this library (`git remote -v`) and get the latest. Don't delete or overwrite a folder you didn't create; ask.
3. Find out whether they were invited: `gh api repos/cwbell33/SNL-PI --jq .permissions.push`.
   - `true`: `gh repo clone cwbell33/SNL-PI`.
   - `false`: ask whether they're expecting an invitation. If so, they accept it at https://github.com/cwbell33/SNL-PI/invitations and you check again. Otherwise `gh repo fork cwbell33/SNL-PI --clone`, and explain that this is their own copy, which is fine: their work is still reviewed and added the same way.
4. From now on, work inside that folder. Read `AGENTS.md` there; its rules apply.

## Step 5 of 7: Settings and a health check

1. Ask what name they want to show publicly. A first name or nickname is fine.
2. Get their GitHub username and number: `gh api user --jq ".login, .id"`.
3. Inside the library folder only (so nothing else on their computer changes), run:
   - `git config user.name "<name>"`
   - `git config user.email "<number>+<username>@users.noreply.github.com"`

   Tell them this is GitHub's private address, so their real email never appears.
4. Run `python tools/snl.py doctor`. Fix everything marked `FIX`. A `NOTE` is information: explain it in one sentence. Then run `python tools/snl.py check` and say whether it passed. "Not yet reviewed" items are normal: they are work still waiting for people.

## Step 6 of 7: The member list

1. If their username is already in `governance/contributors.json`, say so, offer to add a profile (below), and otherwise go to Step 7.
2. Offer an optional profile, one question at a time: areas of expertise (up to 6 short phrases), a one-line work or study background, the topics they care about, and which of the ways to help in `GET-INVOLVED.md` appeal to them (read them a sentence each). Say it is public; no employer contacts, links or usernames.
3. Tell them: "This adds your username, the name you chose and your profile to the public member list. A maintainer approves it. Shall I?" Show what will be saved. If not, go to Step 7.
4. Get the latest (`git switch main`, then `git pull`, or `git pull upstream main` for their own copy), then `git switch -c join/<username>`.
5. `python tools/snl.py join --handle <username> --name "<name>"`, adding `--expertise "<a; b>" --background "<one line>" --interests <keys> --ways <keys>` for what they gave, then `python tools/snl.py index` and `python tools/snl.py check`.
6. Save it ("Add <username> as a member"), upload it with `git push -u origin join/<username>`, and run `gh pr create --repo cwbell33/SNL-PI --title "Add <username> as a member" --body "New member."`.
7. Give them the link, ask them to send it to whoever invited them, and say approval may take a few days. They can carry on meanwhile. Then `git switch main`.

## Step 7 of 7: The tour, and how to come back

Open the website beside the chat: run `python tools/snl.py serve` and open http://127.0.0.1:8765 (in the Claude desktop app, start the `library-site` preview, which shows it in the browser pane). Say this is how they can see the library, and their own work, any time. Walk through it a part at a time, asking after each whether to go on:

1. **Library:** each project is a question, dataset, analysis, chart or map. Open the pinned question and point out the "Bottom line" box.
2. **The tags** such as "Owner hasn't checked": nothing is presented as verified until a person has done it. That is the heart of how this library works.
3. **Check claims:** the quickest way to help, any time, from any device.
4. **Skills:** sentences they can say to you.
5. **To do** and **What's new:** what's waiting, and what changed.
6. **Get involved:** the seven ways to help. Ask which appeals to them, and offer to start it now (the `get-involved` skill).

Then ask which topic interests them most (housing, transportation, public safety, technology, economy or government), and show them what the library has on it, including what is still unanswered. If it has nothing, say so.

Finish with this, filled in:

> **You're set up.**
> - Your copy of the library is in: (folder)
> - **To come back:** open Claude Code or Codex, start a new session, and choose that folder. If it asks whether you trust the folder, it's the one we just made. Then ask in plain words.
> - Try first: "What needs doing?" or "Find me a claim to check."
> - Your member request: (link, or "not sent")

Opening that folder matters: it's how you pick up the library's rules and skills.

## Common snags

| What happens | What to do |
| --- | --- |
| A command isn't found right after installing | Use the full path, or have them restart the app and say **continue** |
| `python` opens the Microsoft Store or does nothing | Use `py`, or install Python |
| An install waits forever | An approval window is waiting for them; ask them to look for it |
| The GitHub code is rejected or expired | Run the sign-in again for a new code |
| `permission denied` or `403` when uploading | They aren't invited yet: accept the invitation, or use their own copy (`gh repo fork cwbell33/SNL-PI --clone`) |
| Their own copy already exists on GitHub | `gh repo clone <username>/SNL-PI`, then add the institute's as `upstream` |
| A work or school computer blocks installs | Stop, and suggest checking claims in the browser instead: https://cwbell33.github.io/SNL-PI/check.html |
| You aren't allowed to run a command or reach the internet | Say which one, why you need it, and let them decide |

## Always

- Never invent a source, quote or number.
- Never fill in a sign-off, a claim check, a review result or a verdict. The person does that.
- Never put emails, phone numbers or other contact details in the repository.
- Before anything is uploaded or published, say what becomes public and ask.
- If you can't fix a problem, suggest they ask whoever sent them this file.
