"""The members' version of the website: the pages and buttons that save changes without GitHub.

website.py builds the library's pages and calls this module when it is building for members. What the
buttons do is in members/member.js, which talks to the service in service/. Standard library only.
"""
import json
from pathlib import Path

import snl

HERE = Path(__file__).resolve().parent / "members"

PAGES = (("index.html", "Home"), ("check.html", "Check claims"), ("library.html", "Library"), ("add.html", "Add"),
         ("data.html", "Data"), ("todo.html", "To do"), ("changes.html", "What's new"), ("more.html", "You"))
TABS = (("index.html", "Home", "M4 11l8-7 8 7M6 10v10h12V10"),
        ("check.html", "Check", "M4 12a8 8 0 1 0 16 0a8 8 0 1 0-16 0M8.5 12.2l2.4 2.4 4.6-5"),
        ("library.html", "Library", "M5 4h4v16H5zM9 4h4v16H9zM14.5 5l3.6-1 3 15-3.6 1z"),
        ("add.html", "Add", "M12 5v14M5 12h14"),
        ("more.html", "You", "M8 8a4 4 0 1 0 8 0a4 4 0 1 0-8 0M4.5 20c.8-4 3.7-6 7.5-6s6.7 2 7.5 6"))
UNDER_YOU = ("data.html", "todo.html", "skills.html", "changes.html", "join.html", "admin.html")

TILES = (("add.html#question", "Suggest a question", "Is a vote or plan coming up that needs research?"),
         ("add.html#source", "Add a source", "Know a study or dataset we should use?"),
         ("join.html", "More ways to help", "Fix wording, open sources, add data or review work."))

CHECK_CONFIRM = "Other members will see my tag and this note next to the claim."
CHECK_SEND = ('<div class="buttons"><button type="button" class="button primary big" id="sendcheck">Send my check'
              "</button></div>")

RULES = (("private", "Drafts stay private.", "What you read here isn't shared outside the group until it is published."),
         ("personal", "No personal information goes in.", "No emails, phone numbers, home addresses, voter files or "
                                                          "details about private people."),
         ("publish", "The institute may publish your work.", "Finished pieces can go on the public website, with your name."))
EDITABLE = (".md",)
PRIORITIES = (("housing", "Housing"), ("mobility", "Getting around"), ("technology", "Technology"),
              ("markets", "Access to markets"), ("institutions", "Public institutions"))


def w():
    import website  # website.py imports this module, so it is fetched only when a page is being built
    return website


def esc(text):
    return w().esc(text)


# ---------- On a project's page ----------

def about(item):
    """What member.js needs to know about the page it is on."""
    cleaned = item["meta"].get("human_cleaned_by")
    return (f' data-project="{esc(item["path"])}" data-title="{esc(item["title"])}" '
            f'data-owner="{esc(item["meta"].get("owner", ""))}" data-cleaned="{int(snl.filled(cleaned))}"')


def edit_link(path, anchor=""):
    return f"../edit.html?p={w().quote(path, safe='')}{anchor}"


def edit_bar(item):
    return (f'<div class="buttons editbar"><a class="button primary" href="{esc(edit_link(item["path"]))}">Edit</a>'
            f'<a class="button" href="{esc(edit_link(item["path"], "#sources"))}">Add a source</a>'
            '<button type="button" class="button" data-cleaned-button hidden>I&#x27;ve read all of it</button></div>')


def edit_file(path, rel):
    if not rel.lower().endswith(EDITABLE) or rel == "README.md":
        return ""
    return f' · <a class="hint" href="{esc(edit_link(path + "/" + rel))}">Edit</a>'


def source_rows(item):
    """The Sources table as written, so a sign-off names exactly the source on the page."""
    rows = [r for r in snl.table_rows(snl.sections(item["body"]).get("Sources", "")) if len(r) == 5]
    data = json.dumps(rows, ensure_ascii=False).replace("<", "\\u003c")
    return f'<script type="application/json" id="sourcerows">{data}</script>'


def take_part(item):
    asks = "".join(f'<button type="button" class="button" data-copy="{esc(text)}">{esc(label)}</button>'
                   for label, text in w().assistant_requests(item))
    check = '<a class="button" href="../check.html">Check a claim</a>' if item.get("claims") else ""
    return ('<section id="take-part" class="takepart"><h2>Improve this page</h2>'
            '<p class="hint">Changes go live for members in a minute or two, with your tag. They can be undone.</p>'
            f'<div class="buttons"><a class="button primary" href="{esc(edit_link(item["path"]))}">Edit</a>'
            f'<a class="button" href="{esc(edit_link(item["path"], "#sources"))}">Add a source</a>{check}'
            '<button type="button" class="button" data-copy-link>Copy link to discuss</button></div>'
            '<h3>Ask your AI assistant</h3><p class="hint">Copy a request, then paste it into Codex or Claude. '
            '<a href="../more.html#assistant">Connect it first</a>.</p>'
            f'<div class="buttons">{asks}</div></section>')


# ---------- Pages of their own ----------

def page(title, current, body, note):
    return w().site_page(title, current, body, note)


def waiting(text):
    return f'<p class="hint" data-loading>{esc(text)}</p>'


def morelist(rows):
    return '<ul class="morelist">' + "".join(
        f'<li><a href="{esc(href)}"><strong>{esc(title)}</strong><span>{esc(text)}</span></a></li>'
        for href, title, text in rows) + "</ul>"


def welcome_page():
    rules = "".join(f'<label class="tick rule"><input type="checkbox" name="rule" value="{key}"> '
                    f"<span><strong>{esc(short)}</strong> {esc(more)}</span></label>" for key, short, more in RULES)
    return page("Welcome", "", (
        '<div class="narrowform"><h1>Welcome</h1><p class="lead" id="welcomelead">Pick a tag and agree to three rules. It takes a minute.</p>'
        '<form id="welcomeform" novalidate autocomplete="off">'
        '<div class="field"><label for="handle">Your tag</label><p class="hint" id="handlehint">It marks what you add, '
        'and other members see it. Letters and numbers, with hyphens if you like. You can&#x27;t change it later.</p>'
        '<input id="handle" maxlength="39" autocapitalize="none" spellcheck="false" aria-describedby="handlehint"></div>'
        '<div class="field"><label for="name">Name to show <span class="hint">(optional)</span></label>'
        '<p class="hint" id="namehint">A first name or nickname is fine. It can appear on published work.</p>'
        '<input id="name" maxlength="60" aria-describedby="namehint"></div>'
        f'<fieldset class="field rules"><legend>Three rules</legend>{rules}</fieldset>'
        '<p class="problem" id="joinproblem" role="alert" hidden></p>'
        '<div class="buttons"><button type="submit" class="button primary big">Join the library</button></div></form>'
        '<div id="joining" class="sent" role="status" tabindex="-1" hidden><h2>Setting you up</h2>'
        "<p>This takes a minute or two. You can leave this page open.</p></div></div>"), "welcome")


def edit_page():
    return page("Edit", "library.html", (
        '<div class="narrowform"><nav class="crumbs" aria-label="Breadcrumb"><a id="backlink" href="library.html">Back</a></nav>'
        '<h1 id="edittitle">Edit</h1><p class="problem" id="editproblem" role="alert" tabindex="-1" hidden></p>'
        '<div id="editnote" class="sent" role="status" hidden></div>'
        + waiting("Opening the newest version…") +
        '<form id="editform" novalidate autocomplete="off" hidden><p class="hint">To make words bold, put ** on both sides. '
        'Start a line with - for a bullet.</p><div id="fields"></div>'
        '<div class="field"><label for="what">What did you change?</label><p class="hint" id="whathint">A few words, '
        'for the history.</p><input id="what" maxlength="100" aria-describedby="whathint"></div>'
        '<div class="buttons savebar"><button type="submit" class="button primary big">Save</button>'
        '<button type="button" class="button big" id="discard" hidden>Discard my changes</button></div>'
        '<p class="hint" id="draftnote"></p></form></div>'), "edit")


def add_page(root, items):
    ways = "".join(f'<option value="{key}">{esc(label)}</option>' for key, label in PRIORITIES)
    projects = "".join(f'<option value="{esc(i["path"])}">{esc(i["title"])}</option>'
                       for i in sorted(items, key=lambda i: i["title"].lower()) if i["path"].startswith("library/"))
    known = [{"title": i["title"], "page": i["page"], "path": i["path"]} for i in items]
    template = root / "templates" / "question.md"
    if not template.is_file():
        template = snl.DEFAULT_ROOT / "templates" / "question.md"
    data = json.dumps({"template": snl.read(template), "known": known},
                      ensure_ascii=False).replace("<", "\\u003c")
    asks = (("Add a dataset", "Add this dataset to the library: [paste the link]. Follow the library's rules, show me what "
                              "you'll add, and send it when I say so."),
            ("Start an analysis", "Help me start an analysis in the library about: [your question]. Search for existing work "
                                  "first, and follow the library's rules."),
            ("Make a chart or map", "Make a chart or map for the library from this data: [name or link]. Follow the library's "
                                    "rules, and show me before you send it."))
    cards = "".join(f'<button type="button" class="button" data-copy="{esc(text)}">{esc(label)}</button>' for label, text in asks)
    return page("Add", "add.html", (
        '<div class="narrowform"><h1>Add to the library</h1>'
        '<nav class="pickone" aria-label="What to add"><a href="#question" class="button" data-pick-add="question">A question</a>'
        '<a href="#source" class="button" data-pick-add="source">A source</a>'
        '<a href="#other" class="button" data-pick-add="other">Data, analysis or a chart</a></nav>'
        '<form id="addquestion" data-add="question" novalidate autocomplete="off">'
        '<div class="field"><label for="qtitle">What should we find out?</label><p class="hint" id="qtitlehint">One question '
        'a person could answer with evidence.</p><textarea id="qtitle" rows="2" maxlength="150" aria-describedby="qtitlehint" '
        'placeholder="Did ending parking minimums near transit lower building costs?"></textarea>'
        '<div id="similar" role="status"></div></div>'
        '<div class="field"><label for="qwhy">Why does it matter here?</label>'
        '<textarea id="qwhy" rows="3" placeholder="Who is deciding what, and who is affected?"></textarea></div>'
        f'<div class="field"><label for="qtopic">Which part of the mission is it about?</label><select id="qtopic">{ways}</select></div>'
        '<details class="field"><summary>There&#x27;s a decision coming up</summary>'
        '<label for="qbody">Who decides?</label><input id="qbody" maxlength="100" placeholder="Seattle City Council">'
        '<label for="qdate">When?</label><input id="qdate" type="date"></details>'
        '<details class="field"><summary>I know a source to start with</summary>'
        '<label for="qclaim">What does it say?</label><input id="qclaim" maxlength="300">'
        '<label for="qsource">Link or citation</label><input id="qsource" maxlength="400"></details>'
        '<p class="problem" id="addproblem" role="alert" hidden></p>'
        '<div class="buttons"><button type="submit" class="button primary big">Add the question</button></div></form>'
        '<div id="added" class="sent" role="status" tabindex="-1" hidden><h2>Sent</h2><p>It is being checked, and shows up for '
        'everyone in a minute or two. You&#x27;ll be told here if something needs fixing.</p><div class="buttons">'
        '<button type="button" class="button" id="another">Add another</button><a class="button" href="more.html">See your changes</a></div></div>'
        '<form id="addsource" data-add="source" novalidate autocomplete="off" hidden>'
        '<div class="field"><label for="where">Which project is it for?</label><p class="hint" id="wherehint">If none fits, add '
        f'a question first.</p><select id="where" aria-describedby="wherehint"><option value="">Choose one</option>{projects}</select></div>'
        '<div class="buttons"><button type="submit" class="button primary big">Next</button></div></form>'
        '<section data-add="other" hidden><p>These need files and a few steps, so an AI assistant is the easiest way. '
        'Copy a request, fill in the part in brackets, and paste it into Codex or Claude.</p>'
        f'<div class="buttons">{cards}</div><p><a href="more.html#assistant">Connect your assistant</a> first, if you haven&#x27;t.</p>'
        f'</section></div><script type="application/json" id="adddata">{data}</script>'), "add")


def admin_link(prefix, current):
    """Stays hidden until the service says the person signed in is an admin, and the service won't open the page for anyone else."""
    here = ' aria-current="page"' if current == "admin.html" else ""
    return f'<a class="adminlink" href="{prefix}admin.html" data-admin-only hidden{here}>Admin<span class="howmany" data-admin-waiting hidden></span></a>'


def you_page():
    return page("You", "more.html", (
        '<h1>You</h1><p id="mebox" class="mebox"><strong data-me-handle>…</strong> <span class="badge" data-me-level></span></p>'
        '<div data-admin-only hidden>' + morelist((("admin.html", "Admin", "People, changes, and whether everything is working"),)) + "</div>"
        '<section><h2>Your recent changes</h2><div id="mychanges">' + waiting("Loading…") + "</div></section>"
        '<section id="assistant"><h2>Connect your AI assistant</h2><p>Codex or Claude can search the library and send '
        'changes for you. It signs in as you, with the same emailed code. It can&#x27;t sign off checks or reviews.</p>'
        '<div class="connect"><details><summary>Claude app</summary><ol><li>Open Claude&#x27;s connector settings.</li>'
        '<li>Choose <strong>Add custom connector</strong> and paste this address.</li><li>Sign in when asked.</li></ol>'
        '<div class="copyline"><code data-address></code><button type="button" class="button small" data-copy-address="{address}">Copy</button></div></details>'
        '<details><summary>Claude Code</summary><p>Run these two commands. The second opens the sign-in.</p>'
        '<div class="copyline"><code data-claude></code><button type="button" class="button small" '
        'data-copy-address="claude mcp add --transport http snl-library {address} &amp;&amp; claude mcp login snl-library">Copy</button></div></details>'
        '<details><summary>Codex</summary><p>Run these two commands. The second opens the sign-in.</p>'
        '<div class="copyline"><code data-codex></code><button type="button" class="button small" '
        'data-copy-address="codex mcp add snl-library --url {address} &amp;&amp; codex mcp login snl-library">Copy</button></div></details></div></section>'
        '<h2>More</h2>' + morelist((
            ("join.html", "Ways to help", "From five minutes to owning a piece of research"),
            ("data.html", "Data", "Every dataset in the library, to browse and download"),
            ("todo.html", "To do", "Open work: sources to open, reviews waiting"),
            ("changes.html", "What's new", "Recent changes to the library"),
            ("skills.html", "What to ask an assistant", "Jobs it can do with the library"))) +
        '<section id="app"><h2>Keep this on your phone</h2><p id="install" hidden><button type="button" class="button primary" '
        'data-install>Add to home screen</button></p><ul><li><strong>Android:</strong> open the browser menu, then '
        '<strong>Add to Home screen</strong>.</li><li><strong>iPhone:</strong> tap <strong>Share</strong>, then '
        '<strong>Add to Home Screen</strong>.</li></ul></section>'
        '<p><a class="button" href="/cdn-cgi/access/logout" data-signout>Sign out</a></p>'), "you")


def ways_page():
    ways = (("check.html", "Check a claim", "Open a source and say whether it supports the claim. A few minutes each, with no expertise needed."),
            ("todo.html", "Open a source", "Find a source nobody has read yet, read it, and record that you did, from its project's page."),
            ("library.html", "Fix wording", "Open any project and tap Edit. Plain, short words are always welcome."),
            ("add.html#question", "Suggest a question", "Tell us about a vote or plan that needs research."),
            ("add.html#source", "Add a source", "Bring in a study, a report or official data."),
            ("add.html#other", "Add data, an analysis or a chart", "Your AI assistant does the fiddly parts."),
            ("library.html#kind-question", "Take on a question", "Pick one that's open and start answering it with evidence."))
    return page("Ways to help", "join.html", '<h1>Ways to help</h1><p class="lead">Pick whatever suits the time you have.</p>' + morelist(ways),
                "ways to help")


ADMIN_PARTS = (("overview", "Overview"), ("people", "People"), ("changes", "Changes"), ("record", "Record"))


def admin_page():
    parts = "".join(f'<a class="button" href="#{key}" data-part-link="{key}">{esc(label)}</a>' for key, label in ADMIN_PARTS)
    return page("Admin", "admin.html", (
        '<h1>Admin</h1><p class="problem" id="adminproblem" role="alert" hidden></p>' + waiting("Loading…") + '<div id="adminbody" hidden>'
        f'<nav class="pickone adminparts" aria-label="Parts of the admin page">{parts}</nav>'
        '<div data-part="overview"><p id="duty" class="lead"></p>'
        '<section><h2>Needs an admin</h2><ul class="rows people" id="needs"></ul></section>'
        '<section id="connectbox" hidden><h2>Connect GitHub</h2><p>This is what makes saving work. GitHub keeps the library, and '
        'this gives the website its own key to it. Nobody sees the key, and it opens nothing else.</p>'
        '<form id="connect" class="panel" novalidate autocomplete="off" hidden><div class="field"><label for="organization">Your organization&#x27;s '
        'name on GitHub</label><p class="hint" id="organizationhint">The last part of its address, after github.com/. The library should '
        'already be in a private repository there.</p><input id="organization" maxlength="120" autocapitalize="none" spellcheck="false" '
        'aria-describedby="organizationhint"></div><div class="buttons"><button type="submit" class="button primary">Continue on GitHub</button></div></form>'
        '<div id="choose" class="panel" hidden><p><strong>One step left.</strong> On GitHub, choose <strong>Only select repositories</strong>, '
        'pick the library, and tap <strong>Install</strong>. It brings you back here.</p><div class="buttons"><a class="button primary" '
        'id="chooselink">Choose the repository</a><button type="button" class="button" id="chosen">I&#x27;ve done that</button>'
        '<button type="button" class="button" id="restart">Start again</button></div></div>'
        '<p class="problem" id="connectproblem" role="alert" hidden></p></section>'
        '<section><h2>Is everything working?</h2><ul class="rows people" id="working"></ul></section></div>'
        '<div data-part="people" hidden>'
        '<section id="waitingbox" hidden><h2>Waiting for a second admin</h2><div id="waitinglist" class="people"></div></section>'
        '<section><h2>Members <span class="count" id="membercount"></span></h2><ul class="rows people" id="people"></ul></section>'
        '<section><h2>Add someone</h2><form id="invite" class="panel" novalidate autocomplete="off">'
        '<p class="theirs" id="notyet" hidden>Saving isn&#x27;t connected yet, so new people couldn&#x27;t finish joining. Wait until the '
        'overview says it is working.</p>'
        '<div class="field"><label for="email">Their email</label><p class="hint" id="emailhint">Only admins see it. They sign in '
        'with a code sent there.</p><input id="email" type="email" maxlength="200" aria-describedby="emailhint"></div>'
        '<fieldset class="choices"><legend>How do you know them?</legend>'
        '<label class="choice"><input type="radio" name="met" value="in person"><span>I&#x27;ve met them</span></label>'
        '<label class="choice"><input type="radio" name="met" value="online"><span>Only online</span></label></fieldset>'
        '<p class="hint" id="methint">Someone you only know online needs a second admin to agree.</p>'
        '<div class="field"><label for="tag">Tag they already have <span class="hint">(optional)</span></label><p class="hint" id="taghint">'
        'Only for someone who was in the library before this website. They keep that tag and the credit for their work.</p>'
        '<input id="tag" maxlength="39" autocapitalize="none" spellcheck="false" aria-describedby="taghint"></div>'
        '<p class="problem" id="inviteproblem" role="alert" hidden></p><div class="sent" id="invited" role="status" hidden></div>'
        '<div class="buttons"><button type="submit" class="button primary">Add them</button></div></form></section></div>'
        '<div data-part="changes" hidden><section><h2>Changes in the last week</h2><p class="hint">Look for anything that shouldn&#x27;t be here: personal '
        'details, copied text, or facts with no source.</p><ul class="rows changelist" id="allchanges"></ul></section></div>'
        '<div data-part="record" hidden><section><h2>Who did what</h2><p class="hint">Changes to the member list, and download links '
        'made for assistants. The newest 50.</p><ul class="rows people" id="record"></ul></section></div></div>'), "admin")


def write_extras(root, out, items):
    snl.write(out / "welcome.html", welcome_page())
    snl.write(out / "edit.html", edit_page())
    snl.write(out / "add.html", add_page(root, items))
    snl.write(out / "admin.html", admin_page())
    snl.write(out / "404.html", page("Not here", "", "<h1>There&#x27;s nothing here</h1><p>The page may have moved. "
                                     '<a href="/library.html">Look in the library</a>.</p>', "not here"))
    for name in ("editor.js", "member.js", "member.css"):
        snl.write(out / name, snl.read(HERE / name))


# The library is private here, so nothing from it is kept on the device: only a page saying you're offline.
WORKER = """'use strict';
var CACHE = 'snl-members-1', KEPT = ['offline.html', 'style.css', 'member.css', 'icons/icon-192.png'];
self.addEventListener('install', function (event) {
  event.waitUntil(caches.open(CACHE).then(function (c) { return c.addAll(KEPT); }).then(function () { return self.skipWaiting(); }));
});
self.addEventListener('activate', function (event) {
  event.waitUntil(caches.keys().then(function (names) {
    return Promise.all(names.filter(function (n) { return n !== CACHE; }).map(function (n) { return caches.delete(n); }));
  }).then(function () { return self.clients.claim(); }));
});
self.addEventListener('fetch', function (event) {
  if (event.request.mode !== 'navigate') { return; }
  event.respondWith(fetch(event.request).catch(function () { return caches.match('offline.html'); }));
});
"""
