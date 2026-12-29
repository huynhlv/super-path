# SuperPath Implementation Plan

## Outcome

Build a portfolio-quality full-stack superannuation member platform where a member can review their account, import a statement PDF, correct extracted values, confirm the import, and explore projected retirement savings.

## Phase 0: Foundation

Create the development baseline before feature work:

- Set up `super-path-fe/` and `super-path-be/` as independent projects in one repository. Structure the frontend as a pnpm-workspaces monorepo with `apps/web` and `packages/ui`.
- Configure Shadcn UI and Tailwind CSS in `super-path-fe/packages/ui`; use direct primitive imports for simple controls and reserve `Su*` components for composed behavior. Keep the member application in `super-path-fe/apps/web` with `#66d3ee` as the default accent.
- Configure PostgreSQL and Docker Compose for local development.
- Configure JWT access/refresh authentication, UUID public identifiers, and ACL permissions in `super-path-be/`.
- Add environment configuration, formatting, linting, and test runners independently in both projects.
- Establish CI for backend and frontend checks.
- Create the initial data model and seed synthetic member data.

Exit criteria:

- Both applications start through documented local commands from their own folders.
- The frontend workspace app imports and builds shared UI components from `packages/ui`.
- UI and backend projects have independent dependency and CI configuration.
- Database migrations run cleanly.
- UUID identifier and JWT/ACL integration tests pass.
- CI can execute a placeholder or real smoke test.

## Phase 1: Member Account MVP

Implement:

- Member authentication.
- Account balance and account summary.
- Contributions, earnings, fees, and insurance views.
- Filterable transaction history.
- Responsive member dashboard.

Exit criteria:

- A member can sign in and navigate the complete account view.
- Balances and transactions are covered by API and UI tests.

## Phase 2: Statement Import Intelligence

Implement:

- Authenticated PDF upload.
- Import record and processing status model.
- PDF text extraction and field extraction.
- Confidence and warning metadata.
- Review and correction interface.
- Confirmation transaction that persists reviewed statement data.
- Audit history for import and confirmation events.

Exit criteria:

- A synthetic PDF can move from upload to confirmed import.
- Invalid or ambiguous data is visible and cannot be silently confirmed.
- Failure states are retryable or clearly recoverable.

## Phase 3: Retirement Calculator

Implement:

- Salary and contribution assumptions.
- Investment return assumptions.
- Retirement age and existing balance inputs.
- Scenario comparison.
- Clear assumptions and formula explanation.

Exit criteria:

- Calculations are deterministic and unit tested.
- The UI presents scenario differences clearly.
- The interface includes a synthetic-data and not-financial-advice notice.

## Phase 4: Administrative Dashboard

Implement:

- Document and import status list.
- Processing history and audit records.
- Failed and incomplete import views.
- Basic member-safe access controls.

Exit criteria:

- Administrators can diagnose import failures.
- Member data and restricted audit actions are protected by role checks.

## Phase 5: Portfolio Hardening

- Add representative test fixtures and PDFs.
- Document architecture and data flow.
- Add API examples and screenshots.
- Complete accessibility and responsive checks.
- Produce concise demo scripts and known limitations.

## Delivery Sequence

1. Foundation
2. Member Account MVP
3. Statement Import Intelligence
4. Retirement Calculator
5. Administrative Dashboard
6. Portfolio Hardening

Statement import remains the highest-risk feature and should receive a dedicated model, extraction contract, review workflow, and focused test suite before later UI expansion.
