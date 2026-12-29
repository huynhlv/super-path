# API examples

Responses are from the synthetic demo data, shortened where marked `…`. Money is integer cents, signed by its effect on the balance. Error messages follow `Accept-Language` (`en` or `vi`).

```bash
B=http://localhost:8000/api/v1
read -rs DEMO_PASSWORD   # the one given to seed_demo
T=$(curl -s $B/auth/login/ -H 'Content-Type: application/json' \
  -d "{\"username\":\"sarah-synthetic\",\"password\":\"$DEMO_PASSWORD\"}" \
  | python3 -c 'import json,sys; print(json.load(sys.stdin)["access"])')
```

The access token lasts 15 minutes. The refresh token is only set as an `HttpOnly` cookie.

## Register

`POST /auth/register/` takes the same body as login, for a username that is not taken. It returns `201` with an access token. The new account is empty: `statement_period` is `null` until the first statement is confirmed. Refused values return `400`:

```json
{"username": ["This username is already taken."]}
```

## Account

```bash
curl -s $B/member/account/ -H "Authorization: Bearer $T"
```

```json
{
  "uuid": "6edf0783-5063-4c47-8486-ddb11c2b68bf",
  "fund_name": "Synthetic Super Fund",
  "member_name": "Sarah Member",
  "statement_period": {"start": "2025-01-01", "end": "2025-06-30"},
  "opening_balance_cents": 12500000,
  "closing_balance_cents": 12875000,
  "totals": {
    "employer_contributions_cents": 250000,
    "employee_contributions_cents": 80000,
    "investment_earnings_cents": 140000,
    "fees_cents": -18500,
    "insurance_cents": -42000
  }
}
```

## Transactions

```bash
curl -s "$B/member/transactions/?category=fee&start=2025-01-01&end=2025-12-31" -H "Authorization: Bearer $T"
```

```json
{
  "next": null,
  "previous": null,
  "results": [
    {
      "uuid": "f595b6c7-a99d-4663-ae7f-47236d0c1535",
      "date": "2025-05-31",
      "category": "fee",
      "description": "Administration and investment fees",
      "amount_cents": -18500
    }
  ]
}
```

Newest first, one page at a time (`page_size` in `sucore/pagination.py`). For another page, repeat the request with the same filters and `cursor` set to `next` or `previous`, URL-encoded. They are `null` when there is no such page. An invalid cursor returns `400`.

## Import a statement

```bash
curl -s $B/member/imports/ -H "Authorization: Bearer $T" \
  -F file=@samples/synthetic-statement-2026-h1-unclear.pdf
```

This returns `201` and a `uuid`. Once the worker has read the file:

```bash
curl -s $B/member/imports/0b6f3f0e-52c5-4c7e-9a55-6d2f4e1c8a37/ -H "Authorization: Bearer $T"
```

```json
{
  "uuid": "0b6f3f0e-52c5-4c7e-9a55-6d2f4e1c8a37",
  "status": "review_required",
  "original_filename": "synthetic-statement-2026-h1-unclear.pdf",
  "failure": null,
  "revision": 1,
  "reviewed": {"closing_balance_cents": 14176775, "insurance_cents": null, "…": "…"},
  "issues": [
    {
      "key": "required:insurance_cents",
      "code": "required",
      "severity": "error",
      "field": "insurance_cents",
      "message": "Enter a value."
    },
    {
      "key": "ambiguous:closing_balance_cents",
      "code": "ambiguous",
      "severity": "warning",
      "field": "closing_balance_cents",
      "message": "The statement shows more than one value: $141,767.75, $141,872.75. Check which one is right."
    }
  ],
  "…": "…"
}
```

Confirming it now is refused with `409`:

```bash
curl -s $B/member/imports/0b6f3f0e-52c5-4c7e-9a55-6d2f4e1c8a37/confirm/ -H "Authorization: Bearer $T" \
  -H 'Content-Type: application/json' -d '{"revision": 1, "acknowledged_warnings": []}'
```

```json
{"detail": "Correct the highlighted values before confirming.", "code": "has_errors", "issues": ["…"]}
```

Send the whole corrected `reviewed` object as `values` to `PUT …/review/`, then confirm with the new `revision` and the `key` of every warning.

## Compare retirement scenarios

```bash
curl -s $B/member/projections/compare/ -H "Authorization: Bearer $T" -H 'Content-Type: application/json' -d '{
  "member": {
    "current_age": 40, "current_balance_cents": 12875000, "annual_salary_cents": 10000000,
    "annual_costs_cents": 122003, "salary_growth_percent": "3.00", "inflation_percent": "2.50"
  },
  "scenarios": [
    {"name": "Current plan", "retirement_age": 67, "employer_rate_percent": "12.00",
     "salary_sacrifice_cents": 0, "investment_return_percent": "6.00"},
    {"name": "Contribute more", "retirement_age": 67, "employer_rate_percent": "12.00",
     "salary_sacrifice_cents": 500000, "investment_return_percent": "6.00"}
  ]}'
```

The second scenario in the response:

```json
{
  "name": "Contribute more",
  "retirement_age": 67,
  "final_balance_cents": 180809893,
  "final_balance_today_cents": 92827750,
  "difference_today_cents": 19485497,
  "totals": {
    "employer_contributions_cents": 48851560,
    "salary_sacrifice_cents": 20354888,
    "contributions_tax_cents": -10380968,
    "costs_cents": -4625375,
    "investment_earnings_cents": 113734788
  },
  "warnings": [],
  "years": ["…"]
}
```

## Monitor imports

Sign in as `admin-synthetic` (see `seed_admins`).

```bash
curl -s "$B/admin/imports/?view=failed" -H "Authorization: Bearer $T"
```

```json
{
  "count": 3,
  "page": 1,
  "pages": 1,
  "results": [
    {
      "uuid": "c41d7a90-8e3b-4f62-b1d6-2a9f5e7c0b84",
      "member_reference": "6edf0783-5063-4c47-8486-ddb11c2b68bf",
      "status": "failed",
      "failure": {
        "code": "encrypted",
        "message": "This PDF is password protected. Upload a copy without a password."
      },
      "attempts": 1,
      "created_at": "2026-12-28T15:29:36.503462Z",
      "updated_at": "2026-12-28T15:29:36.974245Z"
    }
  ]
}
```

## Errors

| Status | Meaning |
|---|---|
| `400` | A value is not valid. `detail`, or messages by field: `{"scenarios": {"1": {"name": ["…"]}}}` |
| `401` | Not signed in, or the session has ended |
| `403` | Signed in, but without the permission |
| `404` | Unknown, or belongs to another member |
| `409` | Does not fit the import's current state; `code` says why |
| `429` | Too many sign-in attempts; see `Retry-After` |
