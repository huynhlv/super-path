---
name: portfolio-verification
description: "Run a SuperPath release or portfolio quality review. Use before demos, pull requests, deployments, or when checking accessibility, security, tests, documentation, synthetic data, Docker, CI, or known limitations."
argument-hint: "Describe the release scope or demo to verify"
user-invocable: true
disable-model-invocation: false
---

# Portfolio Verification

## Use This Skill For

- Pre-demo readiness checks.
- Pull request verification.
- Security and synthetic-data review.
- Responsive and accessibility checks.
- CI, Docker, migration, and documentation validation.

## Procedure

1. Confirm the exact scope and identify changed backend, frontend, database, and infrastructure files.
2. Run the smallest relevant tests first, then broaden to full suites only if the scope warrants it.
3. Run formatting, linting, migration checks, build checks, and Docker validation as available.
4. Exercise the primary member workflow with synthetic records.
5. Exercise upload success and at least one extraction or validation failure.
6. Check authentication, ownership, public-file access, secret handling, and logs.
7. Check desktop and mobile layouts, keyboard navigation, labels, and form feedback.
8. Verify README setup commands, API documentation, demo seed, and known limitations.
9. Report findings by severity with file and line references when code is involved.

## Release Checklist

- Critical tests and the demo workflow pass.
- Database migrations are reversible or documented.
- No real or personally identifying data is included.
- Uploaded documents are not publicly accessible.
- Secrets and credentials are not in logs or source control.
- The UI communicates that values are synthetic or estimated and not financial advice.
- Setup and verification commands are reproducible from the README.
