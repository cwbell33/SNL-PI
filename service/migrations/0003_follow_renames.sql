-- GitHub's own number for the repository, which stays the same when it is renamed.
ALTER TABLE connection ADD COLUMN repo_id INTEGER;
