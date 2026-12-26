# Madan Mohan Dairy Farm

Responsive dairy website in forest green, cream and gold. Paneer and ghee, family history since 1997, formal establishment in 2026, bilingual headline/story content, product enquiry shortcuts, privacy notice and persisted enquiries.

## Run locally (no packages required)

```powershell
cd C:\workspace\MadanMohanDairy
python server.py
```

Open http://localhost:8000. SQLite is created automatically at `data/dairy.sqlite3` and is ignored by Git. The local server binds to the local machine only. Restarting preserves saved enquiries.

To copy to the requested folder, run `Install-To-Requested-Folder.ps1` from a PowerShell session that has permission to write `C:\MadanMohanDairyWebsite`. Review existing destination files first: matching filenames are replaced by the installer.

## Read enquiries locally

```powershell
python enquiries.py
```

This prints saved enquiries locally. There is intentionally no unauthenticated public enquiry-list endpoint. Protect the database and do not commit customer information.

## Recommended free hosting: Cloudflare Workers + D1

D1 uses SQLite. In production the database is managed D1, rather than a SQLite file on the web server. The frontend and API deploy together using `worker.js` and `wrangler.jsonc`.

1. Create/sign in to your Cloudflare account and install Node.js.
2. From the project folder run `npm install`, then `npx wrangler login`.
3. Run `npx wrangler d1 create dairy`.
4. Copy the returned database UUID into `database_id` in `wrangler.jsonc`.
5. Run `npm run db:remote` to initialize the production schema.
6. Run `npm run deploy`. Wrangler supplies the public workers.dev URL.
7. Optional: attach a domain through Cloudflare. Domain registration is a separate cost.

For Cloudflare local development: `npm run db:local`, then `npm run cf:dev`.
To inspect production enquiries securely: `npx wrangler d1 execute dairy --remote --command "SELECT * FROM enquiries ORDER BY id DESC LIMIT 50"`.

Cloudflare free-plan limits apply. Verify current terms before launch:
- https://developers.cloudflare.com/d1/platform/pricing/
- https://developers.cloudflare.com/workers/platform/pricing/
- https://developers.cloudflare.com/d1/platform/limits/

Render free hosting does not preserve local SQLite files across restarts and is unsuitable for this database design: https://render.com/docs/free

## GitHub

Target: https://github.com/gsujitGit/MadanMohanDairy
The project has a local Git commit. To publish when GitHub write access is available:

```powershell
git push -u origin main
```

## Before public launch

- Replace the MM text emblem and conceptual packaging with the approved logo, packaging, and real dairy/product photos. The hero photo is explicitly representative, not a photo of this business.
- Confirm the official business address, contact telephone and email. No invented contact information or certifications have been published.
- Confirm production/pack-format claims and review Bengali text. Translation currently covers headline, product description and story content; forms and operational text remain English.
- Set a business retention policy for enquiries and review the privacy notice.
- Add Cloudflare edge rate limiting or Turnstile if the public form receives spam. Current controls include a honeypot, input limits, server-side validation and same-origin browser checks; these are not a complete anti-bot system.
- Enquiries are stored, not emailed. The business must check them using the authenticated database tools.
- Do not treat this as online checkout: prices, inventory, payment and shipping are not configured.

## Verification

`python -m unittest discover -s tests -v` tests successful inserts, invalid requests, origin rejection, size limits, and persisted data. `node --test tests/worker.test.js` tests the production Worker with a mocked D1 binding. No deployment or real Cloudflare integration has been performed.
