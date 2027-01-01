// Put the four services on Cloudflare. Run by .github/workflows/members-website.yml, after it has built
// the website (site/) and the search list (catalog/). Settings come from SERVICE_SETTINGS, which holds
// addresses and ids, never keys. What each one is for is in README.md.
import { execFileSync } from 'node:child_process';
import { readFileSync, rmSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const NEEDED = ['CF_ACCOUNT_ID', 'MEMBERS_DATABASE_ID', 'TRANSFERS_ID', 'ACCESS_TEAM', 'ACCESS_AUD_LIBRARY', 'ACCESS_AUD_ASSISTANT', 'ACCESS_AUD_PAGES',
  'ACCESS_GROUP_ID', 'GITHUB_REPO', 'GITHUB_APP_ID', 'GITHUB_INSTALLATION_ID', 'TRANSFER_URL', 'ASSISTANT_URL', 'PAGES_URL'];

/** A service's settings file with this library's own values filled in. */
export function filled(service, template, settings) {
  const missing = NEEDED.filter((name) => !settings[name]);
  if (missing.length) throw new Error(`SERVICE_SETTINGS is missing: ${missing.join(', ')}`);
  if (!/^https:\/\/[a-z0-9-]+\.cloudflareaccess\.com$/.test(settings.ACCESS_TEAM)) throw new Error('ACCESS_TEAM should look like https://name.cloudflareaccess.com');
  if (new Set([settings.ACCESS_AUD_LIBRARY, settings.ACCESS_AUD_ASSISTANT, settings.ACCESS_AUD_PAGES]).size < 3) throw new Error('Each address with a sign-in must be a separate Access application');
  const config = JSON.parse(template.replace(/^\s*\/\/.*$/gm, ''));
  config.account_id = settings.CF_ACCOUNT_ID;
  for (const database of config.d1_databases || []) database.database_id = settings.MEMBERS_DATABASE_ID;
  for (const store of config.kv_namespaces || []) store.id = settings.TRANSFERS_ID;
  for (const name of Object.keys(config.vars || {})) config.vars[name] = String(settings[name === 'ACCESS_AUD' ? `ACCESS_AUD_${service.toUpperCase()}` : name]);
  return config;
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const settings = JSON.parse(process.env.SERVICE_SETTINGS || '{}');
  // The side door first: the assistant connection hands out links to it.
  for (const service of ['transfer', 'pages', 'assistant', 'library']) {
    const file = `wrangler.${service}.filled.json`;
    writeFileSync(file, JSON.stringify(filled(service, readFileSync(`wrangler.${service}.jsonc`, 'utf8'), settings)));
    try {
      execFileSync('npx', ['--no-install', 'wrangler', 'deploy', '-c', file, ...process.argv.slice(2)], { stdio: 'inherit' });
    } finally {
      rmSync(file);
    }
  }
}
