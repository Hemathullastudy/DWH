import unittest
from bank_system import BankSystem, Customer, Account, Transaction, AuditLog

class TestBankSystem(unittest.TestCase):
    
    def setUp(self):
        self.bank_system = BankSystem()
        self.admin_user = "Admin-123"
        self.teller_user = "Teller-456"
        self.viewer_user = "Viewer-789"
        self.customer_id = self.bank_system.create_customer(self.admin_user, "Alice")
        self.account_number = self.bank_system.open_account(self.admin_user, self.customer_id, "checking")

    # Test customer creation
    def test_create_customer(self):
        customer_id = self.bank_system.create_customer(self.admin_user, "Bob")
        self.assertIn(customer_id, self.bank_system.customers)
        self.assertEqual(self.bank_system.customers[customer_id].name, "Bob")

    # Test opening account
    def test_open_account(self):
        account_number = self.bank_system.open_account(self.admin_user, self.customer_id, "savings")
        customer = self.bank_system.customers[self.customer_id]
        self.assertTrue(any(account.account_number == account_number for account in customer.accounts))

    # Test deposits
    def test_deposit(self):
        transaction_key = "tx-key-01"
        transaction_id = self.bank_system.deposit(self.teller_user, self.account_number, 500.0, transaction_key)
        account = self.bank_system.get_account_by_number(self.account_number)
        transaction = next((txn for txn in account.transaction_history if txn.transaction_id == transaction_id), None)
        self.assertIsNotNone(transaction)
        self.assertEqual(transaction.amount, 500.0)
        self.assertEqual(account.balance, 500.0)

    # Test withdrawals
    def test_withdraw(self):
        self.bank_system.deposit(self.teller_user, self.account_number, 500.0, "tx-key-02")
        transaction_key = "tx-key-03"
        transaction_id = self.bank_system.withdraw(self.teller_user, self.account_number, 200.0, transaction_key)
        account = self.bank_system.get_account_by_number(self.account_number)
        transaction = next((txn for txn in account.transaction_history if txn.transaction_id == transaction_id), None)
        self.assertIsNotNone(transaction)
        self.assertEqual(transaction.amount, 200.0)
        self.assertEqual(account.balance, 300.0)

    # Test transfer
    def test_transfer(self):
        account_number_2 = self.bank_system.open_account(self.admin_user, self.customer_id, "savings")
        self.bank_system.deposit(self.teller_user, self.account_number, 500.0, "tx-key-04")
        transaction_key = "tx-key-05"
        transaction_id = self.bank_system.transfer(self.teller_user, self.account_number, account_number_2, 300.0, transaction_key)
        source_account = self.bank_system.get_account_by_number(self.account_number)
        destination_account = self.bank_system.get_account_by_number(account_number_2)
        self.assertEqual(source_account.balance, 200.0)
        self.assertEqual(destination_account.balance, 300.0)

    # Test insufficient funds
    def test_insufficient_funds_withdrawal(self):
        transaction_key = "tx-key-06"
        result = self.bank_system.withdraw(self.teller_user, self.account_number, 100.0, transaction_key)
        self.assertEqual(result, "Insufficient funds")

    def test_insufficient_funds_transfer(self):
        account_number_2 = self.bank_system.open_account(self.admin_user, self.customer_id, "savings")
        transaction_key = "tx-key-07"
        result = self.bank_system.transfer(self.teller_user, self.account_number, account_number_2, 100.0, transaction_key)
        self.assertEqual(result, "Insufficient funds")

    # Test invalid inputs
    def test_negative_deposit(self):
        transaction_key = "tx-key-08"
        with self.assertRaises(AssertionError):
            self.bank_system.deposit(self.teller_user, self.account_number, -100.0, transaction_key)

    def test_negative_withdrawal(self):
        transaction_key = "tx-key-09"
        with self.assertRaises(AssertionError):
            self.bank_system.withdraw(self.teller_user, self.account_number, -100.0, transaction_key)

    def test_negative_transfer(self):
        account_number_2 = self.bank_system.open_account(self.admin_user, self.customer_id, "savings")
        transaction_key = "tx-key-10"
        with self.assertRaises(AssertionError):
            self.bank_system.transfer(self.teller_user, self.account_number, account_number_2, -100.0, transaction_key)

    # Test idempotency
    def test_idempotent_deposit(self):
        transaction_key = "tx-key-11"
        self.bank_system.deposit(self.teller_user, self.account_number, 100.0, transaction_key)
        result = self.bank_system.deposit(self.teller_user, self.account_number, 100.0, transaction_key)
        self.assertEqual(result, "Transaction already processed")

    def test_idempotent_withdraw(self):
        transaction_key = "tx-key-12"
        self.bank_system.deposit(self.teller_user, self.account_number, 200.0, "tx-key-13")
        self.bank_system.withdraw(self.teller_user, self.account_number, 50.0, transaction_key)
        result = self.bank_system.withdraw(self.teller_user, self.account_number, 50.0, transaction_key)
        self.assertEqual(result, "Transaction already processed")

    def test_idempotent_transfer(self):
        account_number_2 = self.bank_system.open_account(self.admin_user, self.customer_id, "savings")
        self.bank_system.deposit(self.teller_user, self.account_number, 200.0, "tx-key-14")
        transaction_key = "tx-key-15"
        self.bank_system.transfer(self.teller_user, self.account_number, account_number_2, 100.0, transaction_key)
        result = self.bank_system.transfer(self.teller_user, self.account_number, account_number_2, 100.0, transaction_key)
        self.assertEqual(result, "Transaction already processed")

    # Test audit log
    def test_audit_log(self):
        transaction_key = "tx-key-16"
        self.bank_system.deposit(self.teller_user, self.account_number, 100.0, transaction_key)
        audit_log = self.bank_system.audit_logs[-1]
        self.assertEqual(audit_log.operation_type, "deposit")
        self.assertEqual(audit_log.user_id, self.teller_user)
        self.assertEqual(audit_log.affected_entity, self.account_number)

    # Test RBAC
    def test_rbac_create_customer(self):
        with self.assertRaises(PermissionError):
            self.bank_system.create_customer(self.teller_user, "Charlie")

    def test_rbac_deposit(self):
        transaction_key = "tx-key-17"
        with self.assertRaises(PermissionError):
            self.bank_system.deposit(self.viewer_user, self.account_number, 100.0, transaction_key)

    def test_rbac_view_balance(self):
        balance = self.bank_system.get_balance(self.viewer_user, self.account_number)
        self.assertEqual(balance, 0.0)

    def test_rbac_viewer_withdraw(self):
        transaction_key = "tx-key-18"
        with self.assertRaises(PermissionError):
            self.bank_system.withdraw(self.viewer_user, self.account_number, 100.0, transaction_key)

if __name__ == '__main__':
    unittest.main()