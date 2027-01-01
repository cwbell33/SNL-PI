import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { copyFileSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import { filled } from '../deploy.mjs';

const settings = {
  CF_ACCOUNT_ID: 'acct', MEMBERS_DATABASE_ID: 'db', TRANSFERS_ID: 'kv', ACCESS_TEAM: 'https://snl.cloudflareaccess.com', ACCESS_AUD_LIBRARY: 'a1',
  ACCESS_AUD_ASSISTANT: 'a2', ACCESS_AUD_PAGES: 'a3', ACCESS_GROUP_ID: 'g', TRANSFER_URL: 'https://t.example', ASSISTANT_URL: 'https://a.example/mcp', PAGES_URL: 'https://p.example',
};
const config = (service, change = {}) => filled(service, readFileSync(new URL(`../wrangler.${service}.jsonc`, import.meta.url), 'utf8'), { ...settings, ...change });

test('every service gets its own values, and nothing is left blank', () => {
  for (const service of ['library', 'assistant', 'pages', 'transfer']) {
    const text = JSON.stringify(config(service));
    assert.doesNotMatch(text, /:""|undefined|:"[A-Z_]+_ID"/, service);
    assert.equal(config(service).preview_urls, false, 'test copies would skip the sign-in');
  }
  assert.equal(config('library').vars.ACCESS_AUD, 'a1');
  assert.equal(config('assistant').vars.ACCESS_AUD, 'a2');
});

test('the side door, which has no sign-in, is given nothing but the upload store', () => {
  const { d1_databases: databases, vars, assets, kv_namespaces: stores } = config('transfer');
  assert.deepEqual([databases, vars, assets, stores.length], [undefined, undefined, undefined, 1]);
});

test('settings that would weaken the sign-in are refused', () => {
  assert.throws(() => config('library', { ACCESS_AUD_ASSISTANT: 'a1' }), /separate Access application/);
  assert.throws(() => config('library', { ACCESS_AUD_LIBRARY: '' }), /missing: ACCESS_AUD_LIBRARY/);
  assert.throws(() => config('library', { ACCESS_TEAM: 'https://evil.example' }), /cloudflareaccess/);
});

test('the automatic jobs run only where the service is set up, and read the side door safely', () => {
  const folder = mkdtempSync(join(tmpdir(), 'snl-settings-')), out = join(folder, 'out');
  const run = (content) => {
    writeFileSync(out, '');
    if (content) writeFileSync(join(folder, 'settings.json'), JSON.stringify(content));
    execFileSync('python3', ['-I', join(folder, 'settings.py')], { env: { ...process.env, GITHUB_OUTPUT: out }, stdio: 'pipe' });
    return readFileSync(out, 'utf8');
  };
  try {
    copyFileSync(new URL('../settings.py', import.meta.url), join(folder, 'settings.py'));
    assert.equal(run(), 'ready=false\n');
    assert.equal(run({ TRANSFER_URL: 'https://t.example' }), 'ready=true\ntransfer_url=https://t.example\n');
    assert.throws(() => run({ TRANSFER_URL: 'https://t.example\nready=true' }), /should look like/);
  } finally { rmSync(folder, { recursive: true }); }
  for (const name of ['intake', 'members-website']) {
    const text = readFileSync(new URL(`../../.github/workflows/${name}.yml`, import.meta.url), 'utf8');
    assert.match(text, /^ {4}if: github\.event\.repository\.private == true && vars\.MEMBER_SERVICE != 'off' && github\.ref == 'refs\/heads\/main'$/m, name);
  }
});
