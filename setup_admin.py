"""Run interactively to create or reset the one administrator account."""
import getpass
import hashlib
import json
import secrets
from contextlib import closing
import admin_core
import server

if __name__ == '__main__':
    email = input('Admin email [madanmohandairy@gmail.com]: ').strip() or 'madanmohandairy@gmail.com'
    password = getpass.getpass('Choose admin password (minimum 14 characters): ')
    if len(password) < 14 or password != getpass.getpass('Confirm password: '):
        raise SystemExit('Passwords must match and contain at least 14 characters. Nothing changed.')
    salt = secrets.token_hex(16)
    settings = {'email': email, 'salt': salt, 'password_hash': hashlib.pbkdf2_hmac('sha256', password.encode(), bytes.fromhex(salt), admin_core.ITERATIONS).hex()}
    server.initialize()
    admin_core.CONFIG.write_text(json.dumps(settings), encoding='utf-8')
    with closing(admin_core.connect(server.DB)) as db, db:
        db.execute('DELETE FROM admin_sessions')
    print('Admin account configured. Password is not stored in plain text. Open /admin.html on the running server.')
