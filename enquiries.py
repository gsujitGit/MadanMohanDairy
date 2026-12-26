from contextlib import closing
"""Read enquiries from the local database; never expose this over HTTP."""
import json, sqlite3
from server import DB
if not DB.exists():
    raise SystemExit("No database yet. Run server.py first.")
with closing(sqlite3.connect(DB)) as db, db:
    db.row_factory = sqlite3.Row
    for row in db.execute("SELECT * FROM enquiries ORDER BY id DESC LIMIT 100"):
        print(json.dumps(dict(row), ensure_ascii=False))
