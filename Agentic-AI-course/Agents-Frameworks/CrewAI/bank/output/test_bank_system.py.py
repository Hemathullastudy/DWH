```python
import unittest
from uuid import uuid4
from bank_system import BankSystem

class TestBankSystem(unittest.TestCase):
    def setUp(self):
        self.bank_system = BankSystem()
        self.admin = 'admin_001'
        self.teller = 'teller_001'
        self.viewer = 'viewer_001'
        # Create users
        self.bank_system.create_user(self.admin, 'Admin')
        self.bank_system.create_user(self.teller, 'Teller')
        self.bank_system.create_user(self.viewer, 'Viewer')

    def test_create_customer(self):
        customer_id = self.bank_system.create_customer(self.admin, 'John Doe', {'email': 'john@example.com'})
        self.assertIn(customer_id, self.bank_system.customers)
        
    def test_open_account(self):
        customer_id = self.bank_system.create_customer(self.admin, 'John Doe', {'email': 'john@example.com'})
        account_number = self.bank_system.open_account(self.admin, customer_id, 'checking')
        self.assertIn(account_number, self.bank_system.accounts)

    def test_deposit(self):
        customer_id = self.bank_system.create_customer(self.admin, 'John Doe', {'email': 'john@example.com'})
        account_number = self.bank_system.open_account(self.admin, customer_id, 'checking')
        txn_key = str(uuid4())
        result = self.bank_system.deposit(self.teller, account_number, 1000, txn_key)
        self.assertEqual(self.bank_system.get_account_balance(self.viewer, account_number), 1000)
        # Test idempotency
        result_duplicate = self.bank_system.deposit(self.teller, account_number, 1000, txn_key)
        self.assertEqual(result_duplicate, 'Duplicate transaction')

    def test_withdraw(self):
        customer_id = self.bank_system.create_customer(self.admin, 'John Doe', {'email': 'john@example.com'})
        account_number = self.bank_system.open_account(self.admin, customer_id, 'checking')
        deposit_txn_key = str(uuid4())
        self.bank_system.deposit(self.teller, account_number, 1000, deposit_txn_key)
        withdraw_txn_key = str(uuid4())
        result = self.bank_system.withdraw(self.teller, account_number, 500, withdraw_txn_key)
        self.assertEqual(self.bank_system.get_account_balance(self.viewer, account_number), 500)
        # Test insufficient funds
        withdraw_txn_key_invalid = str(uuid4())
        result_insufficient = self.bank_system.withdraw(self.teller, account_number, 600, withdraw_txn_key_invalid)
        self.assertEqual(result_insufficient, 'Insufficient funds')

    def test_transfer(self):
        customer_id = self.bank_system.create_customer(self.admin, 'John Doe', {'email': 'john@example.com'})
        checking_account = self.bank_system.open_account(self.admin, customer_id, 'checking')
        savings_account = self.bank_system.open_account(self.admin, customer_id, 'savings')
        deposit_txn_key = str(uuid4())
        self.bank_system.deposit(self.teller, checking_account, 1000, deposit_txn_key)
        transfer_txn_key = str(uuid4())
        result = self.bank_system.transfer(self.teller, checking_account, savings_account, 300, transfer_txn_key)
        self.assertEqual(self.bank_system.get_account_balance(self.viewer, checking_account), 700)
        self.assertEqual(self.bank_system.get_account_balance(self.viewer, savings_account), 300)
        # Test ledger integrity
        history_checking = self.bank_system.get_transaction_history(self.viewer, checking_account)
        history_savings = self.bank_system.get_transaction_history(self.viewer, savings_account)
        self.assertTrue(any(txn.transaction_id == transfer_txn_key for txn in history_checking))
        self.assertTrue(any(txn.transaction_id == transfer_txn_key for txn in history_savings))

    def test_audit_log(self):
        customer_id = self.bank_system.create_customer(self.admin, 'John Doe', {'email': 'john@example.com'})
        self.assertTrue(any(log.operation_type == 'create_customer' for log in self.bank_system.audit_logs))

    def test_permission_checks(self):
        # Viewer should not be able to create a customer
        result = self.bank_system.create_customer(self.viewer, 'Jane Doe', {'email': 'jane@example.com'})
        self.assertEqual(result, 'Permission Denied')

unittest.main()
```