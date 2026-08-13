import uuid
from datetime import datetime
from typing import List, Dict, Optional

class AccessDeniedError(Exception):
    pass

class InsufficientFundsError(Exception):
    pass

class AccountDoesNotExistError(Exception):
    pass

class NegativeAmountError(Exception):
    pass

class DuplicateTransactionError(Exception):
    pass

class Customer:
    def __init__(self, customer_id: str, name: str):
        self.customer_id = customer_id
        self.name = name
        self.accounts = []

class Account:
    def __init__(self, account_number: str, account_type: str):
        self.account_number = account_number
        self.account_type = account_type
        self.balance = 0.0
        self.transactions = []

class Transaction:
    def __init__(self, transaction_id: str, timestamp: datetime, transaction_type: str,
                 amount: float, source_account: Optional[str], destination_account: Optional[str], description: str):
        self.transaction_id = transaction_id
        self.timestamp = timestamp
        self.transaction_type = transaction_type
        self.amount = amount
        self.source_account = source_account
        self.destination_account = destination_account
        self.description = description

class AuditLog:
    def __init__(self):
        self.records = []

    def add_record(self, record: Dict):
        self.records.append(record)

class BankSystem:
    def __init__(self):
        self.customers = {}
        self.accounts = {}
        self.audit_log = AuditLog()
        self.processed_transactions = set()

    def _check_role(self, user_role: str, required_role: str):
        if user_role != required_role:
            raise AccessDeniedError(f"User role {user_role} does not have access to perform this operation.")

    def _validate_account(self, account_number: str):
        if account_number not in self.accounts:
            raise AccountDoesNotExistError(f"Account {account_number} does not exist.")

    def create_customer(self, user: str, role: str, name: str) -> str:
        self._check_role(role, 'Admin')
        customer_id = str(uuid.uuid4())
        self.customers[customer_id] = Customer(customer_id, name)
        self.audit_log.add_record({'operation_type': 'create_customer', 'user': user,
                                   'affected_entities': customer_id, 'timestamp': datetime.now(),
                                   'result': 'success'})
        return customer_id

    def open_account(self, user: str, role: str, customer_id: str, account_type: str) -> str:
        self._check_role(role, 'Admin')
        assert account_type in ['checking', 'savings'], "Invalid account type"
        account_number = str(uuid.uuid4())
        account = Account(account_number, account_type)
        self.accounts[account_number] = account
        self.customers[customer_id].accounts.append(account)
        self.audit_log.add_record({'operation_type': 'open_account', 'user': user,
                                   'affected_entities': account_number, 'timestamp': datetime.now(),
                                   'result': 'success'})
        return account_number

    def deposit(self, user: str, role: str, account_number: str, amount: float, transaction_id: str) -> bool:
        self._check_role(role, 'Teller')
        self._validate_account(account_number)
        if amount <= 0:
            raise NegativeAmountError(f"Deposit amount must be positive. Provided: {amount}")
        if transaction_id in self.processed_transactions:
            raise DuplicateTransactionError(f"Transaction ID {transaction_id} has already been processed.")

        account = self.accounts[account_number]
        account.balance += amount
        transaction = Transaction(transaction_id, datetime.now(), 'deposit', amount,
                                  None, account_number, f'Deposit of {amount}')
        account.transactions.append(transaction)
        self.processed_transactions.add(transaction_id)
        self.audit_log.add_record({'operation_type': 'deposit', 'user': user,
                                   'affected_entities': account_number, 'timestamp': datetime.now(),
                                   'result': 'success'})
        return True

    def withdraw(self, user: str, role: str, account_number: str, amount: float, transaction_id: str) -> bool:
        self._check_role(role, 'Teller')
        self._validate_account(account_number)
        if amount <= 0:
            raise NegativeAmountError(f"Withdrawal amount must be positive. Provided: {amount}")
        if transaction_id in self.processed_transactions:
            raise DuplicateTransactionError(f"Transaction ID {transaction_id} has already been processed.")

        account = self.accounts[account_number]
        if account.balance < amount:
            self.audit_log.add_record({'operation_type': 'withdraw', 'user': user,
                                       'affected_entities': account_number, 'timestamp': datetime.now(),
                                       'result': 'failure'})
            raise InsufficientFundsError("Insufficient funds for withdrawal.")

        account.balance -= amount
        transaction = Transaction(transaction_id, datetime.now(), 'withdrawal', amount,
                                  account_number, None, f'Withdrawal of {amount}')
        account.transactions.append(transaction)
        self.processed_transactions.add(transaction_id)
        self.audit_log.add_record({'operation_type': 'withdraw', 'user': user,
                                   'affected_entities': account_number, 'timestamp': datetime.now(),
                                   'result': 'success'})
        return True

    def transfer(self, user: str, role: str, from_account: str, to_account: str, amount: float, transaction_id: str) -> bool:
        self._check_role(role, 'Teller')
        self._validate_account(from_account)
        self._validate_account(to_account)
        if amount <= 0:
            raise NegativeAmountError(f"Transfer amount must be positive. Provided: {amount}")
        if transaction_id in self.processed_transactions:
            raise DuplicateTransactionError(f"Transaction ID {transaction_id} has already been processed.")

        from_acct = self.accounts[from_account]
        to_acct = self.accounts[to_account]

        if from_acct.balance < amount:
            self.audit_log.add_record({'operation_type': 'transfer', 'user': user,
                                       'affected_entities': f'{from_account}->{to_account}',
                                       'timestamp': datetime.now(), 'result': 'failure'})
            raise InsufficientFundsError("Insufficient funds for transfer.")

        from_acct.balance -= amount
        to_acct.balance += amount
        transaction = Transaction(transaction_id, datetime.now(), 'transfer', amount,
                                  from_account, to_account, f'Transfer of {amount} from {from_account} to {to_account}')
        from_acct.transactions.append(transaction)
        to_acct.transactions.append(transaction)
        self.processed_transactions.add(transaction_id)

        self.audit_log.add_record({'operation_type': 'transfer', 'user': user,
                                   'affected_entities': f'{from_account}->{to_account}',
                                   'timestamp': datetime.now(), 'result': 'success'})
        return True

    def get_balance(self, user: str, role: str, account_number: str) -> float:
        self._check_role(role, 'Viewer')
        self._validate_account(account_number)
        account = self.accounts[account_number]
        return account.balance

    def get_transaction_history(self, user: str, role: str, account_number: str) -> List[Dict]:
        self._check_role(role, 'Viewer')
        self._validate_account(account_number)
        account = self.accounts[account_number]
        return [{'transaction_id': t.transaction_id, 'timestamp': t.timestamp, 'type': t.transaction_type,
                 'amount': t.amount, 'source_account': t.source_account, 'destination_account': t.destination_account,
                 'description': t.description} for t in account.transactions]

    def get_customer_accounts(self, user: str, role: str, customer_id: str) -> List[str]:
        self._check_role(role, 'Viewer')
        if customer_id not in self.customers:
            raise ValueError(f"Customer ID {customer_id} does not exist.")
        customer = self.customers[customer_id]
        return [account.account_number for account in customer.accounts]

    def generate_account_statement(self, user: str, role: str, account_number: str) -> str:
        self._check_role(role, 'Viewer')
        self._validate_account(account_number)
        account = self.accounts[account_number]
        statement = f'Account Statement for {account_number}\n'
        statement += f'Account Type: {account.account_type}\n'
        statement += f'Current Balance: {account.balance}\n'
        statement += 'Transactions:\n'
        for t in account.transactions:
            statement += f'{t.timestamp} | {t.transaction_type} | {t.amount} | {t.source_account or ""} -> {t.destination_account or ""} | {t.description}\n'
        return statement

# Example usage
bs = BankSystem()
admin_id = "admin"
teller_id = "teller"
viewer_id = "viewer"

try:
    # Admin creates a customer
    cid = bs.create_customer(admin_id, "Admin", "John Doe")

    # Admin opens an account for the customer
    acc_num = bs.open_account(admin_id, "Admin", cid, "checking")

    # Teller deposits money
    bs.deposit(teller_id, "Teller", acc_num, 100.0, "txn-1001")

    # Teller withdraws money
    bs.withdraw(teller_id, "Teller", acc_num, 50.0, "txn-1002")

    # Try to view balance as a Viewer
    balance = bs.get_balance(viewer_id, "Viewer", acc_num)
    print(f"Balance: {balance}")
except Exception as e:
    print(e)