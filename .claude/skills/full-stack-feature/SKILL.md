---
name: full-stack-feature
description: "Design and implement a SuperPath React TypeScript and Django REST feature end to end. Use for account dashboards, calculators, transaction views, admin screens, API contracts, models, migrations, or cross-stack feature work."
argument-hint: "Describe the feature and target behavior"
user-invocable: true
disable-model-invocation: false
---

# Full-Stack Feature

## Use This Skill For

- Cross-stack feature implementation.
- Django models, migrations, serializers, permissions, and endpoints.
- React routes, pages, state, forms, and accessible components.
- API contract and integration changes.

## Procedure

1. Read the implementation plan and acceptance criteria.
2. Name the user role, explicit outcome, and required ACL permission.
3. Identify the smallest Django resource and React route that satisfy it, keeping changes in the appropriate `super-path-be/` or `super-path-fe/` repository/folder.
4. Design the versioned API contract, validation, UUID identifiers, permissions, and failure states first.
5. Add or update backend models and migrations for persisted behavior.
6. Implement backend serializers, services, and endpoints with focused tests.
7. Add the React data-access and JWT session handling layer plus UI states: loading, empty, success, and failure.
8. Use Shadcn primitives directly for simple controls; add a SuperPath `Su*` component only for composed behavior. Preserve accessible labels, keyboard flows, Tailwind styles, and consistent monetary formatting.
9. Verify the API and UI together with the narrowest relevant test command.
10. Update documentation only when setup or public behavior changes.

## Implementation Boundaries

- Keep business rules in Django services or domain modules, not React.
- Keep React components focused on presentation and interaction.
- Keep UI and backend implementations independent, with API contracts as the integration boundary.
- Do not add an API endpoint without JWT authentication and ownership or ACL checks.
- Do not expose database primary keys to the UI.
- Do not duplicate validation rules without a clear shared contract.
- Prefer one migration at a focused stage over multiple speculative schema changes.

## Verification Checklist

- Backend happy, validation, and authorization tests pass.
- Frontend loading, success, empty, and error states pass.
- Migration check is clean.
- Responsive and keyboard checks cover the main workflow.
- No synthetic production assumptions leak into user-facing copy.
