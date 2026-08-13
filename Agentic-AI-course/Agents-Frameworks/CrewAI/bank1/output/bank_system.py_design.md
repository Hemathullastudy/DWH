```markdown
# bank_system.py Module Design

## Overview
The `bank_system.py` module provides a simple core banking system suitable for a digital banking platform. The module uses in-memory storage to remain self-contained and includes the necessary classes, methods, and functionality to fulfill all specified requirements. The module is designed with security, determinism, idempotency, auditability, and testability in mind.

## Classes and Methods

### Class: `BankSystem`
This is the primary class that manages customers, accounts, and transactions.

#### Attributes:
- `customers`: A dictionary storing customer information with customer IDs as keys.
- `accounts`: A dictionary storing account information with account numbers as keys.
- `transactions`: A list of all transaction records.
- `audit_log`: A list of all audit log entries.
- `transaction_id_counter`: A counter for generating unique transaction IDs.
- `account_number_counter`: A counter for generating unique account numbers.

#### Methods:

- `__init__(self)`
  - Initializes the in-memory storage and counters.

- `create_customer(self, admin_id: str, user_role: str, customer_info: dict) -> str`
  - Creates a new customer. Only accessible by Admins.
  - **Parameters**: 
    - `admin_id`: ID of the admin performing the action.
    - `user_role`: Role of the user performing the action.
    - `customer_info`: Dictionary containing the customer's basic profile information.
  - **Returns**: Customer ID
  - **Audit Log Entry**: Records the operation, timestamp, user, affected customer, and result.
  
- `open_account(self, admin_id: str, user_role: str, customer_id: str, account_type: str) -> str`
  - Opens a new account for a customer. Account types can be "checking" or "savings". Only accessible by Admins.
  - **Parameters**:
    - `admin_id`: ID of the admin performing the action.
    - `user_role`: Role of the user performing the action.
    - `customer_id`: ID of the customer.
    - `account_type`: Type of account to be opened.
  - **Returns**: Account number
  - **Audit Log Entry**: Records the operation, timestamp, user, affected account, and result.

- `deposit(self, teller_id: str, user_role: str, account_number: str, amount: float, transaction_key: str) -> bool`
  - Deposits an amount into an account. Only accessible by Tellers.
  - **Parameters**:
    - `teller_id`: ID of the teller performing the action.
    - `user_role`: Role of the user performing the action.
    - `account_number`: The account number for the deposit.
    - `amount`: The amount to be deposited.
    - `transaction_key`: Unique key to ensure idempotency.
  - **Returns**: Success of the operation
  - **Transaction Record**: Creates a transaction entry with type `deposit`.
  - **Audit Log Entry**: Records the operation, timestamp, user, affected account, and result.

- `withdraw(self, teller_id: str, user_role: str, account_number: str, amount: float, transaction_key: str) -> bool`
  - Withdraws an amount from an account, ensuring no negative balance occurs. Only accessible by Tellers.
  - **Parameters**:
    - `teller_id`: ID of the teller performing the action.
    - `user_role`: Role of the user performing the action.
    - `account_number`: The account number for the withdrawal.
    - `amount`: The amount to be withdrawn.
    - `transaction_key`: Unique key to ensure idempotency.
  - **Returns**: Success of the operation
  - **Transaction Record**: Creates a transaction entry with type `withdrawal`.
  - **Audit Log Entry**: Records the operation, timestamp, user, affected account, and result.
  
- `transfer(self, teller_id: str, user_role: str, from_account: str, to_account: str, amount: float, transaction_key: str) -> bool`
  - Transfers an amount between two accounts, ensuring the source has sufficient funds and both accounts exist. Only accessible by Tellers.
  - **Parameters**:
    - `teller_id`: ID of the teller performing the action.
    - `user_role`: Role of the user performing the action.
    - `from_account`: Source account for the transfer.
    - `to_account`: Destination account for the transfer.
    - `amount`: The amount to be transferred.
    - `transaction_key`: Unique key to ensure idempotency.
  - **Returns**: Success of the operation
  - **Transaction Records**: Creates two transaction entries, one for debiting and one for crediting, following double-entry principles.
  - **Audit Log Entry**: Records the operation, timestamp, user, affected accounts, and result.

- `get_account_balance(self, viewer_id: str, user_role: str, account_number: str) -> float`
  - Retrieves the current balance of an account. Accessible by any role with viewer privilege.
  - **Parameters**:
    - `viewer_id`: ID of the viewer performing the action.
    - `user_role`: Role of the user performing the action.
    - `account_number`: The account number to check.
  - **Returns**: Current account balance

- `get_transaction_history(self, viewer_id: str, user_role: str, account_number: str) -> list`
  - Retrieves the transaction history for a given account. Accessible by any role with viewer privilege.
  - **Parameters**:
    - `viewer_id`: ID of the viewer performing the action.
    - `user_role`: Role of the user performing the action.
    - `account_number`: The account number to retrieve history from.
  - **Returns**: A list of transactions
  
- `get_customer_accounts(self, viewer_id: str, user_role: str, customer_id: str) -> list`
  - Retrieves all accounts associated with a customer. Accessible by any role with viewer privilege.
  - **Parameters**:
    - `viewer_id`: ID of the viewer performing the action.
    - `user_role`: Role of the user performing the action.
    - `customer_id`: The customer ID to retrieve accounts for.
  - **Returns**: A list of account numbers

- `generate_account_statement(self, viewer_id: str, user_role: str, account_number: str) -> dict`
  - Generates a statement including the balance and summary of transactions for an account. Accessible by any role with viewer privilege.
  - **Parameters**:
    - `viewer_id`: ID of the viewer performing the action.
    - `user_role`: Role of the user performing the action.
    - `account_number`: The account number for which to generate a statement.
  - **Returns**: A dictionary containing the account balance and transaction summary.

## Data Models

### Customer
- `customer_id`: Unique identifier for the customer
- `profile_info`: Dictionary holding customer’s profile information

### Account
- `account_number`: Unique identifier for the account
- `customer_id`: ID of the owner customer
- `account_type`: Type of the account (checking or savings)
- `balance`: Current balance in the account

### Transaction
- `transaction_id`: Unique identifier for the transaction
- `timestamp`: Time when the transaction occurred
- `transaction_type`: Type of transaction (deposit, withdrawal, transfer)
- `amount`: Amount involved in the transaction
- `source_account`: Account debited (None for deposits)
- `destination_account`: Account credited (None for withdrawals)
- `description`: Description or note for the transaction

### Audit Log Entry
- `operation_type`: Type of operation performed
- `timestamp`: Time when the operation occurred
- `user_id`: ID of the user performing the action
- `affected_account_or_customer`: Account number or customer ID affected by the action
- `result`: Result of the operation (success or failure)

## Conclusion
The `bank_system.py` module is designed to provide a robust, secure, and testable core banking solution adhering to fundamental banking principles and specified requirements. It enables flexible interaction through well-defined APIs while maintaining comprehensive audit trails and preserving idempotency to prevent duplicate transactions.
```

This design document outlines the classes, methods, data models, and logic necessary to implement the banking system in a single Python module. The design supports various roles and ensures critical banking constraints, such as preventing overdrafts and enforcing double-entry accounting practices. It can be easily extended with additional features or integrated with UI components or automated tests for further validation and user interaction.