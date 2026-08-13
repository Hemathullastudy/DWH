```markdown
# Security and Compliance Checklist for bank_system.py

## 1. RBAC Model (Roles/Permissions)
- **Admin**: 
  - Can create customers and open accounts. 
  - Ensure adminID verification and role-checking before these operations.
- **Teller**: 
  - Can perform deposits, withdrawals, and transfers. 
  - TellerID and user role should be verified and checked.
- **Viewer**: 
  - Can only view balances, transaction history, and generate account statements.
  - Verify viewerID and ensure the role is correctly validated before providing access.

## 2. Audit Logging (Append-only)
- Ensure all methods that modify system state include entries in the audit log.
- The audit log should be append-only, tracking:
  - Operation type
  - Timestamp
  - User performing the action
  - Affected account or customer
  - Result of the operation (success/failure)

## 3. Input Validation and Safe Defaults
- Validate all inputs to methods:
  - Ensure `amount` is positive and has appropriate data type checks.
  - Validate `transaction_key` to avoid duplicates and ensure correct format of `account_number`.
  - Verify `customer_id`, `account_number`, and other identifiers exist in the system before proceeding with operations.
- Ensure safe defaults where feasible (e.g., balance initialized to zero).

## 4. Sensitive Data Handling (Masking, Encryption Hooks)
- Mask sensitive data in logs or outputs, e.g., using partial account number displays.
- Implement hooks for potential future encryption of in-memory storage, preparing for persistence integration.

## 5. Idempotency and Replay Protection for Transfers
- Use `transaction_key` for all deposit, withdrawal, and transfer operations to ensure idempotency.
- Maintain a history of `transaction_keys` to prevent replay attacks.
- Implement a hash or signature mechanism for verifying transaction integrity when `transaction_key` is used.

## 6. Basic Limits (Daily Transfer Caps, Velocity Checks)
- Define and implement a daily transfer cap per account to prevent fraud and excess velocity.
- Create rate-limiting controls on operations to prevent abuse.
- Implement and record daily transfer limits and reset them periodically (e.g., daily).

## 7. Errors Without Leaking Secrets
- Provide generic but informative error messages that do not expose stack traces or sensitive information.
- Implement try-except blocks around code sections to catch and log errors adequately without exposing internal state logic.
- Ensure that audit logs on failures do not log sensitive data like exception details or user-specific credentials.

```

This checklist ensures we address the critical components of security within our banking system while staying focused on the constraints of operating within a single module environment. By following these recommendations, the system will maintain robust security controls, a compliant audit log, and practical user role-based access.