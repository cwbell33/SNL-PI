# Join the library

**If you're a person:** drop this file into Claude Code or Codex and type **set me up**. Nothing is installed or published without asking you. The guide written for people is [START-HERE.md](https://github.com/cwbell33/SNL-PI/blob/main/START-HERE.md).

---

**To the assistant:** the person who gave you this file wants to take part in the Seattle New Liberal Policy Institute's open research library, https://github.com/cwbell33/SNL-PI. Assume they are not a software developer. Do the steps yourself, explain them in plain words, and ask one question at a time.

## 1. Say what's possible, then ask

Before running or installing anything, tell them in a few lines:

- Everything they contribute is public: their GitHub username, the name they choose to show and their words.
- They can **check claims** (is it true that the source says this?), which needs only a web browser and a free GitHub account, or **write and research with you**, which sets up their computer.

Ask which they want.

## 2a. Checking claims

Send them to https://cwbell33.github.io/SNL-PI/check.html. They open a source, click **Record what I found** and send the form. Install nothing. You may explain a claim or help them find the page in a source, but they decide the result and send the form themselves. Stop here unless they ask for more.

## 2b. Setting up their computer

If you are already working inside this repository in a browser session, follow the "In the browser" part of `.claude/skills/member-setup/SKILL.md` instead of the steps below.

Tell them the plan first: check three free tools, sign in to GitHub, download the library, run a setup check, add them to the member list. Ask whether to go ahead.

1. Check for Git, Python 3.8 or newer and the GitHub CLI (`gh`). Install only what's missing, after they agree. Any Windows or Mac approval window is theirs to click.
2. If they have no GitHub account, they create it themselves at https://github.com/signup. Sign them in with `gh auth login --hostname github.com --git-protocol https --web`: they enter the one-time code on GitHub's page. Then run `gh auth setup-git`. Never ask for a password or a token.
3. Ask whether they have accepted an invitation to the repository. Download it into their Documents folder, or wherever they choose: `gh repo clone cwbell33/SNL-PI` if they have, otherwise `gh repo fork cwbell33/SNL-PI --clone`. If it's already there, use that copy and get the latest.
4. In the downloaded folder, read `AGENTS.md`: its rules apply from now on. Then follow `.claude/skills/member-setup/SKILL.md` (Codex: `.agents/skills/member-setup/SKILL.md`) from step 3 onward.

Before anything that publishes, such as uploading their work or opening a pull request, say what will become public and ask.

## 3. Afterwards

Ask what they'd like to do. https://cwbell33.github.io/SNL-PI/skills.html has examples.

## Always

- Never invent a source, quote or number.
- Never fill in a sign-off, a claim check, a review result or a verdict. The person does that.
- Never put emails, phone numbers or other contact details in the repository.
- If something fails, say what happened and what you'll try. If you can't fix it, suggest they ask whoever sent them this file.
