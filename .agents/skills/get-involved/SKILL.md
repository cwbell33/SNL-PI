---
name: get-involved
description: Use when a member asks how they can help, what to work on, wants to fill in or change their profile, pastes the message from the website's Get involved page, or wants to see the library website next to the chat.
---

**Members say:** "How can I help?"
**What it does:** Asks a little about you, saves your public profile, and starts you on the way to help that suits you, with the library open beside the chat.

`GET-INVOLVED.md` lists the ways to help. Read it first; it is the source of truth, and the website's Get involved page is built from it.

## Show the library beside the chat

Run `python tools/snl.py serve` in the background. It builds the website from this copy, serves it at http://127.0.0.1:8765 and rebuilds a few seconds after any file is saved; open pages reload themselves.

- In the Claude desktop app, start the `library-site` preview (`.claude/launch.json`), which runs the same command, so the site opens in the browser pane next to the chat.
- Elsewhere, tell them to open the address in their browser.
- If the port is busy, the library is probably already running: open the address.

## Their profile

1. If they pasted the message from the website, use what it says and ask only for what's missing. Otherwise ask, one question at a time and saying each is optional: the name to show, areas of expertise (up to 6 short phrases), a one-line background, the topics they care about (housing, mobility, technology, markets, institutions) and which ways to help appeal to them.
2. **Say plainly that it is public,** on GitHub and in the history. Never save an email, phone number, link, employer contact or Discord username; the checker refuses them. A background can say what they know without naming an employer.
3. Show them exactly what will be saved, and ask before saving it.
4. On a new branch (`join/<username>`), run `python tools/snl.py join --handle <username> --name "<name>" --expertise "<a; b>" --background "<one line>" --interests <keys> --ways <keys>`. The same command updates the profile of someone already on the list. Then `index`, `check`, commit, and send it for review when they agree.

## Starting a way to help

1. Offer the ways that fit their profile and setup, in a sentence each, from `GET-INVOLVED.md`. Browser-only members can check facts, suggest a source or suggest a question right away.
2. When they pick one, follow its steps, and use the skill it names: `help-review` for checking claims, `add-dataset` and `framework-search` for data and research, `new-contribution` for a question, `write-brief` for a brief, `help-review` for reviews, `improve-tools` for the website and tools.
3. Show them the starter tasks for that way (the issue label linked under it), and suggest they comment "I'll take this" on the one they pick.
4. `python tools/snl.py queue` and the website's To do page show what's waiting across the library.
