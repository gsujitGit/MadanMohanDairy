CREATE TABLE IF NOT EXISTS admin_sessions (token_hash TEXT PRIMARY KEY, email TEXT NOT NULL, csrf TEXT NOT NULL, expires_at INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS login_attempts (id INTEGER PRIMARY KEY, client_key TEXT NOT NULL, created_at INTEGER NOT NULL);
CREATE INDEX IF NOT EXISTS login_attempts_client ON login_attempts(client_key,created_at);
CREATE TABLE IF NOT EXISTS email_outbox (id INTEGER PRIMARY KEY, enquiry_id INTEGER NOT NULL UNIQUE, state TEXT NOT NULL DEFAULT 'queued', attempts INTEGER NOT NULL DEFAULT 0, provider_id TEXT, last_attempt_at TEXT);
CREATE TABLE IF NOT EXISTS approval_audit (id INTEGER PRIMARY KEY, enquiry_id INTEGER NOT NULL, admin_email TEXT NOT NULL, action TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TRIGGER IF NOT EXISTS enqueue_enquiry_email AFTER INSERT ON enquiries BEGIN INSERT OR IGNORE INTO email_outbox(enquiry_id) VALUES (NEW.id); END;
CREATE TRIGGER IF NOT EXISTS record_enquiry_approval AFTER UPDATE OF status ON enquiries WHEN NEW.status='approved' AND OLD.status='pending' BEGIN INSERT INTO approval_audit(enquiry_id,admin_email,action) VALUES (NEW.id,NEW.approved_by,'approved'); END;
