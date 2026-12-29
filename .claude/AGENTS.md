# SuperPath Engineering Instructions

## Project Principles

- SuperPath is a synthetic-data portfolio application, not financial advice.
- Keep the implementation accessible, maintainable, and portfolio-ready.
- Always design for extension: SuperPath will keep growing. Before writing code, consider which features are likely to come next and make sure they can be added without rewriting what exists.
- Extend through clear domain boundaries and small, replaceable parts. Do not build features, options, or layers that nothing uses yet.
- Protect statement data and generated document state with validation and auditability.
- Use Australian superannuation terminology consistently: superannuation, member, employer contributions, investment earnings, fees, and insurance premiums.

## Architecture

- UI and backend are separate projects in one repository: `super-path-fe/` and `super-path-be/`. Keep their dependencies, tests and CI workflows independent.
- UI: React, TypeScript, Tailwind CSS, and Shadcn UI primitives.
- Use Shadcn primitives directly for simple controls. Create `Su*` components only when they compose primitives or add meaningful SuperPath-specific behavior, such as `SuDialog`.
- UI default brand/accent color: `#66d3ee` (bright cyan sky-aqua).
- Backend: Django REST Framework with PostgreSQL.
- Backend uses random UUIDs for public-facing resource identifiers; database primary keys remain internal unless a domain ID is explicitly required.
- Backend authentication uses JWT access and refresh tokens with short-lived access tokens and revocable refresh state.
- Backend authorization uses ACL-style roles and object permissions; every view enforces them with `permission_classes`.
- Put permission classes in the app's `permissions.py` and list them after `IsAuthenticated`. Do not repeat the check in services.
- Services that act for a member take the `MemberAccount` that the permission class loaded, and look up other records only through that account, so another member's record is reported as not found.
- Any other caller of a service, such as a command or a new view, must check access first. Test each endpoint signed out, without the permission, and with another member's record.
- API views are DRF `ViewSet` classes, not `APIView`. Use the standard action names (`list`, `retrieve`, `create`, `update`, `destroy`) and `@action` for steps such as `confirm`.
- Create every API URL with `router.register` in the app's `urls.py`, never with `as_view` in a `path`. Use DRF's `SimpleRouter`; do not add custom routers.
- For a resource that has only one instance, such as the member's account, use `@action(detail=False)` instead of `list` or `retrieve`.
- PDF extraction: PyMuPDF or pdfplumber.
- API: versioned REST resources with stable JSON contracts.
- Document processing is asynchronous and must expose import status, validation errors, and audit history.

## Engineering Rules

- Use environment variables for secrets and environment-specific settings.
- Never use real member data or store credentials in source control.
- Never expose database primary keys in API routes, responses, or browser state; use random UUIDs for public resource identifiers.
- Validate every value at API boundaries and again before confirmed statement data is persisted.
- JWTs must not contain sensitive member data or serve as ACL policy by themselves.
- Every privileged operation must verify both JWT authentication and the relevant ACL permission.
- Store monetary values as integer cents or a fixed-decimal representation, never as binary floating-point values.
- Represent extracted values separately from confirmed values until the member approves the import.
- Add tests for success, validation failure, and persistence failure paths.
- Keep migrations reproducible and avoid manual database changes.
- Prefer existing project conventions once a codebase exists; do not introduce a second framework for the same concern.

## Classes and Functions

- For new backend code, consider a class before a plain function, especially in `services/` and `repositories/`.
- Use a class when it holds data or shared context, groups operations on the same subject, or may need another implementation later, such as a second PDF reader or statement parser.
- Return dataclasses from `entities/` instead of `dict[str, Any]` when the result has a fixed shape.
- Pass dependencies and shared context through `__init__`. Do not write a class that only wraps static methods.
- Keep a plain function for a small, stateless helper or a pure calculation.
- Existing function-based modules are valid. Convert one when a change benefits from it, not only for style, and do not mix both styles for the same subject.

## Verification

- Run the smallest relevant backend or frontend test slice after each implementation change.
- Run migrations check and lint/format validation before reporting a feature complete.
- Use synthetic PDFs and synthetic member records for tests.
- Do not claim end-to-end readiness unless the relevant API, UI, and database paths were exercised.
