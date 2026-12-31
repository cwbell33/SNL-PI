-- Who may use the library, and what they have sent. This is the only place an email address is kept.
CREATE TABLE members (
  id         TEXT PRIMARY KEY,
  email      TEXT NOT NULL UNIQUE COLLATE NOCASE,
  handle     TEXT UNIQUE COLLATE NOCASE,          -- the tag they chose; what other members see
  name       TEXT,
  level      TEXT NOT NULL DEFAULT 'contributor' CHECK (level IN ('contributor', 'reviewer', 'admin')),
  -- waiting: needs a second admin. invited: may sign in, hasn't joined. active: joined. removed: locked out.
  status     TEXT NOT NULL CHECK (status IN ('waiting', 'invited', 'active', 'removed')),
  met        TEXT NOT NULL CHECK (met IN ('in person', 'online')),
  vouched    TEXT NOT NULL DEFAULT '[]',          -- ids of the admins who vouched
  agreed_at  TEXT,
  joined_at  TEXT,                                -- when the library first had their tag
  created_at TEXT NOT NULL
);

CREATE TABLE changes (
  id          TEXT PRIMARY KEY,
  member      TEXT NOT NULL REFERENCES members (id),
  via         TEXT NOT NULL CHECK (via IN ('website', 'assistant')),
  tool        TEXT NOT NULL,
  action      TEXT NOT NULL,
  title       TEXT NOT NULL,
  projects    TEXT NOT NULL DEFAULT '[]',
  bytes       INTEGER NOT NULL DEFAULT 0,
  status      TEXT NOT NULL CHECK (status IN ('sending', 'checking', 'live', 'refused')),
  problems    TEXT NOT NULL DEFAULT '[]',
  effect      TEXT,                               -- what else to update once it is live
  created_at  TEXT NOT NULL,
  finished_at TEXT
);
CREATE INDEX changes_by_member ON changes (member, created_at);
CREATE INDEX changes_by_time ON changes (created_at);

-- Who added, removed or changed whom, and which private download links were made.
CREATE TABLE log (
  at     TEXT NOT NULL,
  member TEXT NOT NULL,
  action TEXT NOT NULL,
  detail TEXT NOT NULL
);
