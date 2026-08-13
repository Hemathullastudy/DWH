#!/usr/bin/env python
import sys
import warnings
import os

from datetime import datetime

from banktestapp.crew import Banktestapp

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")
os.makedirs("output", exist_ok=True)


requirements = """
A simple core banking system for a digital banking platform.

The system should allow administrators to create customers with basic profile information.
The system should allow customers to open one or more bank accounts (checking or savings).
Each account should have a unique account number and track its current balance.

The system should allow deposits and withdrawals.
The system should prevent withdrawals that would result in a negative balance.

The system should allow transfers between accounts.
Transfers must follow double-entry accounting principles (debit one account and credit another).
The system should prevent transfers if insufficient funds are available.

The system should maintain a complete transaction history for each account.
Each transaction should include:
- a unique transaction ID
- timestamp
- transaction type (deposit, withdrawal, transfer)
- amount
- source and/or destination account
- description

The system should provide the ability to:
- Retrieve account balance at any time
- Retrieve transaction history for an account
- Retrieve customer accounts
- Generate a simple account statement (summary of transactions and balance)

The system should maintain an audit log of all state-changing operations.
The audit log should record:
- operation type
- timestamp
- user performing the action
- affected account/customer
- result (success/failure)

The system should enforce basic role-based access control (RBAC):
- Admin: can create customers and accounts
- Teller: can perform deposits, withdrawals, and transfers
- Viewer: can only view balances and transaction history

The system should prevent:
- Negative balances
- Transfers to non-existent accounts
- Duplicate transaction processing (idempotency using a transaction key)

The system should use  in-memory storage by default so it is self-contained.
The system should be implemented in a single Python module and be fully testable without external infrastructure.
"""

module_name = "bank_system.py"
class_name = "BankSystem"


def run():
    inputs = {
        "requirements": requirements,
        "module_name": module_name,
        "class_name": class_name,
    }
    return Banktestapp().crew().kickoff(inputs=inputs)


if __name__ == "__main__":
    run()