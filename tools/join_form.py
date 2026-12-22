#!/usr/bin/env python3
"""Record a "Join the library" form (a GitHub issue) in the member list, for the maintainer to review,
and reply with where to start.

Run by .github/workflows/join-form.yml. Standard library only.

Anyone with a GitHub account can send the form, so everything in it is treated as text: it is never
run, never used as a path or a command, and is checked before it is saved. The member's username comes
from the GitHub account that sent the form, not from anything typed. Levels, topics and reviews are
never set here: maintainers set those by hand.

The entry is committed to the "new-members" branch. Nothing reaches the library until the maintainer
merges that branch.
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import claim_form  # noqa: E402
import snl  # noqa: E402
from claim_form import Refused  # noqa: E402

# Field id in .github/ISSUE_TEMPLATE/join.yml: its label, in the order the form shows them. The website's
# Get involved page writes the same headings.
FIELDS = {"name": "Name to show", "expertise": "Areas of expertise", "background": "Work or study background",
          "interests": "Topics you care about", "ways": "How you'd like to help", "setup": "How you'll work",
          "confirm": "Before you send"}
INTERESTS = {"housing": "Housing", "mobility": "Transportation and mobility", "technology": "Technology",
             "markets": "Economy and markets", "institutions": "Government and institutions"}
SETUPS = {"browser": "Just my browser", "web": "Claude Code in my browser",
          "computer": "An AI assistant on my computer", "unsure": "Not sure yet"}
BRANCH = "new-members"
SITE = "https://cwbell33.github.io/SNL-PI/"


def ticked(text):
    """The labels of the ticked boxes in a checkboxes answer."""
    return [m.group(1).strip() for m in re.finditer(r"(?m)^- \[[xX]\] (.+)$", text or "")]


def profile_of(root, fields):
    """{expertise, background, interests, ways} from the form, cleaned. Unknown boxes are ignored."""
    titles = {way["title"].lower(): way["key"] for way in snl.read_ways(root)}
    labels = {label.lower(): key for key, label in INTERESTS.items()}
    expertise = [claim_form.clean(e) for e in snl.split_list(fields.get("expertise", ""))]
    return {"expertise": [e for e in expertise if e],
            "background": claim_form.clean(fields.get("background", "")),
            "interests": [labels[t.lower()] for t in ticked(fields.get("interests")) if t.lower() in labels],
            "ways": [titles[t.lower()] for t in ticked(fields.get("ways")) if t.lower() in titles]}


def record(root, login, fields):
    """Add or update the sender in the member list. Returns {handle, status, ways, setup}. Raises Refused."""
    if not snl.GITHUB_HANDLE.fullmatch(login or ""):
        raise Refused("the GitHub username couldn't be read")
    if not ticked(fields.get("confirm")):
        raise Refused("tick the box under \"Before you send\"")
    raw = " ".join(fields.get(k, "") for k in ("name", "expertise", "background"))
    if snl.CONTACT.search(raw):
        raise Refused("the form holds an email address, phone number, link or @username. The library is "
                      "public, so please remove it")
    if snl.has_secret(raw):
        raise Refused("the form looks like it holds a password or key. Remove it")
    name = " ".join(fields.get("name", "").split())
    name = name if claim_form.NAME.fullmatch(name) else login
    people = snl.read_people_safely(root) or {}
    handle = next((h for h in people if h.lower() == login.lower()), login)
    profile = profile_of(root, fields)
    if handle in people and not any(profile.values()):
        raise Refused("you're already on the member list. Fill in at least one part of your profile to update it")
    try:
        status = snl.join(root, handle, name, profile)
    except SystemExit as why:
        raise Refused(str(why.code).rstrip(".") if str(why.code).startswith("The profile") else
                      "you couldn't be added to the member list. The maintainer will look")
    if snl.check(root):
        raise Refused("saving it would break the library's checks. The maintainer will look")
    setup = next((key for key, label in SETUPS.items() if label == fields.get("setup", "").strip()), "unsure")
    return {"handle": handle, "status": status, "ways": profile["ways"], "setup": setup}


def save(root, login, fields, issue):
    return claim_form.save_on_branch(
        root, BRANCH, lambda folder: record(folder, login, fields),
        lambda done: (f"Member: {'update' if done['status'] == 'updated' else 'add'} {done['handle']}\n\n"
                      f"Closes #{int(issue)}\n"), what="new members")


def reply_for(root, done, repo):
    """Where to start, for the ways they picked (or all of them)."""
    ways = snl.read_ways(root)
    picked = [w for w in ways if w["key"] in done["ways"]] or ways
    lines = [("Welcome! You're on the member list" if done["status"] == "added" else
              "Thanks, your profile is updated") + ", pending the maintainer's approval. You can start now.", ""]
    if done["setup"] in ("web", "computer"):
        lines += [f"**Setting up your assistant:** follow [START-HERE.md]({repo}/blob/main/START-HERE.md), "
                  f"way {'B' if done['setup'] == 'web' else 'C'}. Then ask it in plain words.", ""]
    lines.append("**Where to start**" if done["ways"] else "**Ways to help** (pick any)")
    lines.append("")
    for way in picked:
        lines.append(f"- **{way['title']}:** {way['in short']} Start: {way['start here']}. "
                     f"Starter tasks: {way['starter tasks']}. With an assistant, say {way['ask your assistant']}")
    lines += ["", f"All the ways, and your profile, are on the website's [Get involved]({SITE}join.html) page.",
              "", f"Maintainer: [review the waiting new members]({repo}/compare/main...{BRANCH}"
                  "?quick_pull=1&title=New+members)."]
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--reply", required=True, help="file to write the reply to the sender into")
    parser.add_argument("--event", default=os.environ.get("GITHUB_EVENT_PATH"), help="the GitHub event (JSON)")
    parser.add_argument("--root", default=str(snl.DEFAULT_ROOT))
    args = parser.parse_args(argv)
    event = json.loads(Path(args.event).read_text(encoding="utf-8"))
    issue, repo = event["issue"], event["repository"]["html_url"]
    root = Path(args.root).resolve()
    recorded = False
    try:
        done = save(root, issue["user"]["login"], claim_form.parse_form(issue.get("body"), FIELDS),
                    issue["number"])
        recorded = True
        reply = reply_for(root, done, repo)
    except Refused as why:
        reply = f"This couldn't be recorded yet: {why}. Edit this issue to fix it and it will try again."
    Path(args.reply).write_text(reply + "\n", encoding="utf-8")
    output = os.environ.get("GITHUB_OUTPUT")
    if output:
        with open(output, "a", encoding="utf-8") as f:
            f.write(f"recorded={'true' if recorded else 'false'}\n")
    print("recorded" if recorded else "not recorded")


if __name__ == "__main__":
    main()
