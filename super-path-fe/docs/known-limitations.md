# Known limitations

SuperPath is a portfolio project. These are deliberate or known, not surprises.

## Accounts

- Registration asks for no email address, so members cannot reset a forgotten password themselves. A superuser resets it in the Django admin site, which does not end sessions that are already open.
- Registration is not rate limited, and has no CAPTCHA. The API sees only the web server's address, so a limit per visitor belongs in front of the web app.
- Registration reveals whether a username is taken.
- Members cannot change their password or delete their account in the app.

## Statements

- Only text PDFs with one labelled value and one transaction per line are read, like the samples. There is no OCR, and real funds' layouts are not supported.
- Uploads are not scanned for malware. They are parsed in a separate, time-limited process and never served.
- A confirmed statement cannot be corrected or removed in the app.

## Calculator

- One constant return each year, with no market ups and downs.
- The Age Pension, after-tax contributions, Division 293 tax, and tax on contributions above the cap are not included.
- The 2026-27 rates are in the code and must be updated every 1 July.
- Scenarios are not saved.

## Administration

- Read-only. Roles are assigned in the Django admin site, which is not limited in the way these pages are: a superuser there can read all data.
- Looking at an import is not itself recorded in the audit history.
- Audit events cannot be changed through the application, but the database does not prevent it.

## Identifiers

- Every public identifier is a random UUID. Primary keys are still integers, and are never exposed.

## Quality

- Automated frontend tests cover data conversion, sessions, API handling, and the review and calculator forms. The other screens were checked by hand in Chrome only, with Lighthouse and at 390 px wide; no screen reader was used.
- Dark mode colours exist, but nothing switches them on.
- Sharing renewed sessions between several web servers needs sticky sessions or a shared store.
- Deployment is manual and to one server, with no monitoring and a short interruption at each update. See [the deployment guide](../../docs/deployment.md). The root `docker-compose.yml` alone is a local demonstration with development settings.
