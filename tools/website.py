"""Builds the institute's browsable website from the repository. Standard library only.

    python tools/snl.py site

Everything members wrote is escaped before it reaches a page. Links work only for http(s)
addresses and for files inside the contribution. Pages link to each other with relative paths,
so the folder works opened straight from disk or copied to a host.
"""
import csv
import hashlib
import html
import io
import json
import posixpath
import re
import shutil
import sys
from datetime import date
from pathlib import Path
from urllib.parse import quote, urlencode

import claim_form
import members_site
import snl

MARKER = ".snl-site"
IMAGES = {".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp"}
TABLES = {".csv": ",", ".tsv": "\t"}
PREVIEW_ROWS = 50
EMBED_ROWS = 5000  # rows a page carries for searching, sorting and charts; the download has all
DEFAULT_REPO = "https://github.com/cwbell33/SNL-PI"
# True while building the members' website (tools/members_site.py), which saves changes through its own
# service (service/) instead of sending people to GitHub.
MEMBERS = False
OVERVIEW_ROWS = 4  # how many of each kind the Library page opens with, before "See all"
# The kinds of work, in the order people meet them: (type, one, several, what it is, icon strokes on a 24 by 24
# drawing). Each has its own color in STYLE (.k-question and so on) and its own look on the Library page.
KINDS = (
    ("question", "Question", "Questions", "What we want to find out before a decision, and the answer so far.",
     "M9 9a3 3 0 1 1 4.2 2.8c-.8.4-1.2 1-1.2 2M12 17.2v.1M3.5 12a8.5 8.5 0 1 0 17 0a8.5 8.5 0 1 0-17 0"),
    ("analysis", "Research", "Research", "What the data shows, and how we worked it out.",
     "M6 3h8l4 4v14H6zM14 3v4h4M9 12h6M9 16h6"),
    ("publication", "Brief", "Briefs", "Finished recommendations, reviewed and signed off.",
     "M4 5h16v14H4zM8 9h8M8 13h8M8 16h4"),
    ("map", "Map", "Maps", "Where things happen around Puget Sound.",
     "M9 4l6 2 5-2v14l-5 2-6-2-5 2V6zM9 4v14M15 6v14"),
    ("visualization", "Chart or tool", "Charts and tools", "Models and charts you can open and explore.",
     "M4 20V4M4 20h16M8 16v-4M12 16V8M16 16v-6"),
    ("dataset", "Dataset", "Datasets", "The numbers behind the work, ready to download and reuse.",
     "M5 6a7 2.5 0 1 0 14 0a7 2.5 0 1 0-14 0M5 6v12c0 1.4 3.1 2.5 7 2.5s7-1.1 7-2.5V6M5 12c0 1.4 3.1 2.5 7 2.5s7-1.1 7-2.5"))
TYPE_LABELS = {key: one for key, one, _, _, _ in KINDS}
SUMMARY_SECTIONS = ("Scope", "Finding", "Summary", "What it shows", "Recommendation")
FACT_LABELS = {"owner": "Owner", "human_cleaned_by": "Read and cleaned by", "priority": "Mission priority",
               "queue": "Queue", "bill": "Bill or ordinance", "deciding_body": "Deciding body",
               "next_date": "Next decision", "contributors": "Contributors", "datasets": "Datasets used",
               "data_file": "Data file", "data_date": "Data date", "data_year": "Data year",
               "framework_source": "Framework source", "release_approved_by": "Release approved by"}
HIDDEN_FACTS = {"title", "type", "status", "topic", "level", "pinned"}


# ---------- Text ----------

def esc(text):
    return html.escape(str(text), quote=True)


def inline(text, link=None):
    """Escape, then allow `code`, **bold**, *italic*, [text](https://...) and bare https addresses.
    'link', if given, turns a relative target such as literature.md into a safe address, or None."""
    codes = []

    def keep(match):
        codes.append(match.group(1))
        return f"\x00{len(codes) - 1}\x00"

    def relative(match):
        href = link(match.group(2)) if link else None
        return f'<a href="{esc(href)}">{match.group(1)}</a>' if href else match.group(1)

    # \x00 marks where code goes below, so it can't be in the text itself
    out = re.sub(r"`([^`]+)`", keep, esc(text).replace("\x00", ""))
    out = re.sub(r"\[([^\]]+)\]\((https?://[^\s)]+)\)", r'<a href="\2">\1</a>', out)
    out = re.sub(r"\[([^\]]+)\]\(([A-Za-z0-9_./-]+)\)", relative, out)
    out = re.sub(r'(?<![="\w>])(https?://[^\s<]+[^\s<.,;:)])', r'<a href="\1">\1</a>', out)
    out = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", out)
    out = re.sub(r"(?<![\*\w])\*(?!\s)(.+?)(?<!\s)\*(?![\*\w])", r"<em>\1</em>", out)
    return re.sub("\x00(\\d+)\x00", lambda m: f"<code>{codes[int(m.group(1))]}</code>", out)


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def markdown(text, link=None):
    """A small, safe Markdown subset: headings, paragraphs, lists, tables, quotes, code blocks.
    'link' resolves relative links; see inline()."""
    lines = re.sub(r"<!--.*?-->", "", text.replace("\r\n", "\n"), flags=re.S).split("\n")
    out, para, i = [], [], 0

    def flush():
        if para:
            text = " ".join(para)
            style = "" if snl.filled(text) else ' class="missing"'  # an unwritten TODO section
            out.append(f"<p{style}>{inline(text, link)}</p>")
            para.clear()

    while i < len(lines):
        line = lines[i].strip()
        heading = re.match(r"(#{1,6})\s+(.*)", line)
        if line.startswith("```"):
            flush()
            block = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                block.append(lines[i])
                i += 1
            out.append(f"<pre><code>{esc(chr(10).join(block))}</code></pre>")
        elif not line:
            flush()
        elif heading:
            flush()
            level = min(max(len(heading.group(1)), 2), 6)  # the page title is the only h1
            out.append(f"<h{level}>{inline(heading.group(2), link)}</h{level}>")
        elif line.startswith("|"):
            flush()
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(cells(lines[i]))
                i += 1
            i -= 1
            head = rows[0] if len(rows) > 1 and all(re.fullmatch(r":?-{2,}:?", c) for c in rows[1]) else None
            body = rows[2:] if head else rows
            table = ["<div class=\"tablewrap\"><table>"]
            if head:
                table.append("<thead><tr>" + "".join(f"<th>{inline(c, link)}</th>" for c in head) + "</tr></thead>")
            table.append("<tbody>" + "".join("<tr>" + "".join(f"<td>{inline(c, link)}</td>" for c in row) + "</tr>"
                                             for row in body if any(row)) + "</tbody></table></div>")
            out.append("".join(table))
        elif re.match(r"([-*+]|\d+[.)])\s+", line):
            flush()
            tag = "ol" if line[0].isdigit() else "ul"
            items = []
            while i < len(lines) and re.match(r"\s*([-*+]|\d+[.)])\s+", lines[i]):
                items.append(re.sub(r"^\s*([-*+]|\d+[.)])\s+", "", lines[i]))
                i += 1
            i -= 1
            out.append(f"<{tag}>" + "".join(f"<li>{inline(item, link)}</li>" for item in items) + f"</{tag}>")
        elif line.startswith(">"):
            flush()
            quoted = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                quoted.append(lines[i].strip()[1:].strip())
                i += 1
            i -= 1
            out.append(f"<blockquote>{inline(' '.join(quoted), link)}</blockquote>")
        elif re.fullmatch(r"(-{3,}|\*{3,})", line):
            flush()
            out.append("<hr>")
        else:
            para.append(line)
        i += 1
    flush()
    return "\n".join(out)


def plain(text, limit=220):
    """First words of a section as plain text, for cards and search."""
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"[#*`>|]", "", text)
    text = " ".join(text.split())
    if limit is None or len(text) <= limit:
        return text
    return text[:limit].rsplit(" ", 1)[0] + "…"


# ---------- Data about each contribution ----------

def page_name(path):
    return path.replace("/", "--") + ".html"


def repo_url(root):
    """The repository's GitHub address, from the 'origin' remote, for comment and edit links."""
    remote = snl.git(root, "remote", "get-url", "origin") or ""
    found = re.fullmatch(r"(?:https://github\.com/|git@github\.com:)([\w.-]+)/([\w.-]+?)(?:\.git)?/?", remote)
    return f"https://github.com/{found.group(1)}/{found.group(2)}" if found else DEFAULT_REPO


def updated(root, path):
    """Date of the last commit touching the folder, or of its newest file if not committed yet."""
    found = snl.git(root, "log", "-1", "--format=%cs", "--", path)
    if found:
        return found
    times = [p.stat().st_mtime for p in (root / path).rglob("*") if p.is_file()]
    return date.fromtimestamp(max(times)).isoformat() if times else ""


BOTTOM_LINE = "Bottom line"
BOTTOM_LINE_TYPES = {"question", "analysis", "visualization", "map"}


def without_section(body, name):
    """The write-up minus one '## name' section, so a section shown elsewhere isn't repeated."""
    return re.sub(rf"(?ms)^##[ \t]+{re.escape(name)}[ \t]*\n.*?(?=^##[ \t]|\Z)", "", body)


def answer_of(body):
    """The 'Answer so far' line of the bottom line, if it is written."""
    found = re.search(r"\*\*Answer so far:\*\*\s*(.+)", snl.sections(body).get(BOTTOM_LINE, ""))
    return found.group(1).strip() if found and snl.filled(found.group(1)) else ""


def summary_of(body):
    if answer_of(body):
        return plain(answer_of(body))
    found = snl.sections(body)
    for name in SUMMARY_SECTIONS:
        if snl.filled(found.get(name, "")):
            return plain(found[name])
    return ""


def enrich(root, items, errors):
    problems = {}
    for error in errors:
        where, _, message = error.partition(": ")
        key = snl.group_key(where)
        detail = where[len(key):].lstrip("/")
        problems.setdefault(key, []).append(f"{detail}: {message}" if detail else message)
    for item in items:
        item["updated"] = updated(root, item["path"])
        item["summary"] = summary_of(item["body"])
        item["problems"] = problems.get(item["path"], [])
        item["page"] = page_name(item["path"])
        item["text"] = all_text(root, item)
        words = [item["title"], item["summary"], snl.TOPICS[item["topic"]], snl.LEVELS.get(item["level"], ""),
                 TYPE_LABELS.get(item["type"], ""), item["type"], str(item["meta"].get("owner", "")),
                 str(item["meta"].get("bill", ""))] + [snl.REVIEW_TAGS[t] for t in item.get("review", [])]
        item["search"] = " ".join(words + [plain(item["text"], 10 ** 7)]).lower()
    return items


def all_text(root, item):
    """The write-up and every notes file of a contribution, for full-text search and 'Used by'."""
    folder = root / item["path"]
    notes = sorted(p for p in folder.glob("*.md") if p.name not in ("README.md",))
    return "\n".join([item["body"]] + [snl.decode(p.read_bytes())[0] for p in notes if not p.is_symlink()])


# ---------- Shared pieces ----------

def badge(text, kind):
    return f'<span class="badge {kind}">{esc(text)}</span>'


def kind_of(item):
    return item["type"] if item["type"] in TYPE_LABELS else "other"


def kind_icon(key):
    strokes = next((icon for kind, _, _, _, icon in KINDS if kind == key), "M5 5h14v14H5z")
    return f'<span class="kicon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="{strokes}"/></svg></span>'


def where_of(item):
    level = snl.LEVELS.get(item["level"], "").split(" & ")[0]
    return " · ".join(x for x in (snl.TOPICS[item["topic"]], level) if x)


def badges(item):
    out = [badge(TYPE_LABELS.get(item["type"], item["type"] or "Unknown"), f"type k-{esc(kind_of(item))}")]
    if item["stage"] != "internal":
        out.append(badge(snl.STAGE_LABELS[item["stage"]], "stage"))
    if item["problems"]:
        out.append(badge("Fails checks", "draft"))
    for tag in item.get("review", []):
        out.append(badge(snl.REVIEW_TAGS[tag], "ok" if tag in snl.GOOD_TAGS else "review"))
    return " ".join(out)


SIGNED_IN = ' crossorigin="use-credentials"'


def head(title, prefix):
    return (f'<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            f'<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
            f'<title>{esc(title)}</title>\n<link rel="stylesheet" href="{prefix}style.css">\n'
            + (f'<link rel="stylesheet" href="{prefix}member.css">\n' if MEMBERS else "") +
            # Behind a sign-in, the browser has to be told to fetch this file as the person signed in.
            f'<link rel="manifest" href="{prefix}manifest.webmanifest"{SIGNED_IN if MEMBERS else ""}>\n'
            f'<link rel="icon" type="image/png" href="{prefix}icons/icon-192.png">\n'
            f'<link rel="apple-touch-icon" href="{prefix}icons/apple-touch-icon.png">\n'
            '<meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)">\n'
            '<meta name="theme-color" content="#1c2028" media="(prefers-color-scheme: dark)">\n'
            f'</head>\n<body>\n<a class="skip" href="#main">Skip to content</a>\n')


# Wide screens show every page in a row at the top; phones show five tabs along the bottom instead.
SITE_PAGES = (("index.html", "Home"), ("check.html", "Check claims"), ("library.html", "Library"),
              ("join.html", "Get involved"), ("data.html", "Data"), ("todo.html", "To do"),
              ("skills.html", "Skills"), ("changes.html", "What's new"))
# (page, label, icon: the strokes of a 24 by 24 drawing)
TABS = (("index.html", "Home", "M4 11l8-7 8 7M6 10v10h12V10"),
        ("check.html", "Check", "M4 12a8 8 0 1 0 16 0a8 8 0 1 0-16 0M8.5 12.2l2.4 2.4 4.6-5"),
        ("library.html", "Library", "M5 4h4v16H5zM9 4h4v16H9zM14.5 5l3.6-1 3 15-3.6 1z"),
        ("join.html", "Help out", "M12 20s-7.5-4.6-7.5-10A4.3 4.3 0 0 1 12 7.4 4.3 4.3 0 0 1 19.5 10C19.5 15.4 12 20 12 20z"),
        ("more.html", "More", "M5 7h14M5 12h14M5 17h14"))
UNDER_MORE = ("data.html", "todo.html", "skills.html", "changes.html")


def scripts(prefix):
    return (f'<script src="{prefix}app.js"></script>\n'
            + (f'<script src="{prefix}editor.js"></script>\n<script src="{prefix}member.js"></script>\n' if MEMBERS else "") + "</body>\n</html>\n")


def top(prefix, search=False, current=""):
    box = ('<label class="search"><span class="sr">Search the library</span>'
           '<input id="q" type="search" placeholder="Search titles, text, bills, owners" '
           'autocomplete="off"></label>') if search else ""
    pages, tabs_shown = (members_site.PAGES, members_site.TABS) if MEMBERS else (SITE_PAGES, TABS)
    links = "".join(f'<a href="{prefix}{href}"' + (' aria-current="page"' if href == current else "")
                    + f">{esc(label)}</a>" for href, label in pages)
    tab = "more.html" if current in (members_site.UNDER_YOU if MEMBERS else UNDER_MORE) else current
    tabs = "".join(f'<a href="{prefix}{href}"' + (' aria-current="page"' if href == tab else "")
                   + f'><svg viewBox="0 0 24 24" aria-hidden="true"><path d="{icon}"/></svg>{esc(label)}</a>'
                   for href, label, icon in tabs_shown)
    return (f'<header class="top"><div class="wrap bar"><a class="brand" href="{prefix}index.html">'
            f'Seattle New Liberal Policy Institute<span>Member research library</span></a>'
            f'<nav class="sitenav" aria-label="Site">{links}</nav>{members_site.admin_link(prefix, current) if MEMBERS else ""}{box}</div></header>\n'
            f'<nav class="tabs" aria-label="Main">{tabs}</nav>\n')


def foot(note):
    if MEMBERS:
        return (f'<footer class="wrap foot">Updated {date.today().isoformat()} · {esc(note)}. Private: for members '
                f'only. Tags such as <span class="badge review">{esc(snl.REVIEW_TAGS["unchecked"])}</span> mean no '
                'person has verified that part yet; treat it as unreviewed.</footer>\n')
    return (f'<footer class="wrap foot">Updated {date.today().isoformat()} · {esc(note)}. Tags such as '
            f'<span class="badge review">{esc(snl.REVIEW_TAGS["unchecked"])}</span> mean no person has '
            f'verified that part yet; treat it as unreviewed. Comments and reports go to the GitHub '
            f'repository; saved and read marks stay in your browser.</footer>\n')


# ---------- Library page: every project, by topic ----------

def card(item):
    where = where_of(item)
    when = f'Decision {item["next_date"]}' if item["next_date"] else (
        f'Updated {item["updated"]}' if item["updated"] else "")
    summary = f'<span class="summary">{esc(item["summary"])}</span>' if item["summary"] else ""
    return (f'<a class="card item k-{esc(kind_of(item))}" href="pages/{esc(item["page"])}" data-type="{esc(item["type"])}" '
            f'data-path="{esc(item["path"])}" data-search="{esc(item["search"])}"><span class="kicker">{esc(where)}</span>'
            f'<strong class="title">{esc(item["title"])}</strong>{summary}'
            f'<span class="meta">{badges(item)}<span class="when">{esc(when)}</span></span></a>')


def dataset_facts(root, item):
    """(years covered, rows, where it came from), read from the files once per build."""
    if "dataset_facts" not in item:
        item["dataset_facts"] = coverage(root, item), row_count(root, item), first_source(item)
    return item["dataset_facts"]


def picture_of(root, item):
    """A map's picture for the Library page: the plainest-named map, or else its first image."""
    folder = root / item["path"]
    images = sorted((p.relative_to(folder).as_posix() for p in folder.rglob("*")
                     if p.suffix.lower() in IMAGES and "raw" not in p.relative_to(folder).parts and not p.is_symlink()),
                    key=lambda name: (not name.split("/")[-1].startswith("map"), len(name), name))
    return images[0] if images else ""


def opens_at(root, item):
    """The page of an interactive tool, such as app/index.html, or ''."""
    pages = sorted(p.relative_to(root / item["path"]).as_posix() for p in (root / item["path"]).glob("*/index.html")
                   if not p.is_symlink())
    return pages[0] if pages else ""


def review_note(item):
    """One tag in a list, where every item has some; the item's own page says what is missing."""
    tags = item.get("review", [])
    out = [badge(snl.REVIEW_TAGS[tag], "ok") for tag in tags if tag in snl.GOOD_TAGS]
    if item["stage"] != "internal":
        out.append(badge(snl.STAGE_LABELS[item["stage"]], "stage"))
    if item["problems"]:
        out.append(badge("Fails checks", "draft"))
    if any(tag not in snl.GOOD_TAGS for tag in tags):
        out.append(badge("Not fully reviewed", "review"))
    if item["pinned"]:
        out.insert(0, badge("Pinned", "pin"))
    return "".join(out)


def entry(root, item):
    """One item on the Library page, showing what matters for its kind."""
    page, kind, media, line, extra = f'pages/{esc(item["page"])}', item["type"], "", "", ""
    if kind == "dataset":
        years, rows, source = dataset_facts(root, item)
        source = re.sub(r"[\s:;,]*…$", "…", source)
        facts = [years, plural(rows, "row") if rows else "", f"From {source}" if source else ""]
        line = esc(" · ".join(f for f in facts if f))
    elif kind == "question":
        answer = item["summary"] if answer_of(item["body"]) else ""
        none = not answer or re.match(r"(?i)none yet\b", answer)
        rest = re.sub(r"(?i)^none yet\.?\s*", "", answer) if none else answer
        line = f'<strong>{"No answer yet." if none else "Answer so far:"}</strong> {esc(rest)}'
        if item["next_date"]:
            line += f' <strong>Decision {esc(item["next_date"])}.</strong>'
    else:
        line = esc(item["summary"])
    if kind == "map":
        picture = picture_of(root, item)
        if picture:
            media = (f'<a class="shot" href="{page}" tabindex="-1" aria-hidden="true">'
                     f'<img src="{esc(file_link(item["path"], picture)[3:])}" alt="" loading="lazy"></a>')
    if kind == "visualization":
        start = opens_at(root, item)
        if start:
            extra = (f'<a class="button small primary" href="{esc(file_link(item["path"], start)[3:])}">Open it'
                     f'<span class="sr">: {esc(item["title"])}</span></a>')
    when = f'<span class="when">Updated {esc(item["updated"])}</span>' if item["updated"] else ""
    return (f'<li class="entry item" data-type="{esc(kind_of(item))}" data-topic="{esc(item["topic"])}" '
            f'data-path="{esc(item["path"])}" data-search="{esc(item["search"])}">{media}<div class="about">'
            f'<span class="kicker">{esc(where_of(item))}</span><a class="name" href="{page}">{esc(item["title"])}</a>'
            + (f'<p class="line">{line}</p>' if line else "")
            + f'<span class="meta">{extra}{review_note(item)}{when}</span></div></li>')


def kind_tiles(items, href, empty=True):
    """A tile for each kind, with how many there are. On the Library page app.js makes them filters."""
    tiles = []
    for key, _, several, _, _ in KINDS:
        count = sum(kind_of(i) == key for i in items)
        if count or empty:
            tiles.append(f'<a class="kind-tile k-{key}{"" if count else " none"}" href="{href}#kind-{key}" '
                         f'data-kind="{key}">{kind_icon(key)}<span>{esc(several)}</span>'
                         f'<span class="count">{count}</span></a>')
    return "".join(tiles)


def kind_section(root, key, several, about, items):
    items = sorted(items, key=lambda i: (i["updated"], i["title"].lower()), reverse=True)
    items.sort(key=lambda i: not i["pinned"])
    more = ' <a href="data.html">Compare them in the data catalog</a>' if key == "dataset" else ""
    body = (f'<ul class="entries">{"".join(entry(root, i) for i in items)}</ul>'
            f'<a class="button small" data-more hidden href="#kind-{key}">See all</a>'
            if items else '<p class="empty">None yet.</p>')
    return (f'<section class="kind k-{key}" id="kind-{key}" data-kind="{key}" data-name="{esc(several.lower())}">'
            f'<h2>{kind_icon(key)}{esc(several)} <span class="count">{len(items)}</span></h2>'
            f'<p class="hint">{esc(about)}{more}</p>{body}</section>')


def issue_link(repo, template, title, page=""):
    """A pre-filled GitHub form (see .github/ISSUE_TEMPLATE)."""
    fields = {"template": template, "title": title}
    if page:
        fields["page"] = page
    return f"{repo}/issues/new?{urlencode(fields)}"


# ---------- Decision calendar ----------

def upcoming(items, today=None):
    """Questions with a decision date today or later, soonest first."""
    today = (today or date.today()).isoformat()
    return sorted((i for i in items if i["next_date"] and i["next_date"] >= today),
                  key=lambda i: (i["next_date"], i["title"].lower()))


def calendar_name(item):
    return "calendar/" + item["page"].replace(".html", ".ics")


def long_date(iso):
    when = date.fromisoformat(iso)
    return f"{when:%a}, {when:%b} {when.day}, {when.year}"


def coming_up(items):
    found = upcoming(items)
    if not found:
        rows = ('<p class="empty">No dates confirmed yet. Council votes and hearings appear here once '
                'an official date is set.</p>')
    else:
        rows = '<ol class="agenda">' + "".join(
            f'<li><span class="day"><strong>{esc(long_date(i["next_date"]))}</strong>'
            f'<span class="countdown" data-date="{esc(i["next_date"])}"></span></span>'
            f'<span class="what"><a href="pages/{esc(i["page"])}">{esc(i["title"])}</a>'
            f'<span class="hint">{esc(" · ".join(str(x) for x in (i["meta"].get("bill"), i["meta"].get("deciding_body")) if snl.filled(x)))}</span></span>'
            f'<a class="button small" href="{esc(calendar_name(i))}" download>Add to calendar</a></li>'
            for i in found) + "</ol>"
        rows += '<p class="hint"><a href="calendar.ics" download>Add all decision dates to your calendar</a></p>'
    return ('<section id="coming-up"><h2>Coming up</h2><p class="hint">Council votes, hearings and other '
            f'decisions our research bears on.</p>{rows}</section>')


def ics_text(value):
    return (str(value).replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,")
            .replace("\r\n", "\\n").replace("\n", "\\n"))


def ics_fold(line):
    """Lines longer than 75 bytes continue on the next line after a space (RFC 5545)."""
    out, cur = [], ""
    for ch in line:
        if len((cur + ch).encode("utf-8")) > 74:
            out.append(cur)
            cur = " "
        cur += ch
    return "\r\n".join(out + [cur])


def ics(events, repo):
    """An iCalendar file of all-day decision dates."""
    stamp = date.today().strftime("%Y%m%dT000000Z")
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Seattle New Liberal Policy Institute//Library//EN",
             "CALSCALE:GREGORIAN"]
    for item in events:
        start = date.fromisoformat(item["next_date"])
        link = item["path"] if MEMBERS else f"{repo}/tree/main/{item['path']}"
        bill, body = item["meta"].get("bill"), item["meta"].get("deciding_body")
        summary = (f"{bill}: " if snl.filled(bill) else "") + item["title"]
        detail = (f"Decided by {body}. " if snl.filled(body) else "") + f"Research: {link}"
        lines += ["BEGIN:VEVENT", f"UID:{item['path'].replace('/', '-')}-{item['next_date']}@snl-library",
                  f"DTSTAMP:{stamp}", f"DTSTART;VALUE=DATE:{start:%Y%m%d}",
                  f"DTEND;VALUE=DATE:{date.fromordinal(start.toordinal() + 1):%Y%m%d}",
                  f"SUMMARY:{ics_text(summary)}", f"DESCRIPTION:{ics_text(detail)}"] + (
                      [] if MEMBERS else [f"URL:{link}"]) + ["END:VEVENT"]
    lines.append("END:VCALENDAR")
    return "\r\n".join(ics_fold(line) for line in lines) + "\r\n"


def library_page(root, items, repo=DEFAULT_REPO):
    """Everything in the library, split by kind. The tiles, topic and saved filters work through app.js; without
    it the tiles jump to each section."""
    sections = [kind_section(root, key, several, about, [i for i in items if kind_of(i) == key])
                for key, _, several, about, _ in KINDS]
    other = [i for i in items if kind_of(i) == "other"]
    if other:
        sections.append(kind_section(root, "other", "Other", "Work whose type isn't set yet.", other))
    topics = "".join(f'<option value="{key}">{esc(label)}</option>' for key, label in snl.TOPICS.items()
                     if any(i["topic"] == key for i in items))
    return (head("Library · Seattle New Liberal Policy Institute", "") + top("", True, "library.html")
            + '<main id="main" class="wrap"><h1>Library</h1>'
            + f'<nav class="kinds" aria-label="Kinds of work"><a class="kind-tile k-all" href="#kind-all" data-kind="" '
              f'aria-current="true">{kind_icon("all")}<span>All</span><span class="count">{len(items)}</span></a>'
            + kind_tiles(items, "") + "</nav>"
            + '<div class="filterbar" id="filterbar" hidden><label>Topic <select id="topic"><option value="">All topics'
              f'</option>{topics}</select></label><button type="button" class="chip" data-saved-filter '
              'aria-pressed="false">Saved for later</button></div>'
            + '<p id="nomatch" class="empty" role="status" hidden>No matches. Try fewer or different words.</p>'
            + "".join(sections)
            + f'<p><a class="button small" href="{"add.html#question" if MEMBERS else esc(issue_link(repo, "question.yml", "[Question idea] "))}">'
              'Suggest a research question</a></p>'
            + "</main>" + foot(plural(len(items), "project")) + scripts(""))


# ---------- Project pages ----------

def fact_value(value):
    text = ", ".join(value) if isinstance(value, list) else str(value)
    if not snl.filled(value):
        return f'<span class="missing">{esc(text or "Not filled in yet")}</span>'
    if re.fullmatch(r"https?://\S+", text):
        return f'<a href="{esc(text)}">{esc(text)}</a>'
    return esc(text)


def review_fact(found):
    """A data or claims review in words, for Key facts."""
    if not found:
        return '<span class="missing">Not reviewed yet</span>'
    reviewer, verdict, when = found
    if verdict == "pass":
        return esc(f"Passed: {reviewer}, {when}")
    return f'<span class="missing">{esc(f"Changes asked: {reviewer}, {when}")}</span>'


def facts(item):
    meta = item["meta"]
    out = [("Topic", esc(snl.TOPICS[item["topic"]])), ("Level", esc(snl.LEVELS.get(item["level"], "Not set")))]
    for key, value in meta.items():
        if key not in HIDDEN_FACTS and not key.startswith("_"):
            out.append((FACT_LABELS.get(key, key.replace("_", " ").capitalize()), fact_value(value)))
    for role, label in (("data", "Data review"), ("claims", "Claims review")):
        if item["type"] in snl.REVIEWS_FOR[role]:
            out.append((label, review_fact(item.get("reviews", {}).get(role))))
    out.append(("Last updated", esc(item["updated"] or "Not committed yet")))
    return "<dl class=\"facts\">" + "".join(f"<dt>{esc(k)}</dt><dd>{v}</dd>" for k, v in out) + "</dl>"


def preview(path, delimiter, number=0):
    """A table of the first rows, plus the data (up to EMBED_ROWS rows) for app.js to search,
    sort and chart. Without JavaScript the plain table still shows."""
    text = snl.decode(path.read_bytes())[0]
    try:
        rows = list(csv.reader(io.StringIO(text), delimiter=delimiter))
    except csv.Error:
        return '<p class="missing">This file could not be read as a table.</p>', 0
    if not rows:
        return '<p class="missing">This file is empty.</p>', 0
    header, body = rows[0], rows[1:]
    shown = body[:PREVIEW_ROWS]
    table = ('<div class="tablewrap"><table><thead><tr>' + "".join(f"<th>{esc(c)}</th>" for c in header)
             + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r) + "</tr>"
                                                for r in shown) + "</tbody></table></div>")
    data = json.dumps({"header": header, "rows": body[:EMBED_ROWS], "total": len(body)}, ensure_ascii=False)
    data = data.replace("<", "\\u003c")  # cannot close the script element, whatever the cells say
    return (f'<div class="datatable" data-source="data-{number}">{table}'
            f'<script type="application/json" id="data-{number}">{data}</script></div>'), len(body)


def review_status(item):
    """How far the work has been checked, in words for a citation."""
    if item["stage"] == "public":
        return "Public brief"
    if item["stage"] == "approved":
        status = "Peer reviewed"
    elif "checked" in item.get("review", []):
        status = "Checked by its owner"
    else:
        status = "Internal draft, not yet checked by its owner"
    reviews, parts = item.get("reviews", {}), [status]
    for role in snl.REVIEW_KINDS:
        if item["type"] not in snl.REVIEWS_FOR[role]:
            continue
        found = reviews.get(role)
        parts.append(f"{role} reviewed by {found[0]}" if found and found[1] == "pass"
                     else f"{role} not yet reviewed")
    claims = item.get("claims")
    if claims and claims["claims"]:
        parts.append(f"{claims['checked']} of {claims['claims']} claims checked against their sources"
                     + (f" ({claims['must_checked']} of {claims['must']} must-check)" if claims["must"] else ""))
    return "; ".join(parts)


def citation(item):
    owner = item["meta"].get("owner") or item["meta"].get("editor") or "Unknown"
    year = (item["updated"] or date.today().isoformat())[:4]
    return (f'{owner} ({year}). "{item["title"]}". Seattle New Liberal Policy Institute, member research '
            f'library, {item["path"]}. Last updated {item["updated"] or "not yet saved"}. {review_status(item)}.')


def bottom_line(item, link=None):
    """The box at the top of a project: the owner's '## Bottom line', or what is known without it,
    plus how far the work has been checked."""
    if item["type"] not in BOTTOM_LINE_TYPES:
        return ""
    text = snl.sections(item["body"]).get(BOTTOM_LINE, "")
    if text.strip():
        inner = markdown(text, link)
    else:
        inner = (f'<ul><li><strong>Question:</strong> {esc(item["title"])}</li>'
                 '<li class="missing"><strong>Answer so far:</strong> not written yet. The owner adds a '
                 '"## Bottom line" section to the write-up.</li></ul>')
    return (f'<section class="bottomline" aria-labelledby="bl-{esc(item["page"])}">'
            f'<h2 id="bl-{esc(item["page"])}">Bottom line</h2>{inner}'
            f'<p class="checked"><strong>How far it has been checked:</strong> {esc(review_status(item))}.</p>'
            '</section>')


def actions(item):
    """Save, read and cite: the first two are kept in the reader's browser by app.js."""
    return (f'<div class="actions" data-path="{esc(item["path"])}">'
            '<button type="button" class="act" data-save aria-pressed="false" hidden>Save for later</button>'
            '<button type="button" class="act" data-read aria-pressed="false" hidden>Mark as read</button>'
            f'<button type="button" class="act" data-copy="{esc(citation(item))}">Copy citation</button>'
            '<button type="button" class="act" data-print hidden>Print handout</button>'
            + ("" if MEMBERS else '<a class="act" href="#take-part">Comment or report</a>') + "</div>")


HANDOUT_FACTS = (("owner", "Owner"), ("bill", "Bill or ordinance"), ("deciding_body", "Deciding body"),
                 ("next_date", "Next decision"))


def handout(item, link, repo):
    """A one-page version for printing: bottom line, key facts, sources and review status. Hidden on
    screen; 'Print handout' prints only this."""
    meta, rows = item["meta"], []
    for key, label in HANDOUT_FACTS:
        if snl.filled(meta.get(key)):
            rows.append((label, esc(meta[key])))
    for role, label in (("data", "Data review"), ("claims", "Claims review")):
        if item["type"] in snl.REVIEWS_FOR[role]:
            rows.append((label, review_fact(item.get("reviews", {}).get(role))))
    sources = snl.sections(item["body"]).get("Sources", "")
    address = f"{repo}/tree/main/{item['path']}"
    return ('<section class="handout"><p class="kicker">Seattle New Liberal Policy Institute · research '
            f'handout · {esc(date.today().isoformat())}</p><h1>{esc(item["title"])}</h1>'
            + bottom_line(item, link).replace('"bl-', '"handout-bl-')
            + '<dl class="facts">' + "".join(f"<dt>{esc(k)}</dt><dd>{v}</dd>" for k, v in rows) + "</dl>"
            + (f'<h2>Sources</h2>{markdown(sources, link)}' if sources.strip() else "")
            + f'<p class="hint">Cite as: {esc(citation(item))}' + ("" if MEMBERS else f"<br>Online: {esc(address)}") + "</p></section>")


def load_glossary(root):
    """{term: meaning} from glossary.md's table, for plain-word definitions on project pages."""
    path = root / "glossary.md"
    if not path.is_file():
        return {}
    return {plain(r[0], None): plain(r[1], None) for r in snl.table_rows(snl.decode(path.read_bytes())[0])
            if len(r) > 1 and r[0] and r[1]}


def define(html_text, glossary, used):
    """Mark the first use of each glossary term on a page, outside links, code and headings. 'used'
    carries the terms already marked on this page."""
    if not glossary:
        return html_text
    parts = re.split(r"(<[^>]+>)", html_text)
    skip = 0
    for n, part in enumerate(parts):
        if part.startswith("<"):
            tag = re.match(r"</?\s*([a-zA-Z0-9]+)", part)
            if tag and tag.group(1).lower() in ("a", "code", "pre", "h1", "h2", "h3", "h4", "h5", "h6", "abbr", "dt"):
                skip += -1 if part.startswith("</") else (0 if part.endswith("/>") else 1)
            continue
        if skip > 0 or not part.strip():
            continue
        hits = []  # (start, end, meaning), found in the original text so definitions are never searched
        for term, meaning in glossary.items():
            if term in used:
                continue
            flags = re.IGNORECASE if term.islower() else 0
            found = re.search(rf"(?<![\w-]){re.escape(esc(term))}(?![\w-])", part, flags)
            if found and not any(s < found.end() and found.start() < e for s, e, _ in hits):
                used.add(term)
                hits.append((found.start(), found.end(), meaning))
        for start, end, meaning in sorted(hits, reverse=True):
            tip = esc(meaning)
            part = (part[:start] + f'<abbr class="term" tabindex="0" title="{tip}" data-def="{tip}">'
                    + part[start:end] + "</abbr>" + part[end:])
        parts[n] = part
    return "".join(parts)


def assistant_requests(item):
    """Ready-made requests for a member's AI assistant, about this page."""
    where = (f'In the Seattle New Liberal Policy Institute library (my copy of the SNL-PI repository), '
             f'look at {item["path"]}.')
    asks = [("Explain it in plain words", f"{where} Explain it in plain words: the question, what it has "
                                          "found so far, and what is still unverified.")]
    if item["type"] == "dataset":
        asks.append(("Check the data is current", f"{where} Read its script and tell me what it downloads. "
                                                   "Ask me before running it, then tell me whether the data "
                                                   "has changed since it was saved."))
    else:
        asks.append(("Fact-check its sources", f"{where} Use the source-check skill and tell me which "
                                                "claims are not supported by their cited source."))
        asks.append(("Challenge the conclusion", f"{where} Act as a skeptic with the adversarial-review "
                                                  "skill: what is the strongest case against it?"))
    if item["type"] in snl.REVIEWS_FOR["data"]:
        asks.append(("Help me review the data", f"{where} I'm doing its data review. Use the "
                                                 "reproducibility-check skill and go through each check in "
                                                 "templates/data-review.md with me. Don't fill in the "
                                                 "review file; I do that."))
    if item["type"] in snl.REVIEWS_FOR["claims"]:
        asks.append(("Help me review the claims", f"{where} I'm doing its claims review. Use the "
                                                   "source-check skill and go through each check in "
                                                   "templates/claims-review.md with me. Don't fill in the "
                                                   "review file; I do that."))
    if item.get("gaps"):
        asks.append(("Go through what's unreviewed", f"{where} Walk me through its 'Not yet reviewed' items "
                                                      "one at a time and show me what to check for each. "
                                                      "Don't fill in any sign-offs; people do that."))
    return asks


def take_part(item, repo):
    if MEMBERS:
        return members_site.take_part(item)
    path, title = item["path"], item["title"]
    forms = [("Comment or ask a question", "comment.yml", "[Comment] "),
             ("Report an error", "error.yml", "[Error] "),
             ("Suggest a source", "source.yml", "[Source] ")]
    links = [(label, issue_link(repo, template, prefix + title, path)) for label, template, prefix in forms]
    if item.get("claims"):
        links.insert(0, ("Check a claim", "../check.html"))
    links.append(("Suggest an edit", f"{repo}/edit/main/{quote(path)}/README.md"))
    found = f'{repo}/issues?{urlencode({"q": f"is:issue {chr(34)}{path}{chr(34)}"})}'
    asks = "".join(f'<button type="button" class="button" data-copy="{esc(text)}">{esc(label)}</button>'
                   for label, text in assistant_requests(item))
    return ('<section id="take-part" class="takepart"><h2>Take part</h2>'
            '<p class="hint">Each button opens a short form on GitHub (sign in first). The owner is told, '
            'and it stays on record, so corrections are open.</p><div class="buttons">'
            + "".join(f'<a class="button" href="{esc(href)}">{esc(label)}</a>' for label, href in links)
            + f'</div><p><a href="{esc(found)}">See what others have said about this page</a></p>'
            '<h3>Ask your AI assistant</h3><p class="hint">Copy a request, then paste it into Claude or '
            'another coding assistant that has your copy of the library.</p>'
            f'<div class="buttons">{asks}</div></section>')


def copy_files(root, path, out):
    """Copy a contribution's files for viewing and download. Links and secret-style files are skipped."""
    source, target = root / path, out / "files" / path
    copied = []
    for file in sorted(source.rglob("*")):
        rel = file.relative_to(source)
        if file.is_symlink() or not file.is_file() or any(p.is_symlink() for p in file.parents
                                                            if source in p.parents):
            continue
        if snl.secret_file(file.name) or "raw" in rel.parts[:-1]:
            continue  # raw/ holds big local downloads that are never committed
        dest = target / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(str(file), str(dest))
        copied.append((rel.as_posix(), file))
    return copied


def file_link(path, rel):
    return "../files/" + quote(f"{path}/{rel}")


def notes_of(files):
    """Extra Markdown files shown on the project page, such as literature.md, with their anchors."""
    docs = [(rel, f) for rel, f in files if f.suffix.lower() == ".md"
            and rel not in ("README.md", "methodology.md") and not rel.startswith("reviews/")]
    return [(rel, f, "doc-" + re.sub(r"[^a-z0-9]+", "-", rel.lower()).strip("-")) for rel, f in docs]


def resolver(path, files, notes, pages=None):
    """Turn a relative link inside a contribution into a safe address on this page, or None.
    'pages' maps other contributions' paths to their page names, so a link such as
    ../../datasets/x/README.md opens that contribution's page. Anything else outside the
    contribution stays plain text."""
    names = {rel for rel, _ in files}
    anchors = {rel: anchor for rel, _, anchor in notes}
    pages = pages or {}

    def link(target):
        target = target[2:] if target.startswith("./") else target
        if not target or target.startswith("/") or "\\" in target:
            return None
        if ".." in target.split("/"):
            full = posixpath.normpath(posixpath.join(path, target))
            folder = full[:-len("/README.md")] if full.endswith("/README.md") else full
            if folder != path and folder in pages:
                return quote(pages[folder])
            return None
        if target in ("README.md", "methodology.md"):
            return "#main"
        if target in anchors:
            return "#" + anchors[target]
        if target in names:
            return file_link(path, target)
        return None

    return link


def project(root, item, out, pages=None, repo=DEFAULT_REPO, glossary=None):
    path, meta = item["path"], item["meta"]
    files = copy_files(root, path, out)
    notes = notes_of(files)
    link = resolver(path, files, notes, pages)
    used = set()

    def md(text):
        return define(markdown(text, link), glossary or {}, used)

    kind = kind_of(item)
    several = next((name for key, _, name, _, _ in KINDS if key == kind), "Other")
    parts = [head(f"{item['title']} · Library", "../") + top("../"),
             f'<main id="main" class="wrap narrow"{members_site.about(item) if MEMBERS else ""}>',
             f'<nav class="crumbs" aria-label="Breadcrumb"><a href="../library.html">Library</a> › '
             f'<a href="../library.html#kind-{kind}">{esc(several)}</a></nav>',
             f'<p class="kicker kindline k-{kind}">{kind_icon(kind)}<a href="../library.html#topic-{item["topic"]}">'
             f'{esc(where_of(item))}</a></p>',
             f'<h1>{esc(item["title"])}</h1><p class="badges">{badges(item)}'
             + (' <span class="badge pin">Pinned</span>' if item["pinned"] else "") + "</p>",
             (members_site.edit_bar(item) if MEMBERS else "") + actions(item), define(bottom_line(item, link), glossary or {}, used)]
    if item["problems"]:
        parts.append(f'<details class="todo"><summary><strong>Fails checks:</strong> {len(item["problems"])} '
                     "thing(s) to fix before it can merge (show details)</summary><ul>"
                     + "".join(f"<li>{esc(p)}</li>" for p in item["problems"]) + "</ul></details>")
    if item.get("gaps"):
        parts.append(f'<details class="todo"><summary><strong>Not yet reviewed:</strong> {len(item["gaps"])} '
                     "open item(s) for a person to check or fill in (show details)</summary><ul>"
                     + "".join(f"<li>{esc(p)}</li>" for p in item["gaps"]) + "</ul></details>")
    parts.append(f'<section><h2>Key facts</h2>{facts(item)}</section>')
    parts.append(f'<article class="prose">{md(without_section(item["body"], BOTTOM_LINE))}</article>')
    for rel, file, anchor in notes:
        text = snl.decode(file.read_bytes())[0]
        title = "" if re.search(r"(?m)^#\s+\S", text) else f"<h2>{esc(rel)}</h2>"
        parts.append(f'<section class="doc prose" id="{anchor}">{title}{md(text)}</section>')
    images = [(rel, f) for rel, f in files if f.suffix.lower() in IMAGES]
    if images:
        parts.append('<section><h2>Charts and maps</h2><div class="gallery">' + "".join(
            f'<figure><a href="{esc(file_link(path, rel))}"><img src="{esc(file_link(path, rel))}" '
            f'alt="{esc(rel)}" loading="lazy"></a><figcaption>{esc(rel)}</figcaption></figure>'
            for rel, _ in images) + "</div></section>")
    tables = [(rel, f) for rel, f in files if f.suffix.lower() in TABLES]
    if tables:
        parts.append("<section><h2>Data</h2>")
        for number, (rel, file) in enumerate(tables):
            table, count = preview(file, TABLES[file.suffix.lower()], number)
            note = f"Showing the first {min(count, PREVIEW_ROWS)} of {count} rows." if count else ""
            parts.append(f"<h3>{esc(rel)}</h3>{table}<p class=\"hint nojs\">{note} </p><p class=\"hint\">"
                         f'<a href="{esc(file_link(path, rel))}" download>Download {esc(rel)}</a></p>')
        parts.append("</section>")
    method = root / path / "methodology.md"
    if method.is_file():
        parts.append(f'<section><h2>Methodology</h2><div class="prose">{markdown(snl.parse(method)[1], link)}</div></section>')
    reviews = sorted((root / path / "reviews").glob("*.md"))
    if reviews:
        rows = []
        for review in reviews:
            info = snl.parse(review)[0]
            rows.append(f"<li><strong>{esc(info.get('role', review.stem))}</strong>: "
                        f"{fact_value(info.get('reviewer', ''))}, verdict {fact_value(info.get('verdict', ''))}</li>")
        parts.append(f'<section><h2>Reviews</h2><ul>{"".join(rows)}</ul></section>')
    parts.append(take_part(item, repo))
    if files:
        parts.append('<section><h2>All files</h2><ul class="files">' + "".join(
            f'<li><a href="{esc(file_link(path, rel))}">{esc(rel)}</a> '
            f'<span class="hint">{max(1, f.stat().st_size // 1024)} KB</span>'
            + (members_site.edit_file(path, rel) if MEMBERS else "") + "</li>" for rel, f in files)
            + "</ul></section>")
    parts.append(handout(item, link, repo))
    parts.append((members_site.source_rows(item) if MEMBERS else "") + "</main>" + foot(path) + scripts("../"))
    return "\n".join(parts)


# ---------- Site pages: to do, data catalog, what's new ----------

def site_page(title, current, body, note):
    return (head(f"{title} · Seattle New Liberal Policy Institute", "") + top("", False, current)
            + f'<main id="main" class="wrap">{body}</main>' + foot(note) + scripts(""))


def link_to(item):
    return f'<a href="pages/{esc(item["page"])}">{esc(item["title"])}</a>'


# ---------- Check claims: one claim at a time, recorded through a GitHub form ----------

def source_url(text):
    """The first web address in a source cell, or ''. Keeps brackets that belong to the address."""
    found = re.search(r"https?://[^\s;<>\"]+", text)
    if not found:
        return ""
    url = found.group(0).rstrip(".,:")
    while url.endswith(")") and url.count(")") > url.count("("):
        url = url[:-1].rstrip(".,:")
    return url


def github_form(repo, path, row):
    """A pre-filled "Check a claim" form (see .github/ISSUE_TEMPLATE/claim-check.yml)."""
    return f"{repo}/issues/new?" + urlencode({
        "template": "claim-check.yml", "title": f"[Claim check] {row['id']}", "project": path,
        "claim": row["id"], "claim_text": " ".join(row["claim"].split())})


# What a person can find, as the "What did you find?" list in claim-check.yml words it: (that wording, the
# button here, what the page then asks for).
CHECK_RESULTS = (
    ("supported: the source says it", "Yes, it says this", "Where did you see it?"),
    ("partly: only some of it holds", "Only partly", "What matches, and what doesn't?"),
    ("unsupported: the source doesn't say it", "No, it doesn't", "What does it say instead?"),
    ("unreachable: I couldn't open the source", "I couldn't open it", "What happened when you tried?"))
CHECK_CONFIRM = ("I opened the source myself and read the part that matters.",
                 "I understand my GitHub username, this name and my note will be public.")

CHECK_TRIED = "I tried to open the source myself."  # instead of the first one, for "I couldn't open it"


def claim_anchor(item, row):
    return f"{item['path'].split('/')[-1]}-{row['id']}"


def waiting_claims(root, items):
    """([(tier, item, row)], counts) for every claim still waiting for a volunteer, best to do first:
    unchecked before unreachable, then with a link, then key and sampled. A claim found partly or not
    supported waits for its owner instead."""
    waiting, counts = [], {"total": 0, "done": 0, "flagged": 0}
    for item in items:
        if not item.get("claims"):
            continue
        _, rows = snl.ledger_table(root / item["path"] / "reviews" / snl.LEDGER_FILE)
        for row in rows:
            if row["_cells"] != len(snl.LEDGER_COLUMNS):
                continue
            counts["total"] += 1
            result = row["result"].lower()
            if result == "supported":
                counts["done"] += 1
                continue
            if result in ("partly", "unsupported"):
                counts["flagged"] += 1
                continue
            rank = (0 if result not in snl.LEDGER_RESULTS else 1, 0 if source_url(row["source"]) else 1,
                    0 if row["must check"].lower() in snl.LEDGER_MUST else 1,
                    item["title"].lower(), int(re.sub(r"\D", "", row["id"]) or 0))
            waiting.append((rank, item, row))
    waiting.sort(key=lambda w: w[0])
    return [("".join(str(n) for n in rank[:3]), item, row) for rank, item, row in waiting], counts


def check_form(repo):
    """The answer form app.js moves into the claim on show. It writes the same text GitHub makes of
    claim-check.yml, so tools/claim_form.py records either one."""
    choices = "".join(
        f'<label class="choice"><input type="radio" name="result" value="{esc(value)}" data-ask="{esc(ask)}">'
        f"<span>{esc(label)}</span></label>" for value, label, ask in CHECK_RESULTS)
    ticks = "".join(f'<label class="tick"><input type="checkbox" name="confirm" value="{esc(text)}"> '
                    f"<span>{esc(text)}</span></label>" for text in CHECK_CONFIRM)
    tried = esc(CHECK_TRIED)
    if MEMBERS:
        send = members_site.CHECK_SEND
        ticks = ticks.replace(esc(CHECK_CONFIRM[1]), esc(members_site.CHECK_CONFIRM))
    else:
        send = ('<div class="buttons"><a class="button primary big" id="sendcheck" target="_blank" '
                f'rel="noopener" href="{esc(repo)}/issues/new">Send my check</a></div>'
                '<p class="hint">GitHub opens with your answer filled in. Sign in if asked, then tap '
                '<strong>Create</strong>. That part is public.</p>')
    where = "" if MEMBERS else f'data-new="{esc(repo)}/issues/new" '
    return (f'<form id="checkform" {where}'
            f'data-labels="{esc(json.dumps(claim_form.FIELDS))}" autocomplete="off" novalidate hidden>'
            f'<fieldset class="choices"><legend>2. Does it say that?</legend>{choices}</fieldset>'
            '<div class="field"><label for="found">3. <span id="ask">Where did you see it?</span></label>'
            '<p class="hint" id="foundhint">The page, table or number, in a sentence or two. If you quote, keep '
            'it under 40 words.</p>'
            f'<textarea id="found" name="found" rows="3" maxlength="{claim_form.MAX_NOTE_CHARS}" '
            f'data-words="{claim_form.MAX_NOTE_WORDS}" aria-describedby="foundhint" '
            'placeholder="Page 12, Table 3 shows 2,120, which matches."></textarea></div>'
            '<div class="field" id="namefield"><label for="checkname">Your name on the member list '
            '<span class="hint">(optional; a first name is fine)</span></label>'
            '<input id="checkname" name="name" maxlength="60"></div>'
            f'<div class="field" id="confirms" data-tried="{tried}">{ticks}</div>'
            '<p id="checkproblem" class="problem" role="alert" hidden></p>'
            f'{send}</form>'
            '<div id="checksent" class="sent" role="status" tabindex="-1" hidden>'
            '<h2>Did you tap Create on GitHub?</h2>'
            '<p class="hint">Your check counts once it is created there. A reply on GitHub confirms it.</p>'
            '<div class="buttons"><button type="button" class="button primary big" data-sent>Yes, next claim</button>'
            '<button type="button" class="button big" data-notsent>Not yet, go back</button></div>'
            '<p class="hint">GitHub opened empty? <button type="button" class="linkbutton" data-copycheck>Copy my '
            'answer</button>, paste it as the description, and use the title '
            '<strong id="checktitle"></strong>.</p></div>')


def claim_card(item, row, repo, tier="", glossary=None):
    must = row["must check"].lower()
    badge = {"key": "Key claim", "sample": "Picked for review"}.get(must, "")
    url = source_url(row["source"])
    before = ""
    if row["result"].lower() == "unreachable":
        before = (f'<p class="hint">{esc(row["checked by"])} couldn&#x27;t open this source: {esc(row["note"])}. '
                  "Can you?</p>")
    hint = ""
    if row["assistant pre-check"]:
        said = re.sub(r"^Assistant:\s*", "", row["assistant pre-check"])
        hint = ('<details><summary>Stuck? Show the AI assistant&#x27;s hint (look yourself first; it is not a '
                f'check)</summary><p>{inline(said)}</p></details>')
    source = (f'<a class="button step" href="{esc(url)}" target="_blank" rel="noopener noreferrer">1. Open the '
              'source</a>') if url else ""
    missing = "" if url else ('<p class="hint">No link is recorded for this source. Search for it by name, or '
                              "record that you couldn&#x27;t open it.</p>")
    return (f'<article class="claim" id="{esc(claim_anchor(item, row))}" data-project="{esc(item["path"])}" '
            f'data-number="{esc(row["id"])}" data-text="{esc(" ".join(row["claim"].split()))}" '
            f'data-tier="{esc(tier)}" data-claim>'
            f'<p class="kicker">{link_to(item)} · claim {esc(row["id"])}'
            + (f' <span class="badge draft">{badge}</span>' if badge else "") + "</p>"
            f'<blockquote class="claimtext">{define(inline(row["claim"]), glossary, set())}</blockquote>'
            f'<p><strong>Look in:</strong> {inline(row["source"])}</p>'
            f'<p><strong>Where:</strong> {inline(row["page, table or field"] or "Not given")}</p>'
            f"{before}{missing}<div class=\"buttons\">{source}"
            f'<a class="button primary" data-record href="{"#" if MEMBERS else esc(github_form(repo, item["path"], row))}">'
            f"2. Record what I found</a></div>{hint}</article>")


# ---------- Skills: what members can ask their AI assistant ----------

# Page groups. A skill not listed here still appears, under "Other".
SKILL_GROUPS = (("Getting started", ("get-involved", "member-setup", "new-contribution", "duplicate-search")),
                ("Doing research", ("framework-search", "add-dataset", "chart-and-map", "methodology-draft",
                                    "write-brief")),
                ("Testing and review", ("source-check", "reproducibility-check", "adversarial-review",
                                        "help-review")),
                ("Building the library", ("improve-tools",)))


def read_skills(root):
    """{name: (what members say, what it does)} from each skill's own file."""
    found = {}
    for path in sorted((root / ".claude" / "skills").glob("*/SKILL.md")):
        text = snl.decode(path.read_bytes())[0].replace("\r\n", "\n")
        say = re.search(r'(?m)^\*\*Members say:\*\*\s*"?(.*?)"?\s*$', text)
        does = re.search(r"(?m)^\*\*What it does:\*\*\s*(.*?)\s*$", text)
        if say and does:
            found[path.parent.name] = (say.group(1), does.group(1))
    return found


def skills_page(root, repo):
    skills = read_skills(root)
    guide = f"{repo}/blob/main/START-HERE.md"
    body = ['<h1>What your assistant can do</h1>'
            '<p>If you use Claude Code or Codex with a copy of the library, just ask in your own words. These are '
            'the jobs it has written instructions for, called skills. You never need their names: copy a sentence, '
            + ('or say your own. <a href="more.html#assistant">Connect your assistant</a>.</p>' if MEMBERS else
               f'or say your own. <a href="{esc(guide)}">How to get set up</a>.</p>') +
            '<p class="hint">No assistant? You can still <a href="check.html">check a claim</a> for free in your '
            'browser. An assistant can be wrong: read what it gives you before you rely on it.</p>']
    listed = {n for _, names in SKILL_GROUPS for n in names}
    groups = list(SKILL_GROUPS) + [("Other", tuple(n for n in skills if n not in listed))]
    for title, names in groups:
        cards = "".join(
            f'<article class="skill"><p class="say">&ldquo;{esc(skills[n][0])}&rdquo;</p><p>{esc(skills[n][1])}</p>'
            f'<div class="buttons"><button type="button" class="button" data-copy="{esc(skills[n][0])}">Copy</button>'
            + ("" if MEMBERS else f'<a class="hint" href="{esc(repo)}/blob/main/.claude/skills/{quote(n)}/SKILL.md">'
                                  "Read its instructions</a>") + "</div></article>" for n in names if n in skills)
        if cards:
            body.append(f'<section><h2>{esc(title)}</h2><div class="skills">{cards}</div></section>')
    if not skills:
        body.append('<p class="empty">No skills yet.</p>')
    return site_page("What your assistant can do", "skills.html", "".join(body), "skills")


# ---------- Get involved: a profile, and the ways to help (GET-INVOLVED.md) ----------

MD_LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
# The labels of .github/ISSUE_TEMPLATE/join.yml and tools/join_form.py: the page writes the same form.
JOIN_INTERESTS = (("housing", "Housing"), ("mobility", "Transportation and mobility"),
                  ("technology", "Technology"), ("markets", "Economy and markets"),
                  ("institutions", "Government and institutions"))
JOIN_SETUPS = (("browser", "Just my browser"), ("web", "Claude Code in my browser"),
               ("computer", "An AI assistant on my computer"), ("unsure", "Not sure yet"))


def way_card(way):
    start = MD_LINK.search(way["start here"])
    tasks = MD_LINK.search(way["starter tasks"])
    ask = way["ask your assistant"].strip('"\u201c\u201d')
    buttons = ""
    if start:
        buttons += (f'<a class="button primary" href="{esc(start.group(2))}">{esc(start.group(1))}</a>')
    if tasks:
        buttons += f'<a class="button" href="{esc(tasks.group(2))}">Starter tasks</a>'
    buttons += f'<button type="button" class="button" data-copy="{esc(ask)}">Copy for your assistant</button>'
    return (f'<article class="way" id="way-{esc(way["key"])}" data-way="{esc(way["key"])}">'
            f'<h3>{esc(way["title"])}</h3><p class="lead">{inline(way["in short"])}</p>'
            f'<dl><dt>Good for</dt><dd>{inline(way["good for"])}</dd><dt>Time</dt><dd>{inline(way["time"])}</dd>'
            f'<dt>You need</dt><dd>{inline(way["you need"])}</dd>'
            f'<dt>Ask your assistant</dt><dd>&ldquo;{esc(ask)}&rdquo;</dd></dl>'
            f'<div class="buttons">{buttons}</div>'
            f'<details><summary>How it works</summary>{markdown(way["steps"])}</details></article>')


def join_page(root, repo):
    ways = snl.read_ways(root)
    form = f"{repo}/issues/new?template=join.yml"

    def boxes(name, options):
        return "".join(f'<label class="tick"><input type="checkbox" name="{name}" value="{esc(key)}" '
                       f'data-label="{esc(label)}"> {esc(label)}</label>' for key, label in options)

    setups = "".join(f'<label class="tick"><input type="radio" name="setup" value="{esc(key)}" '
                     f'data-label="{esc(label)}"' + (" checked" if key == "unsure" else "") + f'> {esc(label)}</label>'
                     for key, label in JOIN_SETUPS)
    body = [
        '<h1>Get involved</h1>'
        '<p class="lead">The library is written by volunteers: people who check facts, find data, research '
        'questions before a council vote, write briefs and build the tools. Tell us a little about yourself, '
        'pick how you&#x27;d like to help, and we&#x27;ll point you to where to start.</p>'
        f'<p class="hint">No time for a profile? Skip to the <a href="#ways">ways to help</a>, or just '
        '<a href="check.html">check a claim</a>: it takes five minutes and nothing to install.</p>',
        '<section class="profile" aria-labelledby="about"><h2 id="about">1. About you</h2>'
        '<p class="warn"><strong>Everything you send is public,</strong> on GitHub and the member list, and stays '
        'in the history. Please leave out emails, phone numbers, links, employer contacts and Discord usernames. '
        'Every field is optional.</p>'
        '<form id="joinform" autocomplete="off">'
        '<label>GitHub username <span class="hint">(for your assistant; the GitHub form knows it already)</span>'
        '<input name="handle" maxlength="39" pattern="[A-Za-z0-9](?:[A-Za-z0-9]|-(?=[A-Za-z0-9])){0,38}"></label>'
        '<label>Name to show <span class="hint">(a first name or nickname is fine)</span>'
        '<input name="name" maxlength="60"></label>'
        f'<label>Areas of expertise <span class="hint">(up to {snl.MAX_EXPERTISE}, separated by semicolons)</span>'
        '<input name="expertise" placeholder="transit planning; GIS; housing finance"></label>'
        f'<label>Work or study background <span class="hint">(one line; say what you know, not who you work '
        f'for, if you prefer)</span><input name="background" maxlength="{snl.BACKGROUND_CHARS}" '
        'placeholder="Urban planning graduate student; five years in transportation consulting"></label>'
        f'<fieldset><legend>Topics you care about</legend>{boxes("interests", JOIN_INTERESTS)}</fieldset>'
        '<fieldset><legend>How you&#x27;d like to help</legend>'
        f'{boxes("ways", [(w["key"], w["title"]) for w in ways])}</fieldset>'
        f'<fieldset><legend>How you&#x27;ll work</legend>{setups}</fieldset>'
        '<p class="hint" id="problem" role="alert" hidden></p>'
        '<div class="buttons">'
        f'<a class="button primary" id="sendjoin" href="{esc(form)}" target="_blank" rel="noopener">Send to '
        'GitHub</a>'
        '<button type="button" class="button" id="copyjoin">Copy for your AI assistant</button></div>'
        '<p class="hint"><strong>Send to GitHub</strong> opens a filled-in form (sign in if asked, then click '
        '<strong>Create</strong>). It adds you to the member list once a maintainer approves, and the reply '
        'says where to start. <strong>Copy for your AI assistant</strong> gives Claude Code or Codex the same '
        'details, so it can add you and walk you through your first task. Your answers stay in this browser '
        'until you send them.</p></form></section>',
        f'<section id="ways" aria-labelledby="waysh"><h2 id="waysh">2. Ways to help</h2>'
        f'<p class="hint" id="waysnote">{len(ways)} ways, from five minutes in a browser to owning a piece of '
        'research. The ones you tick above move to the top. The same list is in '
        f'<a href="{esc(repo)}/blob/main/{snl.WAYS_FILE}">{snl.WAYS_FILE}</a>, for people and assistants alike.</p>'
        f'<div class="ways">{"".join(way_card(w) for w in ways)}</div></section>',
        '<section aria-labelledby="side"><h2 id="side">3. The library and your assistant, side by side</h2>'
        '<p>With a copy of the library on your computer, run <code>python tools/snl.py serve</code> and open '
        '<code>http://127.0.0.1:8765</code>. It is this website, built from your copy, and it rebuilds a few seconds '
        'after you or your assistant save a file, so you see your work as it will look.</p>'
        '<ul><li><strong>Claude desktop app:</strong> ask &ldquo;Show me the library in the browser pane.&rdquo; '
        'It opens beside the chat.</li>'
        '<li><strong>Claude Code in a terminal, Codex or another assistant:</strong> ask it to run the command, '
        'then open the address in your browser next to it.</li>'
        f'<li><strong>New to all this?</strong> <a href="{esc(repo)}/blob/main/START-HERE.md">START-HERE.md</a> '
        'gets you set up.</li></ul></section>']
    return site_page("Get involved", "join.html", "".join(body), "get involved")


def claims_page(root, items, repo):
    """The waiting claims, one at a time. app.js shuffles claims of equal priority, so visitors don't all
    start on the same one, and lets people answer here. Without it, the button opens GitHub's own form."""
    waiting, counts = waiting_claims(root, items)
    flagged = counts["flagged"]
    body = ['<h1>Check a claim</h1>'
            '<p>Does the source really say that? Open it, look, and tell us what you see. No expertise needed. '
            + ("" if MEMBERS else 'To send it you need a free <a href="https://github.com/signup">GitHub account</a>.')
            + "</p>"
            + f'<p class="hint">{counts["done"]} of {plural(counts["total"], "claim")} checked and supported so far.'
            + (f" {flagged} found a problem and wait for the owner to fix." if flagged else "")
            + ' <span id="mychecks"></span></p>']
    if waiting:
        body.append('<div class="claimnav" id="claimnav" hidden>'
                    '<button type="button" class="button" data-prev>Previous</button>'
                    '<button type="button" class="button" data-next>Skip</button>'
                    '<span class="hint" id="claimcount"></span>'
                    '<button type="button" class="button" data-all aria-pressed="false">Show all</button></div>')
        body.append('<p id="alldone" class="empty" hidden>You have sent a check for every claim waiting here. '
                    'Thank you. <a href="join.html#ways">Other ways to help</a></p>')
        glossary = load_glossary(root)
        body.extend(claim_card(item, row, repo, tier, glossary) for tier, item, row in waiting)
        body.append(check_form(repo))
    else:
        body.append('<p class="empty">Every claim has been checked. Thank you.</p>')
    return site_page("Check a claim", "check.html", "".join(body), "check claims")


# ---------- Home: one small thing to do, then what the library is ----------

HOME_PICKS = 5  # claims the home page can open with; app.js picks one, so visitors see different ones


def start_page(root, items, repo):
    waiting, counts = waiting_claims(root, items)
    body = ['<div class="hello"><h1>Is that really what the source says?</h1>'
            '<p class="lead">Volunteers here research housing, transportation and government decisions around '
            'Puget Sound. Every fact needs a person to check it. You can do one in about five minutes, with no '
            'expertise.</p></div>']
    # A first check should be easy to start: a link to open, no word from the glossary, then the shortest.
    glossary = load_glossary(root)

    def hardness(entry):
        tier, _, row = entry
        jargon = set()
        define(inline(row["claim"]), glossary, jargon)
        return not source_url(row["source"]), bool(jargon), tier, len(row["claim"])

    picks = [(item, row) for _, item, row in sorted(waiting, key=hardness)[:HOME_PICKS]]
    if picks:
        cards = "".join(
            f'<div data-pick="{esc(claim_anchor(item, row))}"' + (" hidden" if number else "") + ">"
            f'<blockquote class="claimtext">{inline(row["claim"])}</blockquote>'
            f'<p class="hint">From: {link_to(item)}</p>'
            f'<a class="button primary big" href="check.html#{esc(claim_anchor(item, row))}">Check this claim</a></div>'
            for number, (item, row) in enumerate(picks))
        percent = round(100 * counts["done"] / counts["total"])
        body.append(
            f'<section class="startcard" aria-labelledby="try"><h2 id="try" class="kicker">A claim to check</h2>{cards}'
            f'<div class="progress"><span class="track"><span style="width:{percent}%"></span></span>'
            f'<span class="hint">{counts["done"]} of {plural(counts["total"], "claim")} checked. '
            '<span id="mychecks"></span></span></div></section>')
    else:
        body.append('<section class="startcard"><p>Every claim has been checked for now.</p>'
                    '<a class="button primary big" href="join.html#ways">Other ways to help</a></section>')
    body.append('<section id="install" class="install" hidden><p><strong>Keep this on your phone.</strong> Add it to '
                'your home screen to open it like an app.</p><button type="button" class="button" data-install>Add '
                'to home screen</button></section>')
    tiles = ((issue_link(repo, "question.yml", "[Question idea] "), "Suggest a question",
              "Is a vote or plan coming up that needs research?"),
             (issue_link(repo, "source.yml", "[Source] "), "Share a source",
              "Know a study or dataset we should use?"),
             ("join.html", "More ways to help", "Add data, write a brief, review work or improve this site."))
    if MEMBERS:
        tiles = members_site.TILES
    body.append('<section><h2>Other quick ways to help</h2><div class="tiles">' + "".join(
        f'<a class="tile" href="{esc(href)}"><strong>{esc(title)}</strong><span>{esc(text)}</span></a>'
        for href, title, text in tiles) + "</div></section>")
    if upcoming(items):
        body.append(coming_up(items))
    pinned = sorted([i for i in items if i["pinned"]], key=lambda i: (i["next_date"] or "9999", i["title"].lower()))
    if pinned:
        body.append('<section><h2>What we&#x27;re working on</h2><div class="cards">'
                    + "".join(card(i) for i in pinned[:3]) + "</div></section>")
    body.append('<section><h2>In the library</h2><nav class="kinds" aria-label="Kinds of work">'
                + kind_tiles(items, "library.html", empty=False) + "</nav></section>")
    return site_page("Home", "index.html", "".join(body), plural(len(items), "project") + " in the library")


def more_page(repo):
    def links(rows):
        return '<ul class="morelist">' + "".join(
            f'<li><a href="{esc(href)}"><strong>{esc(title)}</strong><span>{esc(text)}</span></a></li>'
            for href, title, text in rows) + "</ul>"

    body = ['<h1>More</h1>',
            links((("data.html", "Data", "Every dataset in the library, to browse and download"),
                   ("todo.html", "To do", "Open work: sources to open, reviews waiting"),
                   ("changes.html", "What's new", "Recent changes to the library"),
                   ("skills.html", "Skills", "What to ask an AI assistant to do with the library"))),
            '<h2>Tell us something</h2>',
            links(((issue_link(repo, "question.yml", "[Question idea] "), "Suggest a question", "A decision we should research"),
                   (issue_link(repo, "source.yml", "[Source] "), "Share a source", "A study or dataset we should use"),
                   (issue_link(repo, "error.yml", "[Error] "), "Report a mistake", "Something here is wrong"))),
            '<section id="app"><h2>Keep this on your phone</h2>'
            '<p id="install" hidden><button type="button" class="button primary" data-install>Add to home '
            'screen</button></p>'
            '<ul><li><strong>Android:</strong> open the browser menu, then <strong>Add to Home screen</strong> or '
            '<strong>Install app</strong>.</li><li><strong>iPhone:</strong> tap <strong>Share</strong>, then '
            '<strong>Add to Home Screen</strong>.</li></ul>'
            '<p class="hint">Pages you have opened still work without a connection. Your drafts and marks stay on this '
            'device.</p></section>',
            '<section><h2>About</h2><p>The Seattle New Liberal Policy Institute (working name) is a volunteer '
            'research library. The mission chooses the questions; evidence decides the answers. '
            f'<a href="{esc(repo)}/blob/main/START-HERE.md">How it works</a> · <a href="{esc(repo)}">Everything on '
            'GitHub</a></p></section>']
    return site_page("More", "more.html", "".join(body), "more")


def offline_page():
    return site_page("You're offline", "", '<h1>You&#x27;re offline</h1><p>This page hasn&#x27;t been opened on this '
                     'device yet, so there is no copy to show. Try again once you&#x27;re connected.</p>'
                     '<p><a class="button primary" href="index.html">Home</a></p>', "offline")


# ---------- The app: an icon on the home screen, and pages that open without a connection ----------

ICONS = Path(__file__).resolve().parent / "icons"
# Kept on the device from the first visit. Other pages are kept as they are opened.
SHELL = ("index.html", "check.html", "join.html", "more.html", "offline.html", "style.css", "app.js",
         "manifest.webmanifest", "icons/icon-192.png")


def manifest():
    def icon(name, size, purpose="any"):
        return {"src": f"icons/{name}.png", "sizes": f"{size}x{size}", "type": "image/png", "purpose": purpose}

    return json.dumps({
        "name": "Seattle New Liberal Policy Institute", "short_name": "SNL Library",
        "description": "Check facts and read local policy research for the Puget Sound area.",
        "id": "./index.html", "start_url": "./index.html", "scope": "./", "display": "standalone",
        "background_color": "#f7f7f5", "theme_color": "#0b5cad",
        "icons": [icon("icon-192", 192), icon("icon-512", 512), icon("icon-maskable", 512, "maskable")],
        "shortcuts": [{"name": "Check a claim", "url": "./check.html"}, {"name": "Library", "url": "./library.html"}],
    }, indent=2) + "\n"


def service_worker(out):
    """sw.js, with a version that changes whenever the pages it keeps do."""
    digest = hashlib.sha256()
    for name in SHELL:
        digest.update((out / name).read_bytes())
    return (WORKER.replace("__VERSION__", digest.hexdigest()[:12])
            .replace("__SHELL__", json.dumps(["./"] + list(SHELL))))


def plural(count, word):
    return f"{count} {word}" + ("" if count == 1 else "s")


def todo_page(items, people):
    """Every open item across the library, by what it's waiting for and who can do it."""
    people = people or {}
    reviewers = {role: {h for h, p in people.items() if role in as_list(p.get("reviews"))}
                 for role in snl.REVIEW_KINDS}
    groups = {"check": [], "open": [], "owner": [], "data": [], "claims": [], "returned": []}
    members = set(people)
    for item in sorted(items, key=lambda i: i["title"].lower()):
        if item["stage"] == "public":
            continue
        meta = item["meta"]
        owner = str(meta.get("owner", ""))
        authors = {owner} | set(as_list(meta.get("contributors")))
        tags = item.get("gap_tags", [])
        needs = []
        if item["problems"]:
            needs.append(plural(len(item["problems"]), "failing check"))
        if "unchecked" in tags:
            needs.append("sign off as read and cleaned")
        if tags.count("unopened"):  # "Opened by" is whoever opened it, so any member can
            groups["open"].append((members, f'{link_to(item)} <span class="hint">'
                                            f'{esc(plural(tags.count("unopened"), "source"))} to open</span>'))
        if tags.count("todo"):
            needs.append(plural(tags.count("todo"), "other TODO"))
        if needs:
            groups["owner"].append(({owner}, f'{link_to(item)} <span class="hint">{esc(owner)}: '
                                              f'{esc("; ".join(needs))}</span>'))
        claims = item.get("claims")
        if claims and claims["checked"] < claims["claims"]:
            must = claims["must"] - claims["must_checked"]
            left = claims["claims"] - claims["checked"]
            groups["check"].append((members, f'{link_to(item)} <span class="hint">'
                                    f'{esc(plural(left, "claim"))} to check'
                                    + (f', {must} of them must-check' if must else "")
                                    + ': <a href="check.html">check one</a></span>'))
        reviews = item.get("reviews", {})
        for role in snl.REVIEW_KINDS:
            if item["type"] not in snl.REVIEWS_FOR[role]:
                continue
            found = reviews.get(role)
            if not found:
                groups[role].append((reviewers[role] - authors, f'{link_to(item)} <span class="hint">'
                                     f'start with <code>python tools/snl.py review {esc(item["path"])} '
                                     f'{role}</code></span>'))
            elif found[1] != "pass":
                groups["returned"].append(({owner}, f'{link_to(item)} <span class="hint">{esc(found[0])} '
                                                    f'asked for changes in the {role} review</span>'))
    names = sorted(set(people) | {str(i["meta"].get("owner", "")) for i in items if i["meta"].get("owner")})
    choose = ('<label class="who">Show what <select id="who"><option value="">everyone</option>'
              + "".join(f'<option value="{esc(n)}">{esc(n)}</option>' for n in names)
              + '</select> can do</label>')
    titles = {"check": ("Claims anyone can check", "Open a source and say whether it supports the claim. The Check "
                                                  "claims page shows them one at a time."),
              "open": ("Sources anyone can open", "Open each source in the project's Sources table, check it says "
                                                  "what the claim says, and put your GitHub username in its "
                                                  "“Opened by” cell. You don't need to be the owner. If it "
                                                  "doesn't match, or the link is broken, tell the owner instead."),
              "owner": ("Waiting on the owner", "Sign-offs, TODOs and failing checks. Only the owner can fill "
                                                "these in."),
              "data": ("Waiting for a data review", "Numbers, files and scripts, checked by a data reviewer who "
                                                    "didn't write the work."),
              "claims": ("Waiting for a claims review", "What the text says, checked against its sources by a "
                                                        "claims reviewer who didn't write the work."),
              "returned": ("Changes asked by a reviewer", "The owner revises the work, then asks for the review "
                                                          "again.")}
    body = ['<h1>What needs doing</h1><p class="hint">Everything open across the library, by what it is '
            'waiting for. Pick a name to see what that person can do.</p>'
            '<p>New here? The first two lists are open to every member, with no expertise needed.</p>', choose]
    for key, (title, hint) in titles.items():
        rows = groups[key]
        body.append(f'<section class="todolist"><h2>{esc(title)} <span class="count">{len(rows)}</span></h2>'
                    f'<p class="hint">{esc(hint)}</p>')
        body.append('<ul class="rows">' + "".join(
            f'<li class="row" data-who="{esc(" ".join(sorted(who)))}">{text}</li>' for who, text in rows)
            + "</ul>" if rows else '<p class="empty">Nothing waiting.</p>')
        body.append("</section>")
    body.append('<p id="nomatch" class="empty" hidden>Nothing for this person right now.</p>')
    return site_page("What needs doing", "todo.html", "".join(body), "to do")


def as_list(value):
    return snl.as_list(value)


def coverage(root, item):
    """'first–last' year across a dataset's tables, from a column named like 'year', or ''."""
    years = []
    for path in sorted((root / item["path"]).glob("*.csv")):
        try:
            rows = list(csv.reader(io.StringIO(snl.decode(path.read_bytes())[0])))
        except csv.Error:
            continue
        if not rows:
            continue
        columns = [i for i, h in enumerate(rows[0]) if re.search(r"(?i)(^|_)year$", h.strip())]
        for row in rows[1:]:
            for i in columns:
                cell = row[i].strip() if i < len(row) else ""
                if re.fullmatch(r"(19|20)\d\d", cell):
                    years.append(int(cell))
    return f"{min(years)}–{max(years)}" if years else ""


def row_count(root, item):
    total = 0
    for path in (root / item["path"]).glob("*.csv"):
        total += max(0, len([line for line in snl.decode(path.read_bytes())[0].splitlines() if line.strip()]) - 1)
    return total


def first_source(item):
    rows = snl.table_rows(snl.sections(item["body"]).get("Sources", ""))
    return plain(rows[0][1], 90) if rows and len(rows[0]) > 1 else ""


def terms(value):
    text = ", ".join(value) if isinstance(value, list) else str(value or "")
    if not snl.filled(text):
        return '<span class="missing">Not confirmed</span>'
    return esc(text.split(" (")[0])


def used_by(dataset, items):
    slug = dataset["path"].split("/")[-1]
    return [i for i in items if i is not dataset and (
        f"datasets/{slug}" in i.get("text", "") or dataset["path"] in as_list(i["meta"].get("datasets")))]


def data_page(root, items):
    datasets = sorted((i for i in items if i["type"] == "dataset"), key=lambda i: i["title"].lower())
    rows = []
    for d in datasets:
        users = used_by(d, items)
        years, count, source = dataset_facts(root, d)
        rows.append(
            f'<tr class="item" data-search="{esc(d["search"][:4000])}"><td>{link_to(d)}</td>'
            f'<td>{esc(years or "—")}</td><td>{esc(snl.LEVELS.get(d["level"], "—"))}</td>'
            f'<td>{esc(source or "—")}</td><td>{terms(d["meta"].get("license"))}</td>'
            f'<td>{esc(d["meta"].get("retrieved") or "—")}</td><td class="num">{count:,}</td>'
            f'<td>{review_fact(d.get("reviews", {}).get("data"))}</td>'
            f'<td>{", ".join(link_to(u) for u in users) or "—"}</td></tr>')
    table = ('<div class="tablewrap"><table class="catalog"><thead><tr><th>Dataset</th><th>Years</th>'
             '<th>Area</th><th>Source</th><th>Terms</th><th>Retrieved</th><th>Rows</th><th>Data review</th>'
             '<th>Used by</th></tr></thead><tbody>' + "".join(rows) + "</tbody></table></div>"
             ) if rows else '<p class="empty">No datasets yet.</p>'
    body = ('<h1>Data catalog</h1><p class="hint">Every dataset in the library, so you can reuse one instead '
            'of downloading the same data again. Each has a data dictionary and a script that rebuilds it. '
            'Sharing terms follow <code>governance/data-policy.md</code>.</p>'
            '<label class="search inline"><span class="sr">Search datasets</span><input id="q" type="search" '
            'placeholder="Search datasets" autocomplete="off"></label>' + table
            + '<p id="nomatch" class="empty" hidden>No matches.</p>')
    return site_page("Data catalog", "data.html", body, f"{len(datasets)} dataset(s)")


CORRECTION = re.compile(r"(?i)^(correct(ion)?|fix(es|ed)?)\b")


def history(root, limit=80):
    """(date, short id, subject, changed paths) for recent changes to library work, newest first."""
    out = snl.git(root, "log", "--no-merges", f"-n{limit}", "--format=%x1e%cs%x1f%h%x1f%s", "--name-only",
                  "--", "library", "approved", "publications") or ""
    found = []
    for chunk in out.split("\x1e"):
        lines = [line for line in chunk.strip().splitlines() if line.strip()]
        if lines and lines[0].count("\x1f") == 2:
            when, short, subject = lines[0].split("\x1f")
            found.append((when, short, subject, lines[1:]))
    return found


def changes_page(root, items, repo):
    by_path = {i["path"]: i for i in items}
    entries = []
    for when, short, subject, paths in history(root):
        touched = []
        for path in paths:
            item = by_path.get(snl.group_key(path))
            if item and item not in touched:
                touched.append(item)
        mark = ' <span class="badge draft">Correction</span>' if CORRECTION.match(subject) else ""
        entries.append(f'<li class="row"><span class="when">{esc(when)}</span><span class="what">'
                       f'{esc(subject)}{mark}<span class="hint">{", ".join(link_to(i) for i in touched)}</span>'
                       + "</span>" + ("" if MEMBERS else f'<a class="hint" href="{esc(repo)}/commit/{esc(short)}">'
                                                         f"{esc(short)}</a>") + "</li>")
    body = ('<h1>What\'s new and corrected</h1><p class="hint">Recent changes to the research, newest first. '
            'Corrections are marked, because errors are fixed, dated and logged in the open.</p>'
            + (f'<ul class="rows changes">{"".join(entries)}</ul>' if entries
               else '<p class="empty">No history available. The site was built outside a Git copy.</p>'))
    return site_page("What's new", "changes.html", body, f"{len(entries)} recent change(s)")


# ---------- Build ----------

def build(root, out, members=False):
    """Write the website into 'out' and return the path of its home page. With 'members', it is the private
    version that service/ puts behind a sign-in, with ways to save changes built in."""
    global MEMBERS
    MEMBERS = members
    try:
        return write_site(root, out)
    finally:
        MEMBERS = False


def write_site(root, out):
    root, out = Path(root).resolve(), Path(out).resolve()
    if out == root or out in root.parents:
        sys.exit("--out must be a new folder, not the repository or a folder above it")
    if out.exists() and any(out.iterdir()) and not (out / MARKER).is_file():
        sys.exit(f"{out} already holds other files. Choose an empty folder with --out.")
    if out.exists():
        shutil.rmtree(str(out))
    (out / "pages").mkdir(parents=True)
    (out / MARKER).write_text("Built by 'python tools/snl.py site'. Safe to delete.\n", encoding="utf-8")
    items = enrich(root, snl.catalog(root), snl.check(root))
    pages = {item["path"]: item["page"] for item in items}
    repo = repo_url(root)
    glossary = load_glossary(root)
    for item in items:
        snl.write(out / "pages" / item["page"], project(root, item, out, pages, repo, glossary))
    snl.write(out / "index.html", start_page(root, items, repo))
    snl.write(out / "library.html", library_page(root, items, repo))
    snl.write(out / "more.html", members_site.you_page() if MEMBERS else more_page(repo))
    snl.write(out / "offline.html", offline_page())
    snl.write(out / "todo.html", todo_page(items, snl.read_people_safely(root)))
    snl.write(out / "check.html", claims_page(root, items, repo))
    snl.write(out / "skills.html", skills_page(root, repo))
    snl.write(out / "join.html", members_site.ways_page() if MEMBERS else join_page(root, repo))
    if MEMBERS:
        members_site.write_extras(root, out, items)
    snl.write(out / "data.html", data_page(root, items))
    snl.write(out / "changes.html", changes_page(root, items, repo))
    events = upcoming(items)
    snl.write(out / "calendar.ics", ics(events, repo))
    for item in events:
        snl.write(out / calendar_name(item), ics([item], repo))
    snl.write(out / "style.css", STYLE)
    snl.write(out / "app.js", SCRIPT.replace("__OVERVIEW__", str(OVERVIEW_ROWS)))
    shutil.copytree(str(ICONS), str(out / "icons"))
    snl.write(out / "manifest.webmanifest", manifest())
    snl.write(out / "sw.js", members_site.WORKER if MEMBERS else service_worker(out))
    return out / "index.html"


def search_list(root):
    """What the assistant connection (service/) searches: one short entry for each project."""
    items = enrich(Path(root).resolve(), snl.catalog(root), [])
    return [{"path": item["path"], "title": item["title"], "kind": item["type"], "topic": snl.TOPICS[item["topic"]],
             "level": snl.LEVELS.get(item["level"], item["level"]), "owner": str(item["meta"].get("owner", "")),
             "summary": item["summary"], "words": plain(item["text"], 4000)} for item in items]


WORKER = r"""// Keeps the library readable without a connection. The network always comes first, so a page is never
// older than it has to be; the kept copy is used only when the network fails or is very slow.
'use strict';
// Every project of this owner shares one web address, so only caches with this prefix are ours to delete.
var PREFIX = 'snl-library-', CACHE = PREFIX + '__VERSION__', SHELL = __SHELL__;
var SCOPE = new URL('./', self.location).href;

self.addEventListener('install', function (event) {
  event.waitUntil(caches.open(CACHE).then(function (c) { return c.addAll(SHELL); })
    .then(function () { return self.skipWaiting(); }));
});

self.addEventListener('activate', function (event) {
  event.waitUntil(caches.keys().then(function (names) {
    return Promise.all(names.filter(function (n) { return n.indexOf(PREFIX) === 0 && n !== CACHE; })
      .map(function (n) { return caches.delete(n); }));
  }).then(function () { return self.clients.claim(); }));
});

self.addEventListener('fetch', function (event) {
  var request = event.request, url = request.url.split('#')[0];
  // Downloads and interactive models (files/) can be large: leave them to the browser.
  if (request.method !== 'GET' || url.indexOf(SCOPE) !== 0 || url.indexOf(SCOPE + 'files/') === 0) { return; }
  var kept = function () { return caches.match(request, { ignoreSearch: true }); };
  var fresh = fetch(request).then(function (response) {
    if (response.ok && response.type === 'basic') {
      var copy = response.clone();
      event.waitUntil(caches.open(CACHE).then(function (c) { return c.put(url, copy); }));
    }
    return response;
  });
  event.respondWith(new Promise(function (resolve, reject) {
    var timer = setTimeout(function () { kept().then(function (r) { if (r) { resolve(r); } }); }, 5000);
    fresh.then(function (r) { clearTimeout(timer); resolve(r); }, function (error) {
      clearTimeout(timer);
      kept().then(function (r) {
        return r || (request.mode === 'navigate' ? caches.match('offline.html') : null);
      }).then(function (r) { if (r) { resolve(r); } else { reject(error); } });
    });
  }));
});
"""

SCRIPT = r"""(function () {
  'use strict';
  // Served on this computer by 'python tools/snl.py serve': reload after each rebuild (build.txt changes).
  var here = document.currentScript && document.currentScript.src;
  if (here && /^https?:$/.test(location.protocol) && /^(127\.0\.0\.1|localhost|\[::1\])$/.test(location.hostname)) {
    var stampUrl = new URL('build.txt', here).href, lastStamp = null;
    setInterval(function () {
      fetch(stampUrl, { cache: 'no-store' }).then(function (r) { return r.ok ? r.text() : null; }).then(function (t) {
        if (t === null) { return; }
        if (lastStamp !== null && t !== lastStamp) { location.reload(); }
        lastStamp = t;
      }).catch(function () { /* the server is rebuilding or stopped */ });
    }, 2000);
  }
  // The published site keeps pages for reading offline (sw.js). The local one always shows the latest save.
  try {
    if (here && location.protocol === 'https:' && 'serviceWorker' in navigator) {
      navigator.serviceWorker.register(new URL('sw.js', here).href).catch(function () { /* not essential */ });
    }
  } catch (e) { /* refused inside some embedded pages: the site works without it */ }
  // Links from before the library had its own page: index.html#topic-housing.
  if (document.querySelector('.startcard') && /^#(topic-|directory$)/.test(location.hash)) {
    location.replace('library.html' + location.hash);
    return;
  }
  // "Add to home screen", where the browser offers it.
  var installBox = document.getElementById('install'), offer = null;
  if (installBox) {
    window.addEventListener('beforeinstallprompt', function (event) {
      event.preventDefault(); offer = event; installBox.hidden = false;
    });
    window.addEventListener('appinstalled', function () { installBox.hidden = true; });
    installBox.querySelector('[data-install]').addEventListener('click', function () {
      if (offer) { offer.prompt(); offer = null; installBox.hidden = true; }
    });
  }

  // Everything shown from the data is set with textContent, never as HTML.
  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) { e.className = cls; }
    if (text !== undefined) { e.textContent = text; }
    return e;
  }

  // ---------- Saved and read marks: kept in this browser only ----------
  var KEY = 'snl-library';
  function load() { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { return {}; } }
  function store(data) { try { localStorage.setItem(KEY, JSON.stringify(data)); return true; } catch (e) { return false; } }
  var canStore = store(load());
  function marks(kind) { return load()[kind] || {}; }
  function setMark(kind, path, on) {
    var data = load(); data[kind] = data[kind] || {};
    if (on) { data[kind][path] = 1; } else { delete data[kind][path]; }
    store(data);
  }

  // ---------- Copy buttons: citations and requests for an AI assistant ----------
  function copied(button) {
    button.dataset.label = button.dataset.label || button.textContent;
    button.textContent = 'Copied';
    setTimeout(function () { button.textContent = button.dataset.label; }, 1600);
  }
  function copy(text, button) {
    function fallback() {
      var area = el('textarea'); area.value = text; area.setAttribute('readonly', '');
      area.style.position = 'fixed'; area.style.opacity = '0'; document.body.appendChild(area); area.select();
      var ok = false; try { ok = document.execCommand('copy'); } catch (e) { ok = false; }
      document.body.removeChild(area);
      if (ok) { copied(button); } else { window.prompt('Copy this text:', text); }
    }
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(text).then(function () { copied(button); }, fallback);
    } else { fallback(); }
  }
  document.querySelectorAll('[data-copy]').forEach(function (b) {
    b.addEventListener('click', function () { copy(b.getAttribute('data-copy'), b); });
  });

  // ---------- Project page: Save for later, Mark as read ----------
  var bar = document.querySelector('.actions[data-path]');
  if (bar && canStore) {
    var here = bar.getAttribute('data-path');
    [['save', 'saved', 'Save for later', '★ Saved'], ['read', 'read', 'Mark as read', '✓ Read']].forEach(function (t) {
      var b = bar.querySelector('[data-' + t[0] + ']');
      if (!b) { return; }
      function show() {
        var on = !!marks(t[1])[here];
        b.setAttribute('aria-pressed', String(on)); b.textContent = on ? t[3] : t[2];
      }
      b.addEventListener('click', function () { setMark(t[1], here, !marks(t[1])[here]); show(); });
      b.hidden = false; show();
    });
  }

  // ---------- Library and data pages: search, kind, topic and saved filters ----------
  var q = document.getElementById('q'), savedChip = document.querySelector('[data-saved-filter]'),
      topicBox = document.getElementById('topic'), tiles = document.querySelectorAll('#main > .kinds [data-kind]'),
      OVERVIEW = __OVERVIEW__, kind = '', onlySaved = false;
  function decorate() {
    var saved = marks('saved'), read = marks('read');
    document.querySelectorAll('.item[data-path]').forEach(function (item) {
      var p = item.getAttribute('data-path'), meta = item.querySelector('.meta');
      item.querySelectorAll('.mine').forEach(function (x) { x.parentNode.removeChild(x); });
      [[read, 'Read'], [saved, 'Saved']].forEach(function (m) {
        if (m[0][p] && meta) { meta.insertBefore(el('span', 'badge mine', m[1]), meta.firstChild); }
      });
      item.classList.toggle('is-read', !!read[p]);
    });
  }
  function apply() {
    if (!q) { return; }
    var words = (q.value || '').toLowerCase().split(/\s+/).filter(Boolean), topic = topicBox ? topicBox.value : '',
        saved = marks('saved'), counts = {}, total = 0, shown = 0;
    // The first few of each kind, unless the reader asked for one kind or is looking for something.
    var short = !kind && !words.length && !onlySaved;
    document.querySelectorAll('.item').forEach(function (item) {
      var is = item.getAttribute('data-type') || '', ok = (!topic || item.getAttribute('data-topic') === topic) &&
        (!onlySaved || saved[item.getAttribute('data-path')]) &&
        words.every(function (w) { return item.getAttribute('data-search').indexOf(w) >= 0; });
      if (ok) { counts[is] = (counts[is] || 0) + 1; total++; }
      ok = ok && (!kind || is === kind);
      if (ok) { shown++; }
      item.hidden = !ok || (short && tiles.length > 0 && counts[is] > OVERVIEW);
    });
    tiles.forEach(function (tile) {
      var is = tile.getAttribute('data-kind');
      tile.querySelector('.count').textContent = is ? counts[is] || 0 : total;
      tile.classList.toggle('none', !(is ? counts[is] : total));
      if (is === kind) { tile.setAttribute('aria-current', 'true'); } else { tile.removeAttribute('aria-current'); }
    });
    document.querySelectorAll('.kind').forEach(function (sec) {
      var is = sec.getAttribute('data-kind'), n = counts[is] || 0, more = sec.querySelector('[data-more]');
      sec.hidden = kind ? is !== kind : !n;
      sec.querySelector('h2 .count').textContent = n;
      if (more) { more.hidden = !short || n <= OVERVIEW; more.textContent = 'See all ' + n; more.setAttribute('aria-label', 'See all ' + n + ': ' + sec.getAttribute('data-name')); }
    });
    var none = document.getElementById('nomatch');
    none.textContent = onlySaved && !words.length && !topic
      ? 'Nothing saved here yet. Open something and choose Save for later.'
      : 'No matches. Try another topic, or fewer or different words.';
    none.hidden = shown > 0 || !(words.length || topic || onlySaved);
  }
  function fromHash() {
    var found = /^#(kind|topic)-([a-z-]+)$/.exec(location.hash);
    if (!tiles.length) { return; }
    kind = found && found[1] === 'kind' && found[2] !== 'all' ? found[2] : '';
    if (found && found[1] === 'topic') { topicBox.value = found[2]; if (topicBox.selectedIndex < 0) { topicBox.value = ''; } }
    apply();
  }
  if (q) { q.addEventListener('input', apply); }
  if (topicBox) {
    document.getElementById('filterbar').hidden = false;
    topicBox.addEventListener('change', apply);
    document.querySelectorAll('#main > .kinds [data-kind], [data-more]').forEach(function (link) {
      link.addEventListener('click', function (event) {
        event.preventDefault();
        try { history.pushState(null, '', link.getAttribute('href')); } catch (e) { /* some embedded pages refuse */ }
        kind = /^#kind-(.*)$/.exec(link.getAttribute('href'))[1].replace(/^all$/, '');
        apply();
        if (link.hasAttribute('data-more')) { window.scrollTo(0, 0); }
      });
    });
    window.addEventListener('popstate', fromHash);
    window.addEventListener('hashchange', fromHash);
    fromHash();
  }
  if (savedChip) {
    if (!canStore) { savedChip.hidden = true; }
    savedChip.addEventListener('click', function () {
      onlySaved = !onlySaved; savedChip.setAttribute('aria-pressed', String(onlySaved)); apply();
    });
  }
  decorate();
  window.addEventListener('pageshow', function () { decorate(); apply(); });

  // ---------- Decision calendar: days to go, counted from the reader's today ----------
  document.querySelectorAll('.countdown[data-date]').forEach(function (span) {
    var parts = span.getAttribute('data-date').split('-').map(Number), now = new Date();
    var days = Math.round((new Date(parts[0], parts[1] - 1, parts[2]) - new Date(now.getFullYear(), now.getMonth(), now.getDate())) / 864e5);
    span.textContent = days === 0 ? 'today' : days === 1 ? 'tomorrow' : days > 1 ? 'in ' + days + ' days' : Math.abs(days) + ' days ago';
  });

  // ---------- To do: show what one person can do ----------
  var who = document.getElementById('who');
  if (who) {
    who.addEventListener('change', function () {
      var name = who.value, shown = 0;
      document.querySelectorAll('[data-who]').forEach(function (li) {
        var ok = !name || (' ' + li.getAttribute('data-who') + ' ').indexOf(' ' + name + ' ') >= 0;
        li.hidden = !ok; if (ok) { shown++; }
      });
      document.getElementById('nomatch').hidden = !name || shown > 0;
    });
  }

  // ---------- Checks: drafts and what was sent, kept in this browser only ----------
  var CHECKKEY = 'snl-checks';
  function loadChecks() {
    var d;
    try { d = JSON.parse(localStorage.getItem(CHECKKEY)); } catch (e) { d = null; }
    d = d && typeof d === 'object' ? d : {};
    return { sent: d.sent || {}, drafts: d.drafts || {}, name: d.name || '', at: d.at || '' };
  }
  function saveChecks(d) { try { localStorage.setItem(CHECKKEY, JSON.stringify(d)); } catch (e) { /* private browsing */ } }
  function showMine() {
    var span = document.getElementById('mychecks'), n = Object.keys(loadChecks().sent).length;
    if (span) { span.textContent = n ? 'You have sent ' + n + (n === 1 ? ' check' : ' checks') + ' from this device.' : ''; }
  }
  showMine();

  // ---------- Home: open with a claim this visitor hasn't checked ----------
  var picks = Array.prototype.slice.call(document.querySelectorAll('[data-pick]'));
  if (picks.length) {
    var sentAlready = loadChecks().sent;
    var openPicks = picks.filter(function (p) { return !sentAlready[p.getAttribute('data-pick')]; });
    var pick = openPicks.length ? openPicks[Math.floor(Math.random() * openPicks.length)] : picks[0];
    picks.forEach(function (p) { p.hidden = p !== pick; });
  }

  // ---------- Check claims: one at a time, answered here and sent through GitHub ----------
  var claimNav = document.getElementById('claimnav'), form = document.getElementById('checkform');
  if (claimNav && form) {
    // Different visitors start on different claims: shuffle within each priority group.
    var claims = Array.prototype.map.call(document.querySelectorAll('[data-claim]'), function (c) {
      return { card: c, tier: c.getAttribute('data-tier'), key: Math.random() };
    }).sort(function (a, b) {
      return a.tier < b.tier ? -1 : a.tier > b.tier ? 1 : a.key - b.key;
    }).map(function (x) { x.card.parentNode.appendChild(x.card); return x.card; });
    var checks = loadChecks(), current = null, all = false;
    var sentBox = document.getElementById('checksent'), sendLink = document.getElementById('sendcheck'),
        found = document.getElementById('found'), nameBox = document.getElementById('checkname'),
        checkProblem = document.getElementById('checkproblem'), allButton = claimNav.querySelector('[data-all]'),
        LABELS = JSON.parse(form.getAttribute('data-labels')), maxWords = +found.getAttribute('data-words');
    var READ_IT = document.querySelector('#confirms input').value;
    // The same limits as tools/claim_form.py, so nobody is turned away after sending.
    var EMAIL = /[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}/, PHONE = /(^|\D)\(?\d{3}\)?[-. ]\d{3}[-. ]\d{4}(?!\d)/;

    var field = function (name) { return Array.prototype.slice.call(form.querySelectorAll('[name="' + name + '"]')); };
    var picked = function () { return field('result').filter(function (r) { return r.checked; })[0]; };
    // One line, so an answer can't be mistaken for another part of the form; "@" would notify someone on GitHub.
    var tidy = function (text) { return text.replace(/\s+/g, ' ').trim(); };
    var waiting = function () { return claims.filter(function (c) { return !checks.sent[c.id]; }); };

    var saveDraft = function () {
      if (!current) { return; }
      var r = picked();
      if (r || found.value) { checks.drafts[current.id] = { result: r ? r.value : '', found: found.value }; }
      else { delete checks.drafts[current.id]; }
      checks.name = nameBox.value; checks.at = current.id;
      saveChecks(checks);
    };
    var showAsk = function () {
      var r = picked();
      document.getElementById('ask').textContent = r ? r.getAttribute('data-ask') : 'Where did you see it?';
      var box = field('confirm')[0], says = r && /^unreachable/.test(r.value)
        ? document.getElementById('confirms').getAttribute('data-tried') : READ_IT;
      if (box.value !== says) {
        box.value = says; box.checked = false; box.nextElementSibling.textContent = says;
      }
    };
    var wrong = function () {
      var note = tidy(found.value);
      if (!picked()) { return ['Choose what you found.', field('result')[0]]; }
      if (!note) { return ['Add a sentence, such as the page or table you looked at.', found]; }
      if (note.split(' ').length > maxWords) { return ['Shorten your note to ' + maxWords + ' words or fewer.', found]; }
      if (EMAIL.test(note) || PHONE.test(note)) { return ['Take out the email address or phone number.', found]; }
      if (EMAIL.test(nameBox.value)) { return ['Use a name, not an email address: this is public.', nameBox]; }
      var left = field('confirm').filter(function (b) { return !b.checked; });
      if (left.length) { return ['Tick both boxes to confirm.', left[0]]; }
      return null;
    };
    var title = function () { return '[Claim check] ' + current.getAttribute('data-number'); };
    // The text GitHub makes of the claim-check form, which tools/claim_form.py reads.
    var answer = function () {
      var values = {
        project: current.getAttribute('data-project'), claim: current.getAttribute('data-number'),
        claim_text: current.getAttribute('data-text'), result: picked().value,
        found: tidy(found.value).replace(/@/g, ' at '), name: tidy(nameBox.value) || '_No response_',
        confirm: field('confirm').map(function (b) { return '- [' + (b.checked ? 'X' : ' ') + '] ' + b.value; }).join('\n')
      };
      return Object.keys(LABELS).map(function (k) { return '### ' + LABELS[k] + '\n\n' + values[k]; }).join('\n\n');
    };

    var showClaim = function (card, focus) {
      var list = waiting();
      current = all ? null : card || list[0] || null;
      claims.forEach(function (c) { c.hidden = all ? !!checks.sent[c.id] : c !== current; });
      document.getElementById('alldone').hidden = !!list.length || !!current;
      form.hidden = !current; sentBox.hidden = true;
      claimNav.querySelector('[data-prev]').hidden = claimNav.querySelector('[data-next]').hidden = all || list.length < 2;
      document.getElementById('claimcount').textContent = list.length + ' waiting';
      allButton.hidden = !list.length;
      allButton.textContent = all ? 'One at a time' : 'Show all';
      allButton.setAttribute('aria-pressed', String(all));
      document.body.classList.toggle('one-claim', !all);
      if (!current) { return; }
      var draft = checks.drafts[current.id] || {}, details = current.querySelector('details');
      current.insertBefore(form, details); current.insertBefore(sentBox, details);
      field('result').forEach(function (r) { r.checked = r.value === draft.result; });
      field('confirm').forEach(function (b) { b.checked = false; });
      found.value = draft.found || ''; nameBox.value = checks.name;
      document.getElementById('namefield').hidden = Object.keys(checks.sent).length > 0;
      checkProblem.hidden = true; showAsk();
      checks.at = current.id; saveChecks(checks);
      if (focus) {
        // Not on the first view: the browser would scroll past the heading to the claim.
        history.replaceState(null, '', '#' + current.id); current.setAttribute('tabindex', '-1'); current.focus({ preventScroll: true }); window.scrollTo(0, 0); }
    };
    var step = function (by) {
      var list = waiting(), i = list.indexOf(current);
      showClaim(list[(i + by + list.length) % list.length], true);
    };

    claimNav.querySelector('[data-prev]').addEventListener('click', function () { step(-1); });
    claimNav.querySelector('[data-next]').addEventListener('click', function () { step(1); });
    allButton.addEventListener('click', function () { all = !all; showClaim(null, true); });
    claims.forEach(function (c) {
      c.querySelector('[data-record]').addEventListener('click', function (event) {
        event.preventDefault(); all = false; showClaim(c, true);
      });
    });
    form.addEventListener('submit', function (event) { event.preventDefault(); sendLink.click(); });
    form.addEventListener('input', function () { checkProblem.hidden = true; showAsk(); saveDraft(); });
    sendLink.addEventListener('click', function (event) {
      var bad = wrong();
      if (bad) {
        event.preventDefault();
        checkProblem.textContent = bad[0]; checkProblem.hidden = false; bad[1].focus();
        return;
      }
      if (window.snlSendCheck) {  // the members' website (member.js) saves it itself
        var card = current;
        event.preventDefault();
        window.snlSendCheck({
          project: card.getAttribute('data-project'), claim: card.getAttribute('data-number'), claim_text: card.getAttribute('data-text'),
          result: picked().value.split(':')[0], found: tidy(found.value), opened: true
        }, sendLink, checkProblem, function () {
          checks.sent[card.id] = picked().value.split(':')[0]; delete checks.drafts[card.id];
          saveChecks(checks); showMine(); showClaim(null, true);
        });
        return;
      }
      sendLink.href = form.getAttribute('data-new') + '?title=' + encodeURIComponent(title()) +
        '&body=' + encodeURIComponent(answer());
      document.getElementById('checktitle').textContent = title();
      // After the browser has followed the link: hiding it first would cancel that.
      setTimeout(function () { form.hidden = true; sentBox.hidden = false; sentBox.focus(); }, 0);
    });
    sentBox.querySelector('[data-notsent]').addEventListener('click', function () { form.hidden = false; sentBox.hidden = true; });
    sentBox.querySelector('[data-copycheck]').addEventListener('click', function () { copy(answer(), this); });
    sentBox.querySelector('[data-sent]').addEventListener('click', function () {
      checks.sent[current.id] = picked().value.split(':')[0]; delete checks.drafts[current.id];
      saveChecks(checks); showMine(); showClaim(null, true);
    });
    var linked = function () {
      return claims.filter(function (c) { return c.id === decodeURIComponent(location.hash.slice(1)); })[0];
    };
    window.addEventListener('hashchange', function () { var c = linked(); if (c && c !== current) { all = false; showClaim(c, true); } });
    claimNav.hidden = false;
    // A link to one claim wins; then the one last open (phones may reload this page after the source).
    showClaim(linked() || waiting().filter(function (c) { return c.id === checks.at; })[0]);
    window.scrollTo(0, 0);
  }

  // ---------- Print handout: a one-page version of the project ----------
  var printer = document.querySelector('[data-print]');
  if (printer && document.querySelector('.handout')) {
    printer.hidden = false;
    printer.addEventListener('click', function () {
      document.body.classList.add('print-handout');
      window.print();
    });
    window.addEventListener('afterprint', function () { document.body.classList.remove('print-handout'); });
  }

  // ---------- Data tables: search, sort, chart ----------
  function num(v) {
    var t = String(v === undefined ? '' : v).replace(/[$,%\s]/g, '');
    if (t === '') { return null; }
    var n = Number(t);
    return isFinite(n) ? n : NaN;
  }
  function fmt(n) { return Math.abs(n) >= 1000 ? Math.round(n).toLocaleString() : String(Math.round(n * 100) / 100); }
  var SVG = 'http://www.w3.org/2000/svg';
  function svg(tag, attrs, text) {
    var e = document.createElementNS(SVG, tag);
    Object.keys(attrs || {}).forEach(function (k) { e.setAttribute(k, attrs[k]); });
    if (text !== undefined) { e.textContent = text; }
    return e;
  }

  document.querySelectorAll('.datatable').forEach(function (box) {
    var source = document.getElementById(box.getAttribute('data-source'));
    if (!source) { return; }
    var data;
    try { data = JSON.parse(source.textContent); } catch (e) { return; }
    var head = data.header, rows = data.rows, total = data.total || rows.length;
    var numeric = head.map(function (_, c) {
      var seen = 0;
      for (var r = 0; r < rows.length; r++) {
        var x = num(rows[r][c]);
        if (x === null) { continue; }
        if (isNaN(x)) { return false; }
        seen++;
      }
      return seen > 0;
    });
    var numCols = head.map(function (_, i) { return i; }).filter(function (i) { return numeric[i]; });
    var state = { words: [], sort: -1, dir: 1, limit: 50 };

    var tools = el('div', 'tablebar'), search = el('input'), info = el('span', 'hint'),
        chartBtn = el('button', 'button small', 'Chart it'), more = el('button', 'button small', 'Show 50 more rows');
    search.type = 'search'; search.placeholder = 'Search this table'; search.setAttribute('aria-label', 'Search this table');
    chartBtn.type = 'button'; more.type = 'button'; chartBtn.setAttribute('aria-expanded', 'false');
    chartBtn.hidden = !numCols.length;
    tools.appendChild(search); tools.appendChild(chartBtn); tools.appendChild(info);

    var chart = el('div', 'chartbox'), xSel = el('select'), ySel = el('select'), drawing = el('div', 'chart');
    chart.hidden = true;
    head.forEach(function (h, i) { xSel.add(new Option(h, String(i))); });
    numCols.forEach(function (i) { ySel.add(new Option(head[i], String(i))); });
    var yDefault = numCols.filter(function (i) { return i !== 0; });
    if (yDefault.length) { ySel.value = String(yDefault[yDefault.length - 1]); }
    var xLabel = el('label', '', 'Across '), yLabel = el('label', '', 'Up the side ');
    xLabel.appendChild(xSel); yLabel.appendChild(ySel);
    chart.appendChild(xLabel); chart.appendChild(yLabel); chart.appendChild(drawing);
    chart.appendChild(el('p', 'hint', 'Charts the rows found by the search above: up to 40 bars, or 500 points when the across column is numbers.'));

    var wrap = box.querySelector('.tablewrap'), table = el('table');
    wrap.textContent = ''; wrap.appendChild(table);
    box.insertBefore(tools, wrap); box.insertBefore(chart, wrap); box.appendChild(more);
    var plainNote = box.parentNode.querySelector('.nojs');
    if (plainNote) { plainNote.hidden = true; }

    function found() {
      var list = rows.filter(function (r) {
        var line = r.join(' ').toLowerCase();
        return state.words.every(function (w) { return line.indexOf(w) >= 0; });
      });
      if (state.sort >= 0) {
        var c = state.sort;
        list = list.slice().sort(function (a, b) {
          if (numeric[c]) {
            var x = num(a[c]), y = num(b[c]);
            x = x === null ? -Infinity : x; y = y === null ? -Infinity : y;
            return x === y ? 0 : (x < y ? -1 : 1) * state.dir;
          }
          return String(a[c] || '').localeCompare(String(b[c] || ''), undefined, { numeric: true }) * state.dir;
        });
      }
      return list;
    }

    function draw(list) {
      drawing.textContent = '';
      var xi = +xSel.value, yi = +ySel.value, xNum = numeric[xi];
      var pts = list.map(function (r) { return { label: r[xi] === undefined ? '' : r[xi], x: num(r[xi]), y: num(r[yi]) }; })
        .filter(function (p) { return p.y !== null && !isNaN(p.y) && (!xNum || (p.x !== null && !isNaN(p.x))); });
      if (xNum) { pts.sort(function (a, b) { return a.x - b.x; }); pts = pts.slice(0, 500); } else { pts = pts.slice(0, 40); }
      if (!pts.length) { drawing.appendChild(el('p', 'hint', 'Nothing to chart for these columns.')); return; }
      var W = 640, H = 300, L = 64, R = 16, T = 16, B = xNum ? 36 : 70;
      var ys = pts.map(function (p) { return p.y; });
      var lo = Math.min(0, Math.min.apply(null, ys)), hi = Math.max(0, Math.max.apply(null, ys));
      if (lo === hi) { hi = lo + 1; }
      function Y(v) { return T + (H - T - B) * (1 - (v - lo) / (hi - lo)); }
      var s = svg('svg', { viewBox: '0 0 ' + W + ' ' + H, role: 'img' });
      s.appendChild(svg('title', {}, head[yi] + ' by ' + head[xi]));
      [lo, (lo + hi) / 2, hi].forEach(function (v) {
        s.appendChild(svg('line', { x1: L, x2: W - R, y1: Y(v), y2: Y(v), 'class': 'axis' }));
        s.appendChild(svg('text', { x: L - 6, y: Y(v) + 4, 'text-anchor': 'end' }, fmt(v)));
      });
      if (xNum) {
        var x0 = pts[0].x, x1 = pts[pts.length - 1].x;
        if (x0 === x1) { x1 = x0 + 1; }
        var X = function (v) { return L + (W - L - R) * (v - x0) / (x1 - x0); };
        s.appendChild(svg('polyline', { 'class': 'series', points: pts.map(function (p) { return X(p.x) + ',' + Y(p.y); }).join(' ') }));
        pts.forEach(function (p) {
          var dot = svg('circle', { cx: X(p.x), cy: Y(p.y), r: 3, 'class': 'dot' });
          dot.appendChild(svg('title', {}, p.label + ': ' + fmt(p.y))); s.appendChild(dot);
        });
        var every = Math.max(1, Math.ceil(pts.length / 6));
        pts.forEach(function (p, i) {
          if (i % every && i !== pts.length - 1) { return; }
          var anchor = i === 0 ? 'start' : (i === pts.length - 1 ? 'end' : 'middle');
          s.appendChild(svg('text', { x: X(p.x), y: H - 12, 'text-anchor': anchor }, String(p.label).slice(0, 12)));
        });
      } else {
        var step = (W - L - R) / pts.length, names = pts.map(function (p) { return String(p.label); }), cut = 0;
        if (names.length > 1) {  // drop words every label shares, so the differences show
          var first = names[0].split(' ');
          while (cut < first.length - 1 && names.every(function (n) { return n.split(' ')[cut] === first[cut]; })) { cut++; }
        }
        pts.forEach(function (p, i) {
          var top = Y(Math.max(0, p.y)), bottom = Y(Math.min(0, p.y));
          var bar = svg('rect', { x: L + i * step + step * 0.15, y: top, width: step * 0.7, height: Math.max(1, bottom - top), 'class': 'bar' });
          bar.appendChild(svg('title', {}, p.label + ': ' + fmt(p.y))); s.appendChild(bar);
          if (pts.length <= 20) {
            var cx = L + i * step + step / 2, text = names[i].split(' ').slice(cut).join(' ').slice(0, 16);
            s.appendChild(svg('text', { x: cx, y: H - B + 14, transform: 'rotate(35 ' + cx + ' ' + (H - B + 14) + ')' }, text));
          }
        });
      }
      drawing.appendChild(s);
    }

    function render() {
      var list = found();
      table.textContent = '';
      var thead = el('thead'), tr = el('tr');
      head.forEach(function (h, c) {
        var th = el('th'), sorted = state.sort === c;
        th.setAttribute('aria-sort', sorted ? (state.dir > 0 ? 'ascending' : 'descending') : 'none');
        var b = el('button', 'sort', h + (sorted ? (state.dir > 0 ? ' ▲' : ' ▼') : ''));
        b.type = 'button';
        b.addEventListener('click', function () {
          if (state.sort === c) { state.dir = -state.dir; } else { state.sort = c; state.dir = 1; }
          render();
        });
        th.appendChild(b); tr.appendChild(th);
      });
      thead.appendChild(tr); table.appendChild(thead);
      var tbody = el('tbody');
      list.slice(0, state.limit).forEach(function (r) {
        var row = el('tr');
        head.forEach(function (_, c) { row.appendChild(el('td', numeric[c] ? 'num' : '', r[c] === undefined ? '' : r[c])); });
        tbody.appendChild(row);
      });
      table.appendChild(tbody);
      info.textContent = 'Showing ' + Math.min(state.limit, list.length) + ' of ' + list.length +
        (state.words.length ? ' matching' : '') + ' rows' +
        (total > rows.length ? ' (this page holds the first ' + rows.length + ' of ' + total + '; download for all)' : '') +
        '. Tap a column name to sort.';
      more.hidden = list.length <= state.limit;
      if (!chart.hidden) { draw(list); }
    }

    search.addEventListener('input', function () {
      state.words = search.value.toLowerCase().split(/\s+/).filter(Boolean); state.limit = 50; render();
    });
    more.addEventListener('click', function () { state.limit += 50; render(); });
    chartBtn.addEventListener('click', function () {
      chart.hidden = !chart.hidden; chartBtn.setAttribute('aria-expanded', String(!chart.hidden));
      chartBtn.textContent = chart.hidden ? 'Chart it' : 'Hide chart'; render();
    });
    xSel.addEventListener('change', render); ySel.addEventListener('change', render);
    // Year-by-year data (a number in the first column) opens with its chart showing.
    if (numeric[0] && yDefault.length) {
      chart.hidden = false; chartBtn.setAttribute('aria-expanded', 'true'); chartBtn.textContent = 'Hide chart';
    }
    render();
  });

  // ---------- Get involved: a profile, sent as a GitHub form or copied for an assistant ----------
  var joinform = document.getElementById('joinform');
  if (joinform) {
    var JOINKEY = 'snl-join';
    var send = document.getElementById('sendjoin'), problem = document.getElementById('problem');
    var formBase = send.getAttribute('href').split('?')[0];
    var waysGrid = document.querySelector('.ways');
    var cards = waysGrid ? Array.prototype.slice.call(waysGrid.querySelectorAll('.way')) : [];
    // Same rule as the checker (tools/snl.py CONTACT): the member list is public.
    var contact = /[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}|\(?\d{3}\)?[-. ]\d{3}[-. ]\d{4}(?!\d)|https?:\/\/|www\.|@\w/;
    var TEXTS = ['handle', 'name', 'expertise', 'background'];
    function value(name) { return (joinform.elements[name].value || '').replace(/\s+/g, ' ').trim(); }
    function inputs(name) { return Array.prototype.slice.call(joinform.querySelectorAll('input[name="' + name + '"]')); }
    function chosen(name) { return inputs(name).filter(function (b) { return b.checked; }); }
    function labelsOf(name) { return chosen(name).map(function (b) { return b.getAttribute('data-label'); }); }
    function ticks(name) {
      return inputs(name).map(function (b) { return '- [' + (b.checked ? 'X' : ' ') + '] ' + b.getAttribute('data-label'); }).join('\n');
    }
    function setup() { var r = chosen('setup')[0]; return r ? r.getAttribute('data-label') : 'Not sure yet'; }
    function remember() {
      var data = {};
      TEXTS.forEach(function (n) { data[n] = joinform.elements[n].value; });
      ['interests', 'ways', 'setup'].forEach(function (n) { data[n] = chosen(n).map(function (b) { return b.value; }); });
      try { localStorage.setItem(JOINKEY, JSON.stringify(data)); } catch (e) { /* private browsing */ }
    }
    function restore() {
      var data;
      try { data = JSON.parse(localStorage.getItem(JOINKEY)) || {}; } catch (e) { data = {}; }
      TEXTS.forEach(function (n) { if (typeof data[n] === 'string') { joinform.elements[n].value = data[n]; } });
      ['interests', 'ways', 'setup'].forEach(function (n) {
        if (Array.isArray(data[n])) { inputs(n).forEach(function (b) { b.checked = data[n].indexOf(b.value) >= 0; }); }
      });
      if (!chosen('setup').length) { inputs('setup').forEach(function (b) { b.checked = b.value === 'unsure'; }); }
    }
    function blocked() { return contact.test(TEXTS.map(value).join(' ')); }
    function update() {
      var bad = blocked();
      problem.hidden = !bad;
      problem.textContent = bad ? 'Please remove the email, phone number, link or @username: everything here is public.' : '';
      var body = ['### Name to show', value('name') || '_No response_',
                  '### Areas of expertise', value('expertise') || '_No response_',
                  '### Work or study background', value('background') || '_No response_',
                  '### Topics you care about', ticks('interests'),
                  "### How you'd like to help", ticks('ways'),
                  "### How you'll work", setup(),
                  '### Before you send', '- [X] I understand my GitHub username and everything above will be public.'];
      send.href = formBase + '?title=' + encodeURIComponent('[Join] ' + (value('name') || value('handle'))) +
        '&body=' + encodeURIComponent(body.join('\n\n'));
      send.setAttribute('aria-disabled', bad ? 'true' : 'false');
      var picked = chosen('ways').map(function (b) { return b.value; });
      cards.slice().sort(function (a, b) {
        var ia = picked.indexOf(a.getAttribute('data-way')), ib = picked.indexOf(b.getAttribute('data-way'));
        if (ia < 0) { ia = picked.length + cards.indexOf(a); }
        if (ib < 0) { ib = picked.length + cards.indexOf(b); }
        return ia - ib;
      }).forEach(function (card) {
        card.classList.toggle('picked', picked.indexOf(card.getAttribute('data-way')) >= 0);
        waysGrid.appendChild(card);
      });
      remember();
    }
    send.addEventListener('click', function (event) {
      if (blocked()) { event.preventDefault(); update(); return; }
      if (!window.confirm('This opens a public GitHub form with your answers. Your GitHub username and ' +
                          'everything you wrote will be visible to anyone. Continue?')) { event.preventDefault(); }
    });
    document.getElementById('copyjoin').addEventListener('click', function () {
      if (blocked()) { update(); return; }
      var ways = labelsOf('ways');
      var lines = [
        "I'd like to help with the Seattle New Liberal Policy Institute's research library: " + formBase.replace(/\/issues\/new$/, ''),
        'Read AGENTS.md and GET-INVOLVED.md there first. If the library is not on this computer yet, follow JOIN.md.',
        'My GitHub username: ' + (value('handle') || '(ask me)'),
        'Name to show: ' + (value('name') || '(ask me)'),
        'Areas of expertise: ' + (value('expertise') || '(none given)'),
        'Background: ' + (value('background') || '(none given)'),
        'Topics I care about: ' + (labelsOf('interests').join(', ') || '(none given)'),
        "Ways I'd like to help: " + (ways.join(', ') || '(help me choose)'),
        "I'll work with: " + setup(),
        'Add me to the member list with this profile using python tools/snl.py join, or update my profile if ' +
        "I'm already on it. It is public, so show me what will be saved and ask before you send it for review.",
        'Then help me start on ' + (ways.length ? '"' + ways[0] + '"' : 'the way that suits me best') +
        ', one step at a time, in plain words.'];
      copy(lines.join('\n'), this);
    });
    restore();
    joinform.addEventListener('input', update);
    joinform.addEventListener('change', update);
    update();
  }
})();
"""

STYLE = """:root {
  --bg: #f7f7f5; --panel: #ffffff; --ink: #1c2230; --muted: #5a6273; --line: #e2e4e8;
  --accent: #0b5cad; --accent-soft: #e7f0fb; --draft: #8a4b00; --draft-soft: #fdf0dc;
  --pin: #6b3fa0; --pin-soft: #f1eafa; --radius: 10px;
  font-family: -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
  color: var(--ink); background: var(--bg); line-height: 1.55;
}
@media (prefers-color-scheme: dark) {
  :root { --bg: #14171d; --panel: #1c2028; --ink: #e8eaee; --muted: #a3aab8; --line: #2c323d;
          --accent: #7ab4f5; --accent-soft: #1d2b3d; --draft: #f3c27a; --draft-soft: #3a2c17;
          --pin: #c9a7f2; --pin-soft: #2d2340; }
}
* { box-sizing: border-box; }
[hidden] { display: none !important; }
[id] { scroll-margin-top: 84px; }
body { margin: 0; font-size: 16px; }
a { color: var(--accent); }
a:focus-visible, button:focus-visible, input:focus-visible { outline: 3px solid var(--accent); outline-offset: 2px; }
code { font-family: Consolas, Menlo, monospace; font-size: .9em; background: var(--accent-soft); padding: 0 .25em; border-radius: 4px; }
.wrap { max-width: 1160px; margin: 0 auto; padding-left: max(20px, env(safe-area-inset-left)); padding-right: max(20px, env(safe-area-inset-right)); }
.narrow { max-width: 860px; }
.skip { position: absolute; left: -999px; } .skip:focus { left: 12px; top: 12px; background: var(--panel); padding: 8px; z-index: 9; }
.sr { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); }
.top { background: var(--panel); border-bottom: 1px solid var(--line); position: sticky; top: 0; z-index: 5; }
.bar { display: flex; align-items: center; justify-content: space-between; gap: 16px; padding-top: 12px; padding-bottom: 12px; flex-wrap: wrap; }
.brand { font-weight: 700; color: var(--ink); text-decoration: none; font-size: 1.05rem; }
.brand span { display: block; font-weight: 400; color: var(--muted); font-size: .85rem; }
.search input { width: min(420px, 80vw); padding: 10px 14px; border: 1px solid var(--line); border-radius: 999px; font-size: 1rem; background: var(--bg); color: var(--ink); }
.back { text-decoration: none; font-weight: 600; }
.count { color: var(--muted); font-weight: 400; font-size: .85em; }
.chips { display: flex; flex-wrap: wrap; gap: 6px; }
.chip { border: 1px solid var(--line); background: var(--panel); color: var(--ink); border-radius: 999px; padding: 5px 12px; cursor: pointer; font: inherit; font-size: .9rem; }
.chip[aria-pressed="true"] { background: var(--accent); border-color: var(--accent); color: #fff; }
main h2 { font-size: 1.4rem; margin: 8px 0 4px; }
.hint { color: var(--muted); font-size: .92rem; margin-top: 0; }
.cards { display: grid; grid-template-columns: repeat(auto-fill, minmax(270px, 1fr)); gap: 14px; margin-bottom: 36px; }
.card { display: flex; flex-direction: column; gap: 6px; background: var(--panel); border: 1px solid var(--line); border-left: 4px solid var(--pin); border-radius: var(--radius); padding: 14px 16px; text-decoration: none; color: var(--ink); }
.card:hover { border-color: var(--accent); }
.kicker { font-size: .78rem; text-transform: uppercase; letter-spacing: .05em; color: var(--muted); }
.title { font-size: 1.05rem; }
.summary { color: var(--muted); font-size: .93rem; }
.meta { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; margin-top: auto; }
.when { color: var(--muted); font-size: .85rem; margin-left: auto; }
.badge { display: inline-block; font-size: .75rem; font-weight: 600; padding: 2px 8px; border-radius: 999px; background: var(--accent-soft); color: var(--accent); }
.badge.draft { background: var(--draft-soft); color: var(--draft); }
.badge.review { background: var(--draft-soft); color: var(--draft); font-weight: 500; }
.badge.ok { background: var(--line); color: var(--ink); }
.badge.pin { background: var(--pin-soft); color: var(--pin); }
.badge.stage { background: var(--line); color: var(--ink); }
.rows { list-style: none; margin: 0; padding: 0; }
.row { display: flex; flex-wrap: wrap; align-items: center; gap: 8px 12px; padding: 10px 0; border-top: 1px solid var(--line); }
.row:first-child { border-top: 0; } .row > a { font-weight: 600; text-decoration: none; }
.row .meta { margin-top: 0; flex: 1; justify-content: flex-end; }
.empty { color: var(--muted); }
.crumbs { margin: 22px 0 6px; color: var(--muted); font-size: .92rem; }
h1 { font-size: 2rem; line-height: 1.2; margin: 6px 0 10px; }
.todo { background: var(--draft-soft); border-radius: var(--radius); padding: 10px 18px; margin: 18px 0; }
.todo summary { cursor: pointer; color: var(--draft); }
.todo ul { margin-bottom: 4px; }
.facts { display: grid; grid-template-columns: max-content 1fr; gap: 6px 18px; background: var(--panel); border: 1px solid var(--line); border-radius: var(--radius); padding: 14px 18px; }
.facts dt { color: var(--muted); } .facts dd { margin: 0; overflow-wrap: anywhere; }
.missing { color: var(--draft); font-style: italic; }
section { margin: 26px 0; }
.doc { border-top: 3px solid var(--line); margin-top: 40px; padding-top: 6px; }
.prose { overflow-wrap: break-word; } .prose a { overflow-wrap: anywhere; }
.prose h2 { font-size: 1.3rem; margin-top: 28px; border-bottom: 1px solid var(--line); padding-bottom: 4px; }
.tablewrap { overflow-x: auto; border: 1px solid var(--line); border-radius: var(--radius); background: var(--panel); }
table { border-collapse: collapse; width: 100%; font-size: .92rem; }
th, td { text-align: left; padding: 8px 10px; border-bottom: 1px solid var(--line); vertical-align: top; }
th { background: var(--bg); position: sticky; top: 0; }
blockquote { border-left: 4px solid var(--line); margin: 0; padding: 4px 16px; color: var(--muted); }
pre { background: var(--panel); border: 1px solid var(--line); border-radius: var(--radius); padding: 12px; overflow-x: auto; }
.gallery { display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 16px; }
figure { margin: 0; background: var(--panel); border: 1px solid var(--line); border-radius: var(--radius); padding: 10px; }
figure img { width: 100%; height: auto; display: block; border-radius: 6px; background: #fff; }
figcaption { color: var(--muted); font-size: .85rem; margin-top: 6px; }
.files { padding-left: 18px; }
.foot { color: var(--muted); font-size: .85rem; padding-top: 30px; padding-bottom: 40px; }
.actions { display: flex; flex-wrap: wrap; gap: 8px; margin: 4px 0 8px; }
.act, .button { display: inline-block; border: 1px solid var(--line); background: var(--panel); color: var(--ink); border-radius: 999px; padding: 6px 14px; font: inherit; font-size: .9rem; cursor: pointer; text-decoration: none; }
.act:hover, .button:hover { border-color: var(--accent); }
.act[aria-pressed="true"] { background: var(--accent-soft); border-color: var(--accent); color: var(--accent); }
.button.small { padding: 4px 11px; font-size: .85rem; }
.button.primary { background: var(--accent); border-color: var(--accent); color: var(--panel); font-weight: 600; }
.claimnav { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin: 12px 0; }
.skills { display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 12px; }
.skill { background: var(--panel); border: 1px solid var(--line); border-radius: var(--radius); padding: 14px 16px; display: flex; flex-direction: column; }
.skill .say { font-size: 1.1rem; font-weight: 600; margin: 0; }
.skill .buttons { margin: auto 0 0; align-items: center; }
.claim { background: var(--panel); border: 1px solid var(--line); border-radius: var(--radius); padding: 16px 20px; margin: 12px 0; max-width: 760px; overflow-wrap: anywhere; }
.claimtext { color: var(--ink); margin: 8px 0 14px; padding-left: 14px; border-left: 4px solid var(--accent); font-size: 1.2rem; }
.buttons { display: flex; flex-wrap: wrap; gap: 8px; margin: 8px 0 12px; }
.takepart { background: var(--panel); border: 1px solid var(--line); border-radius: var(--radius); padding: 6px 18px 12px; }
.takepart h3 { margin: 18px 0 4px; }
.badge.mine { background: var(--pin-soft); color: var(--pin); }
.is-read .title, .row.is-read > a { color: var(--muted); }
.tablebar { display: flex; flex-wrap: wrap; align-items: center; gap: 8px 12px; margin: 6px 0 8px; }
.tablebar input { padding: 6px 12px; border: 1px solid var(--line); border-radius: 999px; font: inherit; font-size: .9rem; background: var(--bg); color: var(--ink); }
.tablebar .hint { margin: 0; }
th .sort { all: unset; cursor: pointer; font-weight: 600; }
th .sort:focus-visible { outline: 3px solid var(--accent); }
td.num { text-align: right; font-variant-numeric: tabular-nums; }
.datatable > .button { margin-top: 8px; }
.chartbox { background: var(--panel); border: 1px solid var(--line); border-radius: var(--radius); padding: 10px 14px; margin: 0 0 10px; }
.chartbox label { display: inline-block; margin: 0 14px 8px 0; font-size: .9rem; }
.chartbox select { font: inherit; font-size: .9rem; margin-left: 4px; }
.chart svg { width: 100%; height: auto; display: block; }
.chart .axis { stroke: var(--line); }
.chart text { fill: var(--muted); font-size: 12px; }
.chart .series { stroke: var(--accent); fill: none; stroke-width: 2; }
.chart .bar, .chart .dot { fill: var(--accent); }
.sitenav { display: flex; flex-wrap: wrap; gap: 4px; }
.sitenav a { padding: 6px 10px; border-radius: 8px; text-decoration: none; color: var(--ink); font-size: .95rem; }
.sitenav a:hover { background: var(--accent-soft); }
.sitenav a[aria-current="page"] { background: var(--accent-soft); color: var(--accent); font-weight: 600; }
.agenda { list-style: none; margin: 0 0 8px; padding: 0; }
.agenda li { display: flex; flex-wrap: wrap; align-items: center; gap: 8px 16px; background: var(--panel); border: 1px solid var(--line); border-radius: var(--radius); padding: 10px 14px; margin-bottom: 8px; }
.agenda .day { display: flex; flex-direction: column; min-width: 150px; }
.agenda .countdown { color: var(--pin); font-weight: 600; font-size: .9rem; }
.agenda .what { flex: 1; display: flex; flex-direction: column; min-width: 200px; }
.agenda .what a { font-weight: 600; text-decoration: none; }
#coming-up { margin-bottom: 30px; }
.bottomline { background: var(--accent-soft); border-left: 4px solid var(--accent); border-radius: var(--radius); padding: 6px 18px 10px; margin: 14px 0; }
.bottomline h2 { font-size: 1.15rem; margin: 8px 0 4px; }
.bottomline ul { margin: 6px 0; padding-left: 18px; }
.bottomline li { margin: 4px 0; }
.bottomline .checked { font-size: .92rem; color: var(--muted); margin: 6px 0 2px; }
.who { display: inline-block; margin: 4px 0 10px; }
.who select { font: inherit; margin: 0 4px; }
.todolist { background: var(--panel); border: 1px solid var(--line); border-radius: var(--radius); padding: 6px 18px 12px; }
.todolist h2 { font-size: 1.15rem; }
.todolist .row .hint { display: block; flex-basis: 100%; margin: 0; }
.catalog td, .catalog th { white-space: normal; }
.search.inline input { width: min(420px, 100%); margin: 4px 0 12px; }
.lead { font-size: 1.08rem; max-width: 760px; }
.warn { background: var(--draft-soft); border-radius: var(--radius); padding: 10px 14px; max-width: 760px; }
.profile { background: var(--panel); border: 1px solid var(--line); border-radius: var(--radius); padding: 6px 20px 14px; max-width: 800px; }
.profile label { display: block; margin: 12px 0; font-weight: 600; }
.profile label input:not([type]) { display: block; width: 100%; margin-top: 4px; padding: 8px 12px; border: 1px solid var(--line); border-radius: 8px; font: inherit; font-weight: 400; background: var(--bg); color: var(--ink); }
.profile fieldset { border: 1px solid var(--line); border-radius: 8px; margin: 12px 0; padding: 6px 12px 10px; }
.profile legend { font-weight: 600; padding: 0 4px; }
.profile .tick { display: inline-flex; align-items: center; gap: 6px; margin: 6px 16px 0 0; font-weight: 400; }
.profile [aria-disabled="true"] { opacity: .5; }
#problem { color: var(--draft); font-weight: 600; }
.ways { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 12px; }
.way { background: var(--panel); border: 1px solid var(--line); border-top: 4px solid var(--line); border-radius: var(--radius); padding: 4px 16px 12px; display: flex; flex-direction: column; }
.way.picked { border-top-color: var(--accent); box-shadow: 0 0 0 1px var(--accent); }
.way h3 { margin: 10px 0 4px; }
.way .lead { font-size: 1rem; margin: 0 0 8px; }
.way dl { display: grid; grid-template-columns: max-content 1fr; gap: 4px 12px; margin: 0 0 6px; font-size: .92rem; }
.way dt { color: var(--muted); } .way dd { margin: 0; }
.k-question { --k: #6b3fa0; } .k-analysis { --k: #0b5cad; } .k-publication { --k: #9b2c2c; } .k-map { --k: #2d6a1f; }
.k-visualization { --k: #a3286b; } .k-dataset { --k: #0a6670; } .k-all, .k-other { --k: #5a6273; }
@media (prefers-color-scheme: dark) {
  .k-question { --k: #c9a7f2; } .k-analysis { --k: #7ab4f5; } .k-publication { --k: #f2a0a0; } .k-map { --k: #9bd487; }
  .k-visualization { --k: #f29bc8; } .k-dataset { --k: #6fd0da; } .k-all, .k-other { --k: #a3aab8; }
}
.badge.type { color: var(--k); background: color-mix(in srgb, var(--k) 13%, var(--panel)); }
.card { border-left-color: var(--k); }
.kicon { display: inline-flex; flex: none; align-items: center; justify-content: center; width: 32px; height: 32px; border-radius: 8px; color: var(--k); background: color-mix(in srgb, var(--k) 13%, var(--panel)); }
.kicon svg { width: 20px; height: 20px; fill: none; stroke: currentColor; stroke-width: 1.8; stroke-linecap: round; stroke-linejoin: round; }
.kinds { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 8px; margin: 12px 0; }
.kind-tile { display: flex; align-items: center; gap: 9px; min-height: 52px; padding: 8px 10px; border: 1px solid var(--line); border-radius: var(--radius); background: var(--panel); color: var(--ink); text-decoration: none; font-weight: 600; line-height: 1.2; }
.kind-tile .count { margin-left: auto; }
.kind-tile:hover { border-color: var(--k); }
.kind-tile[aria-current] { border-color: var(--k); box-shadow: 0 0 0 1px var(--k); background: color-mix(in srgb, var(--k) 8%, var(--panel)); }
.kind-tile.none { opacity: .6; }
.filterbar { display: flex; flex-wrap: wrap; align-items: center; gap: 10px 16px; margin: 0 0 8px; }
.filterbar select { font: inherit; padding: 7px 10px; border: 1px solid var(--line); border-radius: 8px; background: var(--panel); color: var(--ink); }
.kind { margin: 30px 0; }
.kind h2 { display: flex; align-items: center; gap: 10px; margin: 0 0 4px; }
.entries { list-style: none; margin: 0 0 12px; padding: 0; }
.entry { background: var(--panel); border: 1px solid var(--line); border-left: 4px solid var(--k); border-radius: var(--radius); padding: 12px 16px; margin-bottom: 8px; }
.entry .about { display: flex; flex-direction: column; align-items: flex-start; gap: 4px; }
.entry .name { font-weight: 600; text-decoration: none; color: var(--ink); font-size: 1.05rem; line-height: 1.35; }
.entry .name:hover { color: var(--accent); text-decoration: underline; }
.entry .line { margin: 0; color: var(--muted); font-size: .93rem; } .entry .line strong { color: var(--ink); }
.entry .meta { margin-top: 4px; } .entry .when { margin-left: 0; }
.entry.is-read .name { color: var(--muted); }
.k-map .entries, .k-visualization .entries { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 12px; }
.k-map .entry, .k-visualization .entry { border-left-width: 1px; border-top: 4px solid var(--k); margin: 0; padding: 0; overflow: hidden; }
.k-map .about, .k-visualization .about { padding: 12px 16px; }
.shot img { display: block; width: 100%; height: 190px; object-fit: cover; background: #fff; }
.k-dataset .entries { background: var(--panel); border: 1px solid var(--line); border-left: 4px solid var(--k); border-radius: var(--radius); padding: 0 16px; }
.k-dataset .entry { border: 0; border-radius: 0; padding: 10px 0; margin: 0; } .k-dataset .entry + .entry { border-top: 1px solid var(--line); }
.k-dataset .entry .name { font-size: 1rem; }
.kindline { display: flex; align-items: center; gap: 10px; margin: 10px 0 4px; } .kindline a { color: inherit; }
.big { padding: 12px 22px; font-size: 1.05rem; }
.linkbutton { all: unset; cursor: pointer; color: var(--accent); text-decoration: underline; }
.linkbutton:focus-visible { outline: 3px solid var(--accent); outline-offset: 2px; }
.hello { max-width: 720px; margin-top: 26px; }
.startcard { background: var(--panel); border: 1px solid var(--line); border-top: 4px solid var(--accent); border-radius: var(--radius); padding: 16px 20px; max-width: 720px; }
.startcard .kicker { margin: 0; font-weight: 600; }
.startcard .claimtext { font-size: 1.3rem; line-height: 1.4; }
.progress { margin-top: 18px; } .progress .hint { display: block; margin-top: 6px; }
.track { display: block; height: 6px; border-radius: 999px; background: var(--line); overflow: hidden; }
.track span { display: block; height: 100%; background: var(--accent); }
.install { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px 16px; background: var(--accent-soft); border-radius: var(--radius); padding: 10px 16px; max-width: 720px; }
.install p { margin: 0; flex: 1 1 220px; }
.tiles { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px; margin-top: 10px; }
.tile { display: flex; flex-direction: column; gap: 4px; background: var(--panel); border: 1px solid var(--line); border-radius: var(--radius); padding: 14px 16px; text-decoration: none; color: var(--ink); }
.tile:hover { border-color: var(--accent); } .tile span { color: var(--muted); font-size: .93rem; }
.morelist { list-style: none; margin: 12px 0 24px; padding: 0 16px; background: var(--panel); border: 1px solid var(--line); border-radius: var(--radius); max-width: 720px; }
.morelist li + li { border-top: 1px solid var(--line); }
.morelist a { display: block; padding: 12px 0; text-decoration: none; color: var(--ink); }
.morelist span { display: block; color: var(--muted); font-size: .92rem; }
.one-claim [data-record] { display: none; }
.one-claim .step { border-color: var(--accent); color: var(--accent); font-weight: 600; padding: 12px 20px; }
#checkform { border-top: 1px solid var(--line); margin-top: 6px; padding-top: 14px; }
.choices { border: 0; margin: 0; padding: 0; display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
.choices legend, .field > label { font-weight: 600; padding: 0; margin-bottom: 8px; }
.choice { position: relative; cursor: pointer; }
.choice input { position: absolute; opacity: 0; inset: 0; width: 100%; height: 100%; margin: 0; cursor: pointer; }
.choice span { display: flex; align-items: center; justify-content: center; text-align: center; min-height: 52px; padding: 8px 10px; border: 1px solid var(--line); border-radius: var(--radius); background: var(--bg); }
.choice input:checked + span { background: var(--accent-soft); border-color: var(--accent); box-shadow: 0 0 0 1px var(--accent); color: var(--accent); font-weight: 600; }
.choice input:focus-visible + span { outline: 3px solid var(--accent); outline-offset: 2px; }
.field { margin: 18px 0; } .field > .hint { margin: 2px 0 6px; } .field label .hint { font-weight: 400; }
.field textarea, .field input:not([type]) { display: block; width: 100%; padding: 10px 12px; border: 1px solid var(--line); border-radius: 8px; font: inherit; background: var(--bg); color: var(--ink); }
.field textarea:focus-visible { outline: 3px solid var(--accent); outline-offset: 2px; }
.field .tick { display: flex; align-items: flex-start; gap: 10px; padding: 7px 0; font-weight: 400; margin: 0; }
.field .tick input { width: 20px; height: 20px; margin: 2px 0 0; flex: none; }
.problem { color: var(--draft); background: var(--draft-soft); border-radius: 8px; padding: 8px 12px; font-weight: 600; }
.sent { background: var(--accent-soft); border-radius: var(--radius); padding: 10px 16px; margin: 12px 0; outline: 0; }
.sent h2 { font-size: 1.15rem; }
.tabs { display: none; }
.way .buttons { margin-top: auto; padding-top: 8px; }
.way details summary { cursor: pointer; color: var(--accent); }
.changes .row { align-items: baseline; }
.changes .when { margin-left: 0; min-width: 96px; }
.changes .what { flex: 1; }
.changes .what .hint { display: block; margin: 0; }
abbr.term { text-decoration: underline dotted; text-underline-offset: 3px; cursor: help; position: relative; }
abbr.term:focus::after { content: attr(data-def); position: absolute; left: 0; top: 1.6em; z-index: 6; width: min(320px, 80vw); background: var(--panel); color: var(--ink); border: 1px solid var(--line); border-radius: 8px; padding: 8px 10px; font-size: .88rem; line-height: 1.4; box-shadow: 0 4px 14px rgba(0,0,0,.15); }
.handout { display: none; }
@media print {
  .top, .tabs, .actions, .takepart, .tablebar, .chartbox, .datatable > .button, .skip, .foot, details.todo { display: none !important; }
  body, :root { background: #fff; color: #000; }
  a { color: #000; }
  .bottomline { background: none; border: 1px solid #999; }
  body.print-handout main > :not(.handout) { display: none !important; }
  body.print-handout .handout { display: block; }
  .handout h1 { font-size: 1.5rem; }
  .handout table { font-size: .8rem; }
}
@media (max-width: 820px) {
  [id] { scroll-margin-top: 112px; }
  body { padding-bottom: calc(64px + env(safe-area-inset-bottom)); }
  .sitenav, .brand span { display: none; }
  .bar { gap: 8px; padding-top: max(10px, env(safe-area-inset-top)); padding-bottom: 10px; }
  .brand { font-size: .98rem; }
  .kinds { grid-template-columns: repeat(auto-fit, minmax(min(150px, 100%), 1fr)); }
  .kind-tile { font-size: .95rem; }
  .search, .search input { width: 100%; }
  .tabs { display: flex; position: fixed; left: 0; right: 0; bottom: 0; z-index: 6; background: var(--panel); border-top: 1px solid var(--line); padding: 4px env(safe-area-inset-right) env(safe-area-inset-bottom) env(safe-area-inset-left); }
  .tabs a { flex: 1; display: flex; flex-direction: column; align-items: center; gap: 2px; padding: 6px 2px 8px; font-size: .75rem; text-decoration: none; color: var(--muted); }
  .tabs a[aria-current="page"] { color: var(--accent); font-weight: 600; }
  .tabs svg { width: 24px; height: 24px; fill: none; stroke: currentColor; stroke-width: 1.8; stroke-linecap: round; stroke-linejoin: round; }
  main > h1:first-child, .hello { margin-top: 18px; }
  .button { padding: 9px 16px; } .button.small { padding: 7px 13px; } .button.big { padding: 13px 22px; }
  .claimnav .button { padding: 7px 14px; }
  .row .meta { justify-content: flex-start; }
  .when { margin-left: 0; }
  h1 { font-size: 1.6rem; }
}
"""
