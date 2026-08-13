import datetime
from collections import defaultdict
from uuid import uuid4

class BankSystem:
    class Customer:
        def __init__(self, customer_id, name, profile_info):
            self.customer_id = customer_id
            self.name = name
            self.profile_info = profile_info

    class Account:
        def __init__(self, customer_id, account_type):
            self.account_number = str(uuid4())
            self.customer_id = customer_id
            self.account_type = account_type
            self.balance = 0.0

    class Transaction:
        def __init__(self, transaction_id, timestamp, transaction_type, amount, source_account, destination_account, description):
            self.transaction_id = transaction_id
            self.timestamp = timestamp
            self.transaction_type = transaction_type
            self.amount = amount
            self.source_account = source_account
            self.destination_account = destination_account
            self.description = description

    class AuditLog:
        def __init__(self, operation_type, timestamp, user_id, affected_entity, result):
            self.operation_type = operation_type
            self.timestamp = timestamp
            self.user_id = user_id
            self.affected_entity = affected_entity
            self.result = result

    class User:
        def __init__(self, user_id, role):
            self.user_id = user_id
            self.role = role

    def __init__(self):
        self.customers = {}
        self.accounts = {}
        self.transactions = []
        self.audit_logs = []
        self.users = {}

    def create_customer(self, admin_user_id, customer_name, initial_profile_info):
        if not self.check_permissions(admin_user_id, 'create_customer'):
            return 'Permission Denied'
        customer_id = str(uuid4())
        new_customer = self.Customer(customer_id, customer_name, initial_profile_info)
        self.customers[customer_id] = new_customer
        self.log_audit('create_customer', datetime.datetime.now(), admin_user_id, customer_id, 'success')
        return customer_id

    def open_account(self, admin_user_id, customer_id, account_type):
        if not self.check_permissions(admin_user_id, 'open_account'):
            return 'Permission Denied'
        if customer_id not in self.customers:
            self.log_audit('open_account', datetime.datetime.now(), admin_user_id, customer_id, 'failure')
            return 'Customer does not exist'
        new_account = self.Account(customer_id, account_type)
        self.accounts[new_account.account_number] = new_account
        self.log_audit('open_account', datetime.datetime.now(), admin_user_id, new_account.account_number, 'success')
        return new_account.account_number

    def deposit(self, teller_user_id, account_number, amount, transaction_key):
        if not self.check_permissions(teller_user_id, 'deposit'):
            return 'Permission Denied'
        if amount <= 0:
            return 'Invalid amount'
        account = self.accounts.get(account_number)
        if not account:
            self.log_audit('deposit', datetime.datetime.now(), teller_user_id, account_number, 'failure')
            return 'Account does not exist'
        # Check idempotency
        for txn in self.transactions:
            if txn.transaction_id == transaction_key:
                return 'Duplicate transaction'
        transaction_id = transaction_key
        account.balance += amount
        transaction = self.Transaction(transaction_id, datetime.datetime.now(), 'deposit', amount, None, account_number, 'Deposit to account')
        self.transactions.append(transaction)
        self.log_audit('deposit', datetime.datetime.now(), teller_user_id, account_number, 'success')
        return transaction_id

    def withdraw(self, teller_user_id, account_number, amount, transaction_key):
        if not self.check_permissions(teller_user_id, 'withdraw'):
            return 'Permission Denied'
        if amount <= 0:
            return 'Invalid amount'
        account = self.accounts.get(account_number)
        if not account:
            self.log_audit('withdraw', datetime.datetime.now(), teller_user_id, account_number, 'failure')
            return 'Account does not exist'
        if account.balance < amount:
            self.log_audit('withdraw', datetime.datetime.now(), teller_user_id, account_number, 'failure')
            return 'Insufficient funds'
        # Check idempotency
        for txn in self.transactions:
            if txn.transaction_id == transaction_key:
                return 'Duplicate transaction'
        transaction_id = transaction_key
        account.balance -= amount
        transaction = self.Transaction(transaction_id, datetime.datetime.now(), 'withdrawal', amount, account_number, None, 'Withdrawal from account')
        self.transactions.append(transaction)
        self.log_audit('withdraw', datetime.datetime.now(), teller_user_id, account_number, 'success')
        return transaction_id

    def transfer(self, teller_user_id, from_account, to_account, amount, transaction_key):
        if not self.check_permissions(teller_user_id, 'transfer'):
            return 'Permission Denied'
        if amount <= 0:
            return 'Invalid amount'
        from_acc = self.accounts.get(from_account)
        to_acc = self.accounts.get(to_account)
        if not from_acc or not to_acc:
            self.log_audit('transfer', datetime.datetime.now(), teller_user_id, (from_account, to_account), 'failure')
            return 'One or both accounts do not exist'
        if from_acc.balance < amount:
            self.log_audit('transfer', datetime.datetime.now(), teller_user_id, from_account, 'failure')
            return 'Insufficient funds'
        # Check idempotency
        for txn in self.transactions:
            if txn.transaction_id == transaction_key:
                return 'Duplicate transaction'
        transaction_id = transaction_key
        from_acc.balance -= amount
        to_acc.balance += amount
        transaction = self.Transaction(transaction_id, datetime.datetime.now(), 'transfer', amount, from_account, to_account, 'Transfer between accounts')
        self.transactions.append(transaction)
        self.log_audit('transfer', datetime.datetime.now(), teller_user_id, from_account, 'success')
        return transaction_id

    def get_account_balance(self, user_id, account_number):
        if not self.check_permissions(user_id, 'view_balance'):
            return 'Permission Denied'
        account = self.accounts.get(account_number)
        if not account:
            return 'Account does not exist'
        return account.balance

    def get_transaction_history(self, user_id, account_number):
        if not self.check_permissions(user_id, 'view_transaction'):
            return 'Permission Denied'
        account = self.accounts.get(account_number)
        if not account:
            return 'Account does not exist'
        # Gather transaction history for the account
        history = filter(lambda txn: txn.source_account == account_number or txn.destination_account == account_number, self.transactions)
        return list(history)

    def generate_account_statement(self, user_id, account_number):
        if not self.check_permissions(user_id, 'view_statement'):
            return 'Permission Denied'
        account = self.accounts.get(account_number)
        if not account:
            return 'Account does not exist'
        # Compile a summary of the transactions
        history = self.get_transaction_history(user_id, account_number)
        statement = {
            'account_number': account_number,
            'balance': account.balance,
            'transactions': history
        }
        return statement

    def log_audit(self, operation_type, timestamp, user_id, affected_entity, result):
        log_entry = self.AuditLog(operation_type, timestamp, user_id, affected_entity, result)
        self.audit_logs.append(log_entry)

    def check_permissions(self, user_id, action):
        user = self.users.get(user_id)
        role_permissions = {
            'Admin': ['create_customer', 'open_account'],
            'Teller': ['deposit', 'withdraw', 'transfer'],
            'Viewer': ['view_balance', 'view_transaction', 'view_statement']
        }
        return user and action in role_permissions.get(user.role, [])

    def create_user(self, user_id, role):
        if role not in ['Admin', 'Teller', 'Viewer']:
            return 'Invalid role'
        self.users[user_id] = self.User(user_id, role)
        return 'User created'

# Sample Demonstration of Usage:
def main():
    bank_system = BankSystem()
    # Create users
    admin = 'admin_001'
    bank_system.create_user(admin, 'Admin')

    teller = 'teller_001'
    bank_system.create_user(teller, 'Teller')

    viewer = 'viewer_001'
    bank_system.create_user(viewer, 'Viewer')

    # Admin creates a customer
    customer_id = bank_system.create_customer(admin, 'Alice Green', {'age': 30, 'email': 'alice@example.com'})

    # Admin opens accounts
    checking_account = bank_system.open_account(admin, customer_id, 'checking')
    savings_account = bank_system.open_account(admin, customer_id, 'savings')

    # Teller performs operations
    txn_key_deposit = str(uuid4())
    bank_system.deposit(teller, checking_account, 1000, txn_key_deposit)

    txn_key_withdrawal = str(uuid4())
    bank_system.withdraw(teller, checking_account, 200, txn_key_withdrawal)

    txn_key_transfer = str(uuid4())
    bank_system.transfer(teller, checking_account, savings_account, 300, txn_key_transfer)

    # Viewer can see transaction history and balances
    balance = bank_system.get_account_balance(viewer, checking_account)
    print('Checking Account Balance:', balance)

    transactions = bank_system.get_transaction_history(viewer, checking_account)
    print('Transaction History:', transactions)

    statement = bank_system.generate_account_statement(viewer, checking_account)
    print('Account Statement:', statement)

    # Check audit logs
    print('Audit Logs:', bank_system.audit_logs)

if __name__ == '__main__':
    main()