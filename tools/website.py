"""Builds the institute's browsable website from the repository. Standard library only.

    python tools/snl.py site

Everything members wrote is escaped before it reaches a page. Links work only for http(s)
addresses and for files inside the contribution. Pages link to each other with relative paths,
so the folder works opened straight from disk or copied to a host.
"""
import csv
import html
import io
import posixpath
import re
import shutil
import sys
from datetime import date
from pathlib import Path
from urllib.parse import quote

import snl

MARKER = ".snl-site"
IMAGES = {".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp"}
TABLES = {".csv": ",", ".tsv": "\t"}
PREVIEW_ROWS = 50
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
        out.append(badge(snl.REVIEW_TAGS[tag], "ok" if tag == "checked" else "review"))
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
            f'verified that part yet; treat it as unreviewed.</footer>\n')


# ---------- Home page ----------

def card(item):
    where = " · ".join(x for x in (snl.TOPICS[item["topic"]], snl.LEVELS.get(item["level"], "")) if x)
    when = f'Decision {item["next_date"]}' if item["next_date"] else (
        f'Updated {item["updated"]}' if item["updated"] else "")
    summary = f'<span class="summary">{esc(item["summary"])}</span>' if item["summary"] else ""
    return (f'<a class="card item" href="pages/{esc(item["page"])}" data-type="{esc(item["type"])}" '
            f'data-search="{esc(item["search"])}"><span class="kicker">{esc(where)}</span>'
            f'<strong class="title">{esc(item["title"])}</strong>{summary}'
            f'<span class="meta">{badges(item)}<span class="when">{esc(when)}</span></span></a>')


def row(item):
    when = f'Updated {item["updated"]}' if item["updated"] else ""
    return (f'<li class="row item" data-type="{esc(item["type"])}" data-search="{esc(item["search"])}">'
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


def home(items):
    pinned = sorted([i for i in items if i["pinned"]],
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
            + f'<h2>Show</h2><div class="chips" role="group" aria-label="Type">{chips}</div></nav>'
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


def facts(item):
    meta = item["meta"]
    out = [("Topic", esc(snl.TOPICS[item["topic"]])), ("Level", esc(snl.LEVELS.get(item["level"], "Not set")))]
    for key, value in meta.items():
        if key not in HIDDEN_FACTS and not key.startswith("_"):
            out.append((FACT_LABELS.get(key, key.replace("_", " ").capitalize()), fact_value(value)))
    out.append(("Last updated", esc(item["updated"] or "Not committed yet")))
    return "<dl class=\"facts\">" + "".join(f"<dt>{esc(k)}</dt><dd>{v}</dd>" for k, v in out) + "</dl>"


def preview(path, delimiter):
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
    return table, len(body)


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


def project(root, item, out, pages=None):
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
             + (' <span class="badge pin">Pinned</span>' if item["pinned"] else "") + "</p>"]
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
        for rel, file in tables:
            table, count = preview(file, TABLES[file.suffix.lower()])
            note = f"Showing the first {min(count, PREVIEW_ROWS)} of {count} rows." if count else ""
            parts.append(f"<h3>{esc(rel)}</h3>{table}<p class=\"hint\">{note} "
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
    if files:
        parts.append('<section><h2>All files</h2><ul class="files">' + "".join(
            f'<li><a href="{esc(file_link(path, rel))}">{esc(rel)}</a> '
            f'<span class="hint">{max(1, f.stat().st_size // 1024)} KB</span></li>' for rel, f in files)
            + "</ul></section>")
    parts.append("</main>" + foot(path) + "</body>\n</html>\n")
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
    for item in items:
        snl.write(out / "pages" / item["page"], project(root, item, out, pages))
    snl.write(out / "index.html", home(items))
    snl.write(out / "style.css", STYLE)
    snl.write(out / "app.js", SCRIPT)
    return out / "index.html"


SCRIPT = """(function () {
  var q = document.getElementById('q'), chips = document.querySelectorAll('[data-filter]'), type = '';
  function apply() {
    var words = (q.value || '').toLowerCase().split(/\\s+/).filter(Boolean), active = words.length || type, shown = 0;
    document.querySelectorAll('.item').forEach(function (el) {
      var ok = (!type || el.getAttribute('data-type') === type) && words.every(function (w) {
        return el.getAttribute('data-search').indexOf(w) >= 0; });
      el.hidden = !ok; if (ok) { shown++; }
    });
    document.querySelectorAll('.topic').forEach(function (sec) {
      sec.hidden = active && !sec.querySelector('.item:not([hidden])');
    });
    document.getElementById('nomatch').hidden = !active || shown > 0;
  }
  if (q) { q.addEventListener('input', apply); }
  chips.forEach(function (chip) {
    chip.addEventListener('click', function () {
      type = chip.getAttribute('data-filter');
      chips.forEach(function (o) { o.setAttribute('aria-pressed', String(o === chip)); });
      apply();
    });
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
@media (max-width: 820px) {
  .layout { grid-template-columns: 1fr; gap: 8px; }
  .side { position: static; }
  .side ul { display: flex; flex-wrap: wrap; gap: 4px; margin-bottom: 12px; }
  .side li a { border: 1px solid var(--line); background: var(--panel); gap: 6px; }
  .row .meta { justify-content: flex-start; }
  .when { margin-left: 0; }
  h1 { font-size: 1.6rem; }
}
"""
