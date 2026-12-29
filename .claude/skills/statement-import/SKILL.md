---
name: statement-import
description: "Implement or debug SuperPath PDF superannuation statement imports. Use for PDF upload, extraction, validation, review/edit, confirmation, import status, audit history, or statement parsing."
argument-hint: "Describe the import feature or failing extraction path"
user-invocable: true
disable-model-invocation: false
---

# Statement Import

## Use This Skill For

- PDF upload and storage boundaries.
- Text and field extraction.
- Extraction confidence and warnings.
- Review and correction screens.
- Atomic confirmation and audit history.
- Import status transitions and retries.

## Required Data Boundary

Keep four representations distinct:

1. Raw extracted text.
2. Extracted field values.
3. Normalised field values.
4. Member-confirmed values.

Do not overwrite confirmed values with a later extraction. Preserve source and audit metadata.

## Procedure

1. Identify the owning Django app, model, API route, and React surface.
2. Define import states and allowed transitions before changing code.
3. Add or update the import record and audit model.
4. Add a parser contract for fund name, period, opening balance, closing balance, contributions, fees, insurance premiums, and transactions.
5. Store extracted values, confidence, and validation warnings separately from confirmed values.
6. Validate file type and size before extraction; validate required fields and account-period consistency before confirmation.
7. Build the review UI around editable confirmed values and visible warnings.
8. Perform confirmation atomically and write an audit event.
9. Add synthetic fixtures and tests for success, ambiguity, validation failure, timeout, and partial extraction.

## Validation Checklist

- Upload is authenticated and storage is not publicly accessible.
- Processing failures do not silently mark an import confirmed.
- Monetary values use cents or fixed decimals.
- Period and opening/closing balance reconciliation are tested.
- A member can retry or discard an incomplete import.
- The original extraction remains available for audit.
