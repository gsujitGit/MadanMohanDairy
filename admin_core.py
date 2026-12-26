"""Local admin authentication and durable email outbox. No default password."""
import hashlib
import hmac
import json
import os
import secrets
import sqlite3
import time
import urllib.request
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONFIG = ROOT / 'data' / 'admin.json'
ITERATIONS = 100000

def connect(path):
    db = sqlite3.connect(path, timeout=15)
    db.row_factory = sqlite3.Row
    return db

def migrate(path):
    with closing(connect(path)) as db, db:
        columns = {row['name'] for row in db.execute('PRAGMA table_info(enquiries)')}
        for name, declaration in [('status', "TEXT NOT NULL DEFAULT 'pending'"), ('approved_at', 'TEXT'), ('approved_by', 'TEXT')]:
            if name not in columns:
                db.execute(f'ALTER TABLE enquiries ADD COLUMN {name} {declaration}')
        db.executescript((ROOT / 'admin_schema.sql').read_text(encoding='utf-8'))

def configured():
    return CONFIG.exists()

def config():
    return json.loads(CONFIG.read_text()) if configured() else None

def login(path, email, password, ip):
    now = int(time.time())
    key = hashlib.sha256(ip.encode()).hexdigest()
    with closing(connect(path)) as db, db:
        db.execute('DELETE FROM login_attempts WHERE created_at < ?', (now - 900,))
        if db.execute('SELECT COUNT(*) FROM login_attempts WHERE client_key=?', (key,)).fetchone()[0] >= 5:
            return None, 'Too many attempts. Try again in 15 minutes.'
        db.execute('INSERT INTO login_attempts(client_key,created_at) VALUES (?,?)', (key, now))
    c = config()
    if not c:
        return None, 'Administrator setup is required on the server.'
    digest = hashlib.pbkdf2_hmac('sha256', password.encode(), bytes.fromhex(c['salt']), ITERATIONS).hex()
    if not (hmac.compare_digest(email.lower(), c['email'].lower()) and hmac.compare_digest(digest, c['password_hash'])):
        return None, 'Incorrect email or password.'
    token = secrets.token_hex(32)
    csrf = secrets.token_hex(24)
    with closing(connect(path)) as db, db:
        db.execute('DELETE FROM admin_sessions WHERE expires_at < ?', (now,))
        db.execute('INSERT INTO admin_sessions(token_hash,email,csrf,expires_at) VALUES (?,?,?,?)', (hashlib.sha256(token.encode()).hexdigest(), c['email'], csrf, now + 28800))
        db.execute('DELETE FROM login_attempts WHERE client_key=?', (key,))
    return {'token': token, 'csrf': csrf, 'email': c['email']}, None

def session(path, token):
    if not token:
        return None
    with closing(connect(path)) as db:
        row = db.execute('SELECT email,csrf FROM admin_sessions WHERE token_hash=? AND expires_at>?', (hashlib.sha256(token.encode()).hexdigest(), int(time.time()))).fetchone()
        return dict(row) if row else None

def logout(path, token):
    with closing(connect(path)) as db, db:
        db.execute('DELETE FROM admin_sessions WHERE token_hash=?', (hashlib.sha256(token.encode()).hexdigest(),))

def queue_notification(db, enquiry_id):
    db.execute('INSERT OR IGNORE INTO email_outbox(enquiry_id) VALUES (?)', (enquiry_id,))

def flush_notifications(path):
    """Only configured credentials send mail; saved enquiries survive provider failure."""
    api_key = os.environ.get('RESEND_API_KEY')
    sender = os.environ.get('MAIL_FROM')
    recipient = os.environ.get('ADMIN_EMAIL', 'madanmohandairy@gmail.com')
    if not api_key or not sender:
        return
    with closing(connect(path)) as db:
        jobs = [dict(r) for r in db.execute("SELECT * FROM email_outbox WHERE state='queued' ORDER BY id LIMIT 20")]
    for job in jobs:
        reference = 'MM-' + str(job['enquiry_id']).zfill(6)
        # Only a reference is emailed. Customer details stay behind admin authentication.
        payload = {'from': sender, 'to': [recipient], 'subject': 'New dairy enquiry ' + reference,
                   'text': f'A new enquiry {reference} is awaiting review. Sign in to your Madan Mohan Dairy admin dashboard to view and approve it. Approval requires administrator login.'}
        req = urllib.request.Request('https://api.resend.com/emails', json.dumps(payload).encode(),
            {'Authorization': 'Bearer ' + api_key, 'Content-Type': 'application/json', 'Idempotency-Key': 'dairy-enquiry/' + str(job['enquiry_id'])})
        try:
            with urllib.request.urlopen(req, timeout=12) as response:
                result = json.load(response)
            state, provider_id = 'sent', result.get('id', '')
        except Exception:
            state, provider_id = 'queued', ''
        with closing(connect(path)) as db, db:
            db.execute('UPDATE email_outbox SET state=?,provider_id=?,attempts=attempts+1,last_attempt_at=CURRENT_TIMESTAMP WHERE id=?', (state, provider_id, job['id']))
