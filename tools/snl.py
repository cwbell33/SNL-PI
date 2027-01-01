#!/usr/bin/env python3
"""Institute repository tool. Standard library only (Python 3.8+).

  python tools/snl.py doctor             check your setup, with plain fixes
  python tools/snl.py join --handle GITHUB_USERNAME --name "Your Name" [--expertise ... --ways ...]
  python tools/snl.py new <type> <slug> --owner HANDLE --priority KEY
  python tools/snl.py check              validate every contribution and every file
  python tools/snl.py search WORDS...    look for existing work first
  python tools/snl.py queue              open questions, most urgent first
  python tools/snl.py index              rebuild INDEX.md
  python tools/snl.py site               build the browsable website into site/
  python tools/snl.py serve              run the website on this computer; it rebuilds as you save
  python tools/snl.py review PATH data|claims   start a data or claims review of a contribution
  python tools/snl.py promote PATH       move internal work into promotion review
  python tools/snl.py publish SLUG --editor HANDLE
  python tools/snl.py claims PATH        start or extend a claims ledger (--sample: draw the review sample)
  python tools/snl.py sync-skills        copy .claude/skills to .agents/skills

This tool never runs contributors' scripts. A person reviews and reruns them.
"""
import argparse
import json
import math
import os
import random
import re
import shutil
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path

DEFAULT_ROOT = Path(__file__).resolve().parent.parent
TYPES = {"question": "questions", "dataset": "datasets", "analysis": "analysis",
         "visualization": "visualizations", "map": "maps"}
PRIORITIES = ("housing", "mobility", "technology", "markets", "institutions")
# Browsing topics for the site and INDEX.md, in display order. Separate from mission priorities.
TOPICS = {"housing": "Housing", "transportation": "Transportation",
          "public-safety": "Public safety & justice", "technology": "Technology",
          "economy": "Economy & markets", "government": "Government & institutions", "other": "Other"}
PRIORITY_TOPIC = {"housing": "housing", "mobility": "transportation", "technology": "technology",
                  "markets": "economy", "institutions": "government"}
LEVELS = {"city": "City", "county": "County", "regional": "Regional & transit agencies",
          "state": "State", "federal": "Federal"}
YES, NO = ("yes", "true"), ("no", "false")
QUEUES = ("urgent", "upcoming", "foundational")
TENETS = ("source", "reproducible", "ownership", "evidence", "uncertainty",
          "established-research", "actionable", "plain", "correctable")
FIELDS = {
    "question": ("queue",),
    "dataset": ("license", "retrieved", "data_dictionary", "cleaning_script"),
    "analysis": ("kind",),
    "visualization": ("data_file", "script", "units", "data_date"),
    "map": ("layers", "data_year", "boundaries", "projection", "script"),
}
FILE_FIELDS = ("data_dictionary", "cleaning_script", "data_file", "script", "code")
SECTIONS = {
    "question": ("Scope", "Local relevance", "Existing work", "Evidence that would answer it"),
    "dataset": ("Summary",),
    "analysis": ("Finding", "Limitations"),
    "visualization": ("What it shows",),
    "map": ("What it shows",),
}
METHOD_SECTIONS = ("Question and decision", "Mission priority", "Datasets", "Steps to reproduce",
                   "Framework and local fit", "Sensitivity and limitations",
                   "Strongest counterargument", "AI use and human verification")
PUBLIC_SECTIONS = ("Recommendation", "Mission goal", "Evidence", "Strongest counterargument",
                   "Limits", "Corrections")
MAX_BYTES = 20 * 1024 * 1024
# Large data (see CONTRIBUTING.md): notes that never block, before GitHub's own limits bite
# (100 MB a file; under 1 GB a repository is comfortable).
LARGE_FILE_BYTES = 5 * 1024 * 1024
REPO_NOTE_BYTES = 500 * 1024 * 1024

# Unfinished text: TODO or FIXME anywhere, or a value that is only a placeholder.
PLACEHOLDER = re.compile(r"TODO|FIXME|(?i:\btodo\b|lorem ipsum)")
PLACEHOLDER_ONLY = {"tbd", "tbc", "tba", "xxx", "?", "??", "???", "...", "\u2026", "-", "--", "\u2014"}
# A TODO marks a known gap. In library work a gap does not block merging: it becomes a review tag
# shown in INDEX.md and on the website. Blank or careless values ('tbd', '?') still fail.
# Approved work and publications allow no gaps.
TODO_MARK = re.compile(r"TODO")
REVIEW_TAGS = {"unchecked": "Owner hasn't checked", "unopened": "Sources not opened",
               "unverified": "Claims not checked", "todo": "Has TODOs", "checked": "Checked by owner",
               "data-reviewed": "Data reviewed", "claims-reviewed": "Claims reviewed",
               "data-returned": "Data review asked for changes",
               "claims-returned": "Claims review asked for changes"}
GOOD_TAGS = {"checked", "data-reviewed", "claims-reviewed"}
# Data and claims are reviewed separately, by members marked as data or claims reviewers in
# governance/contributors.json, who did not write the work. A review is reviews/data.md or
# reviews/claims.md in the contribution's folder.
REVIEW_KINDS = ("data", "claims")
REVIEWS_FOR = {"data": {"dataset", "analysis", "visualization", "map"},
               "claims": {"question", "analysis", "visualization", "map"}}
REVIEW_CHECKS = {"data": ("matches-source", "reruns", "dictionary", "terms", "no-personal-data", "size"),
                 "claims": ("sourced", "supported", "numbers", "uncertainty", "counterevidence", "plain")}
# Claims ledger (reviews/claims-ledger.md): one row per factual claim, which any member may check
# against its source. "Must check" rows (key claims, and a random sample drawn when the claims review
# starts) must all be supported before a claims review can pass. An AI assistant may fill the
# "Assistant pre-check" column, never "Checked by", "Result" or "Date".
LEDGER_FILE = "claims-ledger.md"
LEDGER_COLUMNS = ("id", "claim", "where", "source", "page, table or field", "must check",
                  "assistant pre-check", "checked by", "result", "note", "date")
LEDGER_RESULTS = ("supported", "partly", "unsupported", "unreachable")
LEDGER_MUST = ("key", "sample")
# Second opinions and earlier checks, under "## Other checks" in the same file.
OTHER_COLUMNS = ("claim", "checked by", "result", "note", "date")
STRICT_KEYS = ("title", "owner", "priority", "status")
SOURCE_COLUMNS = ("claim", "source", "page/table/field", "retrieved", "opened by")

# Secrets: known key formats, and passwords or keys written into code as quoted text.
SECRETS = re.compile(
    r"\bsk-[A-Za-z0-9_\-]{20,}"                       # OpenAI, Anthropic
    r"|\b[sr]k_live_[A-Za-z0-9]{16,}"                 # Stripe
    r"|\bgh[pousr]_[A-Za-z0-9]{30,}|\bgithub_pat_[A-Za-z0-9_]{40,}"
    r"|\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"                 # AWS
    r"|\bAIza[0-9A-Za-z_\-]{35}"                      # Google
    r"|\bxox[abposr]-[A-Za-z0-9-]{10,}"               # Slack
    r"|-----BEGIN [A-Z ]*PRIVATE KEY-----")
ASSIGNED_SECRET = re.compile(r"""(?i)(?:password|passwd|pwd|secret|token|api_?key)["']?\s*(?:=|:|<-)\s*"""
                             r"""["']([^"'\s]{8,})["']""")
FAKE_SECRET = re.compile(r"(?i)todo|your|example|sample|dummy|xxx|changeme|replace|placeholder|[<{$]")
SECRET_SUFFIXES = (".pem", ".key", ".p12", ".pfx", ".ppk", ".jks", ".keystore", ".env")
SECRET_NAMES = {".env", "id_rsa", "id_dsa", "id_ecdsa", "id_ed25519", "credentials.json",
                ".netrc", "_netrc", ".pgpass"}
ENV_EXAMPLES = {".env.example", ".env.sample", ".env.template"}

# Files the checker cannot look inside, or that the rules keep out.
BLOCKED = {}
for _s in (".pdf",):
    BLOCKED[_s] = "PDFs are not stored here (paywall risk); link to the source in '## Sources' instead"
for _s in (".xlsx", ".xls", ".xlsm", ".xlsb", ".ods"):
    BLOCKED[_s] = "spreadsheets cannot be checked for personal data; save the data as CSV"
for _s in (".zip", ".7z", ".rar", ".gz", ".tgz", ".tar", ".bz2", ".xz"):
    BLOCKED[_s] = "archives cannot be checked; commit the files themselves or a fetch script"
for _s in (".sqlite", ".sqlite3", ".db", ".accdb", ".mdb"):
    BLOCKED[_s] = "database files cannot be checked; export the tables as CSV"
TEXT_SUFFIXES = {".md", ".csv", ".tsv", ".txt", ".json", ".geojson", ".py", ".r", ".rmd", ".qmd",
                 ".ipynb", ".yml", ".yaml", ".sql", ".html", ".svg"}

# Personal data columns. Bare "name" and "address" are allowed: neighborhood names and
# permit or parcel addresses are normal in housing data.
PERSONAL_EXACT = {"dob", "ssn", "fname", "lname", "mname", "phone", "telephone", "cellphone"}
PERSONAL_PARTS = ("voterid", "voterregistrationnumber", "birthdate", "dateofbirth", "birthyear",
                  "birthday", "email", "phonenumber", "phoneno", "firstname", "lastname", "fullname",
                  "middlename", "givenname", "surname", "homeaddress", "mailingaddress",
                  "residenceaddress", "residentialaddress", "socialsecurity", "driverslicense",
                  "driverlicense",
                  # names of private individuals common in public-records data (governance/data-policy.md)
                  "ownername", "taxpayer", "applicantname", "contactname", "tenantname", "landlordname",
                  "plaintiff", "defendant", "complainant", "victimname", "suspectname", "respondentname")

# Invisible characters that don't belong in text and can break the website or hide something.
HIDDEN = re.compile(r"[\x00-\x08\x0b\x0e-\x1f\x7f]")

# Names Windows cannot check out. Members use Windows, Mac and Linux.
WINDOWS_RESERVED = {"con", "prn", "aux", "nul"} | {f"{d}{i}" for d in ("com", "lpt") for i in range(1, 10)}
BAD_NAME_CHARS = re.compile(r'[<>:"\\|?*\x00-\x1f]')


def decode(data):
    """Return (text, is_utf16). UTF-16 is what Windows PowerShell 5.1 and Excel 'Unicode Text' write."""
    if data[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return data.decode("utf-16", errors="replace"), True
    sample = data[:4000]
    quarter = len(sample) // 4
    if quarter and sample.count(0) > quarter:
        odd, even = sample[1::2].count(0), sample[0::2].count(0)
        if odd > quarter and even * 8 < odd:
            return data.decode("utf-16-le", errors="replace"), True
        if even > quarter and odd * 8 < even:
            return data.decode("utf-16-be", errors="replace"), True
    return data.decode("utf-8-sig", errors="replace"), False


def read(path):
    return decode(path.read_bytes())[0]


def parse(path):
    """Return (front matter dict, body). Front matter is flat 'key: value' lines."""
    text = read(path).replace("\r\n", "\n")
    match = re.match(r"---\n(.*?)\n---\n?(.*)", text, re.S)
    if not match:
        return {}, text
    meta = {}
    for line in match.group(1).split("\n"):
        if ":" not in line or line.lstrip().startswith("#"):
            continue
        key, value = line.split(":", 1)
        value = value.strip()
        if value.startswith("[") and value.endswith("]"):
            meta[key.strip()] = [v.strip().strip("\"'") for v in value[1:-1].split(",") if v.strip()]
        else:
            meta[key.strip()] = value.strip("\"'")
    return meta, match.group(2)


def as_list(value):
    """A front matter value as a list: 'bo' and '[bo]' both mean one name."""
    if isinstance(value, list):
        return value
    return [value] if value else []


def filled(value):
    if isinstance(value, list):
        return bool(value) and all(filled(v) for v in value)
    text = str(value or "").strip()
    return bool(text) and not PLACEHOLDER.search(text) and text.lower() not in PLACEHOLDER_ONLY


def marked_todo(value):
    """True for an unfinished value that says TODO: a known gap, not a careless blank."""
    text = " ".join(value) if isinstance(value, list) else str(value or "")
    return not filled(value) and bool(TODO_MARK.search(text))


class Gaps:
    """Where known gaps go. With a list, library gaps are kept as (tag, message) review items;
    without one, or for approved work, they are problems like any other."""

    def __init__(self, errors, items=None, lenient=True):
        self.errors, self.items, self.lenient = errors, items, lenient and items is not None

    def add(self, tag, message):
        if self.lenient:
            self.items.append((tag, message))
        else:
            self.errors.append(message)


def iso_date(value):
    """Return the date for a strict YYYY-MM-DD value, else None."""
    text = str(value or "").strip()
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", text):
        return None
    try:
        return date.fromisoformat(text)
    except ValueError:
        return None


def past_date_problem(value):
    found = iso_date(value)
    if found is None:
        return "must be a date written YYYY-MM-DD"
    if found > date.today() + timedelta(days=1):
        return "is in the future"
    return None


def sections(body):
    found, name = {}, None
    for line in re.sub(r"<!--.*?-->", "", body, flags=re.S).split("\n"):
        heading = re.match(r"##\s+(.*)", line)
        if heading:
            name = heading.group(1).strip()
            found[name] = []
        elif name:
            found[name].append(line)
    return {k: "\n".join(v).strip() for k, v in found.items()}


def table_rows(text):
    rows = [[c.strip() for c in line.strip().strip("|").split("|")]
            for line in text.split("\n") if line.strip().startswith("|")]
    return [r for r in rows[2:] if any(r)]


def need_sections(body, names, where, errors, gaps=None):
    found = sections(body)
    for name in names:
        text = found.get(name, "")
        if filled(text):
            continue
        if gaps is not None and marked_todo(text):
            gaps.add("todo", f"{where}: section '## {name}' has a TODO")
        else:
            errors.append(f"{where}: section '## {name}' is missing or unfinished")


def handles(cell):
    return [h.strip().lstrip("@") for h in re.split(r"[,;&/]|\s+and\s+", cell) if h.strip()]


def need_sources(body, where, errors, people, gaps=None):
    rows = table_rows(sections(body).get("Sources", ""))
    if not rows:
        errors.append(f"{where}: '## Sources' needs at least one row")
    for number, row in enumerate(rows, 1):
        known = gaps is not None and len(row) == 5 and \
            all(filled(c) or marked_todo(c) for c in row)
        if len(row) != 5 or not (known or all(filled(c) for c in row)):
            errors.append(f"{where}: source row {number} needs all 5 columns "
                          "(claim, source, page/table/field, retrieved, opened by)")
            continue
        todo = [column for column, cell in zip(SOURCE_COLUMNS, row) if not filled(cell)]
        if "opened by" in todo:
            others = [c for c in todo if c not in ("opened by", "retrieved")]
            gaps.add("unopened", f"{where}: source row {number}: no member has opened it yet")
            if others:
                gaps.add("todo", f"{where}: source row {number}: {', '.join(others)} TODO")
        elif todo:
            gaps.add("todo", f"{where}: source row {number}: {', '.join(todo)} TODO")
        problem = past_date_problem(row[3]) if filled(row[3]) else None
        if problem:
            errors.append(f"{where}: source row {number}: retrieved '{row[3]}' {problem}")
        strangers = [h for h in handles(row[4]) if h not in people] \
            if people is not None and filled(row[4]) else []
        if strangers:
            errors.append(f"{where}: source row {number}: 'Opened by' must be the handle of a registered "
                          f"member who opened it, not '{', '.join(strangers)}'")


PEOPLE_FILE = Path("governance") / "contributors.json"
# The repository is public: a member entry holds only these. Contact details stay off it.
# The profile keys are optional and written by the member: what they know and how they'd like to help.
PROFILE_KEYS = ("expertise", "background", "interests", "ways")
MEMBER_KEYS = {"handle", "name", "level", "topics", "reviews"} | set(PROFILE_KEYS)
MAX_EXPERTISE, EXPERTISE_CHARS, BACKGROUND_CHARS = 6, 40, 200
CONTACT = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"   # email
                     r"|(?<!\d)\(?\d{3}\)?[-. ]\d{3}[-. ]\d{4}(?!\d)"     # phone
                     r"|https?://|www\.|@\w")                             # links and mentions
WAYS_FILE = "GET-INVOLVED.md"
WAY_MARK = re.compile(r"<!--\s*way:\s*([a-z][a-z-]*)\s*-->")
WAY_FIELDS = ("in short", "good for", "time", "you need", "start here", "ask your assistant", "starter tasks")


def read_ways(root):
    """The ways to help in GET-INVOLVED.md, in order: [{key, title, <field>: text, steps}].
    Fields are the bold-labelled lines under each way; steps is the rest, as Markdown."""
    path = Path(root) / WAYS_FILE
    if not path.is_file():
        return []
    found = []
    for part in re.split(r"(?m)^## ", read(path).replace("\r\n", "\n"))[1:]:
        title, _, body = part.partition("\n")
        mark = WAY_MARK.search(body)
        if not mark:
            continue
        way = {"key": mark.group(1), "title": title.strip()}
        rest = []
        for line in WAY_MARK.sub("", body).strip().split("\n"):
            field = re.match(r"\*\*([^*]+):\*\*\s*(.*)$", line)
            if field and field.group(1).lower() in WAY_FIELDS:
                way[field.group(1).lower()] = field.group(2).strip()
            else:
                rest.append(line)
        way["steps"] = "\n".join(rest).strip()
        found.append(way)
    return found


def way_problems(root):
    problems, keys = [], set()
    for way in read_ways(root):
        missing = [f for f in WAY_FIELDS if not way.get(f)]
        if missing:
            problems.append(f"{WAYS_FILE}: '{way['title']}' is missing {', '.join(missing)}")
        if way["key"] in keys:
            problems.append(f"{WAYS_FILE}: the way '{way['key']}' appears twice")
        keys.add(way["key"])
    return problems


def profile_problems(person, way_keys):
    """Why a member's profile can't be published, in plain words. Empty if it's fine."""
    problems = []
    expertise = person.get("expertise", [])
    if not isinstance(expertise, list) or not all(isinstance(e, str) and e.strip() for e in expertise):
        problems.append("expertise must be a list of short phrases")
        expertise = []
    if len(expertise) > MAX_EXPERTISE or any(len(e) > EXPERTISE_CHARS for e in expertise):
        problems.append(f"expertise is at most {MAX_EXPERTISE} phrases of {EXPERTISE_CHARS} characters")
    background = person.get("background", "")
    if not isinstance(background, str) or len(background) > BACKGROUND_CHARS or "\n" in background:
        problems.append(f"background is one line of at most {BACKGROUND_CHARS} characters")
        background = ""
    if any(CONTACT.search(text) for text in expertise + [background, str(person.get("name", ""))]):
        problems.append("the profile holds an email, phone number, link or username. The library is public, "
                        "so contact details and links stay off it")
    interests = person.get("interests", [])
    if not isinstance(interests, list) or any(i not in PRIORITIES for i in interests):
        problems.append(f"interests must be some of {', '.join(PRIORITIES)}")
    ways = person.get("ways", [])
    if not isinstance(ways, list) or (way_keys and any(w not in way_keys for w in ways)):
        problems.append(f"ways must be some of {', '.join(sorted(way_keys))} (see {WAYS_FILE})")
    return problems


def read_people_safely(root):
    """This tree's members, or None if the file cannot be read (load_people explains why)."""
    try:
        return read_people(root / PEOPLE_FILE)
    except (OSError, ValueError, KeyError, TypeError):
        return None


def read_people(path):
    return {p["handle"]: p for p in json.loads(read(path))["contributors"]}


def people_problem(exc):
    """A plain explanation of why contributors.json could not be read."""
    if isinstance(exc, json.JSONDecodeError):
        return (f"has a typo on line {exc.lineno}, column {exc.colno} ({exc.msg}). Usual causes: a "
                "missing or extra comma, or a missing quote. 'python tools/snl.py join' avoids this")
    if isinstance(exc, OSError):
        return f"cannot be opened ({exc.strerror or exc})"
    return "is missing the 'contributors' list, or an entry has no 'handle'"


def load_people(root, errors, trusted=None):
    """Members from this tree, or None if the file cannot be read. With 'trusted' (the base
    branch's file), levels and topics come from there, and people new in this change count as
    plain members until it is merged."""
    try:
        people = read_people(root / PEOPLE_FILE)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        errors.append(f"governance/contributors.json: {people_problem(exc)}")
        return None
    if trusted is None:
        return people
    try:
        base = read_people(Path(trusted))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        errors.append(f"trusted contributors file: {people_problem(exc)}")
        return None
    return {handle: base.get(handle) or dict(person, level="member", topics=[], reviews=[])
            for handle, person in people.items()}


def in_folder(folder, name):
    """True if 'name' is a file inside 'folder', spelled exactly as on disk (Linux is case-sensitive)."""
    cur = folder
    for part in name.split("/"):
        if part in ("", ".", "..") or not cur.is_dir() or part not in os.listdir(str(cur)):
            return False
        cur = cur / part
    return cur.is_file() and not cur.is_symlink()


def repo_files(root):
    """Relative paths of every file that is, or could be, committed. Falls back to every file."""
    try:
        out = subprocess.run(["git", "-C", str(root), "ls-files", "-z", "--cached", "--others",
                              "--exclude-standard"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                             check=True, timeout=120).stdout
        return sorted({n for n in out.decode("utf-8", "replace").split("\0") if n})
    except (OSError, subprocess.SubprocessError):
        pass
    found = []
    for folder, dirs, files in os.walk(str(root)):
        dirs[:] = [d for d in dirs if d != ".git"]
        base = Path(folder)
        for name in dirs + files:
            path = base / name
            if name in files or path.is_symlink():
                found.append(path.relative_to(root).as_posix())
    return sorted(found)


def megabytes(size):
    return f"{size / (1024 * 1024):.0f} MB"


def history_bytes(root):
    """Size of the Git history on disk (what GitHub stores), or 0 if Git is unavailable."""
    try:
        out = subprocess.run(["git", "-C", str(root), "count-objects", "-v"], stdout=subprocess.PIPE,
                             stderr=subprocess.DEVNULL, check=True, timeout=60).stdout.decode()
    except (OSError, subprocess.SubprocessError):
        return 0
    found = dict(line.split(": ", 1) for line in out.splitlines() if ": " in line)
    return sum(int(found.get(key, 0)) for key in ("size", "size-pack")) * 1024


def size_notes(root, files=None):
    """Large-data notes. They never block; they say when to move data out of Git."""
    notes, total = [], 0
    for rel in repo_files(root) if files is None else files:
        path = root / rel
        if path.is_file() and not path.is_symlink():
            size = path.stat().st_size
            total += size
            if LARGE_FILE_BYTES < size <= MAX_BYTES:
                notes.append(f"{rel}: {megabytes(size)}. Git keeps every version, so each update adds "
                             "this much again. If it will change often, commit a summary and let the "
                             "fetch script get the rest")
    largest = max(total, history_bytes(root))
    if largest > REPO_NOTE_BYTES:
        notes.append(f"Repository: about {megabytes(largest)}. Time to move big files out of Git "
                     "(see 'Large data' in CONTRIBUTING.md)")
    return notes


def name_problem(part):
    if BAD_NAME_CHARS.search(part):
        return "has a character Windows cannot use"
    if part.endswith((".", " ")):
        return "ends with a dot or space, which Windows cannot keep"
    if part.split(".")[0].strip().lower() in WINDOWS_RESERVED:
        return "is a reserved name on Windows"
    return None


def check_names(paths, errors):
    seen, reported = {}, set()
    for rel in paths:
        parts = rel.split("/")
        for part in parts:
            problem = name_problem(part)
            if problem:
                errors.append(f"{rel}: '{part}' {problem}; rename it")
                break
        for i in range(1, len(parts) + 1):
            prefix = "/".join(parts[:i])
            first = seen.setdefault(prefix.lower(), prefix)
            if first != prefix and prefix.lower() not in reported:
                reported.add(prefix.lower())
                errors.append(f"{prefix}: differs from '{first}' only in capitals; Windows and Mac "
                              "treat them as one file")


def secret_file(name):
    low = name.lower()
    if low in ENV_EXAMPLES:
        return False
    return low in SECRET_NAMES or low.startswith(".env.") or low.endswith(SECRET_SUFFIXES)


def has_secret(text):
    if SECRETS.search(text):
        return True
    return any(not FAKE_SECRET.search(m.group(1)) for m in ASSIGNED_SECRET.finditer(text))


def personal(header):
    low = header.lower()
    compact = re.sub(r"[^a-z0-9]", "", low)
    tokens = set(re.split(r"[^a-z0-9]+", low))
    return (compact in PERSONAL_EXACT or bool(tokens & {"dob", "ssn", "fname", "lname"})
            or any(part in compact for part in PERSONAL_PARTS))


def personal_columns(text):
    """Look at the first few lines, so a title line above the header does not hide it."""
    lines = [line for line in text.splitlines() if line.strip()][:5]
    cells = {c.strip().strip("\"'").strip() for line in lines for c in re.split(r"[,;\t|]", line)}
    return sorted(c for c in cells if c and personal(c))


def scan_file(root, rel, errors):
    path = root / rel
    if path.is_symlink():
        errors.append(f"{rel}: links are not allowed")
        return
    if not path.is_file():
        return
    suffix = path.suffix.lower()
    if secret_file(path.name):
        errors.append(f"{rel}: secret-style files are not allowed")
    if suffix in BLOCKED:
        errors.append(f"{rel}: {BLOCKED[suffix]}")
    if path.stat().st_size > MAX_BYTES:
        errors.append(f"{rel}: over 20 MB; commit a fetch script and a link instead "
                      "(see 'Large data' in CONTRIBUTING.md)")
        return
    text, utf16 = decode(path.read_bytes())
    if utf16 and suffix in TEXT_SUFFIXES:
        errors.append(f"{rel}: saved as UTF-16; save it as UTF-8")
    elif suffix in TEXT_SUFFIXES and HIDDEN.search(text):
        line = text.count("\n", 0, HIDDEN.search(text).start()) + 1
        errors.append(f"{rel}: line {line} has a hidden character that isn't text; delete it and type the line again")
    if has_secret(text):
        errors.append(f"{rel}: looks like it contains a key or password")
    if suffix in (".csv", ".tsv") or (suffix == ".txt" and "\t" in text[:2000]):
        bad = personal_columns(text)
        if bad:
            errors.append(f"{rel}: possible personal data columns: {', '.join(bad)} "
                          "(rename a column if it is not about individual people)")


def check_entry(root, folder, stage, people, errors, items=None):
    """Problems go to 'errors'. Known gaps (TODOs, missing sign-offs) in library work go to 'items'
    as (tag, message) when a list is given; otherwise they are problems too."""
    where = folder.relative_to(root).as_posix()
    gaps = Gaps(errors, items, lenient=stage == "internal")
    readme = folder / "README.md"
    if not readme.is_file():
        errors.append(f"{where}: missing README.md")
        return
    meta, body = parse(readme)
    kind = meta.get("type")
    if kind not in TYPES:
        errors.append(f"{where}: type must be one of {', '.join(TYPES)}")
        return

    def need(key, problem, tag="todo"):
        value = meta.get(key)
        if filled(value):
            return
        if key not in STRICT_KEYS and marked_todo(value):
            gaps.add(tag, f"{where}: '{key}' is TODO")
        elif marked_todo(value):
            errors.append(f"{where}: '{key}' can't be TODO: give it a real value")
        else:
            errors.append(f"{where}: {problem}")

    for key in ("title", "owner", "human_cleaned_by", "priority", "status") + FIELDS[kind]:
        need(key, f"'{key}' is missing or unfinished",
             "unchecked" if key == "human_cleaned_by" else "todo")
    if meta.get("status") != stage:
        errors.append(f"{where}: status must be '{stage}' in this folder")
    check_browsing(meta, where, errors)
    if meta.get("priority") not in PRIORITIES:
        errors.append(f"{where}: priority must be one of {', '.join(PRIORITIES)}")
    owner = meta.get("owner")
    if people is not None and owner not in people:
        errors.append(f"{where}: owner '{owner}' is not in governance/contributors.json "
                      "(new members run 'python tools/snl.py join' once)")
    if filled(meta.get("human_cleaned_by")) and meta.get("human_cleaned_by") != owner:
        errors.append(f"{where}: human_cleaned_by must be the owner, who has read and cleaned it")
    required = list(SECTIONS[kind])
    if kind == "question":
        if meta.get("queue") not in QUEUES:
            errors.append(f"{where}: queue must be one of {', '.join(QUEUES)}")
        if meta.get("queue") in ("urgent", "upcoming"):
            for key in ("deciding_body", "next_date"):
                need(key, f"'{key}' is required for {meta['queue']} questions")
        if meta.get("queue") == "urgent":
            need("bill", "urgent questions need the bill or ordinance in 'bill'")
        if filled(meta.get("next_date")) and iso_date(meta["next_date"]) is None:
            errors.append(f"{where}: next_date must be YYYY-MM-DD")
    if kind == "dataset" and filled(meta.get("retrieved")):
        problem = past_date_problem(meta["retrieved"])
        if problem:
            errors.append(f"{where}: retrieved '{meta['retrieved']}' {problem}")
    if kind == "analysis":
        if meta.get("kind") not in ("applied", "descriptive"):
            errors.append(f"{where}: kind must be 'applied' or 'descriptive'")
        if meta.get("kind") == "applied":
            for key in ("framework", "framework_source"):
                need(key, f"applied analysis needs '{key}' (peer reviewed)")
            required.append("Local fit")
        need("code", "'code' must list the files that rerun the calculations")
    for key in FILE_FIELDS:
        values = meta.get(key)
        if not filled(values):
            continue
        for name in as_list(values):
            if "\\" in name:
                errors.append(f"{where}: '{key}' uses backslashes in '{name}'; write it with / "
                              "(for example scripts/clean.py)")
            elif not in_folder(folder, name):
                errors.append(f"{where}: '{key}' points to '{name}', which is not a file in this folder "
                              "(the name must match exactly, including capitals)")
    need_sections(body, required, where, errors, gaps)
    need_sources(body, where, errors, people, gaps)
    ledger = check_ledger(root, folder, meta, people, errors, gaps)
    reviews = check_reviews(root, folder, meta, people, errors, gaps, ledger)
    if stage == "approved":
        check_promotion(root, folder, meta, people, errors, reviews)
    return reviews


def sample_size(count):
    """How many non-key claims a claims review samples: 20%, and at least 5 (or all, if fewer)."""
    return max(min(5, count), math.ceil(0.2 * count)) if count else 0


def ledger_table(path):
    """(header, rows) of the '## Claims' table in a claims ledger; rows are dicts by column name."""
    lines = [line for line in sections(parse(path)[1]).get("Claims", "").split("\n")
             if line.strip().startswith("|")]
    if not lines:
        return [], []
    split = lambda line: [c.strip() for c in line.strip().strip("|").split("|")]
    header = [c.lower() for c in split(lines[0])]
    rows = [split(line) for line in lines[2:] if any(split(line))]
    return header, [{**dict(zip(LEDGER_COLUMNS, r)), "_cells": len(r)} for r in rows]


def other_checks(path):
    """Rows of a ledger's '## Other checks' table: second opinions and earlier checks of a claim."""
    rows = table_rows(sections(parse(path)[1]).get("Other checks", ""))
    return [{**dict(zip(OTHER_COLUMNS, r)), "_cells": len(r)} for r in rows]


def set_other_checks(text, rows):
    """The ledger text with its '## Other checks' section rewritten, kept above '## Sample'."""
    nl = "\n"
    text = re.sub(r"\n## Other checks\n.*?(?=\n## |\Z)", "", text, flags=re.S)
    if not rows:
        return text
    table = ["| Claim | Checked by | Result | Note | Date |", "| --- | --- | --- | --- | --- |"]
    table += ["| " + " | ".join(r.get(c, "") for c in OTHER_COLUMNS) + " |" for r in rows]
    block = nl + "## Other checks" + nl + nl + nl.join(table) + nl
    before, marker, after = text.partition(nl + "## Sample")
    return before.rstrip(nl) + nl + block + marker + after


def ledger_stats(rows):
    """Counts for the website and INDEX: all claims, those checked, and the must-check ones."""
    checked = [r for r in rows if r.get("result", "").lower() in LEDGER_RESULTS]
    must = [r for r in rows if r.get("must check", "").lower() in LEDGER_MUST]
    return {"claims": len(rows), "checked": len(checked), "must": len(must),
            "must_checked": sum(r.get("result", "").lower() in LEDGER_RESULTS for r in must),
            "must_supported": sum(r.get("result", "").lower() == "supported" for r in must),
            "key": sum(r.get("must check", "").lower() == "key" for r in rows),
            "sample": sum(r.get("must check", "").lower() == "sample" for r in rows)}


def check_ledger(root, folder, meta, people, errors, gaps):
    """reviews/claims-ledger.md, if there is one. Returns its stats, or None."""
    path = folder / "reviews" / LEDGER_FILE
    if not path.is_file():
        return None
    name = path.relative_to(root).as_posix()
    if meta.get("type") not in REVIEWS_FOR["claims"]:
        errors.append(f"{name}: a {meta.get('type')} has no claims review, so no claims ledger")
        return None
    header, rows = ledger_table(path)
    if tuple(header) != LEDGER_COLUMNS:
        errors.append(f"{name}: the '## Claims' table needs these columns: "
                      + ", ".join(c.capitalize() for c in LEDGER_COLUMNS))
        return None
    seen = set()
    for row in rows:
        rid = row.get("id", "")
        label = f"{name}: claim {rid or '(no ID)'}"
        if row["_cells"] != len(LEDGER_COLUMNS):
            errors.append(f"{label}: needs {len(LEDGER_COLUMNS)} cells, has {row['_cells']}")
            continue
        if not re.fullmatch(r"C\d+", rid) or rid in seen:
            errors.append(f"{label}: IDs are C1, C2 and so on, each used once")
        seen.add(rid)
        for column in ("claim", "where", "source"):
            if not filled(row[column]):
                if marked_todo(row[column]):
                    gaps.add("todo", f"{label}: '{column}' is TODO")
                else:
                    errors.append(f"{label}: '{column}' is missing")
        must = row["must check"].lower()
        if must and must not in LEDGER_MUST:
            errors.append(f"{label}: 'Must check' is key, sample or left empty")
        result, who, when = row["result"].lower(), row["checked by"], row["date"]
        if not filled(result):
            if filled(who) or filled(when):
                errors.append(f"{label}: has 'Checked by' or 'Date' but no result")
            continue
        if result not in LEDGER_RESULTS:
            errors.append(f"{label}: result must be one of {', '.join(LEDGER_RESULTS)}")
            continue
        strangers = [h for h in handles(who) if people is not None and h not in people]
        if not filled(who) or strangers:
            errors.append(f"{label}: 'Checked by' must be the handle of the registered member who opened "
                          "the source and checked it")
        problem = past_date_problem(when)
        if problem:
            errors.append(f"{label}: date '{when}' {problem}")
        if result != "supported":
            gaps.add("todo", f"{label} was found {result}: fix the text or the source, then check it again")
    for other in other_checks(path):
        label = f"{name}: other check of {other.get('claim') or '(no claim)'}"
        if other["_cells"] != len(OTHER_COLUMNS) or other["claim"] not in seen:
            errors.append(f"{label}: needs a claim number from the table above and all {len(OTHER_COLUMNS)} cells")
            continue
        if other["result"].lower() not in LEDGER_RESULTS:
            errors.append(f"{label}: result must be one of {', '.join(LEDGER_RESULTS)}")
        who = handles(other["checked by"])
        if not who or (people is not None and any(h not in people for h in who)):
            errors.append(f"{label}: 'Checked by' must be the handle of a registered member")
        problem = past_date_problem(other["date"])
        if problem:
            errors.append(f"{label}: date '{other['date']}' {problem}")
    stats = ledger_stats(rows)
    left = stats["must"] - stats["must_checked"]
    if left:
        gaps.add("unverified", f"{name}: {left} of {stats['must']} must-check claim(s) not checked yet "
                               "(any member can check one)")
    elif not stats["key"]:
        gaps.add("todo", f"{name}: no claim is marked key yet (mark the claims in the bottom line or key "
                         "numbers)")
    return stats


def ledger_problems(stats):
    """Why a claims review can't pass yet, or [] when the ledger allows it."""
    if stats is None:
        return [f"there is no reviews/{LEDGER_FILE} (start it with 'python tools/snl.py claims <folder>')"]
    found = []
    if not stats["key"]:
        found.append("no claim is marked key")
    if stats["sample"] < sample_size(stats["claims"] - stats["key"]):
        found.append("the random sample hasn't been drawn (python tools/snl.py claims <folder> --sample)")
    if stats["must_supported"] < stats["must"]:
        found.append(f"{stats['must'] - stats['must_supported']} must-check claim(s) are not checked and "
                     "supported")
    return found


def check_reviews(root, folder, meta, people, errors, gaps, ledger=None):
    """Data and claims reviews (reviews/data.md, reviews/claims.md). Returns {kind: (reviewer, verdict,
    date)} for finished ones. An unfinished review is a known gap, like any TODO. A claims review can
    pass only when the claims ledger's must-check claims are all supported."""
    found, kind = {}, meta.get("type")
    authors = {meta.get("owner")} | set(as_list(meta.get("contributors")))
    for role in REVIEW_KINDS:
        path = folder / "reviews" / f"{role}.md"
        if not path.is_file():
            continue
        name = path.relative_to(root).as_posix()
        if kind not in REVIEWS_FOR[role]:
            errors.append(f"{name}: a {kind} has no {role} review"
                          + (" (review the datasets it uses instead)" if role == "data" else ""))
            continue
        review, body = parse(path)
        rows = {r[0]: r[1].lower() for r in table_rows(sections(body).get("Checks", "")) if len(r) > 1}
        if review.get("role") != role:
            errors.append(f"{name}: role must be '{role}'")
            continue
        if not all(filled(review.get(k)) for k in ("reviewer", "verdict", "date")) or \
                not all(filled(rows.get(c)) for c in REVIEW_CHECKS[role]):
            gaps.add("todo", f"{name}: the {role} review is not finished")
            continue
        reviewer, verdict = review["reviewer"], review["verdict"].lower()
        person = (people or {}).get(reviewer)
        if people is not None and (person is None or role not in person.get("reviews", [])):
            errors.append(f"{name}: '{reviewer}' is not a registered {role} reviewer ('reviews' in "
                          "governance/contributors.json)")
            continue
        if reviewer in authors:
            errors.append(f"{name}: the reviewer must not have written the work")
            continue
        problem = past_date_problem(review["date"])
        failed = [c for c in REVIEW_CHECKS[role] if rows.get(c) not in ("pass", "n/a")]
        if verdict not in ("pass", "return"):
            errors.append(f"{name}: verdict must be pass or return")
        elif problem:
            errors.append(f"{name}: date '{review['date']}' {problem}")
        elif verdict == "pass" and failed:
            errors.append(f"{name}: verdict is pass, but these checks did not pass: {', '.join(failed)}")
        elif verdict == "pass" and role == "claims" and ledger_problems(ledger):
            errors.append(f"{name}: verdict is pass, but the claims ledger isn't finished: "
                          + "; ".join(ledger_problems(ledger)))
        else:
            found[role] = (reviewer, verdict, review["date"])
    return found


def check_browsing(meta, where, errors):
    """Optional fields for the website and INDEX.md. Empty means 'not set'."""
    for key, allowed in (("topic", TOPICS), ("level", LEVELS)):
        value = meta.get(key)
        if value and value not in allowed:
            errors.append(f"{where}: {key} must be one of {', '.join(allowed)} (or left empty)")
    pinned = str(meta.get("pinned") or "").lower()
    if pinned and pinned not in YES + NO:
        errors.append(f"{where}: pinned must be yes or no")


def browsing(root, stage, meta):
    """Topic, level and pinned for an entry. Publications borrow them from their approved source."""
    if stage == "public":
        source = root / str(meta.get("source", "")) / "README.md"
        base = parse(source)[0] if re.fullmatch(r"approved/[a-z0-9-]+", str(meta.get("source", ""))) \
            and source.is_file() else {}
        meta = dict(base, **{k: v for k, v in meta.items() if v})
    topic = meta.get("topic") if meta.get("topic") in TOPICS else \
        PRIORITY_TOPIC.get(meta.get("priority"), "other")
    level = meta.get("level") if meta.get("level") in LEVELS else ""
    pinned = str(meta.get("pinned") or "").lower() in YES or \
        (meta.get("type") == "question" and meta.get("queue") == "urgent")
    return topic, level, pinned


def check_promotion(root, folder, meta, people, errors, reviews=None):
    where = folder.relative_to(root).as_posix()
    kind, reviews = meta.get("type"), reviews or {}
    if kind in REVIEWS_FOR["data"] and reviews.get("data", ("", ""))[1] != "pass":
        errors.append(f"{where}: needs a passing data review (reviews/data.md) by a data reviewer "
                      "who did not write it")
    if kind == "question":
        missing = [d for d in as_list(meta.get("datasets")) if not dataset_reviewed(root, d, people)]
        if missing:
            errors.append(f"{where}: the datasets it uses need a passing data review first: "
                          f"{', '.join(missing)}")
    method = folder / "methodology.md"
    if method.is_file():
        need_sections(parse(method)[1], METHOD_SECTIONS, f"{where}/methodology.md", errors)
    else:
        errors.append(f"{where}: missing methodology.md")
    if not filled(meta.get("datasets")):
        errors.append(f"{where}: 'datasets' must list the data used (paths or URLs)")
    if people is None:
        return  # reviewers cannot be judged until contributors.json is fixed
    authors ={meta.get("owner")} | set(as_list(meta.get("contributors")))
    passed = {}
    for path in sorted((folder / "reviews").glob("*.md")):
        if path.stem in REVIEW_KINDS:
            continue  # data and claims reviews are checked by check_reviews
        review, body = parse(path)
        name = path.relative_to(root).as_posix()
        reviewer, role = review.get("reviewer"), review.get("role")
        person = people.get(reviewer)
        if person is None or reviewer in authors:
            errors.append(f"{name}: reviewer must be a registered member who did not write the work")
            continue
        rows = {r[0]: r[1].lower() for r in table_rows(sections(body).get("Tenets", "")) if len(r) > 1}
        failed = [t for t in TENETS if rows.get(t) != "pass"]
        if review.get("verdict") != "pass" or failed:
            errors.append(f"{name}: not passed (open tenets: {', '.join(failed) or 'none, verdict not pass'})")
            continue
        level = person.get("level")
        in_topic = meta.get("priority") in person.get("topics", [])
        if role == "subject" and level in ("domain-reviewer", "editor", "maintainer") and in_topic:
            passed["subject"] = reviewer
        elif role == "skeptic" and level in ("trusted", "domain-reviewer", "editor", "maintainer"):
            passed["skeptic"] = reviewer
        else:
            errors.append(f"{name}: {reviewer} lacks the level or topic to review as '{role}'")
    if set(passed) != {"subject", "skeptic"} or passed["subject"] == passed["skeptic"]:
        errors.append(f"{where}: needs passing reviews from a subject reviewer and a different skeptic")


def dataset_reviewed(root, entry, people):
    """For a question's 'datasets' list: True if the entry is not a dataset in this repository (a
    URL or outside source), or if it is one and has a passing data review."""
    path = str(entry).strip().rstrip("/")
    if not re.fullmatch(r"(library/datasets|approved)/[a-z0-9-]+", path):
        return True
    folder = root / path
    if not (folder / "README.md").is_file():
        return False
    meta = parse(folder / "README.md")[0]
    if meta.get("type") != "dataset":
        return True
    problems = []
    found = check_reviews(root, folder, meta, people, problems, Gaps(problems, None, lenient=False))
    return not problems and found.get("data", ("", ""))[1] == "pass"


def check_publication(root, folder, people, errors):
    where = folder.relative_to(root).as_posix()
    readme = folder / "README.md"
    if not readme.is_file():
        errors.append(f"{where}: missing README.md")
        return
    meta, body = parse(readme)
    for key in ("title", "source", "editor", "release_approved_by", "contributors", "version"):
        if not filled(meta.get(key)):
            errors.append(f"{where}: '{key}' is missing or unfinished")
    if meta.get("status") != "public":
        errors.append(f"{where}: status must be 'public'")
    check_browsing(meta, where, errors)
    source = str(meta.get("source", ""))
    if not re.fullmatch(r"approved/[a-z0-9-]+", source) or not (root / source / "README.md").is_file():
        errors.append(f"{where}: source must be an existing approved/<slug>")
        author = None
    else:
        author = parse(root / source / "README.md")[0].get("owner")
    for key in ("editor", "release_approved_by"):
        person = (people or {}).get(meta.get(key), {})
        if people is not None and person.get("level") not in ("editor", "maintainer"):
            errors.append(f"{where}: '{key}' must be a registered editor or maintainer")
    if author and meta.get("editor") == author:
        errors.append(f"{where}: the editor must be someone other than the main author")
    need_sections(body, PUBLIC_SECTIONS, where, errors)
    need_sources(body, where, errors, people)


def entries(root):
    """Yield (stage, folder) for every contribution."""
    for kind in TYPES.values():
        base = root / "library" / kind
        for folder in sorted(base.iterdir()) if base.is_dir() else []:
            if folder.is_dir():
                yield "internal", folder
    for stage, name in (("approved", "approved"), ("public", "publications")):
        base = root / name
        for folder in sorted(base.iterdir()) if base.is_dir() else []:
            if folder.is_dir():
                yield stage, folder


def only_restored_data(root, folder, files):
    """True if a folder holds a raw/ folder and nothing that could be committed. Restoring the big
    inputs, or switching branches, leaves such folders behind for work on other branches."""
    inside = folder.relative_to(root).as_posix() + "/"
    return (folder / "raw").is_dir() and not any(name.startswith(inside) for name in files)


def skill_files(root, top):
    base = root / top / "skills"
    return {p.relative_to(base).as_posix(): read(p).replace("\r\n", "\n")
            for p in base.rglob("*") if p.is_file()}


def summary(root):
    for stage, folder in entries(root):
        readme = folder / "README.md"
        if readme.is_file():
            yield stage, folder.relative_to(root).as_posix(), parse(readme)


STAGE_LABELS = {"internal": "Library", "approved": "Approved", "public": "Public brief"}


def catalog(root):
    """One dict per contribution with what the index and website show."""
    items = []
    for stage, where, (meta, body) in summary(root):
        topic, level, pinned = browsing(root, stage, meta)
        gaps, broken, reviews = review_items(root, stage, where)
        items.append({"stage": stage, "path": where, "meta": meta, "body": body,
                      "type": "publication" if stage == "public" else meta.get("type", ""),
                      "title": meta.get("title") if filled(meta.get("title")) else where.split("/")[-1],
                      "topic": topic, "level": level, "pinned": pinned,
                      "next_date": meta.get("next_date") if iso_date(meta.get("next_date")) else "",
                      "gaps": [message.partition(": ")[2] for _, message in gaps],
                      "gap_tags": [tag for tag, _ in gaps],
                      "reviews": reviews,
                      "claims": ledger_summary(root / where),
                      "review": review_tags(stage, gaps, broken, reviews)})
    return items


def ledger_summary(folder):
    """Claims ledger counts for a contribution folder, or None when it has no ledger."""
    path = folder / "reviews" / LEDGER_FILE
    if not path.is_file():
        return None
    header, rows = ledger_table(path)
    return ledger_stats(rows) if tuple(header) == LEDGER_COLUMNS else None


def review_items(root, stage, where):
    """(known gaps as (tag, message), whether it fails checks, finished data and claims reviews)."""
    if stage == "public":
        return [], False, {}
    items, problems = [], []
    reviews = check_entry(root, root / where, stage, read_people_safely(root), problems, items) or {}
    return items, bool(problems), reviews


def review_tags(stage, gaps, broken=False, reviews=None):
    """Tag keys for an entry, in REVIEW_TAGS order. Library work shows its gaps, or "checked" when
    there are none; work that fails checks is never shown as checked. Data and claims reviews add
    their own tags at any stage."""
    found = set()
    if stage == "internal":
        found = {tag for tag, _ in gaps} or (set() if broken else {"checked"})
    for role, (_, verdict, _) in (reviews or {}).items():
        found.add(f"{role}-reviewed" if verdict == "pass" else f"{role}-returned")
    return [tag for tag in REVIEW_TAGS if tag in found]


def md_cell(text):
    return str(text).replace("|", "/").replace("[", "(").replace("]", ")").replace("\n", " ")


def index_text(root):
    """INDEX.md: pinned work, then every topic in order. GitHub shows it as a clickable directory."""
    items = catalog(root)
    lines = ["# Index", "",
             "Generated by `python tools/snl.py index`. Read this before opening files. "
             "For the full website, run `python tools/snl.py site`.", ""]

    def table(rows, last):
        if not rows:
            return ["Nothing yet.", ""]
        out = ["| Title | Type | Stage | Level | " + last + " | Review |",
               "| --- | --- | --- | --- | --- | --- |"]
        for item in sorted(rows, key=lambda i: (i["next_date"] or "9999", i["title"].lower(), i["path"])):
            extra = item["next_date"] if last == "Next date" else TOPICS[item["topic"]]
            review = ", ".join(REVIEW_TAGS[t] for t in item["review"])
            out.append(f"| [{md_cell(item['title'])}]({item['path']}/) | {item['type']} | "
                       f"{STAGE_LABELS[item['stage']]} | {LEVELS.get(item['level'], '-')} | {extra or '-'} | "
                       f"{review or '-'} |")
        return out + [""]

    lines += ["## Pinned", ""] + table([i for i in items if i["pinned"]], "Next date")
    for key, label in TOPICS.items():
        rows = [i for i in items if i["topic"] == key]
        lines += [f"## {label} ({len(rows)})", ""] + table(rows, "Topic")
    return "\n".join(lines).rstrip("\n") + "\n"


def check(root, trusted_people=None, gaps=None):
    """Problems that block merging. Known gaps in library work are collected in 'gaps' if given,
    as (tag, message) pairs; they never block."""
    errors = []
    gaps = [] if gaps is None else gaps
    people = load_people(root, errors, trusted_people)
    way_keys = {way["key"] for way in read_ways(root)}
    for handle, person in (read_people_safely(root) or {}).items():
        extra = sorted(set(person) - MEMBER_KEYS)
        if extra:
            errors.append(f"governance/contributors.json: '{handle}' has {', '.join(extra)}. The repository is "
                          f"public, so entries hold only {', '.join(sorted(MEMBER_KEYS))}")
        wrong = [r for r in as_list(person.get("reviews")) if r not in REVIEW_KINDS]
        if wrong:
            errors.append(f"governance/contributors.json: '{handle}' reviews must be data and/or claims, "
                          f"not {', '.join(map(str, wrong))}")
        for problem in profile_problems(person, way_keys):
            errors.append(f"governance/contributors.json: '{handle}': {problem}")
    errors.extend(way_problems(root))
    check_codeowners(root, people, errors)
    files = repo_files(root)
    for stage, folder in entries(root):
        if folder.is_symlink():
            errors.append(f"{folder.name}: links are not allowed")
        elif only_restored_data(root, folder, files):
            continue
        elif stage == "public":
            check_publication(root, folder, people, errors)
        else:
            check_entry(root, folder, stage, people, errors, gaps)
    for top in ("library", "library/questions", "library/datasets", "library/analysis",
                "library/visualizations", "library/maps", "approved", "publications"):
        base = root / top
        for path in base.iterdir() if base.is_dir() else []:
            if path.is_file() and path.name != ".gitkeep":
                errors.append(f"{path.relative_to(root).as_posix()}: put work in its own folder")
    library = root / "library"
    for path in library.iterdir() if library.is_dir() else []:
        if path.is_dir() and path.name not in TYPES.values():
            errors.append(f"library/{path.name}: unknown folder; use one of {', '.join(TYPES.values())}")
    if skill_files(root, ".claude") != skill_files(root, ".agents"):
        errors.append(".agents/skills: differs from .claude/skills; run 'python tools/snl.py sync-skills'")
    check_names(files, errors)
    for rel in files:
        scan_file(root, rel, errors)
    index = root / "INDEX.md"
    if not index.is_file() or read(index).replace("\r\n", "\n") != index_text(root):
        errors.append("INDEX.md: out of date; run 'python tools/snl.py index'")
    return errors


# Who may approve each part of the library on GitHub (.github/CODEOWNERS), by review kind.
OWNED_PATHS = {"/library/datasets/": ("data",), "/library/questions/": ("claims",),
               "/library/analysis/": REVIEW_KINDS, "/library/visualizations/": REVIEW_KINDS,
               "/library/maps/": REVIEW_KINDS, "/INDEX.md": REVIEW_KINDS}


def check_codeowners(root, people, errors):
    """Code owners of library paths must be registered reviewers of the matching kind, so GitHub
    approvals follow the data and claims split. Teams (@org/name) are not checked."""
    path = root / ".github" / "CODEOWNERS"
    if people is None or not path.is_file():
        return
    for line in read(path).splitlines():
        parts = line.split("#", 1)[0].split()
        roles = OWNED_PATHS.get(parts[0]) if parts else None
        for owner in parts[1:] if roles else []:
            handle = owner.lstrip("@")
            if "/" in handle:
                continue
            if not set(roles) & set(as_list((people.get(handle) or {}).get("reviews"))):
                errors.append(f".github/CODEOWNERS: {owner} approves {parts[0]} but is not a "
                              f"{' or '.join(roles)} reviewer in governance/contributors.json")


def group_key(where):
    """The contribution folder a problem belongs to, so problems print together."""
    parts = where.split("/")
    if parts[0] == "library" and len(parts) >= 3 and parts[1] in TYPES.values():
        return "/".join(parts[:3])
    if parts[0] in ("approved", "publications") and len(parts) >= 2:
        return "/".join(parts[:2])
    return where


def grouped(messages):
    """{contribution folder: [messages]} for 'where: message' lines."""
    groups = {}
    for text in messages:
        where, _, message = text.partition(": ")
        key = group_key(where)
        detail = where[len(key):].lstrip("/")
        groups.setdefault(key, []).append(f"{detail}: {message}" if detail else message)
    return groups


def report(errors, gaps=()):
    """Problems grouped by contribution folder, in plain lines, then open review items."""
    lines = []
    if errors:
        groups = grouped(errors)
        for key, messages in groups.items():
            lines.append(f"{key}: {len(messages)} thing(s) to fix")
            lines.extend(f"  - {m}" for m in messages)
        lines.append("")
        lines.append(f"{len(errors)} problem(s) in {len(groups)} place(s).")
        if any("unfinished" in e for e in errors):
            lines.append("'Missing or unfinished' means it is blank or a placeholder. Write TODO for a "
                         "known gap: it is then tagged for review instead of blocking.")
    else:
        lines.append("All checks passed.")
    if gaps:
        groups = grouped(message for _, message in gaps)
        lines += ["", "Not yet reviewed (shown as tags in INDEX.md and on the website; "
                      "these do not block merging):"]
        for key, messages in groups.items():
            lines.append(f"{key}: {len(messages)} open item(s)")
            lines.extend(f"  - {m}" for m in messages)
    return lines


def slug_ok(slug):
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug):
        sys.exit("slug must be lowercase words joined by hyphens")
    if slug in WINDOWS_RESERVED:
        sys.exit(f"'{slug}' is a reserved name on Windows; choose another")
    # Only contribution folders count; a Git branch with the same name is fine.
    places = [DEFAULT_ROOT / "library" / kind for kind in TYPES.values()]
    for place in places + [DEFAULT_ROOT / "approved", DEFAULT_ROOT / "publications"]:
        if (place / slug).exists():
            sys.exit(f"'{slug}' already exists in {(place / slug).relative_to(DEFAULT_ROOT).as_posix()}")


def template(name, values):
    text = read(DEFAULT_ROOT / "templates" / f"{name}.md")
    for key, value in values.items():
        text = text.replace("{{" + key + "}}", value)
    return text


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))


def write_index():
    write(DEFAULT_ROOT / "INDEX.md", index_text(DEFAULT_ROOT))


def cmd_new(args):
    slug_ok(args.slug)
    folder = DEFAULT_ROOT / "library" / TYPES[args.type] / args.slug
    text = template(args.type, {"owner": args.owner, "priority": args.priority})
    if args.title:
        title = " ".join(args.title.split())
        text = re.sub(r"(?m)^title: TODO$", lambda _: f"title: {title}", text, count=1)
    write(folder / "README.md", text)
    write_index()
    print(f"Created {folder.relative_to(DEFAULT_ROOT).as_posix()}/README.md")
    if not args.title:
        print("Give it a title first: 'title' is the one field that can't stay TODO.")
    print("Next: replace each TODO with real material, then run 'python tools/snl.py check'.")


def cmd_promote(args):
    source = Path(args.path).resolve()
    if (DEFAULT_ROOT / "library") not in source.parents or not (source / "README.md").is_file():
        sys.exit("give a contribution folder under library/")
    target = DEFAULT_ROOT / "approved" / source.name
    if target.exists():
        sys.exit(f"{target.name} is already in approved/")
    problems = []
    check_entry(DEFAULT_ROOT, source, "internal", load_people(DEFAULT_ROOT, problems), problems)
    if problems:
        sys.exit("Finish these first: promotion needs every TODO filled and the owner's and sources' "
                 "sign-offs.\n" + "\n".join(report(problems)))
    shutil.move(str(source), str(target))
    text = read(target / "README.md").replace("status: internal", "status: approved", 1)
    if "\ndatasets:" not in text:
        text = text.replace("status: approved", "status: approved\ndatasets: [TODO]\ncontributors: []", 1)
    write(target / "README.md", text)
    write(target / "methodology.md", template("methodology", {}))
    for role in ("subject", "skeptic"):
        write(target / "reviews" / f"{role}.md", template("review", {"role": role}))
    kind = parse(target / "README.md")[0].get("type")
    if kind in REVIEWS_FOR["data"] and not (target / "reviews" / "data.md").is_file():
        write(target / "reviews" / "data.md", template("data-review", {}))
    write_index()
    print(f"Moved to approved/{target.name}. It will fail checks until the methodology "
          "and both reviews are complete. Open it as a pull request.")


def cmd_review(args):
    """Start a data or claims review: copy the template into the folder for the reviewer to fill in."""
    folder = Path(args.path).resolve()
    places = [DEFAULT_ROOT / "library", DEFAULT_ROOT / "approved"]
    if not any(p in folder.parents for p in places) or not (folder / "README.md").is_file():
        sys.exit("give a contribution folder under library/ or approved/")
    kind = parse(folder / "README.md")[0].get("type")
    if kind not in REVIEWS_FOR[args.kind]:
        sys.exit(f"a {kind} has no {args.kind} review"
                 + ("; review the datasets it uses instead" if args.kind == "data" else ""))
    target = folder / "reviews" / f"{args.kind}.md"
    if target.exists():
        sys.exit(f"{target.relative_to(DEFAULT_ROOT).as_posix()} already exists; edit it")
    write(target, template(f"{args.kind}-review", {}))
    print(f"Created {target.relative_to(DEFAULT_ROOT).as_posix()}. The reviewer fills it in: their handle, "
          "each check, the verdict and the date. The reviewer must be a registered "
          f"{args.kind} reviewer who did not write the work.")
    if args.kind == "claims":
        added, drawn = build_ledger(folder, sample=True)
        print(f"Claims ledger: added {added} claim(s) from '## Sources' and drew {drawn} at random to check. "
              f"The review can pass when every 'key' and 'sample' claim in reviews/{LEDGER_FILE} is supported.")


def ledger_cell(text):
    return re.sub(r"\s+", " ", str(text)).replace("|", "/").strip()


def build_ledger(folder, sample=False, rng=None):
    """Create or extend reviews/claims-ledger.md from the folder's '## Sources' rows, keeping every
    existing row as it is. With sample=True, draw the random sample of non-key claims the claims review
    needs, if it hasn't been drawn. Returns (rows added, rows sampled)."""
    path = folder / "reviews" / LEDGER_FILE
    text = read(path) if path.is_file() else template("claims-ledger", {})
    _, rows = ledger_table(path) if path.is_file() else ([], [])
    known = {ledger_cell(r.get("claim", "")).lower() for r in rows}
    number = max([int(r["id"][1:]) for r in rows if re.fullmatch(r"C\d+", r.get("id", ""))] or [0])
    added, previous = 0, ""
    body = parse(folder / "README.md")[1]
    for index, source in enumerate(table_rows(sections(body).get("Sources", "")), 1):
        if len(source) != 5:
            continue
        # "Same paper" or "Same table" refers to the row above; spell it out, since ledger rows stand alone.
        if re.match(r"(?i)same\b", source[1].strip()) and previous:
            source = [source[0], previous, *source[2:]]
        previous = source[1]
        if ledger_cell(source[0]).lower() in known or not filled(source[0]):
            continue
        number += 1
        added += 1
        rows.append({"id": f"C{number}", "claim": ledger_cell(source[0]), "where": f"README.md, Sources row {index}",
                     "source": ledger_cell(source[1]), "page, table or field": ledger_cell(source[2]),
                     "must check": "", "assistant pre-check": "", "checked by": "TODO", "result": "TODO",
                     "note": "", "date": "TODO"})
    drawn = []
    if sample:
        others = [r for r in rows if r.get("must check", "").lower() != "key"]
        need = sample_size(len(others)) - sum(r.get("must check", "").lower() == "sample" for r in others)
        pool = [r for r in others if not r.get("must check", "").strip()]
        drawn = (rng or random.SystemRandom()).sample(pool, min(max(need, 0), len(pool)))
        for r in drawn:
            r["must check"] = "sample"
    header = "| " + " | ".join(c[0].upper() + c[1:] if c != "id" else "ID" for c in LEDGER_COLUMNS) + " |"
    table = [header, "| " + " | ".join("---" for _ in LEDGER_COLUMNS) + " |"]
    table += ["| " + " | ".join(r.get(c, "") for c in LEDGER_COLUMNS) + " |" for r in rows]
    before, _, rest = text.partition("## Claims")
    nl = "\n"
    after = rest[rest.index(nl + "## ", 1):] if (nl + "## ") in rest[1:] else nl
    if drawn:
        ids = ", ".join(r["id"] for r in sorted(drawn, key=lambda r: int(r["id"][1:])))
        line = f"Drawn at random on {date.today().isoformat()} by snl.py: {ids}."
        after = after.replace("No sample drawn yet.", "").rstrip(nl)
        if "## Sample" not in after:
            after += nl + nl + "## Sample"
        after += nl + nl + line + nl
    write(path, before + "## Claims" + nl + nl + nl.join(table) + nl + after)
    return added, len(drawn)


def cmd_claims(args):
    """Start or extend a claims ledger, and draw the claims review's random sample."""
    folder = Path(args.path).resolve()
    places = [DEFAULT_ROOT / "library", DEFAULT_ROOT / "approved"]
    if not any(p in folder.parents for p in places) or not (folder / "README.md").is_file():
        sys.exit("give a contribution folder under library/ or approved/")
    kind = parse(folder / "README.md")[0].get("type")
    if kind not in REVIEWS_FOR["claims"]:
        sys.exit(f"a {kind} has no claims review, so no claims ledger")
    added, drawn = build_ledger(folder, sample=args.sample)
    name = (folder / "reviews" / LEDGER_FILE).relative_to(DEFAULT_ROOT).as_posix()
    print(f"{name}: added {added} claim(s) from '## Sources'" + (f"; drew {drawn} for the sample" if args.sample
                                                                   else "") + ".")
    print("Mark the claims in the bottom line or key numbers as 'key', and add rows for claims in other "
          "files. Any member can then check a claim: open the source, and fill in 'Checked by', 'Result' "
          "and 'Date'.")


def cmd_publish(args):
    if not re.fullmatch(r"[a-z0-9-]+", args.slug) or not (DEFAULT_ROOT / "approved" / args.slug).is_dir():
        sys.exit("no such folder in approved/")
    target = DEFAULT_ROOT / "publications" / args.slug / "README.md"
    if target.exists():
        sys.exit("already drafted")
    write(target, template("publication", {"slug": args.slug, "editor": args.editor}))
    write_index()
    print(f"Drafted publications/{args.slug}/README.md")


def cmd_search(args):
    words = [w.lower() for w in args.words]
    hits = []
    for stage, where, (meta, body) in summary(DEFAULT_ROOT):
        text = (where + " " + str(meta) + " " + body).lower()
        score = sum(w in text for w in words)
        if score:
            hits.append((-score, where, stage, meta.get("title", "")))
    for _, where, stage, title in sorted(hits):
        print(f"{where}  [{stage}]  {title}")
    if not hits:
        print("No existing work matched. Try other words before starting.")


def cmd_queue(_):
    items = [(QUEUES.index(m["queue"]), m["next_date"] if iso_date(m.get("next_date")) else "9999", where, m)
             for _, where, (m, _) in summary(DEFAULT_ROOT)
             if m.get("type") == "question" and m.get("queue") in QUEUES]
    for rank, when, where, meta in sorted(items, key=lambda i: i[:3]):
        print(f"{QUEUES[rank]:<13}{'-' if when == '9999' else when:<12}{meta.get('title', '')}  ({where})")
    if not items:
        print("The queue is empty.")


def cmd_index(_):
    write_index()
    print("Wrote INDEX.md")


def cmd_sync(_):
    for name, text in skill_files(DEFAULT_ROOT, ".claude").items():
        write(DEFAULT_ROOT / ".agents" / "skills" / name, text)
    print("Copied .claude/skills to .agents/skills")
    extra = set(skill_files(DEFAULT_ROOT, ".agents")) - set(skill_files(DEFAULT_ROOT, ".claude"))
    if extra:
        print("Remove by hand, no longer in .claude/skills:", ", ".join(sorted(extra)))


GITHUB_HANDLE = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9]|-(?=[A-Za-z0-9])){0,38}")


def people_json(data):
    """contributors.json with one member per line, so additions are easy to review."""
    lines = ["{"]
    for key, value in data.items():
        if key != "contributors":
            lines.append(f"  {json.dumps(key)}: {json.dumps(value, ensure_ascii=False)},")
    rows = ",\n".join("    " + json.dumps(p, ensure_ascii=False) for p in data.get("contributors", []))
    lines += ['  "contributors": [', rows, "  ]", "}"]
    return "\n".join(lines) + "\n"


def split_list(text):
    """'a; b, c' -> ['a', 'b', 'c']; a list is cleaned as it is."""
    parts = text if isinstance(text, list) else re.split(r"[;,\n]", str(text or ""))
    return [" ".join(str(p).split()) for p in parts if str(p).strip()]


def join(root, handle, name, profile=None):
    """Add a new member at the 'member' level, or, given a profile, update an existing member's name and
    profile. Maintainers change levels, topics and reviews by hand. Returns 'added' or 'updated'.
    The repository is public: only the GitHub username, the chosen name and the member's own profile
    (expertise, background, interests, ways) are stored."""
    if not GITHUB_HANDLE.fullmatch(handle):
        sys.exit("--handle must be your GitHub username: letters, numbers and single hyphens")
    if not name.strip():
        sys.exit("--name cannot be empty")
    path = root / PEOPLE_FILE
    try:
        data = json.loads(read(path))
        people = data["contributors"]
    except (OSError, ValueError, KeyError, TypeError) as exc:
        sys.exit(f"governance/contributors.json {people_problem(exc)}. Ask a maintainer to fix it first.")
    profile = {k: v for k, v in (profile or {}).items() if k in PROFILE_KEYS and v not in (None, "", [])}
    for key in ("expertise", "interests", "ways"):
        if key in profile:
            profile[key] = split_list(profile[key])
    if "interests" in profile:
        profile["interests"] = [i.lower() for i in profile["interests"]]
    if "background" in profile:
        profile["background"] = " ".join(str(profile["background"]).split())
    problems = profile_problems(dict(profile, name=name), {w["key"] for w in read_ways(root)})
    if problems:
        sys.exit("The profile can't be saved: " + "; ".join(problems) + ".")
    existing = next((p for p in people if str(p.get("handle", "")).lower() == handle.lower()), None)
    if existing is not None:
        if not profile:
            sys.exit(f"'{handle}' is already in governance/contributors.json")
        existing["name"] = name.strip()
        existing.update(profile)
        status = "updated"
    else:
        people.append(dict({"handle": handle, "name": name.strip(), "level": "member", "topics": [],
                            "reviews": []}, **profile))
        status = "added"
    write(path, people_json(data))
    return status


def git(root, *args):
    """Output of a git command, or None if git is missing or the command fails."""
    try:
        done = subprocess.run(["git", "-C", str(root)] + list(args), stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return None
    return done.stdout.decode("utf-8", "replace").strip() if done.returncode == 0 else None


def doctor(root, cwd):
    """(status, advice) pairs for a member's setup. Status is OK, FIX or NOTE."""
    found = []
    version = sys.version_info
    if version >= (3, 8):
        found.append(("OK", f"Python {version.major}.{version.minor}"))
    else:
        found.append(("FIX", f"Python {version.major}.{version.minor} is too old; install 3.8 or newer "
                             "from python.org"))
    if Path(cwd).resolve() == root.resolve():
        found.append(("OK", "Running from the repository folder"))
    else:
        found.append(("FIX", f'Run commands from the repository folder. First type: cd "{root}"'))
    if not shutil.which("git"):
        found.append(("FIX", "Git is not installed. Install it from git-scm.com, then open a new terminal"))
        return found
    if git(root, "rev-parse", "--is-inside-work-tree") != "true":
        found.append(("FIX", "This folder is not a Git repository. Download the repository with GitHub "
                             "Desktop or 'gh repo clone' instead of copying the files"))
        return found
    found.append(("OK", "Git is installed and this is a Git repository"))
    name, email = git(root, "config", "user.name"), git(root, "config", "user.email")
    if name and email:
        found.append(("OK", f"Git knows you as {name}"))
    else:
        found.append(("FIX", "Git does not know your name and email yet. Type:\n"
                             '         git config --global user.name "Your Name"\n'
                             '         git config --global user.email "your-noreply-address"\n'
                             "       GitHub shows your private noreply address under Settings > Emails"))
    branch = git(root, "symbolic-ref", "--short", "HEAD")
    if branch in ("main", "master"):
        found.append(("NOTE", f"You are on '{branch}'. Before changing anything, start a branch, "
                              "for example: git switch -c question/your-slug"))
    elif branch:
        found.append(("OK", f"On branch '{branch}'"))
    if git(root, "remote", "get-url", "origin") is None:
        found.append(("NOTE", "Not connected to GitHub yet (no 'origin'). That is normal until the "
                              "online repository exists"))
    else:
        found.append(("OK", "Connected to GitHub"))
    errors = []
    if load_people(root, errors) is None:
        found.append(("FIX", errors[0]))
    else:
        found.append(("OK", "governance/contributors.json reads correctly"))
    return found


def cmd_join(args):
    profile = {key: getattr(args, key) for key in PROFILE_KEYS}
    status = join(DEFAULT_ROOT, args.handle, args.name, profile)
    if status == "updated":
        print(f"Updated {args.handle}'s name and profile in governance/contributors.json.")
    else:
        print(f"Added {args.handle} to governance/contributors.json as a member.")
    print("It is public. Commit it on your branch and include it in a pull request; a maintainer reviews it.")


def cmd_doctor(_):
    found = doctor(DEFAULT_ROOT, Path.cwd())
    for status, advice in found:
        print(f"{status:<5}{advice}")
    problems = sum(status == "FIX" for status, _ in found)
    print(f"\n{problems} thing(s) to fix." if problems else "\nYour setup looks ready.")
    sys.exit(1 if problems else 0)


def cmd_site(args):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import website  # tools/website.py, next to this file
    out = Path(args.out).resolve() if args.out else DEFAULT_ROOT / "site"
    page = website.build(Path(args.root).resolve(), out, members=args.members)
    print(f"Built the website. Open this file in your browser:\n  {page}")


def cmd_searchlist(args):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import website  # tools/website.py, next to this file
    out = Path(args.out).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    found = website.search_list(Path(args.root).resolve())
    write(out, json.dumps(found, ensure_ascii=False) + "\n")
    print(f"Listed {len(found)} projects in {out}")


SKIP_WATCHING = {".git", "site", "catalog", "raw", "__pycache__", "node_modules", "worktrees"}


def site_stamp(root):
    """Changes whenever a file the website is built from is added, removed or saved."""
    newest, count = 0.0, 0
    for folder, dirs, files in os.walk(str(root)):
        dirs[:] = [d for d in dirs if d not in SKIP_WATCHING]
        for name in files:
            try:
                newest = max(newest, os.stat(os.path.join(folder, name)).st_mtime)
            except OSError:
                continue
            count += 1
    return newest, count


def cmd_serve(args):
    """Build the website, serve it on this computer, and rebuild it a few seconds after any file is saved.
    Pages open in a browser reload themselves after each rebuild."""
    import functools
    import http.server
    import importlib
    import threading
    import time
    import webbrowser
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import website  # tools/website.py, next to this file
    root, out = Path(args.root).resolve(), Path(args.root).resolve() / "site"

    def rebuild():
        # Reloaded each time, so a change to the website's code shows too. A change to this file needs a restart.
        importlib.reload(website).build(root, out)
        (out / "build.txt").write_text(f"{time.time()}\n", encoding="utf-8")

    class Quiet(http.server.SimpleHTTPRequestHandler):
        def end_headers(self):
            self.send_header("Cache-Control", "no-store")
            super().end_headers()

        def log_message(self, *_):
            pass

    rebuild()
    try:
        server = http.server.ThreadingHTTPServer(("127.0.0.1", args.port),
                                                 functools.partial(Quiet, directory=str(out)))
    except OSError:
        sys.exit(f"Port {args.port} is busy: the library may already be running there. Open "
                 f"http://127.0.0.1:{args.port}/ or choose another port with --port.")
    url = f"http://127.0.0.1:{args.port}/"
    threading.Thread(target=server.serve_forever, daemon=True).start()
    print(f"The library is running at {url}\nIt rebuilds a few seconds after any file is saved. "
          "Press Ctrl+C to stop.", flush=True)
    if args.open:
        webbrowser.open(url)
    stamp = site_stamp(root)
    try:
        while True:
            time.sleep(2)
            now = site_stamp(root)
            if now == stamp:
                continue
            try:
                rebuild()
                stamp = now
                print(f"{time.strftime('%H:%M:%S')} rebuilt", flush=True)
            except (OSError, SystemExit, ValueError) as exc:
                print(f"{time.strftime('%H:%M:%S')} couldn't rebuild ({exc}); trying again after the next save",
                      flush=True)
                stamp = now
    except KeyboardInterrupt:
        server.shutdown()
        print("Stopped.")


def cmd_check(args):
    gaps = []
    root = Path(args.root).resolve()
    errors = check(root, args.trusted_people, gaps)
    for line in report(errors, gaps):
        print(line)
    notes = size_notes(root)
    if notes:
        print("\nSize notes (these do not block merging):")
        for note in notes:
            print(f"  - {note}")
    sys.exit(1 if errors else 0)


def main(argv=None):
    # A Windows console or redirected output may not handle every character in a title.
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("new"); p.add_argument("type", choices=TYPES); p.add_argument("slug")
    p.add_argument("--owner", required=True); p.add_argument("--priority", required=True, choices=PRIORITIES)
    p.add_argument("--title", help="the title, in plain words (it can't stay TODO)")
    p.set_defaults(func=cmd_new)
    p = sub.add_parser("check"); p.add_argument("--root", default=str(DEFAULT_ROOT))
    p.add_argument("--trusted-people", help="contributors.json from the base branch (used by CI)")
    p.set_defaults(func=cmd_check)
    p = sub.add_parser("search"); p.add_argument("words", nargs="+"); p.set_defaults(func=cmd_search)
    sub.add_parser("queue").set_defaults(func=cmd_queue)
    sub.add_parser("index").set_defaults(func=cmd_index)
    p = sub.add_parser("promote"); p.add_argument("path"); p.set_defaults(func=cmd_promote)
    p = sub.add_parser("review"); p.add_argument("path"); p.add_argument("kind", choices=REVIEW_KINDS)
    p.set_defaults(func=cmd_review)
    p = sub.add_parser("claims"); p.add_argument("path")
    p.add_argument("--sample", action="store_true", help="draw the claims review's random sample of claims")
    p.set_defaults(func=cmd_claims)
    p = sub.add_parser("publish"); p.add_argument("slug"); p.add_argument("--editor", required=True)
    p.set_defaults(func=cmd_publish)
    sub.add_parser("sync-skills").set_defaults(func=cmd_sync)
    p = sub.add_parser("join"); p.add_argument("--handle", required=True, help="your GitHub username")
    p.add_argument("--name", required=True, help="the name to show publicly")
    p.add_argument("--expertise", help="optional, public: up to 6 short phrases, separated by ';'")
    p.add_argument("--background", help="optional, public: one line on your work or study, no contact details")
    p.add_argument("--interests", help=f"optional: some of {', '.join(PRIORITIES)}, separated by ','")
    p.add_argument("--ways", help=f"optional: ways you'd like to help, from {WAYS_FILE}, separated by ','")
    p.set_defaults(func=cmd_join)
    sub.add_parser("doctor").set_defaults(func=cmd_doctor)
    p = sub.add_parser("site"); p.add_argument("--root", default=str(DEFAULT_ROOT))
    p.add_argument("--out", help="folder to write the website to (default: site/)"); p.set_defaults(func=cmd_site)
    p.add_argument("--members", action="store_true", help="build the private members' version that service/ runs")
    p = sub.add_parser("search-list", help="write the list the assistant connection searches")
    p.add_argument("--root", default=str(DEFAULT_ROOT)); p.add_argument("--out", required=True); p.set_defaults(func=cmd_searchlist)
    p = sub.add_parser("serve", help="run the website on this computer and rebuild it as files change")
    p.add_argument("--root", default=str(DEFAULT_ROOT)); p.add_argument("--port", type=int, default=8765)
    p.add_argument("--open", action="store_true", help="open it in your browser")
    p.set_defaults(func=cmd_serve)
    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
