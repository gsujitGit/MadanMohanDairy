from contextlib import closing
"""Dependency-free local server with a real SQLite enquiry database."""
import json, os, sqlite3, threading, hmac
from http.cookies import SimpleCookie
from urllib.parse import urlparse, parse_qs
import admin_core
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
ROOT = Path(__file__).resolve().parent
DB = ROOT / "data" / "dairy.sqlite3"
PRODUCTS = {"Malai Paneer", "Pure Ghee", "Both products"}
TYPES = {"Home customer", "Retailer", "Distributor", "Restaurant / caterer"}
def initialize():
    DB.parent.mkdir(exist_ok=True)
    with closing(sqlite3.connect(DB)) as db, db:
        db.executescript((ROOT / "schema.sql").read_text())
    admin_core.migrate(DB)
def validate(data):
    fields = {key: str(data.get(key, "")).strip() for key in ("name", "phone", "email", "product", "customer_type", "message")}
    if not 2 <= len(fields["name"]) <= 100 or not 7 <= len(fields["phone"]) <= 30:
        raise ValueError("Please provide a name and a valid phone number.")
    if not 10 <= len(fields["message"]) <= 2000 or len(fields["email"]) > 200:
        raise ValueError("Please enter a message between 10 and 2000 characters.")
    if fields["email"] and ("@" not in fields["email"] or "." not in fields["email"].split("@")[-1]):
        raise ValueError("Please provide a valid email address.")
    if fields["product"] not in PRODUCTS or fields["customer_type"] not in TYPES:
        raise ValueError("Please choose a product and customer type.")
    return fields
class Handler(SimpleHTTPRequestHandler):
    def auth(self):
        cookie = SimpleCookie()
        try:
            cookie.load(self.headers.get('Cookie', ''))
            token = cookie['dairy_admin'].value if 'dairy_admin' in cookie else ''
        except Exception:
            token = ''
        return token, admin_core.session(DB, token)

    def do_GET(self):
        path = urlparse(self.path).path
        if not path.startswith('/api/'):
            return super().do_GET()
        if path == '/api/admin/session':
            _, user = self.auth()
            return self.send_json(200 if user else 401, user or {'error': 'Please sign in.'})
        if path == '/api/admin/enquiries':
            _, user = self.auth()
            if not user:
                return self.send_json(401, {'error': 'Please sign in.'})
            query = parse_qs(urlparse(self.path).query)
            try:
                page = max(1, int(query.get('page', ['1'])[0]))
            except ValueError:
                return self.send_json(400, {'error': 'Invalid page'})
            status = query.get('status', ['all'])[0]
            where = ' WHERE e.status=?' if status in ('pending', 'approved') else ''
            args = [status] if where else []
            with closing(sqlite3.connect(DB)) as db:
                db.row_factory = sqlite3.Row
                rows = [dict(r) for r in db.execute("SELECT e.*,COALESCE(o.state,'not queued') AS email_status FROM enquiries e LEFT JOIN email_outbox o ON o.enquiry_id=e.id" + where + ' ORDER BY e.id DESC LIMIT 25 OFFSET ?', args + [(page-1)*25])]
                counts = dict(db.execute('SELECT status,COUNT(*) FROM enquiries GROUP BY status').fetchall())
            return self.send_json(200, {'rows': rows, 'counts': counts, 'page': page, 'email_configured': bool(os.environ.get('RESEND_API_KEY') and os.environ.get('MAIL_FROM'))})
        return self.send_json(404, {'error': 'Not found'})
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT / "public"), **kwargs)
    def end_headers(self):
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
        super().end_headers()
    def send_json(self, status, data, cookie=None):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        if cookie:
            self.send_header('Set-Cookie', cookie)
        self.end_headers()
        self.wfile.write(body)
    def do_POST(self):
        if self.path.startswith('/api/admin/'):
            return self.admin_post()
        if self.path != "/api/enquiries":
            return self.send_json(404, {"error": "Not found"})
        origin = self.headers.get("Origin")
        if origin and origin not in ("http://" + self.headers.get("Host", ""), "https://" + self.headers.get("Host", "")):
            return self.send_json(403, {"error": "Request origin not allowed"})
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 12000:
                return self.send_json(413, {"error": "Request is too large or empty"})
            data = json.loads(self.rfile.read(size))
            if not isinstance(data, dict):
                raise ValueError("Invalid request")
            if data.get("website"):
                return self.send_json(400, {"error": "Unable to accept enquiry"})
            fields = validate(data)
            with closing(sqlite3.connect(DB)) as db, db:
                result = db.execute("INSERT INTO enquiries (name,phone,email,product,customer_type,message) VALUES (?,?,?,?,?,?)", tuple(fields.values()))
                admin_core.queue_notification(db, result.lastrowid)
            threading.Thread(target=admin_core.flush_notifications, args=(DB,), daemon=True).start()
            self.send_json(201, {"reference": "MM-" + str(result.lastrowid).zfill(6)})
        except (ValueError, json.JSONDecodeError):
            self.send_json(400, {"error": "Please check your name, phone, email and message (10–2000 characters)."})
        except sqlite3.Error:
            self.send_json(503, {"error": "Unable to save right now. Please try again later."})

    def admin_post(self):
        origin = self.headers.get('Origin')
        if origin and origin not in ('http://' + self.headers.get('Host', ''), 'https://' + self.headers.get('Host', '')):
            return self.send_json(403, {'error': 'Origin not allowed'})
        try:
            length = int(self.headers.get('Content-Length', '0'))
            if not 0 < length <= 12000:
                return self.send_json(413, {'error': 'Invalid request size'})
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict):
                raise ValueError()
        except (ValueError, json.JSONDecodeError):
            return self.send_json(400, {'error': 'Invalid request'})
        if self.path == '/api/admin/login':
            email, password = data.get('email', ''), data.get('password', '')
            if not isinstance(email, str) or not isinstance(password, str):
                return self.send_json(400, {'error': 'Invalid credentials'})
            result, error = admin_core.login(DB, email, password, self.client_address[0])
            if error:
                return self.send_json(401, {'error': error})
            return self.send_json(200, {'email': result['email'], 'csrf': result['csrf']}, 'dairy_admin=' + result['token'] + '; HttpOnly; SameSite=Strict; Path=/api/admin; Max-Age=28800')
        token, user = self.auth()
        if not user:
            return self.send_json(401, {'error': 'Please sign in.'})
        if not hmac.compare_digest(self.headers.get('X-CSRF-Token', ''), user['csrf']):
            return self.send_json(403, {'error': 'Session verification failed. Reload and sign in again.'})
        if self.path == '/api/admin/logout':
            admin_core.logout(DB, token)
            return self.send_json(200, {'ok': True}, 'dairy_admin=; HttpOnly; SameSite=Strict; Path=/api/admin; Max-Age=0')
        if self.path == '/api/admin/retry-emails':
            threading.Thread(target=admin_core.flush_notifications, args=(DB,), daemon=True).start()
            return self.send_json(200, {'ok': True})
        if self.path == '/api/admin/approve':
            try:
                enquiry_id = int(data.get('id', 0))
            except (ValueError, TypeError):
                return self.send_json(400, {'error': 'Invalid enquiry'})
            with closing(sqlite3.connect(DB)) as db, db:
                result = db.execute("UPDATE enquiries SET status='approved',approved_at=CURRENT_TIMESTAMP,approved_by=? WHERE id=? AND status='pending'", (user['email'], enquiry_id))
                if result.rowcount != 1:
                    return self.send_json(409, {'error': 'Enquiry does not exist or is already approved.'})
            return self.send_json(200, {'ok': True})
        return self.send_json(404, {'error': 'Not found'})
if __name__ == "__main__":
    initialize()
    port = int(os.environ.get("PORT", "8000"))
    httpd = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"Madan Mohan Dairy ready: http://127.0.0.1:{port}", flush=True)
    httpd.serve_forever()
