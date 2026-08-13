```markdown
# bank_system.py

## Overview
This Python module implements a core banking system designed to provide basic functionalities for managing customers and accounts in a digital banking platform. It includes role-based access control, transaction handling, and auditing capabilities, all implemented with in-memory storage for simplicity and testability.

## Classes and Functions

### Class: `BankSystem`

#### Data Models
- `Customer`: Represents a bank customer with profile information.
- `Account`: Represents a bank account with a unique account number and balance.
- `Transaction`: Represents a transaction between accounts.
- `AuditLog`: Represents an audit trail for state-changing operations.
- `User`: Represents a system user with role-based permissions (Admin, Teller, Viewer).

#### Main Attributes
- `customers`: Dictionary storing `Customer` objects keyed by customer ID.
- `accounts`: Dictionary storing `Account` objects keyed by account number.
- `transactions`: List of all `Transaction` objects for complete transaction history.
- `audit_logs`: List of all `AuditLog` objects for audit purposes.
- `users`: Dictionary storing `User` objects keyed by user ID.

#### Initialization
```python
def __init__(self):
    """Initialize the bank system with empty storage structures."""
    pass
```

### Customer Management
```python
def create_customer(self, admin_user_id, customer_name, initial_profile_info):
    """Allows an admin to create a new customer with profile information.
    
    admin_user_id: ID of the admin performing the operation
    customer_name: name of the customer
    initial_profile_info: dictionary containing profile information
    """
    pass

def get_customer_accounts(self, user_id, customer_id):
    """Retrieve accounts associated with a customer.
    
    user_id: ID of the user making the request
    customer_id: ID of the customer
    """
    pass
```

### Account Management
```python
def open_account(self, admin_user_id, customer_id, account_type):
    """Allows an admin to open a new account for a customer.
    
    admin_user_id: ID of the admin performing the operation
    customer_id: ID of the customer
    account_type: 'checking' or 'savings'
    """
    pass

def get_account_balance(self, user_id, account_number):
    """Retrieve the balance of a specified account.
    
    user_id: ID of the user making the request
    account_number: number of the account
    """
    pass
```

### Transaction Management
```python
def deposit(self, teller_user_id, account_number, amount, transaction_key):
    """Allows a teller to deposit money into an account, ensuring idempotency.
    
    teller_user_id: ID of the teller performing the operation
    account_number: number of the account
    amount: amount to deposit
    transaction_key: unique key to prevent duplicate processing
    """
    pass

def withdraw(self, teller_user_id, account_number, amount, transaction_key):
    """Allows a teller to withdraw money from an account, ensuring no negative balance.
    
    teller_user_id: ID of the teller performing the operation
    account_number: number of the account
    amount: amount to withdraw
    transaction_key: unique key to prevent duplicate processing
    """
    pass

def transfer(self, teller_user_id, from_account, to_account, amount, transaction_key):
    """Allows a teller to transfer funds between accounts following double-entry principles.
    
    teller_user_id: ID of the teller performing the operation
    from_account: source account number
    to_account: destination account number
    amount: amount to transfer
    transaction_key: unique key to prevent duplicate processing
    """
    pass

def get_transaction_history(self, user_id, account_number):
    """Retrieve transaction history for an account.
    
    user_id: ID of the user making the request
    account_number: number of the account
    """
    pass
```

### Audit and Logging
```python
def generate_account_statement(self, user_id, account_number):
    """Generate a statement summarizing transactions and the current balance.
    
    user_id: ID of the user making the request
    account_number: number of the account
    """
    pass

def log_audit(self, operation_type, timestamp, user_id, affected_entity, result):
    """Logs an audit entry for state-changing operations.
    
    operation_type: type of operation
    timestamp: time of the operation
    user_id: ID of user performing the operation
    affected_entity: affected account or customer
    result: success or failure
    """
    pass
```

### Access Control
```python
def check_permissions(self, user_id, action):
    """Check if a user has permissions to perform an action based on their role.
    
    user_id: ID of the user attempting the action
    action: action attempting to be performed
    """
    pass
```

## Design Considerations
- **Security-by-default**: Enforce role-based access control (RBAC) and data integrity checks.
- **Deterministic Behavior**: Operations should always yield predictable, repeatable outcomes.
- **Idempotency**: Prevent duplicate processing of transactions with a unique key.
- **Auditability**: Maintain an audit log with sufficient detail for tracking changes.
- **Testability**: In-memory storage for testing without external dependencies.
```