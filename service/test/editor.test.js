// The website's editor takes a page apart into fields. Nothing may be lost or changed on the way.
import assert from 'node:assert/strict';
import { readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';
import vm from 'node:vm';

const root = fileURLToPath(new URL('../../', import.meta.url));
const window = {};
vm.runInNewContext(readFileSync(join(root, 'tools/members/editor.js'), 'utf8'), { window });
const { takeApart, bringTogether } = window.snlEditor;
const values = (page) => Object.fromEntries(page.fields.map((f) => [f.key, f.value]));
const files = ['library', 'templates'].flatMap((folder) => readdirSync(join(root, folder), { recursive: true }).filter((f) => f.endsWith('.md')).map((f) => join(root, folder, f)));

test('every page in the library comes back exactly as it was', () => {
  assert.ok(files.length > 40, `${files.length} pages`);
  for (const file of files) {
    const text = readFileSync(file, 'utf8');
    assert.equal(takeApart(text).put({}), text, file);
    assert.equal(takeApart(text).put(values(takeApart(text))), text, file);
  }
});

test('changing one part leaves every other part alone', () => {
  for (const file of files) {
    const text = readFileSync(file, 'utf8'), page = takeApart(text), before = values(page);
    for (const field of page.fields) {
      const change = field.kind === 'sources' ? JSON.stringify([...JSON.parse(field.value), ['New claim', 'https://example.org/a', 'p. 2', 'TODO', 'TODO']])
        : field.kind === 'front' || field.kind === 'line' ? 'something new' : `${field.value}\n\nA new line.`;
      const after = values(takeApart(page.put({ ...before, [field.key]: change })));
      assert.equal(after[field.key], change.trim(), `${file}: ${field.key}`);
      for (const other of Object.keys(before)) if (other !== field.key) assert.equal(after[other], before[other], `${file}: ${other} after ${field.key}`);
    }
  }
});

test('sign-offs and settings a person must not type are never offered', () => {
  for (const file of files) for (const f of takeApart(readFileSync(file, 'utf8')).fields) assert.doesNotMatch(f.key, /human_cleaned_by|front:owner|front:status|front:type|pinned/);
});

test('two people editing at once keep both sets of changes, and only a real clash needs a decision', () => {
  const row = (name) => [name, name, 'p1', 'TODO', 'TODO'];
  const was = { a: '1', b: '1', c: '1', 'part:Sources#1': JSON.stringify([row('x'), row('y')]) };
  const mine = { a: '2', b: '1', c: '2', 'part:Sources#1': JSON.stringify([row('y'), row('mine')]) };
  const now = { a: '1', b: '3', c: '4', 'part:Sources#1': JSON.stringify([row('x'), row('y'), row('theirs')]) };
  const { values: joined, both } = bringTogether(was, mine, now);
  assert.equal(joined.a, '2');
  assert.ok(!('b' in joined), 'theirs stays');
  assert.deepEqual([...both], ['c']);
  assert.deepEqual(JSON.parse(joined['part:Sources#1']).map((r) => r[0]), ['y', 'theirs', 'mine']);
});
