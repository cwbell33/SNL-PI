// The members' website: saving changes through the service (service/src/library.js). It runs on every
// page, after app.js. Everything that comes from the library or from people is shown as text, never as HTML.
(function () {
  'use strict';
  var ROOT = new URL('./', document.currentScript.src).href;
  var $ = function (id) { return document.getElementById(id); };
  var all = function (selector, from) { return Array.prototype.slice.call((from || document).querySelectorAll(selector)); };
  function el(tag, props, children) {
    var e = document.createElement(tag);
    Object.keys(props || {}).forEach(function (k) {
      if (k === 'on') { Object.keys(props.on).forEach(function (n) { e.addEventListener(n, props.on[n]); }); }
      else if (k === 'text') { e.textContent = props.text; }
      else if (k in e && k !== 'list') { e[k] = props[k]; } else { e.setAttribute(k, props[k]); }
    });
    (children || []).forEach(function (c) { if (c) { e.append(c); } });
    return e;
  }
  function kept(key) { try { return JSON.parse(localStorage.getItem(key)); } catch (e) { return null; } }
  function keep(key, value) {
    try { if (value === null) { localStorage.removeItem(key); } else { localStorage.setItem(key, JSON.stringify(value)); } return true; } catch (e) { return false; }
  }

  // ---------- Talking to the service ----------
  function api(path, input) {
    return fetch(ROOT + 'api/' + path, {
      method: input ? 'POST' : 'GET', redirect: 'manual', cache: 'no-store', credentials: 'same-origin',
      headers: input ? { 'Content-Type': 'application/json' } : {}, body: input ? JSON.stringify(input) : undefined
    }).then(function (r) {
      // A sign-in that has run out answers with a redirect to the sign-in page.
      if (r.type === 'opaqueredirect' || r.status === 401) { throw trouble('Your sign-in has run out. Reload this page to sign in again. What you typed is kept.', 401); }
      return r.json().catch(function () { throw trouble("The library didn't answer. Try again in a minute.", r.status); }).then(function (data) {
        if (!r.ok) { throw trouble(data.error || 'Something went wrong. Try again in a minute.', r.status); }
        return data;
      });
    }, function () { throw trouble("You seem to be offline. What you typed is kept.", 0); });
  }
  function trouble(message, status) { var e = new Error(message); e.status = status; return e; }
  function problem(box, message) {
    box.textContent = message || ''; box.hidden = !message;
    if (message) { box.scrollIntoView({ block: 'center' }); }
  }
  /** Run something once, with the button disabled while it does. */
  function busy(button, work) {
    if (button.disabled) { return Promise.resolve(); }
    var label = button.textContent; button.disabled = true; button.textContent = 'Sending…';
    return work().finally(function () { button.disabled = false; button.textContent = label; });
  }

  // ---------- Who is this? ----------
  var here = location.pathname.split('/').pop() || 'index.html';
  var me = api('me').then(function (found) {
    if (found.status !== 'active' && here !== 'welcome.html') { location.replace(ROOT + 'welcome.html'); }
    if (found.status === 'active' && here === 'welcome.html') { location.replace(ROOT + 'index.html'); }
    all('[data-me-handle]').forEach(function (e) { e.textContent = found.name && found.name !== found.handle ? found.name + ' (' + found.handle + ')' : found.handle; });
    all('[data-me-level]').forEach(function (e) { e.textContent = { contributor: 'Contributor', reviewer: 'Reviewer', admin: 'Admin' }[found.level]; });
    all('[data-admin-only]').forEach(function (e) { e.hidden = found.level !== 'admin' || found.status !== 'active'; });
    all('[data-admin-waiting]').forEach(function (e) { e.hidden = !found.waiting; e.textContent = found.waiting || ''; e.setAttribute('aria-label', found.waiting + ' waiting for you'); });
    return found;
  });
  me.catch(function (error) { if (error.status) { tell(error.message, 'Reload', function () { location.reload(); }); } });

  // ---------- The notice at the bottom, and changes still being checked ----------
  var PENDING = 'snl-pending', notice = null;
  function tell(message, action, run) {
    if (notice) { notice.remove(); }
    var mine = notice = el('div', { className: 'notice', role: 'status' }, [el('span', { text: message }),
      action ? el('button', { type: 'button', text: action, on: { click: function () { mine.remove(); run(); } } }) : null,
      el('button', { type: 'button', text: 'Close', on: { click: function () { mine.remove(); } } })]);
    document.body.append(notice);
    // A plain message leaves by itself. One that asks for something stays until it is answered.
    if (!action) { setTimeout(function () { mine.remove(); }, 12000); }
  }
  /** Follow a change until the library's checks have finished with it, even across pages. */
  function follow(id, title, back, draft) {
    var list = kept(PENDING) || []; list.push({ id: id, title: title, back: back || '', draft: draft || '', at: Date.now() });
    var fix = kept('snl-fix') || {}; if (back) { fix[id] = back; keep('snl-fix', fix); }
    if (draft && kept(draft)) { keep(draft, Object.assign(kept(draft), { sent: id })); }
    keep(PENDING, list.slice(-20)); tell('Sent. The checks take a minute or two.'); watchPending(8000);
  }
  var timer = null;
  function watchPending(wait) {
    clearTimeout(timer);
    if ((kept(PENDING) || []).length) { timer = setTimeout(lookPending, wait); }
  }
  function lookPending() {
    if (document.hidden) { watchPending(5000); return; }
    Promise.all((kept(PENDING) || []).map(function (p) {
      return api('changes/' + p.id).then(function (c) { return [p, c]; }, function (e) { return e.status === 404 ? [p, null] : null; });
    })).then(function (found) {
      found.forEach(function (pair) {
        if (!pair) { return; }
        var p = pair[0], c = pair[1];
        if (c && c.status === 'checking' && !c.stuck) { return; }
        keep(PENDING, (kept(PENDING) || []).filter(function (x) { return x.id !== p.id; }));
        if (!c) { return; }
        if (c.status === 'live') {
          // Only what was sent is cleared: anything typed since then is a new draft.
          if (p.draft && (kept(p.draft) || {}).sent === p.id) { keep(p.draft, null); }
          tell('“' + p.title + '” is saved. The page shows it in a minute or two.');
        } else if (c.stuck) {
          tell('“' + p.title + '” is taking longer than usual. An admin can look into it.');
        } else {
          tell('“' + p.title + '” wasn’t saved.', 'See why', function () { location.href = ROOT + 'more.html'; });
        }
        document.dispatchEvent(new CustomEvent('snl-change'));
      });
      watchPending(8000);
    });
  }
  watchPending(1500);

  // ---------- Joining ----------
  var joinForm = $('welcomeform');
  if (joinForm) {
    var waitToJoin = function () {
      joinForm.hidden = true; $('joining').hidden = false; $('joining').focus();
      var look = function () {
        api('me').then(function (m) {
          if (m.status === 'active') { location.replace(ROOT + 'index.html'); return; }
          return api('changes?mine=1').then(function () { setTimeout(look, 6000); }, function () { setTimeout(look, 6000); });
        }, function () { setTimeout(look, 10000); });
      };
      setTimeout(look, 6000);
    };
    me.then(function (m) {
      if (!m.keepsTag) { return; }
      $('handle').value = m.handle; $('handle').readOnly = true;
      $('welcomelead').textContent = 'Agree to three rules and you’re in. It takes a minute.';
      $('handlehint').textContent = 'You already have this tag in the library, so you keep it and the credit for your work.';
      if (m.name) { $('name').value = m.name; }
    }, function () {});
    joinForm.addEventListener('submit', function (event) {
      event.preventDefault();
      var box = $('joinproblem'), handle = $('handle').value.trim();
      if (!/^[A-Za-z0-9](?:[A-Za-z0-9]|-(?=[A-Za-z0-9])){1,38}$/.test(handle)) { problem(box, 'Pick a tag of 2 or more letters and numbers, with no spaces.'); $('handle').focus(); return; }
      if (all('[name="rule"]').some(function (r) { return !r.checked; })) { problem(box, 'Tick all three rules to join.'); return; }
      problem(box);
      busy(joinForm.querySelector('[type="submit"]'), function () {
        return api('join', { handle: handle, name: $('name').value, agree: true }).then(function (done) {
          if (done.joined) { location.replace(ROOT + 'index.html'); } else { waitToJoin(); }
        }, function (e) { problem(box, e.message); });
      });
    });
  }

  // ---------- Checking a claim: app.js runs the page and hands the answer over ----------
  if ($('checkform')) {
    window.snlSendCheck = function (answer, button, box, done) {
      busy(button, function () {
        return api('claim-check', answer).then(function (r) { follow(r.change, 'Your check'); done(); },
          function (e) { box.textContent = e.message; box.hidden = false; });
      });
    };
  }

  // ---------- A project's page ----------
  var main = $('main'), projectPath = main && main.getAttribute('data-project');
  function ask(title, text, yes) {
    return new Promise(function (resolve) {
      var box = el('dialog', {}, [el('form', { method: 'dialog' }, [el('h2', { text: title }), el('p', { text: text }),
        el('div', { className: 'buttons' }, [el('button', { value: 'yes', className: 'button primary', text: yes }), el('button', { value: 'no', className: 'button', text: 'Cancel' })])])]);
      box.addEventListener('close', function () { resolve(box.returnValue === 'yes'); box.remove(); });
      document.body.append(box); box.showModal();
    });
  }
  if (projectPath) {
    me.then(function (who) {
      var button = document.querySelector('[data-cleaned-button]');
      if (who.handle === main.getAttribute('data-owner') && main.getAttribute('data-cleaned') === '0') {
        button.hidden = false;
        button.addEventListener('click', function () {
          ask('Have you read all of it?', 'This records that you read every line and stand behind it. Only do it if you have.', 'Yes, I have').then(function (ok) {
            if (ok) { busy(button, function () { return api('cleaned', { project: projectPath, read: true }).then(function (r) { button.hidden = true; follow(r.change, 'Your sign-off'); }, function (e) { tell(e.message); }); }); }
          });
        });
      }
      // "I opened this", beside each source this member hasn't recorded opening.
      var heading = all('main h2').filter(function (h) { return h.textContent.trim() === 'Sources' && !h.closest('.handout'); })[0], table = heading;
      while (table && !(table.matches && table.matches('.tablewrap, table'))) { table = table.nextElementSibling; }
      var rows = JSON.parse($('sourcerows').textContent), lines = table ? all('tbody tr', table) : [];
      if (!rows.length || rows.length !== lines.length) { return; }
      rows.forEach(function (row, n) {
        var opened = row[4].split(/[,;&/]|\s+and\s+/).map(function (h) { return h.trim(); });
        if (/^todo/i.test(row[1]) || opened.indexOf(who.handle) >= 0) { return; }
        var cell = lines[n].lastElementChild; cell.classList.add('openedcell');
        cell.append(el('br'), el('button', { type: 'button', className: 'button small', text: 'I opened this', on: { click: function () {
          var b = this;
          ask('Did you open this source yourself?', 'This records your tag next to it: you opened it, and it has what it is cited for.', 'Yes, I did').then(function (ok) {
            if (ok) { busy(b, function () { return api('opened-source', { project: projectPath, source: row[1], opened: true }).then(function (r) { b.hidden = true; follow(r.change, 'Opening that source'); }, function (e) { tell(e.message); }); }); }
          });
        } } }));
      });
    });
    all('[data-copy-link]').forEach(function (b) {
      b.addEventListener('click', function () { copyText(location.href.split('#')[0], b); });
    });
  }
  function copyText(text, button) {
    var label = button.textContent;
    navigator.clipboard.writeText(text).then(function () { button.textContent = 'Copied'; setTimeout(function () { button.textContent = label; }, 1600); },
      function () { window.prompt('Copy this:', text); });
  }

  // ---------- Editing (editor.js takes a page apart into fields and puts it back) ----------
  var takeApart = window.snlEditor.takeApart, bringTogether = window.snlEditor.bringTogether;
  var CHOICES = {
    topic: ['', 'housing', 'transportation', 'public-safety', 'technology', 'economy', 'government', 'other'],
    level: ['', 'city', 'county', 'regional', 'state', 'federal'], queue: ['urgent', 'upcoming', 'foundational'],
    priority: ['housing', 'mobility', 'technology', 'markets', 'institutions']
  };
  var editForm = $('editform');
  if (editForm) {
    var wanted = new URLSearchParams(location.search).get('p') || '';
    var filePath = /\.md$/.test(wanted) ? wanted : wanted + '/README.md', project = filePath.split('/').slice(0, 3).join('/');
    var back = 'pages/' + project.replace(/\//g, '--') + '.html', DRAFT = 'snl-draft:' + filePath;
    var parts = null, base = null, was = {}, values = {}, editBox = $('editproblem');
    $('backlink').href = back;

    var changedKeys = function () { return Object.keys(values).filter(function (k) { return values[k] !== was[k]; }); };
    var saveDraft = function () {
      var changed = changedKeys();
      keep(DRAFT, changed.length || $('what').value ? { base: base, was: was, mine: values, what: $('what').value } : null);
      $('discard').hidden = !changed.length;
      $('draftnote').textContent = changed.length ? 'Kept on this device until you save.' : '';
    };
    var set = function (key, value, wrap) {
      values[key] = value; if (wrap) { wrap.classList.toggle('changed', value !== was[key]); }
      saveDraft();
    };
    var input = function (f, n) {
      var id = 'f' + n, value = values[f.key], control;
      if (CHOICES[f.name] && CHOICES[f.name].indexOf(value) >= 0) {
        control = el('select', { id: id }, CHOICES[f.name].map(function (c) { return el('option', { value: c, text: c ? c.charAt(0).toUpperCase() + c.slice(1).replace('-', ' ') : 'Not set', selected: c === value }); }));
      } else if (f.name === 'next_date' && /^(\d{4}-\d\d-\d\d)?$/.test(value)) {
        control = el('input', { id: id, type: 'date', value: value });
      } else if (f.kind === 'front') {
        control = el('input', { id: id, value: /^TODO$/i.test(value) ? '' : value });
      } else {
        control = el('textarea', { id: id, value: value, rows: Math.min(14, Math.max(f.kind === 'line' ? 2 : 3, Math.ceil(value.length / 60))) });
      }
      var wrap = el('div', { className: 'field' }, [el('label', { htmlFor: id, text: f.label }), f.hint ? el('p', { className: 'hint', id: id + 'h', text: f.hint }) : null, control]);
      if (f.hint) { control.setAttribute('aria-describedby', id + 'h'); }
      if (f.kind !== 'front' && !value) { control.placeholder = 'Still to write'; }
      wrap.classList.toggle('changed', value !== was[f.key]);
      control.addEventListener('input', function () { set(f.key, !control.value && /^TODO$/i.test(was[f.key]) ? was[f.key] : control.value, wrap); });
      return wrap;
    };
    var sourceField = function (label, value, change, area) {
      var id = 's' + Math.random().toString(36).slice(2), control = el(area ? 'textarea' : 'input', { id: id, value: /^TODO$/i.test(value) ? '' : value, rows: 2 });
      // A vertical bar would split the table, so it becomes a slash.
      control.addEventListener('input', function () { change(control.value.replace(/\|/g, '/').replace(/\s+/g, ' ').trim() || 'TODO'); });
      return el('div', { className: 'field' }, [el('label', { htmlFor: id, text: label }), control]);
    };
    var sourcesEditor = function (f) {
      var rows = JSON.parse(values[f.key]), first = JSON.parse(was[f.key]).map(function (r) { return JSON.stringify(r); });
      var holder = el('div', { id: 'sources' }), opened = {};
      var store = function () { set(f.key, JSON.stringify(rows)); };
      var draw = function () {
        holder.replaceChildren(el('h2', { text: 'Sources' }), el('p', { className: 'hint', text: 'One for each factual claim. If you change a source, someone has to open it again.' }));
        rows.forEach(function (row, n) {
          var isNew = first.indexOf(JSON.stringify(row)) < 0;
          var box = el('div', { className: 'source' + (isNew ? ' new' : '') });
          if (opened[n] || row.slice(0, 2).some(function (c) { return /^TODO$/i.test(c); })) {
            var change = function (i) { return function (text) {
              row[i] = text; if (i > 0) { row[3] = 'TODO'; row[4] = 'TODO'; } store();
            }; };
            box.append(sourceField('What does it say?', row[0], change(0), true), sourceField('Link or citation', row[1], change(1), true), sourceField('Page, table or field', row[2], change(2)));
          } else {
            box.append(el('p', {}, [el('strong', { text: row[0] })]), el('p', { text: row[1] + (/^TODO$/i.test(row[2]) ? '' : ' · ' + row[2]) }),
              el('p', { className: 'hint', text: /^TODO$/i.test(row[4]) ? 'Nobody has opened it yet' : 'Opened by ' + row[4] }));
          }
          box.append(el('div', { className: 'buttons' }, [
            opened[n] ? null : el('button', { type: 'button', className: 'button small', text: 'Change', on: { click: function () { opened[n] = true; draw(); } } }),
            el('button', { type: 'button', className: 'button small', text: 'Remove', on: { click: function () { rows.splice(n, 1); opened = {}; store(); draw(); } } })]));
          holder.append(box);
        });
        holder.append(el('button', { type: 'button', className: 'button', id: 'addsourcerow', text: 'Add a source', on: { click: function () {
          rows.push(['TODO', 'TODO', 'TODO', 'TODO', 'TODO']); opened[rows.length - 1] = true; draw();
          all('.source', holder).pop().querySelector('textarea').focus();
        } } }));
      };
      draw();
      return holder;
    };
    var draw = function (both) {
      var more = [], shown = [];
      parts.fields.forEach(function (f, n) {
        var node = f.kind === 'sources' ? sourcesEditor(f) : input(f, n);
        if (both.indexOf(f.key) >= 0) { node.insertBefore(el('div', {}, [el('p', { className: 'hint', text: 'Someone else changed this too. Their version:' }), el('div', { className: 'theirs', text: was[f.key] || '(empty)' }), el('p', { className: 'hint', text: 'Your version is below. Combine them, or keep one.' })]), node.lastElementChild); }
        if (f.kind === 'front' && f.name !== 'title') { more.push(node); } else { shown.push(node); }
      });
      if (more.length) { shown.splice(1, 0, el('details', { className: 'field' }, [el('summary', { text: 'Topic, dates and other details' })].concat(more))); }
      $('fields').replaceChildren.apply($('fields'), shown);
      all('[data-loading]').forEach(function (e) { e.remove(); });
      editForm.hidden = false; saveDraft();
    };
    var open = function () {
      return api('file?path=' + encodeURIComponent(filePath)).then(function (file) {
        var draft = kept(DRAFT), both = [];
        parts = takeApart(file.text); base = file.base; was = {}; parts.fields.forEach(function (f) { was[f.key] = f.value; });
        values = Object.assign({}, was);
        if (draft && draft.mine) {
          var joined = bringTogether(draft.was, draft.mine, was); both = joined.both.filter(function (k) { return k in was; });
          Object.assign(values, joined.values); $('what').value = draft.what || '';
          if (draft.base !== base && changedKeys().length) {
            $('editnote').textContent = both.length ? 'Someone changed this page after you started. Look at the parts marked below, then save.'
              : 'Someone changed another part of this page after you started. Both sets of changes are kept.';
            $('editnote').hidden = false;
          } else if (draft.sent && changedKeys().length && (kept(PENDING) || []).some(function (p) { return p.id === draft.sent; })) {
            $('editnote').textContent = 'Your last change is still being checked. You can carry on from it here.';
            $('editnote').hidden = false;
          }
        }
        var title = was['front:title'] || filePath.split('/').pop();
        $('edittitle').textContent = 'Edit: ' + title; document.title = 'Edit: ' + title;
        draw(both);
        return both.length;
      });
    };
    open().then(function () {
      if (location.hash === '#sources' && $('addsourcerow')) { $('addsourcerow').click(); $('sources').scrollIntoView(); }
    }, function (e) { all('[data-loading]').forEach(function (x) { x.remove(); }); problem(editBox, e.message); });
    $('what').addEventListener('input', saveDraft);
    $('discard').addEventListener('click', function () {
      ask('Discard your changes?', 'What you typed here since the last save will be gone.', 'Discard').then(function (ok) {
        if (ok) { keep(DRAFT, null); location.reload(); }
      });
    });
    editForm.addEventListener('submit', function (event) {
      event.preventDefault();
      var changed = changedKeys();
      var unfinished = parts.fields.some(function (f) { return f.kind === 'sources' && JSON.parse(values[f.key]).some(function (r) { return /^TODO$/i.test(r[0]) !== /^TODO$/i.test(r[1]); }); });
      if (!changed.length) { problem(editBox, 'Nothing has changed yet.'); return; }
      if (unfinished) { problem(editBox, 'Each source needs both what it says and a link or citation.'); return; }
      parts.fields.forEach(function (f) {
        if (f.kind === 'sources') { values[f.key] = JSON.stringify(JSON.parse(values[f.key]).filter(function (r) { return !/^TODO$/i.test(r[0]); })); }
      });
      saveDraft(); problem(editBox);
      var names = changed.map(function (k) { return parts.fields.filter(function (f) { return f.key === k; })[0].label; });
      var title = $('what').value.trim() || 'Edit ' + names.slice(0, 3).join(', ').toLowerCase() + (names.length > 3 ? ' and more' : '');
      var send = function (again) {
        return api('changes', { title: title.slice(0, 100), files: [{ path: filePath, base: base, text: parts.put(values) }] }).then(function (r) {
          follow(r.change, title, 'edit.html?p=' + encodeURIComponent(wanted), DRAFT);
          setTimeout(function () { location.href = back; }, 900);
        }, function (e) {
          if (e.status !== 409 || again) { throw e; }
          // Someone saved first. Bring their version in; carry on only if nothing clashes.
          return open().then(function (clashes) { if (!clashes) { return send(true); } document.querySelector('.theirs').scrollIntoView({ block: 'center' }); });
        });
      };
      busy(editForm.querySelector('[type="submit"]'), function () { return send(false).catch(function (e) { problem(editBox, e.message); }); });
    });
  }

  // ---------- Adding ----------
  var addForm = $('addquestion');
  if (addForm) {
    var known = JSON.parse($('adddata').textContent);
    var pick = function (name) {
      name = ['question', 'source', 'other'].indexOf(name) >= 0 ? name : 'question';
      all('[data-add]').forEach(function (e) { e.hidden = e.getAttribute('data-add') !== name; });
      all('[data-pick-add]').forEach(function (e) { e.setAttribute('aria-current', String(e.getAttribute('data-pick-add') === name)); });
    };
    window.addEventListener('hashchange', function () { pick(location.hash.slice(1)); }); pick(location.hash.slice(1));
    var SMALL = 'about after and are been before can cause did does for from has have how into its less more near not off our out seattle than that the their them then there these they this was were what when where which who why will with would'.split(' ');
    var wordsOf = function (text) { return (text.toLowerCase().match(/[a-z0-9]{3,}/g) || []).filter(function (x) { return SMALL.indexOf(x) < 0; }).map(function (x) { return x.replace(/(ing|ed|es|s)$/, ''); }); };
    $('qtitle').addEventListener('input', function () {
      var mine = wordsOf(this.value), found = known.known.map(function (k) {
        var theirs = wordsOf(k.title); return { k: k, n: mine.filter(function (x, i) { return mine.indexOf(x) === i && theirs.indexOf(x) >= 0; }).length };
      }).filter(function (x) { return x.n >= 2; }).sort(function (a, b) { return b.n - a.n; }).slice(0, 3);
      $('similar').replaceChildren.apply($('similar'), found.length ? [el('div', { className: 'similar' }, [el('strong', { text: 'Already in the library?' }),
        el('ul', {}, found.map(function (x) { return el('li', {}, [el('a', { href: 'pages/' + x.k.page, text: x.k.title })]); }))])] : []);
    });
    // What was typed is kept until it is in the library, so a refusal never costs anyone their words.
    var NEWQ = 'snl-newquestion', boxes = all('input, textarea, select', addForm), typed = kept(NEWQ);
    if (typed) { boxes.forEach(function (b) { if (typed[b.id]) { b.value = typed[b.id]; var d = b.closest('details'); if (d) { d.open = true; } } }); }
    addForm.addEventListener('input', function () { var now = {}; boxes.forEach(function (b) { now[b.id] = b.value; }); keep(NEWQ, now); });
    $('another').addEventListener('click', function () {
      keep(NEWQ, null);
      addForm.reset(); $('similar').replaceChildren(); $('added').hidden = true; addForm.hidden = false; $('qtitle').focus();
    });
    $('addsource').addEventListener('submit', function (event) {
      event.preventDefault();
      if ($('where').value) { location.href = 'edit.html?p=' + encodeURIComponent($('where').value) + '#sources'; } else { $('where').focus(); }
    });
    addForm.addEventListener('submit', function (event) {
      event.preventDefault();
      var line = function (id) { return $(id).value.replace(/\s+/g, ' ').trim(); }, title = line('qtitle'), box = $('addproblem');
      if (title.length < 12) { problem(box, 'Write the question first, in a sentence.'); $('qtitle').focus(); return; }
      if (!!line('qbody') !== !!$('qdate').value) { problem(box, 'For a decision, fill in both who decides and when.'); return; }
      if (!!line('qclaim') !== !!line('qsource')) { problem(box, 'For a source, fill in both what it says and where it is.'); return; }
      problem(box);
      var slug = (title.toLowerCase().normalize('NFKD').replace(/[^a-z0-9]+/g, '-').split('-').filter(function (x) { return x && ['the', 'a', 'an', 'of', 'did', 'does', 'do', 'is', 'are', 'in', 'to', 'and'].indexOf(x) < 0; }).slice(0, 7).join('-') || 'question').slice(0, 60);
      while (known.known.some(function (k) { return k.path === 'library/questions/' + slug; })) { slug += '-2'; }
      busy(addForm.querySelector('[type="submit"]'), function () {
        return me.then(function (who) {
          var text = known.template.replace(/\{\{owner\}\}/g, who.handle).replace(/\{\{priority\}\}/g, $('qtopic').value), page = takeApart(text), now = {};
          page.fields.forEach(function (f) { now[f.key] = f.value; });
          now['front:title'] = title; now['part:Scope#1'] = title;
          if (line('qwhy')) { now['part:Local relevance#1'] = $('qwhy').value.trim(); }
          if (line('qbody')) { now['front:queue'] = 'upcoming'; now['front:deciding_body'] = line('qbody'); now['front:next_date'] = $('qdate').value; }
          if (line('qclaim')) { now['part:Sources#1'] = JSON.stringify([[line('qclaim').replace(/\|/g, '/'), line('qsource').replace(/\|/g, '/'), 'TODO', 'TODO', 'TODO']]); }
          return api('changes', { title: ('Add question: ' + title).slice(0, 100), files: [{ path: 'library/questions/' + slug + '/README.md', base: null, text: page.put(now) }] });
        }).then(function (r) { follow(r.change, title, 'add.html#question', NEWQ); addForm.hidden = true; $('added').hidden = false; $('added').focus(); }, function (e) { problem(box, e.message); });
      });
    });
  }

  // ---------- You: this member's changes, and connecting an assistant ----------
  var STATUS = { live: 'Saved', checking: 'Being checked', refused: 'Not saved' };
  var UNDOABLE = ['files', 'claim_check', 'opened_source', 'cleaned', 'undo'];
  function ago(iso) {
    var minutes = Math.round((Date.now() - Date.parse(iso)) / 6e4);
    return minutes < 1 ? 'just now' : minutes < 60 ? minutes + ' min ago' : minutes < 1440 ? Math.round(minutes / 60) + ' h ago' : Math.round(minutes / 1440) + ' days ago';
  }
  function changeRow(c, showWho, mayUndo) {
    var project = c.projects[0], from = (kept('snl-fix') || {})[c.id];
    return el('li', { className: 'row' }, [
      el('div', { className: 'what' }, [el('strong', { text: c.title }),
        el('span', { className: 'hint', text: (showWho ? c.by + ' · ' : '') + ago(c.sent) + ' · ' + c.with }),
        c.status === 'refused' ? el('ul', {}, c.problems.map(function (p) { return el('li', { text: p.replace(/^library\/\S+?: /, '') }); })) : null]),
      el('span', { className: 'badge ' + (c.status === 'live' ? 'live' : 'draft'), text: c.stuck ? 'Taking longer than usual' : STATUS[c.status] }),
      el('div', { className: 'buttons rowbuttons' }, [c.status === 'refused' && c.kind === 'files' && c.with === 'the website' && from ? el('a', { className: 'button small', href: from, text: 'Fix it' }) : null,
      c.status === 'live' && project ? el('a', { className: 'button small', href: 'pages/' + project.replace(/\//g, '--') + '.html', text: 'Open' }) : null,
      c.status === 'live' && mayUndo && UNDOABLE.indexOf(c.kind) >= 0 ? el('button', { type: 'button', className: 'button small', text: 'Undo', on: { click: function () {
        var b = this;
        ask('Undo this change?', '“' + c.title + '” by ' + c.by + '. The history keeps both.', 'Undo it').then(function (ok) {
          if (ok) { busy(b, function () { return api('undo', { change: c.id }).then(function (r) { follow(r.change, 'Undo'); b.hidden = true; }, function (e) { tell(e.message); }); }); }
        });
      } } }) : null])]);
  }
  var mine = $('mychanges');
  if (mine) {
    var showMine = function () {
      api('changes?mine=1&limit=10').then(function (list) {
        mine.replaceChildren(list.length ? el('ul', { className: 'rows changelist' }, list.map(function (c) { return changeRow(c, false, true); }))
          : el('p', { className: 'empty', text: 'Nothing yet. Checking a claim is a good first one.' }));
      }, function (e) { mine.replaceChildren(el('p', { className: 'empty', text: e.message })); });
    };
    showMine(); document.addEventListener('snl-change', showMine);
    me.then(function (who) {
      var address = who.assistant || '';
      if (!address) { $('assistant').hidden = true; return; }
      document.querySelector('[data-address]').textContent = address;
      document.querySelector('[data-claude]').textContent = 'claude mcp add --transport http snl-library ' + address + '\nclaude mcp login snl-library';
      document.querySelector('[data-codex]').textContent = 'codex mcp add snl-library --url ' + address + '\ncodex mcp login snl-library';
      all('[data-copy-address]').forEach(function (b) { b.addEventListener('click', function () { copyText(b.getAttribute('data-copy-address').replace('{address}', address), b); }); });
    });
    var signOut = document.querySelector('[data-signout]');
    signOut.addEventListener('click', function () {
      // Drafts and marks belong to whoever is signed in, not to the next person on this device.
      try { Object.keys(localStorage).forEach(function (k) { if (/^snl-/.test(k)) { localStorage.removeItem(k); } }); } catch (e) { /* private browsing */ }
    });
  }

  // ---------- Admin ----------
  var adminBody = $('adminbody');
  if (adminBody) {
    var LEVELS = { contributor: 'Contributor', reviewer: 'Reviewer', admin: 'Admin' }, admins = [], self = null;
    var act = function (button, path, input, done) {
      return busy(button, function () { return api(path, input).then(function (r) { if (r.todo) { tell(r.todo); } return done && done(r); }, function (e) { tell(e.message); }).then(load); });
    };
    var personRow = function (m) {
      var name = m.handle || m.name || m.email, active = m.status === 'active', isMe = m.handle === self.handle;
      var level = active && !isMe ? el('select', { className: 'rowselect', 'aria-label': 'Level for ' + name, on: { change: function () {
        var s = this, to = s.value;
        ask('Make ' + name + ' ' + (to === 'admin' ? 'an admin' : 'a ' + to) + '?', { contributor: 'They can add and edit work.', reviewer: 'They can also review data and claims before publication.', admin: 'They can also add and remove people, and undo anyone’s changes.' }[to], 'Yes').then(function (ok) {
          if (!ok) { s.value = m.level; return; }
          s.disabled = true;
          api('members/level', { id: m.id, level: to }).then(function (r) { follow(r.change, name + '’s new level'); }, function (e) { s.value = m.level; tell(e.message); }).then(function () { s.disabled = false; });
        });
      } } }, Object.keys(LEVELS).map(function (k) { return el('option', { value: k, text: LEVELS[k], selected: k === m.level }); })) : el('span', { className: 'badge', text: active ? LEVELS[m.level] : 'Hasn’t joined yet' });
      return el('li', { className: 'row' }, [
        el('div', { className: 'what' }, [el('strong', { text: name + (isMe ? ' (you)' : '') }), name === m.email ? null : el('span', { className: 'hint', text: m.email }),
          el('span', { className: 'hint', text: (m.met === 'online' ? 'Known online' : 'Met in person') + (m.vouched.length ? ' · added by ' + m.vouched.join(' and ') : '') })]),
        level,
        isMe ? null : el('div', { className: 'buttons rowbuttons' }, [el('button', { type: 'button', className: 'button small', text: 'Remove', on: { click: function () {
          var b = this;
          ask('Remove ' + name + '?', 'They lose access at once, on the website and through their assistant. Their work stays.', 'Remove').then(function (ok) { if (ok) { act(b, 'members/remove', { id: m.id }); } });
        } } })])]);
    };
    var PARTS = ['overview', 'people', 'changes', 'record'];
    var show = function () {
      var part = PARTS.indexOf(location.hash.slice(1)) >= 0 ? location.hash.slice(1) : 'overview';
      all('[data-part]').forEach(function (e) { e.hidden = e.getAttribute('data-part') !== part; });
      all('[data-part-link]').forEach(function (e) { e.setAttribute('aria-current', String(e.getAttribute('data-part-link') === part)); });
    };
    window.addEventListener('hashchange', show); show();
    var line = function (title, text, side) { return el('li', { className: 'row' }, [el('div', { className: 'what' }, [el('strong', { text: title }), el('span', { className: 'hint', text: text })]), side]); };
    var people = function (n) { return n === 1 ? '1 person' : n + ' people'; };
    var overview = function (state, here, waitingForMe, changes) {
      var say = { working: 'Working', 'not connected': 'Not connected yet', 'not answering': 'Not answering', 'out of step': 'Out of step' }, signIn = state.signIn, needs = [];
      var badge = function (s) { return el('span', { className: 'badge ' + (s === 'working' ? 'live' : 'draft'), text: say[s] }); };
      var go = function (part, text) { return el('a', { className: 'button small', href: '#' + part, text: text }); };
      var stuck = changes.filter(function (c) { return c.stuck; }).length, off = [signIn.missing ? people(signIn.missing) + ' can’t get a sign-in code' : '', signIn.extra ? people(signIn.extra) + ' can get a code but ' + (signIn.extra === 1 ? 'isn’t a member, so the library still turns them away' : 'aren’t members, so the library still turns them away') : ''].filter(Boolean).join('. ');
      if (waitingForMe) { needs.push(line(people(waitingForMe) + ' waiting for a second admin', 'Vouch for them if you know them, or turn them down.', go('people', 'Look'))); }
      if (stuck) { needs.push(line((stuck === 1 ? '1 change is' : stuck + ' changes are') + ' taking longer than usual', 'The library’s checks should finish within a few minutes.', go('changes', 'Look'))); }
      if (signIn.state === 'out of step') {
        needs.push(line('The sign-in list is out of step', off + '.', el('button', { type: 'button', className: 'button small primary', text: 'Fix it', on: { click: function () { act(this, 'admin/sign-in', {}, function () { tell('The sign-in list matches the member list again.'); }); } } })));
      }
      $('needs').replaceChildren.apply($('needs'), needs.length ? needs : [el('li', { className: 'empty', text: 'Nothing right now.' })]);
      $('working').replaceChildren(
        line('Saving', { working: 'Edits, claim checks and joining reach the library.', 'not connected': 'You can look around, but edits, claim checks and joining won’t work yet.', 'not answering': 'GitHub didn’t answer. Anything people type is kept. Look again in a few minutes.' }[state.saving.state], badge(state.saving.state)),
        line('Sign-in list', { working: 'Codes go to exactly the people on the member list.', 'not connected': 'Adding or removing someone here doesn’t update who gets a code yet. The library still turns away anyone who isn’t a member.', 'not answering': 'Cloudflare didn’t answer. Look again in a few minutes.', 'out of step': off + '.' }[signIn.state], badge(signIn.state)),
        line('Places', here.length + ' of the free plan’s ' + state.places + ' used.', null));
      $('notyet').hidden = state.saving.state !== 'not connected';
      connecting(state.connect);
    };
    // Connecting GitHub: our service describes the connection, and GitHub asks the admin to approve it.
    var connecting = function (c) {
      $('connectbox').hidden = c.step === 'done'; $('connect').hidden = c.step !== 'start'; $('choose').hidden = c.step !== 'install';
      if (c.install) { $('chooselink').href = c.install; }
    };
    var connectStep = function (path, input) {
      problem($('connectproblem'));
      return api('admin/connect/' + path, input).then(function (c) { if (c.step === 'done') { tell('Connected to GitHub.'); } return load(); }, function (e) { return load().then(function () { problem($('connectproblem'), e.message); }); });
    };
    $('connect').addEventListener('submit', function (event) {
      event.preventDefault(); problem($('connectproblem'));
      busy($('connect').querySelector('[type="submit"]'), function () {
        return api('admin/connect/start', { organization: $('organization').value }).then(function (r) {
          var form = el('form', { method: 'post', action: r.action, hidden: true }, [el('input', { type: 'hidden', name: 'manifest', value: r.manifest })]);
          document.body.append(form); form.submit();
        }, function (e) { problem($('connectproblem'), e.message); });
      });
    });
    $('chosen').addEventListener('click', function () { busy(this, function () { return connectStep('finish', {}); }); });
    $('restart').addEventListener('click', function () { connecting({ step: 'start' }); $('organization').focus(); });
    var happened = function (r) {
      var who = r.who || 'someone';
      return { invite: r.by + ' added ' + who + (r.more ? ', who keeps the tag they had' : ''), vouch: r.by + ' vouched for ' + who, remove: r.by + ' removed ' + who, level: r.by + ' set ' + who + '’s level to ' + (LEVELS[r.more] || r.more).toLowerCase(),
        connect: r.by + ' connected saving to ' + r.more, download: r.by + ' made a download link for ' + r.more, 'first admin': who + ' was set up as the first admin', 'sign-in list': r.by + ' put the sign-in list right' }[r.action] || r.by + ': ' + r.action;
    };
    var load = function () {
      return Promise.all([me, api('members'), api('changes?limit=100'), api('admin')]).then(function (got) {
        self = got[0];
        var here = got[1].filter(function (m) { return m.status === 'active' || m.status === 'invited'; }), waitingFor = got[1].filter(function (m) { return m.status === 'waiting'; });
        admins = here.filter(function (m) { return m.level === 'admin' && m.status === 'active'; }).map(function (m) { return m.handle; }).sort();
        // Everyone works out the same name from the date, so nobody has to keep a list. Weeks start on Monday.
        var day = new Date(), week = Math.floor((Date.UTC(day.getFullYear(), day.getMonth(), day.getDate()) / 864e5 + 3) / 7), turn = admins[week % admins.length];
        $('duty').textContent = turn === self.handle ? 'It’s your week to look over changes.' : turn + ' looks over changes this week.';
        $('membercount').textContent = here.length;
        $('people').replaceChildren.apply($('people'), here.map(personRow));
        $('waitingbox').hidden = !waitingFor.length;
        $('waitinglist').replaceChildren.apply($('waitinglist'), waitingFor.map(function (m) {
          var mineAlready = m.vouched.indexOf(self.handle) >= 0;
          return el('div', { className: 'row' }, [el('div', { className: 'what' }, [el('strong', { text: m.name || m.email }), el('span', { className: 'hint', text: (m.name ? m.email + ' · ' : '') + (m.vouched.length ? m.vouched.join(' and ') + ' vouched for them' : 'Nobody has vouched yet') })]),
            mineAlready ? el('span', { className: 'hint', text: 'Needs another admin' }) : el('button', { type: 'button', className: 'button small primary', text: 'I vouch for them too', on: { click: function () { act(this, 'members/vouch', { id: m.id }); } } }),
            el('button', { type: 'button', className: 'button small', text: 'Turn down', on: { click: function () { act(this, 'members/remove', { id: m.id }); } } })]);
        }));
        var recent = got[2].filter(function (c) { return Date.now() - Date.parse(c.sent) < 7 * 864e5; });
        $('allchanges').replaceChildren.apply($('allchanges'), recent.length ? recent.map(function (c) { return changeRow(c, true, true); }) : [el('li', { className: 'empty', text: 'Nothing this week.' })]);
        $('record').replaceChildren.apply($('record'), got[3].record.length ? got[3].record.map(function (r) { return el('li', { className: 'row' }, [el('div', { className: 'what' }, [el('span', { text: happened(r) }), el('span', { className: 'hint', text: ago(r.at) })])]); }) : [el('li', { className: 'empty', text: 'Nothing yet.' })]);
        var forMe = waitingFor.filter(function (m) { return m.vouched.indexOf(self.handle) < 0; }).length;
        overview(got[3], here, forMe, got[2]);
        all('[data-admin-waiting]').forEach(function (e) { e.hidden = !forMe; e.textContent = forMe || ''; });
        all('[data-loading]').forEach(function (e) { e.remove(); }); adminBody.hidden = false;
      }).catch(function (e) { all('[data-loading]').forEach(function (x) { x.remove(); }); problem($('adminproblem'), e.message); });
    };
    var back = new URLSearchParams(location.search);
    if (back.get('code') || back.get('installed')) {
      history.replaceState(null, '', location.pathname); // the code works once, so a reload shouldn't send it again
      if (back.get('code')) { connectStep('key', { code: back.get('code'), state: back.get('state') }); } else { connectStep('finish', {}); }
    } else { load(); }
    document.addEventListener('snl-change', load);
    var invite = $('invite');
    invite.addEventListener('submit', function (event) {
      event.preventDefault();
      var met = all('[name="met"]').filter(function (r) { return r.checked; })[0], box = $('inviteproblem'), email = $('email').value.trim();
      if (!/^\S+@\S+\.\S+$/.test(email)) { problem(box, 'Enter their email address.'); $('email').focus(); return; }
      if (!met) { problem(box, 'Choose how you know them.'); return; }
      problem(box); $('invited').hidden = true;
      busy(invite.querySelector('[type="submit"]'), function () {
        return api('members', { email: email, met: met.value, tag: $('tag').value.trim() }).then(function (r) {
          $('invited').textContent = r.status === 'waiting' ? 'Added. Another admin needs to vouch for them before they can sign in.'
            : 'Added. Tell them to open ' + ROOT.replace(/^https?:\/\/|\/$/g, '') + ' and sign in with that email.' + ($('tag').value.trim() ? ' They start as a contributor. You can change that once they’ve joined.' : '') + (r.todo ? ' ' + r.todo : '');
          $('invited').hidden = false; invite.reset(); return load();
        }, function (e) { problem(box, e.message); });
      });
    });
  }
})();
