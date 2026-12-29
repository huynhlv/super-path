# Backend architecture and data flow

SuperPath is a demonstration with synthetic data. It does not give financial advice.

## Parts

```mermaid
flowchart LR
  Browser -->|HTTPS, HttpOnly cookies| Web[Next.js server]
  Web -->|JWT access token| API[Django REST API]
  API --> DB[(PostgreSQL)]
  API -->|session checks| Cache[(Redis)]
  API -->|stores PDF| Files[(Private file storage)]
  Worker[Import worker] -->|claims queued imports| DB
  Worker -->|reads PDF| Files
```

- The browser only talks to the Next.js server, and never holds a token that JavaScript can read.
- PostgreSQL is also the import queue. Workers claim rows with `SKIP LOCKED`, so several can run.
- Redis only speeds up session checks. Without it, they go to PostgreSQL.
- Uploaded PDFs are never served by any endpoint.

| App | Owns |
|---|---|
| `su_auth` | Sessions, refresh token rotation, sign-in limits |
| `su_accounts` | Accounts, confirmed statements, transactions, object permissions |
| `su_statements` | Imports up to confirmation, audit events, import monitoring |
| `su_projections` | Retirement calculator; stores nothing |

## From PDF to account

```mermaid
sequenceDiagram
  actor Member
  participant API
  participant DB as PostgreSQL
  participant Worker
  Member->>API: Upload PDF
  API->>DB: Import (queued) + audit event
  Worker->>DB: Claim import (processing)
  Worker->>Worker: Read text in a time-limited process
  alt Readable statement
    Worker->>DB: Raw, extracted and normalised values (review_required)
  else Not usable
    Worker->>DB: Failure code (failed)
    Member->>API: Retry or discard
  end
  Member->>API: Save corrections
  API->>DB: Reviewed values, new revision
  API-->>Member: Errors and warnings that are left
  Member->>API: Confirm revision + accepted warnings
  API->>DB: Statement, transactions, balances, audit event (one transaction)
```

| Data | Written by | Changes afterwards |
|---|---|---|
| `raw_text`, `extracted_values`, `normalised_values` | Worker | Never |
| `reviewed_values` | Member | Until confirmation; every save raises `revision` |
| `Statement` and its transactions | Confirmation | Never |
| `StatementImportEvent` | Every change of state | Never |

## Who can see what

| | Own account and imports | Import monitoring | Audit history |
|---|---|---|---|
| Member | Yes, with object permissions on the account | No | Own imports |
| Import support | No | Yes, without member data | No |
| Import administrator | No | Yes, without member data | All imports, without member data |

Views check permissions with `permission_classes`. Services expect that to have happened, so any other caller, such as a command, must check access first. Member services only look inside the account they are given.

See also: [API examples](api-examples.md), [sample PDFs](../samples/README.md).
