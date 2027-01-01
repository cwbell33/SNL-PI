-- The library's connection to GitHub, made once from the Admin page (src/connect.js). The key is locked:
-- what unlocks it is a Cloudflare secret, LOCK_KEY, so a copy of this database can't open the library.
CREATE TABLE connection (
  id              INTEGER PRIMARY KEY CHECK (id = 1),
  organization    TEXT NOT NULL,
  state           TEXT,                            -- shows that GitHub's answer belongs to a request made here
  asked_by        TEXT NOT NULL,
  asked_at        TEXT NOT NULL,
  app_id          TEXT,
  app_slug        TEXT,
  locked_key      TEXT,
  installation_id TEXT,
  repo            TEXT,
  connected_at    TEXT
);
