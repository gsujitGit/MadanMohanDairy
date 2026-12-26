from contextlib import closing
"""Dependency-free local server with a real SQLite enquiry database."""
import json, os, sqlite3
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
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT / "public"), **kwargs)
    def end_headers(self):
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
        super().end_headers()
    def send_json(self, status, data):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def do_POST(self):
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
            self.send_json(201, {"reference": "MM-" + str(result.lastrowid).zfill(6)})
        except (ValueError, json.JSONDecodeError):
            self.send_json(400, {"error": "Please check your name, phone, email and message (10–2000 characters)."})
        except sqlite3.Error:
            self.send_json(503, {"error": "Unable to save right now. Please try again later."})
if __name__ == "__main__":
    initialize()
    port = int(os.environ.get("PORT", "8000"))
    httpd = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"Madan Mohan Dairy ready: http://127.0.0.1:{port}", flush=True)
    httpd.serve_forever()
