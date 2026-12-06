"""Builds the institute's browsable website from the repository. Standard library only.

    python tools/snl.py site

Everything members wrote is escaped before it reaches a page. Links work only for http(s)
addresses and for files inside the contribution. Pages link to each other with relative paths,
so the folder works opened straight from disk or copied to a host.
"""
import csv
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

import snl

MARKER = ".snl-site"
IMAGES = {".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp"}
TABLES = {".csv": ",", ".tsv": "\t"}
PREVIEW_ROWS = 50
EMBED_ROWS = 5000  # rows a page carries for searching, sorting and charts; the download has all
DEFAULT_REPO = "https://github.com/cwbell33/SNL-PI"
SPLIT_AT = 6  # a topic with this many items is split by level
TYPE_LABELS = {"question": "Question", "dataset": "Dataset", "analysis": "Analysis",
               "visualization": "Visualization", "map": "Map", "publication": "Public brief"}
FILTERS = (("", "All"), ("question", "Questions"), ("dataset", "Datasets"), ("analysis", "Analysis"),
           ("visualization", "Visualizations"), ("map", "Maps"), ("publication", "Briefs"))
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

    out = re.sub(r"`([^`]+)`", keep, esc(text))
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
    if len(text) <= limit:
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


def summary_of(body):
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
        words = [item["title"], item["summary"], snl.TOPICS[item["topic"]], snl.LEVELS.get(item["level"], ""),
                 TYPE_LABELS.get(item["type"], ""), str(item["meta"].get("owner", "")),
                 str(item["meta"].get("bill", ""))] + [snl.REVIEW_TAGS[t] for t in item.get("review", [])]
        item["search"] = " ".join(words).lower()
    return items


# ---------- Shared pieces ----------

def badge(text, kind):
    return f'<span class="badge {kind}">{esc(text)}</span>'


def badges(item):
    out = [badge(TYPE_LABELS.get(item["type"], item["type"] or "Unknown"), "type")]
    if item["stage"] != "internal":
        out.append(badge(snl.STAGE_LABELS[item["stage"]], "stage"))
    if item["problems"]:
        out.append(badge("Fails checks", "draft"))
    for tag in item.get("review", []):
        out.append(badge(snl.REVIEW_TAGS[tag], "ok" if tag in snl.GOOD_TAGS else "review"))
    return " ".join(out)


def head(title, prefix):
    return (f'<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            f'<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            f'<title>{esc(title)}</title>\n<link rel="stylesheet" href="{prefix}style.css">\n</head>\n<body>\n'
            f'<a class="skip" href="#main">Skip to content</a>\n')


def top(prefix, search=False):
    box = ('<label class="search"><span class="sr">Search the library</span>'
           '<input id="q" type="search" placeholder="Search titles, topics, owners, bills" autocomplete="off">'
           '</label>') if search else f'<a class="back" href="{prefix}index.html">← All projects</a>'
    return (f'<header class="top"><div class="wrap bar"><a class="brand" href="{prefix}index.html">'
            f'Seattle New Liberal Policy Institute<span>Member research library</span></a>{box}</div></header>\n')


def foot(note):
    return (f'<footer class="wrap foot">Built {date.today().isoformat()} from the repository with '
            f'<code>python tools/snl.py site</code> · {esc(note)}. Tags such as '
            f'<span class="badge review">{esc(snl.REVIEW_TAGS["unchecked"])}</span> mean no person has '
            f'verified that part yet; treat it as unreviewed. Comments and reports go to the GitHub '
            f'repository; saved and read marks stay in your browser.</footer>\n')


# ---------- Home page ----------

def card(item):
    where = " · ".join(x for x in (snl.TOPICS[item["topic"]], snl.LEVELS.get(item["level"], "")) if x)
    when = f'Decision {item["next_date"]}' if item["next_date"] else (
        f'Updated {item["updated"]}' if item["updated"] else "")
    summary = f'<span class="summary">{esc(item["summary"])}</span>' if item["summary"] else ""
    return (f'<a class="card item" href="pages/{esc(item["page"])}" data-type="{esc(item["type"])}" '
            f'data-path="{esc(item["path"])}" data-search="{esc(item["search"])}"><span class="kicker">{esc(where)}</span>'
            f'<strong class="title">{esc(item["title"])}</strong>{summary}'
            f'<span class="meta">{badges(item)}<span class="when">{esc(when)}</span></span></a>')


def row(item):
    when = f'Updated {item["updated"]}' if item["updated"] else ""
    return (f'<li class="row item" data-type="{esc(item["type"])}" data-path="{esc(item["path"])}" '
            f'data-search="{esc(item["search"])}">'
            f'<a href="pages/{esc(item["page"])}">{esc(item["title"])}</a>'
            f'<span class="meta">{badges(item)}<span class="when">{esc(when)}</span></span></li>')


def newest_first(items):
    return sorted(items, key=lambda i: (i["updated"], i["title"].lower()), reverse=True)


def topic_section(key, label, items):
    out = [f'<section class="topic" id="topic-{key}"><h3>{esc(label)} <span class="count">{len(items)}</span></h3>']
    if not items:
        out.append('<p class="empty">Nothing here yet.</p>')
    else:
        levels = {i["level"] for i in items}
        if len(items) >= SPLIT_AT and len(levels) > 1:
            for level_key, level_label in list(snl.LEVELS.items()) + [("", "Level not set")]:
                group = [i for i in items if i["level"] == level_key]
                if group:
                    out.append(f'<h4>{esc(level_label)}</h4><ul class="rows">'
                               + "".join(row(i) for i in newest_first(group)) + "</ul>")
        else:
            out.append('<ul class="rows">' + "".join(row(i) for i in newest_first(items)) + "</ul>")
    return "".join(out) + "</section>"


def issue_link(repo, template, title, page=""):
    """A pre-filled GitHub form (see .github/ISSUE_TEMPLATE)."""
    fields = {"template": template, "title": title}
    if page:
        fields["page"] = page
    return f"{repo}/issues/new?{urlencode(fields)}"


def home(items, repo=DEFAULT_REPO):
    pinned =sorted([i for i in items if i["pinned"]],
                    key=lambda i: (i["next_date"] or "9999", "" if i["updated"] else "~", i["title"].lower()))
    by_topic = {key: [i for i in items if i["topic"] == key] for key in snl.TOPICS}
    nav = [f'<li><a href="#pinned">Pinned <span class="count">{len(pinned)}</span></a></li>']
    for key, label in snl.TOPICS.items():
        empty = "" if by_topic[key] else ' class="none"'
        nav.append(f'<li{empty}><a href="#topic-{key}">{esc(label)} <span class="count">{len(by_topic[key])}</span></a></li>')
    chips = "".join(f'<button type="button" class="chip" data-filter="{key}" aria-pressed="{str(not key).lower()}">'
                    f'{label}</button>' for key, label in FILTERS)
    cards = "".join(card(i) for i in pinned) or '<p class="empty">Nothing pinned right now.</p>'
    topics = "".join(topic_section(key, label, by_topic[key]) for key, label in snl.TOPICS.items())
    return (head("Library · Seattle New Liberal Policy Institute", "") + top("", search=True)
            + '<div class="wrap layout">'
            + f'<nav class="side" aria-label="Topics"><h2>Topics</h2><ul>{"".join(nav)}</ul>'
            + f'<h2>Show</h2><div class="chips" role="group" aria-label="Type">{chips}</div>'
            + '<h2>Your list</h2><div class="chips"><button type="button" class="chip" data-saved-filter '
              'aria-pressed="false">Saved for later</button></div>'
            + '<p class="hint">Saved and read marks stay in this browser only.</p>'
            + f'<h2>Take part</h2><p><a class="button small" href="{esc(issue_link(repo, "question.yml", "[Question idea] "))}">'
              'Suggest a research question</a></p></nav>'
            + '<main id="main">'
            + '<section id="pinned"><h2>Pinned</h2><p class="hint">Urgent questions on live bills, and work a '
              'maintainer pinned.</p>' + f'<div class="cards">{cards}</div></section>'
            + f'<section id="directory"><h2>Directory</h2><p class="hint">Every project by topic, newest first. '
              f'Big topics split by level of government.</p>{topics}</section>'
            + '<p id="nomatch" class="empty" hidden>No matches. Try fewer or different words.</p>'
            + "</main></div>" + foot(f"{len(items)} contribution(s)") + '<script src="app.js"></script>\n</body>\n</html>\n')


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
    return "; ".join(parts)


def citation(item):
    owner = item["meta"].get("owner") or item["meta"].get("editor") or "Unknown"
    year = (item["updated"] or date.today().isoformat())[:4]
    return (f'{owner} ({year}). "{item["title"]}". Seattle New Liberal Policy Institute, member research '
            f'library, {item["path"]}. Last updated {item["updated"] or "not yet saved"}. {review_status(item)}.')


def actions(item):
    """Save, read and cite: the first two are kept in the reader's browser by app.js."""
    return (f'<div class="actions" data-path="{esc(item["path"])}">'
            '<button type="button" class="act" data-save aria-pressed="false" hidden>Save for later</button>'
            '<button type="button" class="act" data-read aria-pressed="false" hidden>Mark as read</button>'
            f'<button type="button" class="act" data-copy="{esc(citation(item))}">Copy citation</button>'
            '<a class="act" href="#take-part">Comment or report</a></div>')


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
    path, title = item["path"], item["title"]
    forms = [("Comment or ask a question", "comment.yml", "[Comment] "),
             ("Report an error", "error.yml", "[Error] "),
             ("Suggest a source", "source.yml", "[Source] ")]
    links = [(label, issue_link(repo, template, prefix + title, path)) for label, template, prefix in forms]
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


def project(root, item, out, pages=None, repo=DEFAULT_REPO):
    path, meta = item["path"], item["meta"]
    files = copy_files(root, path, out)
    notes = notes_of(files)
    link = resolver(path, files, notes, pages)
    topic = snl.TOPICS[item["topic"]]
    parts = [head(f"{item['title']} · Library", "../") + top("../"),
             '<main id="main" class="wrap narrow">',
             f'<nav class="crumbs" aria-label="Breadcrumb"><a href="../index.html">Library</a> › '
             f'<a href="../index.html#topic-{item["topic"]}">{esc(topic)}</a> › <span>{esc(item["title"])}</span></nav>',
             f'<h1>{esc(item["title"])}</h1><p class="badges">{badges(item)}'
             + (' <span class="badge pin">Pinned</span>' if item["pinned"] else "") + "</p>",
             actions(item)]
    if item["problems"]:
        parts.append(f'<details class="todo"><summary><strong>Fails checks:</strong> {len(item["problems"])} '
                     "thing(s) to fix before it can merge (show details)</summary><ul>"
                     + "".join(f"<li>{esc(p)}</li>" for p in item["problems"]) + "</ul></details>")
    if item.get("gaps"):
        parts.append(f'<details class="todo"><summary><strong>Not yet reviewed:</strong> {len(item["gaps"])} '
                     "open item(s) for a person to check or fill in (show details)</summary><ul>"
                     + "".join(f"<li>{esc(p)}</li>" for p in item["gaps"]) + "</ul></details>")
    parts.append(f'<section><h2>Key facts</h2>{facts(item)}</section>')
    parts.append(f'<article class="prose">{markdown(item["body"], link)}</article>')
    for rel, file, anchor in notes:
        text = snl.decode(file.read_bytes())[0]
        title = "" if re.search(r"(?m)^#\s+\S", text) else f"<h2>{esc(rel)}</h2>"
        parts.append(f'<section class="doc prose" id="{anchor}">{title}{markdown(text, link)}</section>')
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
            f'<span class="hint">{max(1, f.stat().st_size // 1024)} KB</span></li>' for rel, f in files)
            + "</ul></section>")
    parts.append("</main>" + foot(path) + '<script src="../app.js"></script>\n</body>\n</html>\n')
    return "\n".join(parts)


# ---------- Build ----------

def build(root, out):
    """Write the website into 'out' and return the path of its home page."""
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
    for item in items:
        snl.write(out / "pages" / item["page"], project(root, item, out, pages, repo))
    snl.write(out / "index.html", home(items, repo))
    snl.write(out / "style.css", STYLE)
    snl.write(out / "app.js", SCRIPT)
    return out / "index.html"


SCRIPT = r"""(function () {
  'use strict';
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

  // ---------- Home page: search, type filter, saved filter ----------
  var q = document.getElementById('q'), chips = document.querySelectorAll('[data-filter]'),
      savedChip = document.querySelector('[data-saved-filter]'), type = '', onlySaved = false;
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
    var words = (q.value || '').toLowerCase().split(/\s+/).filter(Boolean),
        active = words.length || type || onlySaved, shown = 0, saved = marks('saved');
    document.querySelectorAll('.item').forEach(function (item) {
      var ok = (!type || item.getAttribute('data-type') === type) &&
               (!onlySaved || saved[item.getAttribute('data-path')]) &&
               words.every(function (w) { return item.getAttribute('data-search').indexOf(w) >= 0; });
      item.hidden = !ok; if (ok) { shown++; }
    });
    document.querySelectorAll('.topic, #pinned').forEach(function (sec) {
      sec.hidden = active && !sec.querySelector('.item:not([hidden])');
    });
    var none = document.getElementById('nomatch');
    none.textContent = onlySaved && !words.length && !type
      ? 'Nothing saved yet. Open a project and choose Save for later.'
      : 'No matches. Try fewer or different words.';
    none.hidden = !active || shown > 0;
  }
  if (q) { q.addEventListener('input', apply); }
  chips.forEach(function (chip) {
    chip.addEventListener('click', function () {
      type = chip.getAttribute('data-filter');
      chips.forEach(function (o) { o.setAttribute('aria-pressed', String(o === chip)); });
      apply();
    });
  });
  if (savedChip) {
    if (!canStore) { savedChip.parentNode.hidden = true; }
    savedChip.addEventListener('click', function () {
      onlySaved = !onlySaved; savedChip.setAttribute('aria-pressed', String(onlySaved)); apply();
    });
  }
  decorate();
  window.addEventListener('pageshow', function () { decorate(); apply(); });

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
    render();
  });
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
.wrap { max-width: 1160px; margin: 0 auto; padding: 0 20px; }
.narrow { max-width: 860px; }
.skip { position: absolute; left: -999px; } .skip:focus { left: 12px; top: 12px; background: var(--panel); padding: 8px; z-index: 9; }
.sr { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); }
.top { background: var(--panel); border-bottom: 1px solid var(--line); position: sticky; top: 0; z-index: 5; }
.bar { display: flex; align-items: center; justify-content: space-between; gap: 16px; padding-top: 12px; padding-bottom: 12px; flex-wrap: wrap; }
.brand { font-weight: 700; color: var(--ink); text-decoration: none; font-size: 1.05rem; }
.brand span { display: block; font-weight: 400; color: var(--muted); font-size: .85rem; }
.search input { width: min(420px, 80vw); padding: 10px 14px; border: 1px solid var(--line); border-radius: 999px; font-size: 1rem; background: var(--bg); color: var(--ink); }
.back { text-decoration: none; font-weight: 600; }
.layout { display: grid; grid-template-columns: 230px 1fr; gap: 32px; padding-top: 24px; }
.side { position: sticky; top: 90px; align-self: start; }
.side h2 { font-size: .8rem; text-transform: uppercase; letter-spacing: .06em; color: var(--muted); margin: 0 0 8px; }
.side ul { list-style: none; margin: 0 0 24px; padding: 0; }
.side li a { display: flex; justify-content: space-between; padding: 6px 10px; border-radius: 8px; text-decoration: none; color: var(--ink); }
.side li a:hover { background: var(--accent-soft); }
.side li.none a { color: var(--muted); }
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
.topic { background: var(--panel); border: 1px solid var(--line); border-radius: var(--radius); padding: 6px 18px 12px; margin: 14px 0; }
.topic h3 { font-size: 1.1rem; margin: 10px 0 6px; } .topic h4 { margin: 12px 0 4px; color: var(--muted); font-size: .9rem; }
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
@media (max-width: 820px) {
  [id] { scroll-margin-top: 112px; }
  .layout { grid-template-columns: 1fr; gap: 8px; }
  .side { position: static; }
  .side ul { display: flex; flex-wrap: wrap; gap: 4px; margin-bottom: 12px; }
  .side li a { border: 1px solid var(--line); background: var(--panel); gap: 6px; }
  .row .meta { justify-content: flex-start; }
  .when { margin-left: 0; }
  h1 { font-size: 1.6rem; }
}
"""
