#!/usr/bin/env python3
"""Add members' waiting changes to the library, or say in plain words why one can't go in.

Run by .github/workflows/intake.yml. Standard library only. See service/README.md for the whole picture.

The member service (service/) checks who someone is, then pushes a branch "change/<id>" holding only
change.json (who, what, and with which assistant) and the new text files under files/. Uploaded files
wait at the service's side door, and are collected from there. This script takes
the waiting ones in order. For each it applies the change to the newest library, checks it, and either
saves it to main or refuses it. The outcome goes on a "result/<id>" branch, which holds nothing but
result.json, and the change branch is deleted, so refused text is not kept.

Everything in a change is treated as text: it is never run, and never used as a command. These rules
hold whatever the service sends:
  - only library/ can change, never the rules, tools, approved work or publications
  - a sign-off (who opened a source, checked a claim, cleaned or reviewed work) can't arrive inside
    edited files; a member records their own, from the website
  - nobody overwrites a version they haven't seen
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import claim_form  # noqa: E402
import snl  # noqa: E402
import website  # noqa: E402

ID = re.compile(r"[a-z0-9]{16,40}")
PLACE = re.compile(r"library/(?:" + "|".join(snl.TYPES.values()) + r")/([a-z0-9][a-z0-9-]*)/(.+)")
SHA = re.compile(r"[0-9a-f]{40}")
MAX_FILES, MAX_TOTAL = 200, 40 * 1024 * 1024
MAX_TITLE, MAX_NOTE, MAX_PROBLEMS = 100, 600, 40
KEEP_RESULTS_DAYS = 30
SECRET = re.compile(r"[A-Za-z0-9_-]{43}")
COLLECT_WAITS = (0, 5, 15, 30, 40)  # seconds; a new upload can take a minute to reach every Cloudflare location
# Addresses at these providers belong to people, not agencies.
PERSONAL_EMAIL = re.compile(r"(?i)[a-z0-9._%+-]+@(?:gmail|googlemail|yahoo|ymail|outlook|hotmail|live|msn|icloud|me|mac|"
                            r"aol|proton|protonmail|pm|comcast|gmx|fastmail|hey)\.[a-z.]{2,}")
# Sign-offs come from a person on the website, never from an assistant.
PEOPLE_ONLY = {"claim_check", "opened_source", "cleaned", "join", "set_member"}


class Refused(Exception):
    """Why a change can't go in. Each line is shown to the member."""

    def __init__(self, *problems):
        super().__init__("; ".join(problems))
        self.problems = list(problems)


# ---------- Git ----------

def run(root, *args, data=None):
    return subprocess.run(["git", *args], cwd=str(root), input=data, capture_output=True)


def git(root, *args, data=None):
    done = run(root, *args, data=data)
    if done.returncode:
        raise RuntimeError(f"git {args[0]} failed: {done.stderr.decode('utf-8', 'replace').strip()}")
    return done.stdout


def text(root, *args):
    return git(root, *args).decode("utf-8", "replace").strip()


def blob_id(data):
    """The name Git gives a file's contents, which is how a change says which version it started from."""
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


# ---------- Sign-offs ----------

def pairs(meta, keys):
    return {(key, str(meta.get(key))) for key in keys if snl.filled(meta.get(key))}


def signoffs(folder):
    """Every sign-off in a project, each with what it vouches for, so neither half can change alone."""
    found = set()
    readme = folder / "README.md"
    if readme.is_file():
        meta, body = snl.parse(readme)
        found |= {("cleaned",) + pair for pair in pairs(meta, ("human_cleaned_by",))}
        for row in snl.table_rows(snl.sections(body).get("Sources", "")):
            if len(row) == 5 and snl.filled(row[4]):
                found.add(("opened", row[1], row[2], row[4]))
    reviews = folder / "reviews"
    for path in sorted(reviews.rglob("*")) if reviews.is_dir() else []:
        if not path.is_file():
            continue
        name = path.relative_to(folder).as_posix()
        if path.name == snl.LEDGER_FILE:
            for row in snl.ledger_table(path)[1]:
                if any(snl.filled(row.get(c)) for c in ("checked by", "result", "date")):
                    found.add(("claim", name) + tuple(row.get(c, "") for c in snl.LEDGER_COLUMNS
                                                      if c not in ("where", "must check", "assistant pre-check")))
            for row in snl.other_checks(path):
                found.add(("other", name) + tuple(row.get(c, "") for c in snl.OTHER_COLUMNS))
        elif path.suffix.lower() == ".md":
            meta, body = snl.parse(path)
            found |= {("review", name) + pair for pair in pairs(meta, ("reviewer", "verdict", "date"))}
            for section in snl.sections(body).values():
                for row in snl.table_rows(section):
                    if len(row) > 1 and snl.filled(row[1]):
                        found.add(("review", name, row[0], row[1]))
    return found


SIGNOFF_WORDS = {
    "cleaned": "'human_cleaned_by' can't be filled in here. The owner confirms it on the website",
    "opened": "'Opened by' can't be filled in or kept on a source that changed. Leave it TODO; "
              "someone who opened the source records it on the website",
    "claim": "a claim's 'Checked by', 'Result' and 'Date' can't be filled in here, or kept when the claim or "
             "source changes. Leave them TODO; someone checks the claim on the website",
    "other": "'Other checks' in a claims ledger are recorded on the website, not typed in",
    "review": "a review's reviewer, verdict, date and results can't be filled in here. Leave them TODO",
}


# ---------- Uploaded files ----------

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def collect(secret):
    """An uploaded file from the service's side door. Only the setting says where that is, never the change."""
    door = os.environ.get("TRANSFER_URL", "").rstrip("/")
    if not re.match(r"https://|http://127\.0\.0\.1:", door):
        raise RuntimeError("TRANSFER_URL isn't set")
    if not isinstance(secret, str) or not SECRET.fullmatch(secret):
        raise Refused("part of the change is missing. Send it again")
    request = urllib.request.Request(f"{door}/down/{secret}", headers={"User-Agent": "member-library-checks"})
    for wait in COLLECT_WAITS:
        time.sleep(wait)
        try:
            with urllib.request.build_opener(NoRedirect).open(request, timeout=60) as response:
                content = response.read(snl.MAX_BYTES + 1)
        except urllib.error.HTTPError as error:
            print(f"side door answered {error.code}")
        except OSError as error:
            print(f"side door: {type(error).__name__}")
        else:
            if len(content) > snl.MAX_BYTES:
                raise Refused("one file is over 20 MB. Send a script that downloads the data instead")
            return content
    raise Refused("an uploaded file couldn't be collected. Upload it and send the change again")


# ---------- Applying a change ----------

def one_line(value, limit, what):
    value = " ".join(str(value or "").split())
    if len(value) > limit:
        raise Refused(f"keep the {what} under {limit} characters")
    if snl.HIDDEN.search(value) or snl.CONTACT.search(value) or snl.has_secret(value):
        raise Refused(f"the {what} holds contact details, a key or a hidden character. Remove it")
    return value


def folder_of(root, name):
    """A project's folder from its path, such as library/questions/parking, if it exists."""
    found = PLACE.fullmatch(f"{name}/README.md") if isinstance(name, str) else None
    if not found or found.group(2) != "README.md" or not (root / name / "README.md").is_file():
        raise Refused("that project isn't in the library any more")
    return root / name


def check_path(path):
    found = PLACE.fullmatch(path) if isinstance(path, str) else None
    if not found:
        raise Refused(f"{str(path)[:120]}: changes go in a project's own folder, such as "
                      "library/datasets/my-data/README.md")
    parts = path.split("/")
    for part in parts:
        problem = snl.name_problem(part)
        if not part or part.startswith(".") or problem:
            raise Refused(f"{path}: '{part}' {problem or 'is not a usable name'}")
    if "raw" in parts[3:-1]:
        raise Refused(f"{path}: raw/ is for big downloads kept off the library. Send the cleaned file")
    return "/".join(parts[:3])


def apply_files(root, member, admin, data, load):
    """Write, replace or delete files inside projects. Returns the project folders touched."""
    files = data.get("files")
    if not isinstance(files, list) or not files:
        raise Refused("nothing was changed")
    if len(files) > MAX_FILES:
        raise Refused(f"that is {len(files)} files. Send at most {MAX_FILES} at a time")
    plan, stale, total = {}, [], 0
    for item in files:
        path = item.get("path") if isinstance(item, dict) else None
        project = check_path(path)
        if path in plan:
            raise Refused(f"{path}: listed twice")
        target = root / path
        if target.is_dir() or any(parent.is_file() for parent in target.parents if root in parent.parents):
            raise Refused(f"{path}: a file and a folder can't share a name")
        current = blob_id(target.read_bytes()) if target.is_file() else None
        if item.get("base") != current:
            stale.append(path)
        content = None
        if item.get("blob") is not None or item.get("from") is not None:
            content = load(item["blob"]) if item.get("blob") is not None else collect(item["from"])
            total += len(content)
            if total > MAX_TOTAL:
                raise Refused("that is over 40 MB altogether. Send a script that downloads the data instead")
        elif current is None:
            raise Refused(f"{path}: already gone")
        elif path == f"{project}/README.md":
            raise Refused(f"{project}: a whole project can't be deleted here. Ask an admin")
        plan[path] = (project, content)
    if stale:
        raise Refused(*[f"{path}: someone changed this after you opened it. Look at the newest version, "
                        "then send yours again" for path in stale])
    projects = sorted({project for project, _ in plan.values()})
    before = {p: (signoffs(root / p), owner_of(root / p)) for p in projects}
    for path, (_, content) in plan.items():
        target = root / path
        if content is None:
            target.unlink()
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
            if target.suffix.lower() in snl.TEXT_SUFFIXES and PERSONAL_EMAIL.search(snl.decode(content)[0]):
                raise Refused(f"{path}: holds someone's personal email address. Remove it")
    for project in projects:
        old, old_owner = before[project]
        new = sorted(signoffs(root / project) - old)
        if new:
            raise Refused(*[f"{project}: {SIGNOFF_WORDS[kind]}" for kind in sorted({entry[0] for entry in new})])
        owner = owner_of(root / project)
        if owner != old_owner and not admin and member not in (old_owner, None if old_owner else owner):
            raise Refused(f"{project}: 'owner' must be you ({member})" if old_owner is None
                          else f"{project}: only {old_owner} or an admin can change the owner")
    return projects


def owner_of(folder):
    readme = folder / "README.md"
    return snl.parse(readme)[0].get("owner") if readme.is_file() else None


def apply_claim_check(root, member, data):
    try:
        claim_form.record(root, member, {
            "confirm": "- [x] opened the source\n- [x] agree", "project": str(data.get("project", "")),
            "claim": str(data.get("claim", "")), "claim_text": str(data.get("claim_text", "")),
            "result": str(data.get("result", "")), "found": str(data.get("found", ""))}, judge=False)
    except claim_form.Refused as why:
        raise Refused(str(why))


def apply_opened_source(root, member, data, today):
    """Record that this member opened one source of a project."""
    readme = folder_of(root, data.get("project")) / "README.md"
    lines = snl.read(readme).replace("\r\n", "\n").split("\n")
    wanted = " ".join(str(data.get("source", "")).split())
    start = next((i for i, line in enumerate(lines) if re.fullmatch(r"##\s+Sources\s*", line)), len(lines))
    changed = 0
    for number in range(start + 1, len(lines)):
        line = lines[number]
        if line.startswith("## "):
            break
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not line.strip().startswith("|") or len(cells) != 5 or " ".join(cells[1].split()) != wanted or not wanted:
            continue
        who = snl.handles(cells[4]) if snl.filled(cells[4]) else []
        if member not in who:
            cells[4] = ", ".join(who + [member])
            if not snl.filled(cells[3]):
                cells[3] = today.isoformat()
            lines[number] = "| " + " | ".join(cells) + " |"
            changed += 1
    if not changed:
        raise Refused("that source changed, or you already recorded opening it")
    snl.write(readme, "\n".join(lines))


def apply_cleaned(root, member, data):
    """The owner confirms they have read and cleaned the project."""
    folder = folder_of(root, data.get("project"))
    if owner_of(folder) != member:
        raise Refused("only the project's owner can confirm this")
    readme = folder / "README.md"
    done, count = re.subn(r"(?m)^human_cleaned_by:.*$", f"human_cleaned_by: {member}", snl.read(readme), count=1)
    if not count:
        raise Refused("the project has no 'human_cleaned_by' line to fill in")
    snl.write(readme, done)


def apply_join(root, member, data):
    try:
        snl.join(root, member, one_line(data.get("name") or member, 60, "name"))
    except SystemExit as why:
        raise Refused(str(why.code))


def apply_set_member(root, data):
    """An admin changes someone's level or which reviews they may do."""
    path = root / snl.PEOPLE_FILE
    everyone = json.loads(snl.read(path))
    person = next((p for p in everyone["contributors"] if p["handle"] == data.get("handle")), None)
    if person is None:
        raise Refused("that member isn't in the list")
    if data.get("level") is not None:
        if data["level"] not in [level.strip() for level in str(everyone.get("_levels", "")).split("|")]:
            raise Refused("that level doesn't exist")
        person["level"] = data["level"]
    if data.get("reviews") is not None:
        if not isinstance(data["reviews"], list) or not set(map(str, data["reviews"])) <= set(snl.REVIEW_KINDS):
            raise Refused("reviews are data, claims or both")
        person["reviews"] = [k for k in snl.REVIEW_KINDS if k in data["reviews"]]
    snl.write(path, snl.people_json(everyone))


def commit_of(root, change):
    """(commit, member) for a change already in the library, or (None, None)."""
    if not isinstance(change, str) or not ID.fullmatch(change):
        return None, None
    listed = text(root, "log", "origin/main", "--fixed-strings", f"--grep=Change: {change}",
                  "--format=%H%x1f%(trailers:key=Change,valueonly,separator=%x2C)%x1f"
                  "%(trailers:key=Member,valueonly,separator=%x2C)")
    for line in listed.splitlines():
        commit, found, member = line.split("\x1f")
        if found.strip() == change:
            return commit, member.strip()
    return None, None


def apply_undo(root, member, admin, person, data):
    """Reverse one change. 'person' is true when someone asked on the website, not through an assistant."""
    commit, owner = commit_of(root, data.get("change"))
    if commit is None:
        raise Refused("that change isn't in the library")
    if owner != member and not (admin and person):
        raise Refused("you can undo your own changes. An admin can undo someone else's, on the website")
    touched = text(root, "diff", "--name-only", f"{commit}^", commit).splitlines()
    if any(not path.startswith("library/") and path != "INDEX.md" for path in touched):
        raise Refused("that kind of change can't be undone here")
    patch = git(root, "diff", "--binary", "--full-index", commit, f"{commit}^", "--", ".", ":(exclude)INDEX.md")
    if not patch or run(root, "apply", "--index", "-", data=patch).returncode:
        raise Refused("someone has changed the same lines since, so it can't be undone in one step. "
                      "Edit the newest version instead")


def apply(root, change, load, today):
    """Make one change to the library in 'root'. Returns its commit message. Raises Refused."""
    member, action = change.get("member"), change.get("action")
    data = change.get("data") if isinstance(change.get("data"), dict) else {}
    if not isinstance(member, str) or not snl.GITHUB_HANDLE.fullmatch(member):
        raise Refused("we couldn't tell who sent this")
    people = snl.read_people(root / snl.PEOPLE_FILE)
    if action != "join" and member not in people:
        raise Refused("you aren't on the member list yet")
    admin = people.get(member, {}).get("level") == "maintainer"
    if action in PEOPLE_ONLY and change.get("via") != "website":
        raise Refused("a person has to do this on the website. An assistant can't sign off for someone")
    title = one_line(change.get("title"), MAX_TITLE, "title") or "Update the library"
    note = one_line(change.get("note"), MAX_NOTE, "note")
    tool = re.sub(r"[^A-Za-z0-9 .-]", "", str(change.get("tool") or ""))[:40].strip() or "an assistant"
    problems_before = set(snl.check(root))
    if action == "files":
        apply_files(root, member, admin, data, load)
    elif action == "claim_check":
        apply_claim_check(root, member, data)
    elif action == "opened_source":
        apply_opened_source(root, member, data, today)
    elif action == "cleaned":
        apply_cleaned(root, member, data)
    elif action == "join":
        apply_join(root, member, data)
    elif action == "undo":
        apply_undo(root, member, admin, change.get("via") == "website", data)
    elif action == "set_member":
        if not admin:
            raise Refused("only an admin can do this")
        apply_set_member(root, data)
    else:
        raise Refused("we don't know how to do that")
    snl.write(root / "INDEX.md", snl.index_text(root))
    problems = [p for p in snl.check(root) if p not in problems_before]
    if problems:
        raise Refused(*problems)
    with tempfile.TemporaryDirectory() as folder:
        try:
            website.build(root, Path(folder) / "site", members=True)
        except (Exception, SystemExit) as why:  # noqa: B014 - any failure here would stop the website updating
            print(f"website build failed: {type(why).__name__}")
            raise Refused("the website can't show this version. Nothing was changed, and an admin should look")
    made = "the website" if change.get("via") == "website" else tool
    return "\n\n".join([p for p in (title, note) if p]
                       + [f"Change: {change['id']}\nMember: {member}\nMade-with: {made}"]) + "\n"


# ---------- The queue ----------

def waiting(root):
    """Ids of the waiting changes, oldest first."""
    names = text(root, "for-each-ref", "--sort=committerdate", "--format=%(refname:strip=4)",
                 "refs/remotes/origin/change/").splitlines()
    return [name for name in names if ID.fullmatch(name)]


def read_change(root, change_id):
    """(change, function that loads one of its files)."""
    ref = f"refs/remotes/origin/change/{change_id}"

    def size(name):
        done = run(root, "cat-file", "-s", f"{ref}:{name}")
        if done.returncode:
            raise Refused("part of the change is missing. Send it again")
        return int(done.stdout)

    def load(name):
        if not isinstance(name, str) or not re.fullmatch(r"files/\d{1,4}", name):
            raise Refused("part of the change is missing. Send it again")
        if size(name) > snl.MAX_BYTES:
            raise Refused("one file is over 20 MB. Send a script that downloads the data instead")
        return git(root, "cat-file", "blob", f"{ref}:{name}")

    if size("change.json") > 256 * 1024:
        raise Refused("the change is too large to read")
    try:
        change = json.loads(git(root, "cat-file", "blob", f"{ref}:change.json").decode("utf-8"))
    except ValueError:
        raise Refused("the change couldn't be read. Send it again")
    if not isinstance(change, dict) or change.get("id") != change_id:
        raise Refused("the change couldn't be read. Send it again")
    return change, load


def finish(root, change_id, outcome):
    """Leave the outcome where the service looks for it, and remove the change itself."""
    data = (json.dumps(dict(outcome, id=change_id), ensure_ascii=False, indent=1) + "\n").encode("utf-8")
    blob = git(root, "hash-object", "-w", "--stdin", data=data).decode().strip()
    tree = git(root, "mktree", data=f"100644 blob {blob}\tresult.json\n".encode()).decode().strip()
    commit = text(root, "commit-tree", tree, "-m", f"Result of change {change_id}")
    git(root, "push", "-q", "--atomic", "origin", f"+{commit}:refs/heads/result/{change_id}",
        f":refs/heads/change/{change_id}")


def take(root, change_id, today):
    """Add one waiting change to main. Returns its outcome."""
    for _ in range(4):
        git(root, "fetch", "-q", "origin", "+refs/heads/main:refs/remotes/origin/main")
        done, _member = commit_of(root, change_id)
        if done:  # saved last time, but the outcome wasn't
            return {"ok": True, "commit": done}
        git(root, "checkout", "-q", "-f", "--detach", "origin/main")
        git(root, "clean", "-q", "-fd")
        try:
            change, load = read_change(root, change_id)
            message = apply(root, change, load, today)
            git(root, "add", "-A")
            if run(root, "diff", "--cached", "--quiet").returncode == 0:
                # Someone who was already an admin here before they joined the website: both lists now agree.
                if change["action"] == "set_member":
                    return {"ok": True, "commit": text(root, "rev-parse", "HEAD")}
                raise Refused("the library already says this, so nothing changed")
        except Refused as why:
            problems = why.problems[:MAX_PROBLEMS]
            if len(why.problems) > MAX_PROBLEMS:
                problems.append(f"and {len(why.problems) - MAX_PROBLEMS} more")
            return {"ok": False, "problems": problems}
        member = change["member"]
        git(root, "-c", "commit.gpgsign=false", "commit", "-q", f"--author={member} <{member}@members.invalid>",
            "-F", "-", data=message.encode("utf-8"))
        if run(root, "push", "-q", "origin", "HEAD:refs/heads/main").returncode == 0:
            return {"ok": True, "commit": text(root, "rev-parse", "HEAD")}
    return {"ok": False, "problems": ["the library was busy. Send it again in a few minutes"]}


def tidy(root):
    """Remove outcomes nobody collected."""
    old = text(root, "for-each-ref", "--format=%(refname:strip=3) %(committerdate:unix)", "refs/remotes/origin/result/")
    cutoff = time.time() - KEEP_RESULTS_DAYS * 86400
    names = [line.split()[0] for line in old.splitlines() if int(line.split()[1]) < cutoff]
    if names:
        git(root, "push", "-q", "origin", *[f":refs/heads/{name}" for name in names])


def process(root, today=None):
    """Take every waiting change in turn. Returns {id: outcome}."""
    root, outcomes = Path(root).resolve(), {}
    git(root, "config", "user.name", "SNL member service")
    git(root, "config", "user.email", "service@members.invalid")
    git(root, "fetch", "-q", "--prune", "origin", "+refs/heads/change/*:refs/remotes/origin/change/*",
        "+refs/heads/result/*:refs/remotes/origin/result/*")
    for change_id in waiting(root):
        try:
            outcome = take(root, change_id, today or date.today())
        except Exception as why:  # noqa: BLE001 - one broken change must not hold up the rest
            print(f"{change_id}: {type(why).__name__}: {why}")
            outcome = {"ok": False, "fault": True,
                       "problems": ["something went wrong on our side, and nothing was changed. Tell an admin"]}
        finish(root, change_id, outcome)
        outcomes[change_id] = outcome
        print(f"{change_id}: {'added' if outcome['ok'] else 'refused'}")
    tidy(root)
    return outcomes


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", default=str(snl.DEFAULT_ROOT))
    args = parser.parse_args(argv)
    if not os.environ.get("GITHUB_ACTIONS"):  # it discards unsaved work in the folder it runs in
        sys.exit("This runs on GitHub, in its own copy of the library. Nothing was changed.")
    outcomes = process(args.root)
    print(f"{len(outcomes)} change(s) handled")
    if os.environ.get("GITHUB_OUTPUT"):  # tells the workflow whether the website needs updating
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.write(f"added={str(any(outcome['ok'] for outcome in outcomes.values())).lower()}\n")
    if any(outcome.get("fault") for outcome in outcomes.values()):
        sys.exit(1)  # so GitHub tells the admins


if __name__ == "__main__":
    main()
