import unittest
from bank_system import BankSystem

class TestBankSystem(unittest.TestCase):
    def setUp(self):
        self.bank_system = BankSystem()
        self.admin_id = 'admin123'
        self.teller_id = 'teller123'
        self.viewer_id = 'viewer123'
        self.customer_info = {'name': 'John Doe', 'email': 'john.doe@example.com'}

    def test_create_customer(self):
        customer_id = self.bank_system.create_customer(self.admin_id, 'Admin', self.customer_info)
        self.assertIn(customer_id, self.bank_system.customers)

    def test_open_account(self):
        customer_id = self.bank_system.create_customer(self.admin_id, 'Admin', self.customer_info)
        account_number = self.bank_system.open_account(self.admin_id, 'Admin', customer_id, 'checking')
        self.assertIn(account_number, self.bank_system.accounts)

    def test_deposit(self):
        customer_id = self.bank_system.create_customer(self.admin_id, 'Admin', self.customer_info)
        account_number = self.bank_system.open_account(self.admin_id, 'Admin', customer_id, 'savings')
        result = self.bank_system.deposit(self.teller_id, 'Teller', account_number, 100.0, 'txn1')
        self.assertTrue(result)
        self.assertEqual(self.bank_system.accounts[account_number]['balance'], 100.0)

    def test_withdraw(self):
        customer_id = self.bank_system.create_customer(self.admin_id, 'Admin', self.customer_info)
        account_number = self.bank_system.open_account(self.admin_id, 'Admin', customer_id, 'savings')
        self.bank_system.deposit(self.teller_id, 'Teller', account_number, 100.0, 'txn2')
        result = self.bank_system.withdraw(self.teller_id, 'Teller', account_number, 50.0, 'txn3')
        self.assertTrue(result)
        self.assertEqual(self.bank_system.accounts[account_number]['balance'], 50.0)

    def test_transfer(self):
        customer_id1 = self.bank_system.create_customer(self.admin_id, 'Admin', self.customer_info)
        customer_id2 = self.bank_system.create_customer(self.admin_id, 'Admin', self.customer_info)
        account_number1 = self.bank_system.open_account(self.admin_id, 'Admin', customer_id1, 'checking')
        account_number2 = self.bank_system.open_account(self.admin_id, 'Admin', customer_id2, 'savings')

        self.bank_system.deposit(self.teller_id, 'Teller', account_number1, 200.0, 'txn4')
        result = self.bank_system.transfer(self.teller_id, 'Teller', account_number1, account_number2, 100.0, 'txn5')
        self.assertTrue(result)
        self.assertEqual(self.bank_system.accounts[account_number1]['balance'], 100.0)
        self.assertEqual(self.bank_system.accounts[account_number2]['balance'], 100.0)

    def test_insufficient_funds(self):
        customer_id = self.bank_system.create_customer(self.admin_id, 'Admin', self.customer_info)
        account_number = self.bank_system.open_account(self.admin_id, 'Admin', customer_id, 'savings')
        result = self.bank_system.withdraw(self.teller_id, 'Teller', account_number, 50.0, 'txn6')
        self.assertFalse(result)

    def test_prevent_negative_deposit(self):
        customer_id = self.bank_system.create_customer(self.admin_id, 'Admin', self.customer_info)
        account_number = self.bank_system.open_account(self.admin_id, 'Admin', customer_id, 'savings')
        with self.assertRaises(PermissionError):
            self.bank_system.deposit(self.teller_id, 'Teller', account_number, -100.0, 'txn7')

    def test_idempotency(self):
        customer_id = self.bank_system.create_customer(self.admin_id, 'Admin', self.customer_info)
        account_number = self.bank_system.open_account(self.admin_id, 'Admin', customer_id, 'savings')
        self.bank_system.deposit(self.teller_id, 'Teller', account_number, 100.0, 'txn8')
        result = self.bank_system.deposit(self.teller_id, 'Teller', account_number, 100.0, 'txn8')
        self.assertFalse(result)
        self.assertEqual(self.bank_system.accounts[account_number]['balance'], 100.0)

    def test_audit_log(self):
        customer_id = self.bank_system.create_customer(self.admin_id, 'Admin', self.customer_info)
        account_number = self.bank_system.open_account(self.admin_id, 'Admin', customer_id, 'savings')
        self.bank_system.deposit(self.teller_id, 'Teller', account_number, 100.0, 'txn9')
        self.assertGreater(len(self.bank_system.audit_log), 0)

    def test_rbac(self):
        customer_id = self.bank_system.create_customer(self.admin_id, 'Admin', self.customer_info)
        with self.assertRaises(PermissionError):
            self.bank_system.open_account(self.teller_id, 'Teller', customer_id, 'checking')
        with self.assertRaises(PermissionError):
            self.bank_system.deposit(self.viewer_id, 'Viewer', 'nonexistent', 50.0, 'txn10')

if __name__ == '__main__':
    unittest.main()