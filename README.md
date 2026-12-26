# Madan Mohan Dairy Farm — Website v2

Editorial dairy website with English/Bengali content, paneer and ghee product sections, family history, farm contact information, SQLite enquiry persistence, and a private administrator dashboard. Brand roots since 1997; formal establishment in 2026.

## Preview and run

- Open `public/index.html` directly to preview the design. This mode cannot send enquiries or sign in to admin.
- Run `python server.py` (or double-click `Start-Website.bat`) for the complete local app. Open the ready URL printed in the terminal, normally http://127.0.0.1:8000. Keep the terminal open.
- If the browser times out despite the server being ready, local networking is not working in that environment. Direct-file preview still works. Production needs a deployed host.
- Sources are in `C:\workspace\MadanMohanDairy`. The original requested `C:\MadanMohanDairyWebsite` directory was not writable in the agent session. `Install-To-Requested-Folder.ps1` can copy source there when run with appropriate filesystem access; matching source filenames are replaced.

## Set up the one administrator

1. Run `python setup_admin.py` (or `Setup-Admin.bat`) in your own terminal.
2. Accept `madanmohandairy@gmail.com` or supply the administrator's email.
3. Choose a password of at least 14 characters and confirm it. Password input is hidden. Do not send passwords in chat.
4. Run the website and open `/admin.html`, or click **Admin login** in the footer.

No default password and no public registration exist. Passwords are stored as a salted PBKDF2 digest in private `data/admin.json`. Sessions use random tokens stored as digests, HttpOnly same-site cookies, eight-hour expiry, CSRF verification, and logout revocation. Failed sign-ins are throttled per client. The local Python server is for loopback development; use the HTTPS Worker for public hosting.

Only the authenticated administrator can read customer details or approve enquiries. Anyone with direct server filesystem/database or Cloudflare account access can also access stored data; protect those accounts and backups.

## Enquiry lifecycle

1. Visitor submits an enquiry; it is saved as **pending** in SQLite.
2. A notification job is created in the database transaction by a trigger.
3. When email credentials are configured, the administrator receives an email reference. Customer details remain in the protected dashboard.
4. Admin signs in, filters/views enquiries, and selects **Approve enquiry**.
5. The database records approval time, administrator identity and an audit entry. Repeated approval cannot create another transition.

Approval is an internal review status. It does not take payment, confirm stock, send a customer acceptance email, or create a sales order.

Dashboard features: pending/approved totals, product and customer details, pagination, filters, notification state and retry controls. All enquiry records are stored; the dashboard shows 25 per page. The UI renders customer text using `textContent`, not HTML.

## Email notifications — configuration required

Destination confirmed by the owner: **madanmohandairy@gmail.com**.

The implementation uses the Resend email API, with a durable database outbox and idempotency keys. Nothing is sent without credentials. No live delivery has been performed or verified.

Set these environment variables before starting the Python server:

```powershell
$env:ADMIN_EMAIL = "madanmohandairy@gmail.com"
$env:RESEND_API_KEY = "your-sending-key"
$env:MAIL_FROM = "Madan Mohan Dairy <enquiries@your-verified-domain>"
python server.py
```

Use your actual Resend-verified sender domain; a Gmail inbox can receive notifications, but a sender address cannot be forged as `@gmail.com`. Store credentials privately, never in Git. `.env.example` is a reference; the Python server reads process environment variables and does not automatically load a `.env` file. Do not paste real credentials into chat.

Failed notifications remain queued. Locally, use the admin **Retry queued emails** button. Cloudflare retries queued mail every 15 minutes using a scheduled Worker. Provider acceptance is shown as `sent`; this does not prove inbox delivery. Check provider delivery/bounce records for that.

## Free hosting: Cloudflare Workers + D1

D1 is SQLite-based managed storage, rather than an on-server `.sqlite3` file. Both local SQLite and hosted D1 have the same business tables and workflow.

1. `npm install`, then `npx wrangler login`.
2. `npx wrangler d1 create dairy`; copy its ID into `wrangler.jsonc`.
3. **New database:** run `npm run db:remote`, which initializes business and admin schemas.
4. **Existing v1 D1 database:** back it up, run `npx wrangler d1 execute dairy --remote --file=migration_admin.sql` once, then `npm run db:remote`. Do not rerun the ALTER migration after columns exist. Local Python migration is automatic and preserves existing enquiries.
5. Configure private Worker secrets using `npx wrangler secret put ADMIN_SALT`, `ADMIN_PASSWORD_HASH`, `RESEND_API_KEY` and `MAIL_FROM`. For salt/hash, use the matching values in your own private `data/admin.json` after running setup. `ADMIN_EMAIL` is configured in `wrangler.jsonc`; change it if the login identity changes. Never commit the private JSON.
6. `npm run deploy`; Wrangler supplies the actual public URL. No public deployment has been performed yet.

For local Worker testing use `npm run db:local`, configure `.dev.vars` privately with the required secrets, then `npm run cf:dev`. Verify the login, enquiry and scheduled-mail flows on the deployed runtime before launch. Password reset requires replacing both hash and salt and deleting active rows from `admin_sessions` through authenticated database tools.

Free-tier quotas and provider terms apply. Reference docs:
- https://developers.cloudflare.com/d1/platform/pricing/
- https://developers.cloudflare.com/workers/platform/pricing/
- https://resend.com/docs

## Data and privacy

- Local database: private `data/dairy.sqlite3`, ignored by Git and outside the public web root.
- Tables: `enquiries`, `admin_sessions`, `login_attempts`, `email_outbox`, `approval_audit`.
- Only `public/` is served as website files. There is no public listing API.
- No public endpoint permits editing contacts or deleting customer records. Administrators can review and approve only.
- Keep database backups private, set a retention period and remove expired customer data through authenticated operational tools.
- Add edge rate limiting/Turnstile before exposing the enquiry form to heavy public traffic. Current controls include input bounds, parameterized SQL, origin validation and honeypot checks.

## Brand assets and contact information still needed

- The approved logo could not be retrieved in this session. The current typographic brand and decorative leaf are temporary, not a recreated approved logo. Add the original approved logo to `public/assets/approved-logo.png`; the shared brand loader will use it automatically on public and admin pages. Otherwise the typographic brand remains visible.
- Packaging illustrations are explicitly labelled design concepts. The hero photograph is representative serving imagery, not the farm's own photograph.
- Public email is confirmed. The general farm location is known; full street/postal address, PIN code, public telephone/WhatsApp and exact map pin are still pending owner confirmation. The map link currently searches the area; it does not claim an exact farm location.
- Review Bengali wording and product claims before publication. English operational text remains where clarity matters.

## Verification

```powershell
python -m unittest discover -s tests -v
node --test tests/*.test.js
```

Tests cover persisted enquiries, validation, anonymous denial, login, CSRF, expiry, logout, duplicate-approval prevention, audit entries, email failures and mocked retries, and Worker authentication/API behavior. Email-provider tests use mocks, not live mail. Browser review covered the homepage, Bengali switch and admin login design through direct-file preview; authenticated dashboard behavior is verified through local HTTP integration tests.
