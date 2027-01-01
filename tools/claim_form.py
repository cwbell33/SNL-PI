#!/usr/bin/env python3
"""Record a "Check a claim" form (a GitHub issue) in the claims ledger, for the maintainer to review.

Run by .github/workflows/claim-check.yml. Standard library only.

Anyone with a GitHub account can send the form, so everything in it is treated as text: it is never
run, never used as a path or a command, and is checked and cleaned before it is saved. Who checked
comes from the GitHub account that sent the form, not from anything typed.

The check is committed to the "claim-checks" branch. Nothing reaches the library until the
maintainer merges that branch.
"""
import argparse
import json
import os
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import snl  # noqa: E402

# Field id in .github/ISSUE_TEMPLATE/claim-check.yml: its label, in the order the form shows them.
FIELDS = {"project": "Project", "claim": "Claim number", "claim_text": "The claim",
          "result": "What did you find?", "found": "Where you found it",
          "name": "Name to show (first time only)", "confirm": "Before you send"}
BRANCH = "claim-checks"
MAX_NOTE_CHARS, MAX_NOTE_WORDS = 400, 60
MAX_PENDING = 50  # saved checks waiting for the maintainer, so a flood of forms stops somewhere
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE = re.compile(r"(?<!\d)\(?\d{3}\)?[-. ]\d{3}[-. ]\d{4}(?!\d)")
NAME = re.compile(r"[^\W\d_][\w .'\-]{0,59}")
# Which check a claim's row shows when two people check it: a problem outranks "supported", so no later
# form can quietly clear one, and anything outranks "couldn't open it".
RANK = {"": 0, "unreachable": 1, "supported": 2, "partly": 3, "unsupported": 3}


class Refused(Exception):
    """Why a form can't be recorded. The message is shown to the sender, so it never repeats their text."""


def parse_form(body, fields=None):
    """{field id: text} from the Markdown GitHub makes of an issue form ('fields': id -> label, in order)."""
    text = str(body or "").replace("\r\n", "\n")
    found, start = [], 0
    for key, label in (fields or FIELDS).items():
        match = re.compile(r"^### " + re.escape(label) + r"[ \t]*$", re.M).search(text, start)
        if match:
            found.append((key, match.start(), match.end()))
            start = match.end()
    out = {}
    for number, (key, _, end) in enumerate(found):
        stop = found[number + 1][1] if number + 1 < len(found) else len(text)
        value = text[end:stop].strip()
        out[key] = "" if value == "_No response_" else value
    return out


def clean(text):
    """One line that can't break the ledger table, add a link or HTML, or mention anyone."""
    text = re.sub(r"[\x00-\x1f\x7f]+", " ", str(text or ""))
    text = re.sub(r"[|<>`\[\]\\*]", " ", text).replace("@", " at ")
    return " ".join(text.split())


def ledgers(root):
    """{project folder: ledger file} for every claims ledger in the library."""
    found = {}
    for pattern in ("library/*/*/reviews/", "approved/*/reviews/"):
        for path in sorted(root.glob(pattern + snl.LEDGER_FILE)):
            found[path.parent.parent.relative_to(root).as_posix()] = path
    return found


def record(root, login, fields, today=None, judge=True):
    """Write one check into its ledger (and the sender into the member list, if new).
    If someone else checked the claim first, nobody is turned away: the weightier check goes on the
    claim's row (see RANK) and the other under "Other checks".
    Returns {claim, result, project, handle, joined, second, earlier}. Raises Refused."""
    if not snl.GITHUB_HANDLE.fullmatch(login or ""):
        raise Refused("the GitHub username couldn't be read")
    if len(re.findall(r"(?m)^- \[[xX]\] ", fields.get("confirm", ""))) < 2:
        raise Refused("both boxes under \"Before you send\" need to be ticked")
    project = fields.get("project", "").strip()
    path = ledgers(root).get(project)
    if path is None:
        raise Refused("that project has no claims ledger. Start from the Check claims page on the website")
    claim = fields.get("claim", "").strip().upper()
    if not re.fullmatch(r"C\d{1,4}", claim):
        raise Refused("the claim number should look like C12")
    header, rows = snl.ledger_table(path)
    row = next((r for r in rows if r.get("id") == claim), None)
    if tuple(header) != snl.LEDGER_COLUMNS or row is None or row["_cells"] != len(snl.LEDGER_COLUMNS):
        raise Refused(f"claim {claim} isn't in that project's ledger")
    sent = " ".join(fields.get("claim_text", "").split())
    if sent and sent != " ".join(row["claim"].split()):
        raise Refused(f"claim {claim} has changed since the page you came from. Check it again from the website")
    result = fields.get("result", "").split(":")[0].strip().lower()
    if result not in snl.LEDGER_RESULTS:
        raise Refused("choose what you found")
    raw = fields.get("found", "")
    if EMAIL.search(raw) or PHONE.search(raw) or EMAIL.search(fields.get("name", "")):
        raise Refused("the form holds an email address or phone number. This library is public: remove it")
    if snl.has_secret(raw):
        raise Refused("the note looks like it holds a password or key. Remove it")
    note = clean(raw)
    if not note:
        raise Refused("say where you found it, such as the page or table")
    if len(note) > MAX_NOTE_CHARS or len(note.split()) > MAX_NOTE_WORDS:
        raise Refused("keep \"Where you found it\" short: under 60 words, quoting at most about 40")

    people = snl.read_people_safely(root) or {}
    handle = next((h for h in people if h.lower() == login.lower()), None)
    joined = handle is None
    if joined:
        handle = login
        name = " ".join(fields.get("name", "").split())
        try:
            snl.join(root, handle, name if NAME.fullmatch(name) else login)
        except SystemExit:
            raise Refused("you couldn't be added to the member list. The maintainer will look")

    new = {"claim": claim, "checked by": handle, "result": result, "note": note,
           "date": (today or date.today()).isoformat()}
    current = row["result"].lower() if row["result"].lower() in snl.LEDGER_RESULTS else ""
    someone_else = bool(current) and row["checked by"] != handle
    on_row = not someone_else or RANK[result] > RANK[current]
    others = [o for o in snl.other_checks(path) if (o["claim"], o["checked by"]) != (claim, handle)]
    text = path.read_bytes().decode("utf-8").replace("\r\n", "\n")
    if on_row:
        if someone_else:
            others.append(dict({c: row[c] for c in snl.OTHER_COLUMNS if c != "claim"}, claim=claim))
        lines = text.split("\n")
        number = next(i for i, line in enumerate(lines) if line.startswith(f"| {claim} |"))
        cells = [c.strip() for c in lines[number].strip().strip("|").split("|")]
        for column in ("checked by", "result", "note", "date"):
            cells[snl.LEDGER_COLUMNS.index(column)] = new[column]
        lines[number] = "| " + " | ".join(cells) + " |"
        text = "\n".join(lines)
    else:
        others.append(new)
    path.write_bytes(snl.set_other_checks(text, others).encode("utf-8"))
    snl.write(root / "INDEX.md", snl.index_text(root))
    if judge and snl.check(root):  # the member service judges the whole change itself
        raise Refused("saving it would break the library's checks. The maintainer will look")
    return {"claim": claim, "result": result, "project": project, "handle": handle, "joined": joined,
            "second": someone_else, "earlier": current if someone_else else ""}


def run(root, *args):
    return subprocess.run(["git", *args], cwd=str(root), capture_output=True, text=True, encoding="utf-8")


def git(root, *args):
    done = run(root, *args)
    if done.returncode:
        raise RuntimeError(f"git {args[0]} failed: {done.stderr.strip()}")
    return done.stdout.strip()


def save_on_branch(root, branch, change, message, what="checks"):
    """Make 'change' (a function of the folder, returning a result) on top of what is already waiting on
    'branch', commit it with message(result) and push. Retries if another form got there first."""
    git(root, "config", "user.name", "github-actions[bot]")
    git(root, "config", "user.email", "41898282+github-actions[bot]@users.noreply.github.com")
    for _ in range(6):
        git(root, "fetch", "-q", "--prune", "origin")
        waiting = run(root, "rev-parse", "-q", "--verify", f"refs/remotes/origin/{branch}").returncode == 0
        merged = waiting and run(root, "merge-base", "--is-ancestor", f"origin/{branch}", "origin/main").returncode == 0
        git(root, "checkout", "-q", "-f", "-B", branch, f"origin/{branch}" if waiting and not merged else "origin/main")
        if waiting and not merged:
            if run(root, "merge", "-q", "--no-edit", "origin/main").returncode:
                run(root, "merge", "--abort")
                raise Refused(f"earlier {what} are waiting for the maintainer and clash with newer changes. "
                              "Edit this form after they're merged")
            if int(git(root, "rev-list", "--count", "--no-merges", "origin/main..HEAD")) >= MAX_PENDING:
                raise Refused(f"many {what} are already waiting for the maintainer. Please try again later")
        done = change(root)
        git(root, "add", "-A")
        git(root, "commit", "-q", "--allow-empty", "-m", message(done))
        if run(root, "push", "-q", "origin", f"HEAD:refs/heads/{branch}").returncode == 0:
            return done
    raise Refused("it couldn't be saved after several tries. Edit this form to try again")


def save(root, login, fields, issue):
    """Record the check on top of the waiting ones and push."""
    return save_on_branch(
        root, BRANCH, lambda folder: record(folder, login, fields),
        lambda done: (f"Claim check: {done['claim']} {done['result']}, by {done['handle']}\n\n"
                      f"Project: {done['project']}\nCloses #{int(issue)}\n"))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--reply", required=True, help="file to write the reply to the sender into")
    parser.add_argument("--event", default=os.environ.get("GITHUB_EVENT_PATH"), help="the GitHub event (JSON)")
    parser.add_argument("--root", default=str(snl.DEFAULT_ROOT))
    args = parser.parse_args(argv)
    event = json.loads(Path(args.event).read_text(encoding="utf-8"))
    issue, repo = event["issue"], event["repository"]["html_url"]
    recorded = False
    try:
        done = save(Path(args.root).resolve(), issue["user"]["login"], parse_form(issue.get("body")), issue["number"])
        recorded = True
        second = ""
        if done["second"]:
            second = (f"Someone else checked this claim too and found it **{done['earlier']}**. Both are kept"
                      + (", and the maintainer will compare them.\n\n" if done["earlier"] != done["result"]
                         else ": a second opinion is useful.\n\n"))
        reply = (f"Thank you. Your check of claim {done['claim']} (**{done['result']}**) is saved for review. "
                 "It appears on the website once the maintainer merges it, and this closes then.\n\n"
                 + second
                 + ("You've also been added to the member list.\n\n" if done["joined"] else "")
                 + f"Maintainer: [review the waiting claim checks]({repo}/compare/main...{BRANCH}"
                   "?quick_pull=1&title=Claim+checks).")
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
