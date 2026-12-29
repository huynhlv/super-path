# Demo script

About five minutes. Everything shown is synthetic, and nothing is financial advice.

## Before you start

In the backend, start PostgreSQL and Redis, set `DEMO_PASSWORD` in `.env` to a password of your choice, then:

```bash
uv run python src/manage.py migrate
uv run python src/manage.py seed_demo      # resets the demo member
uv run python src/manage.py seed_admins
uv run python src/manage.py runserver
uv run python src/manage.py process_imports   # in a second terminal
```

Start the web app with `pnpm dev` and open http://localhost:3003. Every demo user has the password you chose. The PDFs are in the backend's `samples/` folder.

## 1. Account (`sarah-synthetic`)

To show registration first, choose **Create an account** on the sign-in page. The new account is empty until its first statement is confirmed. Sign out before going on.

1. Sign in as Sarah. The balance is $128,750.00 at 30 June 2025.
2. Filter the transactions by **Fees**.
3. Switch the language to Tiếng Việt and back.

![Account](screenshots/dashboard.png)

## 2. A clean statement

1. Open **Statements** and upload `synthetic-statement-2025-h2.pdf`.
2. The page updates by itself once the worker has read it. Nothing needs correcting, so confirm it.
3. The account now shows $139,775.45.

## 3. An unclear statement

1. Upload `synthetic-statement-2026-h1-unclear.pdf`. It cannot be confirmed yet.
2. Enter `-105.00` for insurance premiums, choose **Insurance premium** for transaction 5, and save.
3. Tick both warnings and confirm. The balance is now $141,767.75.

![Reviewing a statement](screenshots/review.png)

## 4. A failure

Upload `synthetic-scan.pdf`. It fails with a reason, and can be retried or discarded.

## 5. Retirement calculator

1. Open **Calculator**. The balance and yearly costs come from the account.
2. Enter age `40` and salary `95000`, then calculate.
3. Contributing $5,000 more a year makes a difference of about $194,900 in today's dollars.
4. Add a third scenario with retirement age `58` to see a warning.

![Retirement calculator](screenshots/calculator.png)

## 6. Administration (`admin-synthetic`)

1. Sign out, then sign in as the administrator. Imports are counted by status, with the reasons for failures.
2. Open the failed import: attempts, reason and history, but no name, file name or amount.
3. Open **Audit history**.
4. Sign in as `support-synthetic`: the same imports, without the audit history.

![Administration](screenshots/administration.png)
