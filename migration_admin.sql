-- Run ONCE on an existing D1 database created with version 1.
ALTER TABLE enquiries ADD COLUMN status TEXT NOT NULL DEFAULT 'pending';
ALTER TABLE enquiries ADD COLUMN approved_at TEXT;
ALTER TABLE enquiries ADD COLUMN approved_by TEXT;
