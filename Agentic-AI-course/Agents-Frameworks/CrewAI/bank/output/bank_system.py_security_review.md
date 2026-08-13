```markdown
# Security & Compliance Checklist for Core Banking System

This checklist provides a comprehensive security and compliance framework for the core banking system implemented in the `bank_system.py` module, ensuring secure operations, compliance with requirements, and overall system integrity.

## 1. Role-Based Access Control (RBAC)
- **User Roles**: Ensure there are three distinct roles - Admin, Teller, and Viewer:
  - Admin: Can create customers and accounts.
  - Teller: Can perform deposits, withdrawals, and transfers.
  - Viewer: Can only view balances and transaction history.
- **Permissions Checks**: Implement `check_permissions(user_id, action)` to verify user rights before operations.
- **Secure Role Assignment**: Limit role assignment actions to have admin oversight.

## 2. Audit Logging (Append-Only)
- **Comprehensive Audit Logs**: Implement `log_audit(operation_type, timestamp, user_id, affected_entity, result)` to record:
  - Operation type (create, deposit, etc.)
  - Timestamp of operation
  - User performing the action
  - Affected account/customer
  - Operation result (success/failure)
- **Immutable Logs**: Ensure logs are append-only and prevent alteration or deletion.
- **Review and Monitoring**: Regularly review audit logs for suspicious activities.

## 3. Input Validation and Safe Defaults
- **Input Sanitization**: Validate all user inputs for expected data types and constraints:
  - Ensure amounts are positive numbers.
  - Verify account numbers and customer IDs are valid.
- **Data Defaults**: Initialize all lists and dictionaries (customers, accounts, transactions, audit_logs) on startup.
- **Safe Error Handling**: Gracefully handle errors without revealing sensitive details.

## 4. Sensitive Data Handling
- **Minimal Data Exposure**: Mask or hash sensitive customer information when not in use.
- **Encryption Hooks**: Implement placeholders for encrypting sensitive data for future enhancements.

## 5. Idempotency and Replay Protection
- **Unique Transaction Keys**: Use unique `transaction_key` for deposits, withdrawals, and transfers to prevent duplicate processing.
- **Transaction Integrity**: Implement a check to ensure no transaction replays with old keys.
- **Duplicate Checks**: Compare current transactions against recorded transaction keys in `transactions` list.

## 6. Basic Limits and Velocity Checks
- **Withdrawal and Transfer Limits**: Implement checks to prevent negative balances.
- **Daily Transfer Caps**: Set a configurable limit for total daily transfers per account.
- **Velocity Checks**: Monitor the frequency of transactions in a given period to detect potential fraud.

## 7. Errors Without Leaking Secrets
- **Generic Error Messages**: Return generic messages for operations (e.g., "Operation unsuccessful" rather than revealing account existence).
- **Detailed Debug Logs**: Store detailed error descriptions only in protected debug logs.

## Implementation Notes
- Implement the above controls within a single Python module (`bank_system.py`) with in-memory storage.
- Enable exhaustive testing without requiring external databases or services.
- Ensure codebase modularity for future enhancements (like external storage integration).

---

This checklist serves as a foundation for securing a basic banking system, leveraging pragmatic security practices to ensure a balance between security, compliance, and functionality.
```