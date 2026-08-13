```markdown
# Security Checklist and Recommended Controls for `bank_system.py`

## Role-Based Access Control (RBAC)
- **Implementation**: Ensure role verification is enforced at the entry point of each method. For example, use decorators or inline checks to verify if the user has the appropriate role before proceeding.
  - `create_customer`, `open_account` → Admin only
  - `deposit`, `withdraw`, `transfer` → Teller only
  - `get_balance`, `get_transaction_history`, `get_customer_accounts`, `generate_account_statement` → Viewer only
- **Recommended Control**: Implement a decorator that checks permissions before method execution. Ensure there are tests for each method that verify access is denied if the role does not match.

## Audit Logging (Append-Only)
- **Implementation**: Every method that alters the state (`create_customer`, `open_account`, `deposit`, `withdraw`, and `transfer`) should invoke `log_audit`.
- **Audit Log Content**: Operation type, user ID, affected account/customer, timestamp, and result (success/failure).
- **Recommended Control**: Implement the `AuditLog.add_record` as an append-only structure by using in-memory data structures that do not allow modification after insertion. Use unit tests to ensure `add_record` accurately records each operation.

## Input Validation and Safe Defaults
- **Implementation**: Validate all inputs using consistent input validation checks.
  - Enforce type checks for all inputs (e.g., ensure `amount` is a positive `float`, `account_type` is either 'checking' or 'savings').
  - Validate account existence and sufficient funds for operations like withdrawal and transfer.
- **Recommended Control**: Implement utility functions for validation and call them at the start of each method. Add unit tests to cover edge cases and invalid inputs.

## Sensitive Data Handling
- **Implementation**: Although the module uses in-memory storage, simulate masking and encryption hooks for sensitive data like account numbers and transaction details.
- **Recommended Control**: Create utility functions that could hook into a real encryption library for data protection and ensure these are easily replaceable for production systems.

## Idempotency and Replay Protection
- **Implementation**: Validate the `transaction_id` of each operation (`deposit`, `withdraw`, `transfer`) to ensure the operation is only processed once.
- **Recommended Control**: Maintain a set of processed transaction IDs and compare each incoming transaction against it. Design the system to ignore or log duplicate transaction IDs, verifying this with specific tests for each method.

## Basic Transaction Limits and Velocity Checks
- **Implementation**: Enforce daily transfer caps and velocity checks (e.g., number of transactions per minute/hour).
- **Recommended Control**: Track transaction counts and amounts per account within the `Transaction` class. Implement checks at the start of financial operations and test these with scenarios for frequent transactions or transactions exceeding limits.

## Error Handling without Leaking Secrets
- **Implementation**: Use generic error messages that do not expose internal states or sensitive system details.
- **Recommended Control**: Ensure all exceptions and errors return non-technical descriptions suitable for end-users, logging the technical details at a detailed logging level not exposed to users.

By implementing these controls, the `bank_system.py` will address critical security and compliance needs while maintaining robust functionality and secure operations within the in-memory, self-contained module constraints.
```