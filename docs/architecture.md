# SuperPath Architecture

## Project Boundary

SuperPath is one repository with two independent projects:

- `super-path-fe/`: pnpm-workspaces monorepo containing `apps/web` and `packages/ui`, built with Next.js, React, TypeScript, Tailwind CSS, and Shadcn UI.
- `super-path-be/`: Django REST Framework, PostgreSQL, PDF processing, authentication, and authorization.

The projects communicate only through the versioned REST API. They must have independent dependencies, test suites, environment configuration, and CI workflows. The workflows are in the root `.github/workflows/` folder: `frontend.yml` and `backend.yml`.

Within the frontend monorepo, application routes and global styling belong in `apps/web`; reusable Shadcn primitives and composed SuperPath components belong in `packages/ui`.

## UI Conventions

- Use Tailwind CSS for layout and utility styling.
- Use Shadcn UI primitives as the base component implementation.
- Use simple Shadcn primitives directly; do not add pass-through wrappers.
- Create `Su*` components only when they compose primitives or add meaningful SuperPath-specific behavior, such as a `SuDialog` with shared layout and actions.
- Composed components should centralize relevant accessibility, form behavior, loading states, and consistent test identifiers.
- The default brand/accent color is `#66d3ee`. Other colors must maintain readable contrast and be recorded in the Tailwind theme.
- The UI must treat API identifiers as opaque public strings. It must never depend on database primary-key behavior.

## Backend Conventions

- Django REST Framework owns persistence, PDF processing, validation, and audit state.
- Authentication uses JWT access and refresh tokens.
- Access tokens should be short-lived. Refresh state must be revocable.
- The Next.js server keeps both tokens in `HttpOnly` cookies on its own origin and makes all API calls; the browser never contacts the API.
- The API only accepts refresh tokens as an `HttpOnly`, `SameSite=Strict` cookie, and its cookie-authenticated endpoints check `Origin`.
- JWT claims should remain limited to identity and session metadata; they must not carry financial records or authorization policy.
- Database primary keys stay internal. Public API identifiers are random UUIDs, stored in their own unique column.
- Authorization uses ACL-style roles and object permissions. Endpoints must verify authentication, role or object permission, and member ownership as applicable.
- PDF and statement data are separated into raw, extracted, normalised, and confirmed states.

## API Contract

- Use versioned REST resources.
- `super-path-be/docs/openapi.yaml` is the contract. It is generated from the API's code, and the web app's types are generated from it.
- Public identifier fields are random UUIDs (`uuid`), never primary keys.
- Money is represented as integer cents or fixed-decimal values, not binary floating-point values.
- Responses expose stable field names and import status metadata.
- Mutating operations return sufficient state for UI refresh and audit visibility.

## Security Boundaries

- Secrets remain in environment variables.
- JWT refresh state and audit events are persisted and protected.
- Uploaded PDFs are private and require authenticated, authorized access.
- The UI must handle expired access tokens and refresh failures without exposing raw credentials or primary keys.
