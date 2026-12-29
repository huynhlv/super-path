# SuperPath MVP Acceptance Criteria

## Member Dashboard

- The dashboard shows a current balance and opening/closing statement context.
- It separates employer contributions, investment earnings, fees, insurance, and transactions.
- Loading, empty, and API failure states are visible and recoverable.
- All monetary values are presented from a common formatting function.

## Statement Import

- Supported PDF uploads reject files above the configured size/type limits.
- Each upload creates a persisted import record with a stable identifier.
- Processing states include queued, processing, review required, confirmed, and failed.
- Extraction exposes raw values, normalised values, confidence, and warnings.
- Review allows correction of fund, period, balances, contributions, fees, premiums, and transactions.
- Confirmation is atomic and preserves the original extracted state.
- The user can retry a failed import or discard an incomplete import.

## Calculator

- Required inputs are labelled and validated.
- The projection uses tested formula or calculation modules.
- The UI explains assumptions and rounding.
- A disclaimer states that values are estimates and not financial advice.

## Security and Quality

- Member resources require JWT authentication and enforce ownership or ACL permissions.
- Public API resource identifiers use random UUIDs rather than database primary keys.
- Refresh-token revocation and access-token expiry behavior are tested.
- Uploaded PDFs are not publicly accessible.
- Secrets and personal values are absent from logs and source control.
- Backend and frontend test suites cover critical happy and error paths.
- Accessibility checks cover keyboard navigation and form feedback.
- Simple Shadcn primitives are used directly; `Su*` components are reserved for composed SuperPath behavior.
- The UI uses `#66d3ee` as the default brand/accent color with accessible contrast.

## Documentation

- README includes setup, test, architecture, and demo instructions.
- API contracts are documented as they stabilize.
- The repository includes synthetic fixtures and a safe demo seed.
