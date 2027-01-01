// Takes a page of the library apart into the fields the editor shows, and puts it back together. Text
// nobody touched comes back exactly as it was. Tested against every page by service/test/editor.test.js.
(function () {
  'use strict';
  var PLAIN = { title: 'Title', topic: 'Topic', level: 'Level of government', queue: 'How soon', next_date: 'Next decision', deciding_body: 'Who decides', bill: 'Bill or ordinance', priority: 'Part of the mission' };
  var NOT_HERE = ['type', 'status', 'owner', 'human_cleaned_by', 'pinned'];
  var HEADER = '| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |\n| --- | --- | --- | --- | --- |\n';
  var cellsOf = function (line) { return line.trim().replace(/^\||\|$/g, '').split('|').map(function (c) { return c.trim(); }); };
  var rowText = function (cells) { return '| ' + cells.join(' | ') + ' |'; };

  /** {fields: [{key, kind, label, value}], put(values) -> text}. Anything not changed keeps its exact text. */
  function takeApart(text) {
    var front = /^\ufeff?---\r?\n([\s\S]*?)\r?\n---\r?\n?/.exec(text), rest = front ? text.slice(front[0].length) : text;
    var fields = [], parts = [{ head: '', body: '' }], fence = false, seen = {};
    (rest.match(/[^\n]*\n|[^\n]+$/g) || []).forEach(function (line) {
      if (/^\s*(```|~~~)/.test(line)) { fence = !fence; }
      if (!fence && /^## /.test(line)) { parts.push({ head: line, body: '' }); } else { parts[parts.length - 1].body += line; }
    });
    if (front) {
      front[1].split(/\r?\n/).forEach(function (line) {
        var m = /^([a-z_]+):[ \t]*(.*)$/.exec(line);
        if (m && NOT_HERE.indexOf(m[1]) < 0) { fields.push({ key: 'front:' + m[1], name: m[1], kind: 'front', label: PLAIN[m[1]] || m[1].replace(/_/g, ' '), value: m[2] }); }
      });
    }
    parts.forEach(function (part) {
      var name = part.head.replace(/^## /, '').trim();
      seen[name] = (seen[name] || 0) + 1; part.key = 'part:' + name + '#' + seen[name];
      var lines = part.body.split('\n'), start = lines.findIndex(function (l) { return /^\s*\|/.test(l); });
      if (name === 'Sources' && start >= 0 && cellsOf(lines[start]).length === 5) {
        var end = start; while (end < lines.length && /^\s*\|/.test(lines[end])) { end += 1; }
        part.table = { before: lines.slice(0, start).join('\n'), head: lines.slice(start, start + 2), rows: lines.slice(start + 2, end), after: lines.slice(end).join('\n') };
        var rows = part.table.rows.map(cellsOf);
        if (rows.every(function (r) { return r.length === 5; })) {
          fields.push({ key: part.key, kind: 'sources', label: 'Sources', value: JSON.stringify(rows.filter(function (r) { return !r.every(function (c) { return /^(TODO)?$/i.test(c); }); })) });
          return;
        }
        part.table = null;
      }
      var m = /^(\s*(?:<!--[\s\S]*?-->\s*)*)([\s\S]*?)(\s*)$/.exec(part.body); part.lead = m[1]; part.tail = m[3];
      if (!part.head && !m[2]) { return; }
      // A list of "- **Label:** text" lines, such as the bottom line, gets a box for each label.
      var lines2 = m[2].split('\n'), labelled = lines2.map(function (l) { return /^- \*\*([^*]+):\*\*[ \t]*(.*)$/.exec(l); });
      var labels = labelled.map(function (l) { return l && l[1]; });
      if (m[2] && labels.every(function (l, i) { return l && labels.indexOf(l) === i; })) {
        part.lines = labelled.map(function (l, i) { return { key: part.key + '>' + l[1], label: l[1], text: lines2[i] }; });
        labelled.forEach(function (l, i) { fields.push({ key: part.lines[i].key, kind: 'line', label: name + ': ' + l[1].charAt(0).toLowerCase() + l[1].slice(1), hint: i ? '' : m[1].replace(/<!--|-->/g, '').trim(), value: l[2] === 'TODO' ? '' : l[2] }); });
        return;
      }
      fields.push({ key: part.key, kind: 'text', label: name || 'Text', hint: m[1].replace(/<!--|-->/g, '').trim(), value: m[2] === 'TODO' ? '' : m[2] });
    });
    return {
      fields: fields,
      put: function (values) {
        var before = {}; fields.forEach(function (f) { before[f.key] = f.value; });
        var differs = function (key) { return key in values && key in before && values[key] !== before[key]; };
        var top = front ? front[0] : '';
        fields.forEach(function (f) {
          if (f.kind === 'front' && differs(f.key)) {
            top = top.replace(new RegExp('^' + f.name + ':.*$', 'm'), function () { return (f.name + ': ' + values[f.key].replace(/\s+/g, ' ').trim()).trim(); });
          }
        });
        return top + parts.map(function (part) {
          if (part.lines && part.lines.some(function (l) { return differs(l.key); })) {
            return part.head + part.lead + part.lines.map(function (l) {
              return differs(l.key) ? '- **' + l.label + ':** ' + (values[l.key].replace(/\s+/g, ' ').trim() || 'TODO') : l.text;
            }).join('\n') + part.tail;
          }
          if (!differs(part.key)) { return part.head + part.body; }
          if (part.table) {
            var same = {}; part.table.rows.forEach(function (line) { same[JSON.stringify(cellsOf(line))] = line; });
            var rows = JSON.parse(values[part.key]).map(function (cells) { return same[JSON.stringify(cells)] || rowText(cells); });
            if (!rows.length) { rows = [rowText(['TODO', 'TODO', 'TODO', 'TODO', 'TODO'])]; }
            return part.head + [part.table.before].concat(part.table.head, rows, part.table.after).join('\n');
          }
          return part.head + (part.lead || '\n') + (values[part.key].trim() || 'TODO') + (part.tail || '\n');
        }).join('');
      }
    };
  }

  /** Bring someone's unsent edits onto a newer version. Only a field both people changed needs a decision. */
  function bringTogether(was, mine, now) {
    var values = {}, both = [];
    Object.keys(mine).forEach(function (key) {
      if (mine[key] === was[key]) { return; }
      if (!(key in now)) { both.push(key); return; }
      if (now[key] === was[key] || now[key] === mine[key]) { values[key] = mine[key]; return; }
      if (key.indexOf('part:Sources') === 0) {
        var text = JSON.stringify, w = JSON.parse(was[key]).map(text), m = JSON.parse(mine[key]).map(text);
        var stay = JSON.parse(now[key]).map(text).filter(function (r) { return !(w.indexOf(r) >= 0 && m.indexOf(r) < 0); });
        values[key] = '[' + stay.concat(m.filter(function (r) { return w.indexOf(r) < 0 && stay.indexOf(r) < 0; })).join(',') + ']';
        return;
      }
      values[key] = mine[key]; both.push(key);
    });
    return { values: values, both: both };
  }

  window.snlEditor = { takeApart: takeApart, bringTogether: bringTogether };
})();
