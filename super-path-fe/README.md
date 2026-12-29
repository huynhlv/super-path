# SuperPath Frontend

Next.js member app for SuperPath. The Next.js server handles sign-in and is the only thing that talks to the API.

[Demo script](docs/demo.md) · [Known limitations](docs/known-limitations.md)

![The account page](docs/screenshots/dashboard.png)

## Structure

- `apps/web`: Next.js App Router application.
  - `src/features/<name>`: everything that belongs to one feature: components, API calls, business types and constants. A feature may import only the features listed for it in `eslint.config.js`; `features/transactions` holds what `dashboard` and `imports` share.
  - `src/components`: components with app behaviour that several features use.
  - `src/lib`: technical helpers with no business knowledge, such as language, the session cookies and API calls.
  - `src/types`: basic types shared by features.
- `packages/ui`: Shadcn primitives and composed SuperPath `Su*` components.

## Local Development

The SuperPath API must be running on `http://localhost:8000`.

```bash
pnpm install
cp apps/web/.env.example apps/web/.env
pnpm dev
```

Open `http://localhost:3003`.

| Variable | Purpose |
|---|---|
| `API_BASE_URL` | Address of the API, as reached from the Next.js server |
| `API_TRUSTED_ORIGIN` | Origin the server presents to the API; must be listed in the API's `CORS_ALLOWED_ORIGINS` |

Both are server-only. Never give them a `NEXT_PUBLIC_` prefix.

## Language

Use `useI18n` from `@/lib/i18n-client` in client components and `getI18n` from `@/lib/i18n-server` in server code. Text not found in `src/locales/vi.json` is a type error.

## Sessions

1. The login form calls a server action, which signs in to the API and stores both tokens in `HttpOnly` cookies on the Next.js origin. No token reaches browser JavaScript.
2. `src/proxy.ts` runs before each page. When the access cookie has expired, it renews the session, because Server Components cannot set cookies. It also redirects between `/` and `/login`.
3. Pages load data on the server with the access token. The API authorizes every request; the proxy is not a security boundary.
4. Sign-out revokes the refresh token on the API before clearing the cookies. If the API is unavailable, the user stays signed in and sees an error.

Concurrent renewals are shared in memory (`src/features/auth/server/refresh-once.ts`). To run several server instances, use sticky sessions or a shared store.

Session cookies are `Secure` in production builds, so deployments need HTTPS.

## Calling the API

Every call runs on the Next.js server, in three layers:

1. `src/lib/api-client.ts`: the only `fetch`. Adds the base URL, timeout, language and JSON handling.
2. `src/lib/member-api.ts`: calls the API as the signed-in member. It reads the access token itself, sends ended sessions to the login page, and returns other failures as results.
3. `src/features/<name>/server/api.ts`: one function per endpoint. Reads are wrapped in React's `cache`, so any component can call them without a second request.

Fetch in the component that shows the data, and wrap it in `<Suspense>` with a `SuLoading` fallback, so sections load in parallel and fail separately. Never pass the access token to a component. Change data through server actions.

Long lists use `src/components/ScrollTable.tsx`: the server renders the first page, and a server action loads the next one with the API's cursor when the member scrolls near the end of the table.

### API types

`src/lib/api-schema.d.ts` is generated from the backend's `docs/openapi.yaml`; do not edit it. After the API changes, run `pnpm generate:api`. CI fails when the file is out of date. Each feature's `types.ts` picks the types it uses and adds only what belongs to its forms.

## Statement Imports

`/imports` uploads a statement PDF and lists earlier ones. `/imports/<id>` follows one import: it polls while the API's import worker reads the file, then shows the review form, and finally the confirmed values. The worker must be running (see the backend README).

- `lib/money.ts` converts between form text and integer cents without floating-point arithmetic.
- The API decides what blocks confirmation. The form shows its issues, which always describe the last saved values, so edits must be saved before confirming.
- Server actions accept 6 MB (`next.config.ts`) to fit the API's 5 MB file limit.

## Administration

`/admin` shows imports by status, why they failed, and a filtered list; `/admin/imports/<id>` helps to diagnose one import; `/admin/audit` lists every audit event. The API returns no names, file names or statement values, so these pages cannot show them.

`features/auth/server/me.ts` reads the user's role. It only decides which links appear: the API refuses requests without the right permission, and `AdminError` explains it. Administrators without an account of their own are sent from `/` to `/admin`.

## Retirement Calculator

`/calculator` starts from the member's balance and costs, sends the form to the API, and compares up to three scenarios. Nothing is saved.

- The API owns the formula, the limits, and the error messages. The form only turns text into cents and whole numbers, and sends `null` for anything it cannot read (`features/calculator/draft.ts`).
- `memberApi` returns validation messages as `fieldErrors`, keyed by path, such as `scenarios.1.name`. The same path is the input's `id`.
- `features/calculator/components/Assumptions.tsx` explains the formula. Keep it in step with the backend's `calculator.py`.

## End-to-End Test

`apps/web/e2e` signs in, imports a statement and confirms it in a real browser, against the web app, API, worker and database. Run it from the root of the repository; `setup` resets the demo member first:

```bash
docker compose up --build --wait
docker compose run --rm setup
(cd super-path-fe && pnpm --filter @superpath/web exec playwright install chromium && pnpm e2e)
```

## Validation

```bash
pnpm typecheck
pnpm lint
pnpm test
pnpm build
```
