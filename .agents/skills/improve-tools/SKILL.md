---
name: improve-tools
description: Use when a member wants to improve or fix the library's website, checker, forms, workflows or setup guides.
---

**Members say:** "The To do page is confusing. Can we fix it?"
**What it does:** Makes a change to the website or tools, tests it, shows it to you running, and prepares it for a maintainer's review.

`AGENTS.md` says not to edit `tools/`, `tests/`, `.github/`, `governance/`, `.claude/` or `.agents/` unless the member asks for a tooling change. Using this skill is that request; still name each of those files before you change it.

1. **Find the right place.** `tools/snl.py` is the command and the checker, `tools/website.py` builds the website (its page script and styles are the `SCRIPT` and `STYLE` strings at the end), `tools/claim_form.py` and `tools/join_form.py` handle the GitHub forms, `tests/test_snl.py` tests them all, and `.github/` holds the forms and workflows. The ways to help are in `GET-INVOLVED.md`. It is also an app on phones: `SITE_PAGES` is the menu on wide screens and `TABS` the bar on narrow ones, `WORKER` keeps pages for reading offline, and `tools/icons/` holds the home screen icons. The answer form on the Check claims page writes the same text GitHub makes of `claim-check.yml`; change them together.
2. **Keep to the house rules.** Python's standard library only, Python 3.8 or newer. Plain words on every page and message: most members aren't developers. Anything a form or a stranger sends is text, never a command or a path. The repository is public: nothing may let contact details or personal data in.
3. **Run it beside the chat.** `python tools/snl.py serve` serves the website at http://127.0.0.1:8765 and rebuilds as files are saved (in the Claude desktop app, the `library-site` preview). Look at the change in the page, including a phone-sized window and dark mode if you touched styles.
4. **Test.** Add or update a test in `tests/test_snl.py`, then run `python tests/test_snl.py` and `python tools/snl.py check`. Both must pass.
5. **Send it for review.** On a branch, commit with a plain message, then open a pull request that says what changed, why, and how you checked it. Changes to these folders need a maintainer's approval; a maintainer should read any change to a workflow before it runs.
