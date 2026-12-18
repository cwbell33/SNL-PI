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
                 TYPE_LABELS.get(item["type"], ""), str(item["meta"].get("owner", "")),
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


SITE_PAGES = (("index.html", "Library"), ("join.html", "Get involved"), ("check.html", "Check claims"),
              ("skills.html", "Skills"),
              ("data.html", "Data"), ("todo.html", "To do"), ("changes.html", "What's new"))


def top(prefix, search=False, current=""):
    box = ('<label class="search"><span class="sr">Search the library</span>'
           '<input id="q" type="search" placeholder="Search the library: titles, text, bills, owners" '
           'autocomplete="off"></label>') if search else ""
    links = "".join(f'<a href="{prefix}{href}"' + (' aria-current="page"' if href == current else "")
                    + f">{esc(label)}</a>" for href, label in SITE_PAGES)
    return (f'<header class="top"><div class="wrap bar"><a class="brand" href="{prefix}index.html">'
            f'Seattle New Liberal Policy Institute<span>Member research library</span></a>'
            f'<nav class="sitenav" aria-label="Site">{links}</nav>{box}</div></header>\n')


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
        link = f"{repo}/tree/main/{item['path']}"
        bill, body = item["meta"].get("bill"), item["meta"].get("deciding_body")
        summary = (f"{bill}: " if snl.filled(bill) else "") + item["title"]
        detail = (f"Decided by {body}. " if snl.filled(body) else "") + f"Research: {link}"
        lines += ["BEGIN:VEVENT", f"UID:{item['path'].replace('/', '-')}-{item['next_date']}@snl-library",
                  f"DTSTAMP:{stamp}", f"DTSTART;VALUE=DATE:{start:%Y%m%d}",
                  f"DTEND;VALUE=DATE:{date.fromordinal(start.toordinal() + 1):%Y%m%d}",
                  f"SUMMARY:{ics_text(summary)}", f"DESCRIPTION:{ics_text(detail)}", f"URL:{link}", "END:VEVENT"]
    lines.append("END:VCALENDAR")
    return "\r\n".join(ics_fold(line) for line in lines) + "\r\n"


def home(items, repo=DEFAULT_REPO):
    pinned =sorted([i for i in items if i["pinned"]],
                    key=lambda i: (i["next_date"] or "9999", "" if i["updated"] else "~", i["title"].lower()))
    by_topic = {key: [i for i in items if i["topic"] == key] for key in snl.TOPICS}
    nav = [f'<li><a href="#coming-up">Coming up <span class="count">{len(upcoming(items))}</span></a></li>',
           f'<li><a href="#pinned">Pinned <span class="count">{len(pinned)}</span></a></li>']
    for key, label in snl.TOPICS.items():
        empty = "" if by_topic[key] else ' class="none"'
        nav.append(f'<li{empty}><a href="#topic-{key}">{esc(label)} <span class="count">{len(by_topic[key])}</span></a></li>')
    chips = "".join(f'<button type="button" class="chip" data-filter="{key}" aria-pressed="{str(not key).lower()}">'
                    f'{label}</button>' for key, label in FILTERS)
    cards = "".join(card(i) for i in pinned) or '<p class="empty">Nothing pinned right now.</p>'
    topics = "".join(topic_section(key, label, by_topic[key]) for key, label in snl.TOPICS.items())
    return (head("Library · Seattle New Liberal Policy Institute", "") + top("", True, "index.html")
            + '<div class="wrap layout">'
            + f'<nav class="side" aria-label="Topics"><h2>Topics</h2><ul>{"".join(nav)}</ul>'
            + f'<h2>Show</h2><div class="chips" role="group" aria-label="Type">{chips}</div>'
            + '<h2>Your list</h2><div class="chips"><button type="button" class="chip" data-saved-filter '
              'aria-pressed="false">Saved for later</button></div>'
            + '<p class="hint">Saved and read marks stay in this browser only.</p>'
            + '<h2>Take part</h2><p><a class="button small primary" href="join.html">Get involved</a></p>'
            + f'<p><a class="button small" href="{esc(issue_link(repo, "question.yml", "[Question idea] "))}">'
              'Suggest a research question</a></p></nav>'
            + '<main id="main">' + coming_up(items)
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
            '<a class="act" href="#take-part">Comment or report</a></div>')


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
            + f'<p class="hint">Cite as: {esc(citation(item))}<br>Online: {esc(address)}</p></section>')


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

    topic = snl.TOPICS[item["topic"]]
    parts = [head(f"{item['title']} · Library", "../") + top("../"),
             '<main id="main" class="wrap narrow">',
             f'<nav class="crumbs" aria-label="Breadcrumb"><a href="../index.html">Library</a> › '
             f'<a href="../index.html#topic-{item["topic"]}">{esc(topic)}</a> › <span>{esc(item["title"])}</span></nav>',
             f'<h1>{esc(item["title"])}</h1><p class="badges">{badges(item)}'
             + (' <span class="badge pin">Pinned</span>' if item["pinned"] else "") + "</p>",
             actions(item), define(bottom_line(item, link), glossary or {}, used)]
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
            f'<span class="hint">{max(1, f.stat().st_size // 1024)} KB</span></li>' for rel, f in files)
            + "</ul></section>")
    parts.append(handout(item, link, repo))
    parts.append("</main>" + foot(path) + '<script src="../app.js"></script>\n</body>\n</html>\n')
    return "\n".join(parts)


# ---------- Site pages: to do, data catalog, what's new ----------

def site_page(title, current, body, note):
    return (head(f"{title} · Seattle New Liberal Policy Institute", "") + top("", False, current)
            + f'<main id="main" class="wrap">{body}</main>' + foot(note)
            + '<script src="app.js"></script>\n</body>\n</html>\n')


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


def claim_form(repo, path, row):
    """A pre-filled "Check a claim" form (see .github/ISSUE_TEMPLATE/claim-check.yml)."""
    return f"{repo}/issues/new?" + urlencode({
        "template": "claim-check.yml", "title": f"[Claim check] {row['id']}", "project": path,
        "claim": row["id"], "claim_text": " ".join(row["claim"].split())})


def claim_card(item, row, repo, tier=""):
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
    source = (f'<a class="button" href="{esc(url)}" target="_blank" rel="noopener noreferrer">1. Open the '
              'source</a>') if url else ""
    missing = "" if url else ('<p class="hint">No link is recorded for this source. Search for it by name, or '
                              "record that you couldn&#x27;t open it.</p>")
    return (f'<article class="claim" data-tier="{esc(tier)}" data-claim>'
            f'<p class="kicker">{link_to(item)} · claim {esc(row["id"])}'
            + (f' <span class="badge draft">{badge}</span>' if badge else "") + "</p>"
            f'<blockquote class="claimtext">{inline(row["claim"])}</blockquote>'
            f'<p><strong>Look in:</strong> {inline(row["source"])}</p>'
            f'<p><strong>Where:</strong> {inline(row["page, table or field"] or "Not given")}</p>'
            f"{before}{missing}<div class=\"buttons\">{source}"
            f'<a class="button primary" href="{esc(claim_form(repo, item["path"], row))}">2. Record what I '
            f"found</a></div>{hint}</article>")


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
            f'or say your own. <a href="{esc(guide)}">How to get set up</a>.</p>'
            '<p class="hint">No assistant? You can still <a href="check.html">check a claim</a> for free in your '
            'browser. An assistant can be wrong: read what it gives you before you rely on it.</p>']
    listed = {n for _, names in SKILL_GROUPS for n in names}
    groups = list(SKILL_GROUPS) + [("Other", tuple(n for n in skills if n not in listed))]
    for title, names in groups:
        cards = "".join(
            f'<article class="skill"><p class="say">&ldquo;{esc(skills[n][0])}&rdquo;</p><p>{esc(skills[n][1])}</p>'
            f'<div class="buttons"><button type="button" class="button" data-copy="{esc(skills[n][0])}">Copy</button>'
            f'<a class="hint" href="{esc(repo)}/blob/main/.claude/skills/{quote(n)}/SKILL.md">Read its instructions'
            "</a></div></article>" for n in names if n in skills)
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
    """Every claim still waiting for a volunteer. Unchecked ones with a link come first, then key and
    sampled. A claim found partly or not supported waits for its owner instead. app.js shuffles claims
    of equal priority, so visitors don't all start on the same one."""
    waiting, total, done, flagged = [], 0, 0, 0
    for item in items:
        if not item.get("claims"):
            continue
        _, rows = snl.ledger_table(root / item["path"] / "reviews" / snl.LEDGER_FILE)
        for row in rows:
            if row["_cells"] != len(snl.LEDGER_COLUMNS):
                continue
            total += 1
            if row["result"].lower() == "supported":
                done += 1
                continue
            if row["result"].lower() in ("partly", "unsupported"):
                flagged += 1
                continue
            unchecked = row["result"].lower() not in snl.LEDGER_RESULTS
            rank = (0 if unchecked else 1, 0 if source_url(row["source"]) else 1,
                    0 if row["must check"].lower() in snl.LEDGER_MUST else 1,
                    item["title"].lower(), int(re.sub(r"\D", "", row["id"]) or 0))
            waiting.append((rank, claim_card(item, row, repo, "".join(str(n) for n in rank[:3]))))
    body = ['<h1>Check a claim</h1>'
            '<p>Does the source really say that? Pick up a claim, open its source and tell us what you see. '
            'No expertise needed, and it takes a few minutes. You need a free '
            '<a href="https://github.com/signup">GitHub account</a>; the form is public.</p>'
            f'<p class="hint">{done} of {plural(total, "claim")} checked and supported so far.'
            + (f" {flagged} found a problem and wait for the owner to fix." if flagged else "") + "</p>"]
    if waiting:
        body.append('<div class="claimnav" id="claimnav" hidden>'
                    '<button type="button" class="button" data-prev>Previous</button>'
                    '<span class="hint" id="claimcount"></span>'
                    '<button type="button" class="button" data-next>Skip to the next one</button>'
                    '<button type="button" class="button" data-all aria-pressed="false">Show all</button></div>')
        body.extend(card for _, card in sorted(waiting, key=lambda pair: pair[0]))
    else:
        body.append('<p class="empty">Every claim has been checked. Thank you.</p>')
    return site_page("Check a claim", "check.html", "".join(body), "check claims")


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
        rows.append(
            f'<tr class="item" data-search="{esc(d["search"][:4000])}"><td>{link_to(d)}</td>'
            f'<td>{esc(coverage(root, d) or "—")}</td><td>{esc(snl.LEVELS.get(d["level"], "—"))}</td>'
            f'<td>{esc(first_source(d) or "—")}</td><td>{terms(d["meta"].get("license"))}</td>'
            f'<td>{esc(d["meta"].get("retrieved") or "—")}</td><td class="num">{row_count(root, d):,}</td>'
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
                       f'</span><a class="hint" href="{esc(repo)}/commit/{esc(short)}">{esc(short)}</a></li>')
    body = ('<h1>What\'s new and corrected</h1><p class="hint">Recent changes to the research, newest first. '
            'Corrections are marked, because errors are fixed, dated and logged in the open.</p>'
            + (f'<ul class="rows changes">{"".join(entries)}</ul>' if entries
               else '<p class="empty">No history available. The site was built outside a Git copy.</p>'))
    return site_page("What's new", "changes.html", body, f"{len(entries)} recent change(s)")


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
    glossary = load_glossary(root)
    for item in items:
        snl.write(out / "pages" / item["page"], project(root, item, out, pages, repo, glossary))
    snl.write(out / "index.html", home(items, repo))
    snl.write(out / "todo.html", todo_page(items, snl.read_people_safely(root)))
    snl.write(out / "check.html", claims_page(root, items, repo))
    snl.write(out / "skills.html", skills_page(root, repo))
    snl.write(out / "join.html", join_page(root, repo))
    snl.write(out / "data.html", data_page(root, items))
    snl.write(out / "changes.html", changes_page(root, items, repo))
    events = upcoming(items)
    snl.write(out / "calendar.ics", ics(events, repo))
    for item in events:
        snl.write(out / calendar_name(item), ics([item], repo))
    snl.write(out / "style.css", STYLE)
    snl.write(out / "app.js", SCRIPT)
    return out / "index.html"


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
    var upcoming = document.getElementById('coming-up');
    if (upcoming) { upcoming.hidden = !!active; }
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

  // ---------- Check claims: one at a time ----------
  var claimNav = document.getElementById('claimnav');
  if (claimNav) {
    // Different visitors start on different claims: shuffle within each priority group.
    Array.prototype.map.call(document.querySelectorAll('[data-claim]'), function (c) {
      return { card: c, tier: c.getAttribute('data-tier'), key: Math.random() };
    }).sort(function (a, b) {
      return a.tier < b.tier ? -1 : a.tier > b.tier ? 1 : a.key - b.key;
    }).forEach(function (x) { x.card.parentNode.appendChild(x.card); });
    var claims = document.querySelectorAll('[data-claim]'), at = 0, all = false;
    var allButton = claimNav.querySelector('[data-all]');
    var showClaim = function () {
      claims.forEach(function (c, i) { c.hidden = !all && i !== at; });
      document.getElementById('claimcount').textContent = all ? claims.length + ' waiting'
        : (at + 1) + ' of ' + claims.length + ' waiting';
      claimNav.querySelector('[data-prev]').hidden = all;
      claimNav.querySelector('[data-next]').hidden = all;
      allButton.textContent = all ? 'One at a time' : 'Show all';
      allButton.setAttribute('aria-pressed', String(all));
    };
    claimNav.querySelector('[data-prev]').addEventListener('click', function () {
      at = (at + claims.length - 1) % claims.length; showClaim();
    });
    claimNav.querySelector('[data-next]').addEventListener('click', function () {
      at = (at + 1) % claims.length; showClaim();
    });
    allButton.addEventListener('click', function () { all = !all; showClaim(); });
    claimNav.hidden = false;
    showClaim();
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
.button.primary { background: var(--accent); border-color: var(--accent); color: var(--panel); font-weight: 600; }
.claimnav { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin: 12px 0; }
.skills { display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 12px; }
.skill { background: var(--panel); border: 1px solid var(--line); border-radius: var(--radius); padding: 14px 16px; display: flex; flex-direction: column; }
.skill .say { font-size: 1.1rem; font-weight: 600; margin: 0; }
.skill .buttons { margin: auto 0 0; align-items: center; }
.claim { background: var(--panel); border: 1px solid var(--line); border-radius: var(--radius); padding: 16px 20px; margin: 12px 0; max-width: 760px; overflow-wrap: anywhere; }
.claimtext { margin: 8px 0 14px; padding-left: 14px; border-left: 4px solid var(--accent); font-size: 1.2rem; }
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
  .top, .actions, .takepart, .tablebar, .chartbox, .datatable > .button, .skip, .foot, details.todo { display: none !important; }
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
  .layout { grid-template-columns: 1fr; gap: 8px; }
  .side { position: static; }
  .side ul { display: flex; flex-wrap: wrap; gap: 4px; margin-bottom: 12px; }
  .side li a { border: 1px solid var(--line); background: var(--panel); gap: 6px; }
  .row .meta { justify-content: flex-start; }
  .when { margin-left: 0; }
  h1 { font-size: 1.6rem; }
}
"""
