```markdown
# Design for `bank_system.py` Python Module

## Overview

The `bank_system.py` module is a self-contained core banking system, designed for simplicity and robustness. It manages customers, accounts, transactions, and audits, enforcing security and business rules through its methods. The system operates entirely using in-memory storage to ensure easy testing and deployment.

## Primary Class Structure

### 1. `BankSystem`
The main class representing the entire banking system.

#### Methods
- `create_customer(user: str, name: str, role: str) -> str`
  - Creates a new customer.
  - Role: Admin
  - Returns customer ID.
  - **Role**: Admin

- `open_account(user: str, customer_id: str, account_type: str) -> str`
  - Opens a new bank account (checking or savings) for an existing customer and returns the account number.
  - **Role**: Admin

- `deposit(user: str, account_number: str, amount: float, transaction_id: str) -> bool`
  - Deposits a specified amount into an account.
  - Checks idempotency using the transaction key.
  - **Role**: Teller

- `withdraw(user: str, account_number: str, amount: float, transaction_id: str) -> bool`
  - Withdraws a specified amount from an account if funds are sufficient.
  - Checks for negative balance.
  - Uses transaction key for idempotency.
  - **Role**: Teller

- `transfer(user: str, from_account: str, to_account: str, amount: float, transaction_id: str) -> bool`
  - Transfers money between two accounts.
  - Ensures double-entry bookkeeping by debiting one account and crediting the other.
  - Validates sufficient funds and account existence.
  - Applies idempotency with transaction key.
  - **Role**: Teller

- `get_balance(user: str, account_number: str) -> float`
  - Retrieves the current balance of an account.
  - **Role**: Viewer

- `get_transaction_history(user: str, account_number: str) -> List[Dict]`
  - Retrieves the transaction history for a specific account.
  - **Role**: Viewer

- `get_customer_accounts(user: str, customer_id: str) -> List[str]`
  - Lists all accounts associated with a customer.
  - **Role**: Viewer

- `generate_account_statement(user: str, account_number: str) -> str`
  - Generates a summary of transactions and the current balance.
  - **Role**: Viewer

- `log_audit(operation_type: str, user: str, affected_entities: str, result: str)`
  - Logs all changes in account states.
  - Records the operation type, user ID, affected entities, and result.

### 2. `Customer`
Represents a bank customer with basic profile information.

#### Attributes
- `customer_id: str` - Unique identifier for the customer.
- `name: str` - Customer's name.
- `accounts: List[Account]` - A list of all accounts associated with the customer.

### 3. `Account`
Represents a bank account.

#### Attributes
- `account_number: str` - Unique account identifier.
- `account_type: str` - Type of the account (checking or savings).
- `balance: float` - Current balance of the account.
- `transactions: List[Transaction]` - List of all transactions involving this account.

### 4. `Transaction`
Represents a financial transaction.

#### Attributes
- `transaction_id: str` - Unique identifier for the transaction.
- `timestamp: datetime` - Time the transaction occurred.
- `transaction_type: str` - Type of transaction (deposit, withdrawal, transfer).
- `amount: float` - Transaction amount.
- `source_account: Optional[str]` - Source account for the transaction.
- `destination_account: Optional[str]` - Destination account for the transaction.
- `description: str` - Description of the transaction.

### 5. `AuditLog`
Records all state-changing operations.

#### Attributes
- `records: List[Dict]` - A list of audit records.

#### Methods
- `add_record(record: Dict)`
  - Adds a new audit log record with details about the operation.

## Invariants and Business Rules

1. **Role-based Access Control**: Enforced through decorated methods that check user roles before executing operations.
2. **Idempotency**: Ensures operations with a specific transaction ID aren't processed multiple times.
3. **Double-entry Accounting**: Any transfer operation must reflect as a debit in one account and a credit in another.
4. **Prevent Negative Balances**: Withdrawals and balance transfers must check available balances before processing.
5. **Auditability**: All operations that modify system state are logged in detail.

This design covers all stated requirements, and by keeping logic within a single module, it ensures the solution is self-contained and simplifies testing and deployment. Each function and class is structured to meet the required functionalities while maintaining system robustness and security. The in-memory implementation ensures quick access to data and simplifies testing without the need for persistent storage.