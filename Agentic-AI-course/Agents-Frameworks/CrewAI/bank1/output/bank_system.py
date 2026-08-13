import datetime
import uuid

class BankSystem:
    def __init__(self):
        self.customers = {}
        self.accounts = {}
        self.transactions = []
        self.audit_log = []
        self.transaction_id_counter = 0
        self.account_number_counter = 0
        self.transaction_keys = set()

    def _generate_customer_id(self):
        return str(uuid.uuid4())

    def _generate_account_number(self):
        self.account_number_counter += 1
        return f"ACC{self.account_number_counter:06d}"

    def _generate_transaction_id(self):
        self.transaction_id_counter += 1
        return f"TXN{self.transaction_id_counter:06d}"

    def _current_timestamp(self):
        return datetime.datetime.now().isoformat()

    def _log_audit(self, operation_type, user_id, affected_entity, result):
        log_entry = {
            "operation_type": operation_type,
            "timestamp": self._current_timestamp(),
            "user_id": user_id,
            "affected_entity": affected_entity,
            "result": result
        }
        self.audit_log.append(log_entry)
        
    def create_customer(self, admin_id, user_role, customer_info):
        if user_role != 'Admin':
            raise PermissionError("Operation not permitted. Admin access is required.")
        
        customer_id = self._generate_customer_id()
        self.customers[customer_id] = {
            "customer_id": customer_id,
            "profile_info": customer_info
        }
        self._log_audit("create_customer", admin_id, customer_id, "success")
        return customer_id

    def open_account(self, admin_id, user_role, customer_id, account_type):
        if user_role != 'Admin' or customer_id not in self.customers:
            raise PermissionError("Operation not permitted or customer does not exist.")
        
        account_number = self._generate_account_number()
        self.accounts[account_number] = {
            "account_number": account_number,
            "customer_id": customer_id,
            "account_type": account_type,
            "balance": 0.0
        }
        self._log_audit("open_account", admin_id, account_number, "success")
        return account_number

    def deposit(self, teller_id, user_role, account_number, amount, transaction_key):
        if user_role != 'Teller' or account_number not in self.accounts or transaction_key in self.transaction_keys:
            self._log_audit("deposit", teller_id, account_number, "failure")
            return False
        
        self.transaction_keys.add(transaction_key)
        self.accounts[account_number]["balance"] += amount
        
        transaction_id = self._generate_transaction_id()
        transaction_record = {
            "transaction_id": transaction_id,
            "timestamp": self._current_timestamp(),
            "transaction_type": "deposit",
            "amount": amount,
            "source_account": None,
            "destination_account": account_number,
            "description": "Deposit operation"
        }
        self.transactions.append(transaction_record)
        self._log_audit("deposit", teller_id, account_number, "success")
        return True

    def withdraw(self, teller_id, user_role, account_number, amount, transaction_key):
        if (user_role != 'Teller' or account_number not in self.accounts or 
                transaction_key in self.transaction_keys or self.accounts[account_number]["balance"] < amount):
            self._log_audit("withdraw", teller_id, account_number, "failure")
            return False
        
        self.transaction_keys.add(transaction_key)
        self.accounts[account_number]["balance"] -= amount
        
        transaction_id = self._generate_transaction_id()
        transaction_record = {
            "transaction_id": transaction_id,
            "timestamp": self._current_timestamp(),
            "transaction_type": "withdrawal",
            "amount": amount,
            "source_account": account_number,
            "destination_account": None,
            "description": "Withdrawal operation"
        }
        self.transactions.append(transaction_record)
        self._log_audit("withdraw", teller_id, account_number, "success")
        return True

    def transfer(self, teller_id, user_role, from_account, to_account, amount, transaction_key):
        if (user_role != 'Teller' or from_account not in self.accounts or to_account not in self.accounts or 
                transaction_key in self.transaction_keys or self.accounts[from_account]["balance"] < amount):
            self._log_audit("transfer", teller_id, f"{from_account}->{to_account}", "failure")
            return False
        
        self.transaction_keys.add(transaction_key)
        self.accounts[from_account]["balance"] -= amount
        self.accounts[to_account]["balance"] += amount
        
        transaction_id = self._generate_transaction_id()
        transaction_record_debit = {
            "transaction_id": transaction_id,
            "timestamp": self._current_timestamp(),
            "transaction_type": "transfer-debit",
            "amount": amount,
            "source_account": from_account,
            "destination_account": to_account,
            "description": "Transfer debit"
        }
        transaction_record_credit = {
            "transaction_id": transaction_id,
            "timestamp": self._current_timestamp(),
            "transaction_type": "transfer-credit",
            "amount": amount,
            "source_account": from_account,
            "destination_account": to_account,
            "description": "Transfer credit"
        }
        self.transactions.append(transaction_record_debit)
        self.transactions.append(transaction_record_credit)
        self._log_audit("transfer", teller_id, f"{from_account}->{to_account}", "success")
        return True

    def get_account_balance(self, viewer_id, user_role, account_number):
        if user_role not in ['Admin', 'Teller', 'Viewer'] or account_number not in self.accounts:
            raise PermissionError("Operation not permitted or account does not exist.")
        
        return self.accounts[account_number]["balance"]

    def get_transaction_history(self, viewer_id, user_role, account_number):
        if user_role not in ['Admin', 'Teller', 'Viewer'] or account_number not in self.accounts:
            raise PermissionError("Operation not permitted or account does not exist.")
        
        return [tx for tx in self.transactions if tx["source_account"] == account_number or tx["destination_account"] == account_number]

    def get_customer_accounts(self, viewer_id, user_role, customer_id):
        if user_role not in ['Admin', 'Teller', 'Viewer'] or customer_id not in self.customers:
            raise PermissionError("Operation not permitted or customer does not exist.")
        
        return [acc for acc in self.accounts.values() if acc["customer_id"] == customer_id]

    def generate_account_statement(self, viewer_id, user_role, account_number):
        if user_role not in ['Admin', 'Teller', 'Viewer'] or account_number not in self.accounts:
            raise PermissionError("Operation not permitted or account does not exist.")
        
        balance = self.get_account_balance(viewer_id, user_role, account_number)
        transactions = self.get_transaction_history(viewer_id, user_role, account_number)
        return {
            "balance": balance,
            "transactions": transactions
        }