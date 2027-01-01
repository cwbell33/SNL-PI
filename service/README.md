# The member service

This folder is what lets members use the library without a GitHub account. It is off until a maintainer
sets it up. Nothing here holds a key, and none should ever be added.

## How it works

1. A member signs in on the library website with a code sent to their email. There are no passwords.
2. They edit on the website, or ask Codex or Claude Code to. Both send the change to this service.
3. The service checks who they are and what they may do, then leaves the change on GitHub.
4. The library's own checks (`tools/intake.py`) add it, or refuse it and say why. This takes a minute or two.
5. The website is rebuilt.

| Part | What it does | Who can reach it |
| --- | --- | --- |
| `snl-library` | The members' website and its buttons | Signed-in members |
| `snl-assistant` | The connection for Codex and Claude Code | Signed-in members |
| `snl-pages` | Interactive maps and models, kept apart from the website | Signed-in members |
| `snl-transfer` | Moves big files, with links that expire | Anyone holding a link |

## What protects it

- Cloudflare checks the sign-in. The service checks it again, then checks that the person is on the member list.
- Email addresses are kept only in the member list on Cloudflare. The library holds tags and names, never emails.
- An assistant can't sign work off, publish, see the member list, change the rules or undo another member's work.
- A sign-in for the assistant connection doesn't work on the website, so an assistant can't pretend to be a person.
- A change can only touch project files. It is checked twice, here and in `tools/intake.py`.
- Each member has a daily limit, and every change can be undone.
- Files made by members can't run code on the address where people are signed in.

## The files

| File | What it holds |
| --- | --- |
| `src/access.js` | Who is asking, and whether they may |
| `src/members.js` | Inviting, joining, changing levels and removing |
| `src/changes.js` | Sending, following and undoing changes, and the limits |
| `src/github.js` | The only code that talks to GitHub |
| `src/connect.js`, `src/vault.js` | Connecting the library to GitHub, and keeping its key locked |
| `src/admin.js` | What the Admin page shows |
| `src/library.js`, `src/assistant.js`, `src/pages.js`, `src/transfer.js` | The four parts above |
| `src/links.js`, `src/http.js` | One-time links, and how answers and errors are sent |
| `migrations/` | The member list's layout |
| `deploy.mjs` | Puts all four on Cloudflare |

## Trying a change to it

`npm ci --ignore-scripts`, then `npm test`. The tests run the real services in Cloudflare's own local
runtime, with a stand-in for GitHub and the library's real checks. They send nothing anywhere.

## Setting it up

One person does this once, with a coding assistant. The steps marked "you" work in a phone's browser.
Never paste a key into a chat, a file or a GitHub page.

1. **You:** create a Cloudflare account, turn on two-step sign-in, and choose the free Zero Trust plan. It asks for payment details but doesn't charge.
2. **You:** move the library to a private repository in a GitHub organization, and turn on two-step sign-in for everyone in it.
3. **You:** make a Cloudflare key for setting up, and give it to the assistant through its secure form. It needs to edit Workers Scripts, D1, Workers KV Storage, Access apps and policies, and Access groups.
4. **Assistant:** create the member list and the upload store, and apply `migrations/`.
5. **Assistant:** create three Access applications, one for each address with a sign-in. Allow only the "Library members" group. Turn on Managed OAuth for the assistant connection.
6. **Assistant:** put the addresses and ids in `service/settings.json`, in the private repository only. `deploy.mjs` lists what it needs. None of them are keys.
7. **Assistant:** put the services on Cloudflare, give the library and the assistant connection the same random `LOCK_KEY` without showing it, and add the first admin to the member list.
8. **You:** sign in, open the Admin page, and choose Connect GitHub. It makes a key that opens this one repository and stores it locked, so nobody handles it. To connect a different repository later, the assistant clears the `connection` table first.
9. **You:** store two more keys: `ACCESS_API_TOKEN` on Cloudflare, which needs only Edit and Revoke for "Access: Organizations, Identity Providers, and Groups" (choose the type Secret: any other type is readable, and the next update erases it), and `CLOUDFLARE_API_TOKEN` on GitHub.
10. **Assistant:** run the "members' website" workflow.
11. **Both:** try to get in without signing in, with an email that isn't on the list, and as a removed member. All three must fail.

## If something goes wrong

- **Turn it off:** on GitHub, add a repository variable named `MEMBER_SERVICE` with the value `off`. Nothing new is added to the library until you remove it.
- **Is it working?** An admin can open the Admin page on the website. It checks saving and the sign-in list each time it is opened. Nobody else can open it.
- **Lock someone out:** remove them on the Admin page, under People. If Cloudflare's own list couldn't be updated, the Overview says so and has a button to fix it.
- **A key may have leaked:** delete it where it was made, on Cloudflare or GitHub, then make a new one.
- **"Worker exceeded resource limits":** the free plan's processing limit was reached. If it keeps happening, the paid plan removes it.
