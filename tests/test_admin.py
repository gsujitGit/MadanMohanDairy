import hashlib
import json
import secrets
import sqlite3
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path
from contextlib import closing
from unittest.mock import patch
import server
import admin_core

class AdminTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.original_db = server.DB
        self.original_config = admin_core.CONFIG
        server.DB = Path(self.temp.name) / 'test.sqlite3'
        admin_core.CONFIG = Path(self.temp.name) / 'admin.json'
        server.initialize()
        self.password = secrets.token_urlsafe(24)
        salt = secrets.token_hex(16)
        admin_core.CONFIG.write_text(json.dumps({'email': 'admin@example.test', 'salt': salt, 'password_hash': hashlib.pbkdf2_hmac('sha256', self.password.encode(), bytes.fromhex(salt), admin_core.ITERATIONS).hex()}))
        self.http = server.ThreadingHTTPServer(('127.0.0.1', 0), server.Handler)
        self.thread = threading.Thread(target=self.http.serve_forever, daemon=True)
        self.thread.start()
        self.url = 'http://127.0.0.1:' + str(self.http.server_port)

    def tearDown(self):
        self.http.shutdown()
        self.http.server_close()
        self.thread.join()
        server.DB = self.original_db
        admin_core.CONFIG = self.original_config
        self.temp.cleanup()

    def request(self, path, data=None, cookie='', csrf='', origin=None):
        headers = {'Content-Type': 'application/json', 'Cookie': cookie, 'X-CSRF-Token': csrf}
        if origin:
            headers['Origin'] = origin
        req = urllib.request.Request(self.url + path, json.dumps(data).encode() if data is not None else None, headers)
        try:
            with urllib.request.urlopen(req, timeout=8) as response:
                return response.status, json.load(response), response.headers.get('Set-Cookie', '')
        except urllib.error.HTTPError as error:
            return error.code, json.load(error), ''

    def sign_in(self):
        code, data, cookie = self.request('/api/admin/login', {'email': 'admin@example.test', 'password': self.password})
        self.assertEqual(code, 200)
        self.assertIn('HttpOnly', cookie)
        self.assertIn('SameSite=Strict', cookie)
        return cookie.split(';')[0], data['csrf']

    def enquiry(self):
        # Queue is tested without calling a real email provider.
        with patch.object(admin_core, 'flush_notifications'):
            status, data, _ = self.request('/api/enquiries', {'name': 'Test Retailer', 'phone': '+919876543210', 'email': '', 'product': 'Malai Paneer', 'customer_type': 'Retailer', 'message': 'Please send your bulk product details.'})
        self.assertEqual(status, 201)
        return int(data['reference'].split('-')[1])

    def test_anonymous_cannot_read_or_approve(self):
        self.enquiry()
        self.assertEqual(self.request('/api/admin/enquiries')[0], 401)
        self.assertEqual(self.request('/api/admin/approve', {'id': 1})[0], 401)

    def test_login_approval_audit_and_logout(self):
        enquiry_id = self.enquiry()
        cookie, csrf = self.sign_in()
        status, data, _ = self.request('/api/admin/enquiries', cookie=cookie)
        self.assertEqual(status, 200)
        self.assertEqual(data['rows'][0]['status'], 'pending')
        self.assertEqual(data['rows'][0]['email_status'], 'queued')
        self.assertEqual(self.request('/api/admin/approve', {'id': enquiry_id}, cookie)[0], 403)
        self.assertEqual(self.request('/api/admin/approve', {'id': enquiry_id}, cookie, csrf)[0], 200)
        self.assertEqual(self.request('/api/admin/approve', {'id': enquiry_id}, cookie, csrf)[0], 409)
        with closing(sqlite3.connect(server.DB)) as db:
            self.assertEqual(db.execute('SELECT COUNT(*) FROM approval_audit').fetchone()[0], 1)
            self.assertEqual(db.execute('SELECT approved_by FROM enquiries').fetchone()[0], 'admin@example.test')
        self.assertEqual(self.request('/api/admin/logout', {}, cookie, csrf)[0], 200)
        self.assertEqual(self.request('/api/admin/enquiries', cookie=cookie)[0], 401)

    def test_wrong_password_throttled(self):
        for _ in range(5):
            self.assertEqual(self.request('/api/admin/login', {'email': 'admin@example.test', 'password': 'wrong'})[0], 401)
        status, data, _ = self.request('/api/admin/login', {'email': 'admin@example.test', 'password': self.password})
        self.assertEqual(status, 401)
        self.assertIn('Too many', data['error'])

    def test_external_origin_and_expired_session(self):
        cookie, csrf = self.sign_in()
        self.assertEqual(self.request('/api/admin/approve', {'id': 1}, cookie, csrf, 'https://evil.test')[0], 403)
        with closing(sqlite3.connect(server.DB)) as db, db:
            db.execute('UPDATE admin_sessions SET expires_at=0')
        self.assertEqual(self.request('/api/admin/enquiries', cookie=cookie)[0], 401)

    def test_database_and_credentials_not_served(self):
        for path in ['/data/admin.json', '/data/dairy.sqlite3', '/../admin_core.py']:
            with self.assertRaises(urllib.error.HTTPError):
                urllib.request.urlopen(self.url + path, timeout=8)

    def test_email_failure_stays_queued_and_retry_sends(self):
        enquiry_id = self.enquiry()
        with patch.dict('os.environ', {'RESEND_API_KEY': 'test-key', 'MAIL_FROM': 'test@example.test'}), patch('urllib.request.urlopen', side_effect=OSError('offline')):
            admin_core.flush_notifications(server.DB)
        with closing(sqlite3.connect(server.DB)) as db:
            self.assertEqual(db.execute('SELECT state FROM email_outbox').fetchone()[0], 'queued')
            self.assertEqual(db.execute('SELECT COUNT(*) FROM enquiries').fetchone()[0], 1)
        from io import BytesIO
        with patch.dict('os.environ', {'RESEND_API_KEY': 'test-key', 'MAIL_FROM': 'test@example.test'}), patch('urllib.request.urlopen', return_value=BytesIO(b'{"id":"provider-test"}')) as sender:
            admin_core.flush_notifications(server.DB)
            payload = json.loads(sender.call_args.args[0].data)
            self.assertNotIn('Test Retailer', payload['text'])
        with closing(sqlite3.connect(server.DB)) as db:
            self.assertEqual(db.execute('SELECT state FROM email_outbox').fetchone()[0], 'sent')

    def test_unconfigured_admin_has_no_default_login(self):
        admin_core.CONFIG.unlink()
        status, data, _ = self.request('/api/admin/login', {'email': 'admin', 'password': 'admin'})
        self.assertEqual(status, 401)
        self.assertIn('setup', data['error'])
