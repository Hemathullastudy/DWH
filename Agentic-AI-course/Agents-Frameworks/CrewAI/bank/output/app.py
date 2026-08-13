import gradio as gr
from bank_system import BankSystem
from uuid import uuid4

# Initialize the banking system
bank_system = BankSystem()

# Create users
admin = 'admin_001'
bank_system.create_user(admin, 'Admin')

teller = 'teller_001'
bank_system.create_user(teller, 'Teller')

viewer = 'viewer_001'
bank_system.create_user(viewer, 'Viewer')

# Helper functions for Gradio
def create_customer(name, age, email):
    customer_id = bank_system.create_customer(admin, name, {'age': age, 'email': email})
    return f'Customer created with ID: {customer_id}'

def open_account(customer_id, account_type):
    account_number = bank_system.open_account(admin, customer_id, account_type)
    return f'Account created with number: {account_number}'

def deposit(account_number, amount):
    txn_key = str(uuid4())
    result = bank_system.deposit(teller, account_number, float(amount), txn_key)
    return f'Deposit Result: {result}'

def withdraw(account_number, amount):
    txn_key = str(uuid4())
    result = bank_system.withdraw(teller, account_number, float(amount), txn_key)
    return f'Withdrawal Result: {result}'

def transfer(from_account, to_account, amount):
    txn_key = str(uuid4())
    result = bank_system.transfer(teller, from_account, to_account, float(amount), txn_key)
    return f'Transfer Result: {result}'

def view_balance(account_number):
    balance = bank_system.get_account_balance(viewer, account_number)
    return f'Balance: {balance}'

def view_transaction_history(account_number):
    transactions = bank_system.get_transaction_history(viewer, account_number)
    return transactions

def view_audit_logs():
    return bank_system.audit_logs

# Gradio UI
with gr.Blocks() as demo:
    gr.Markdown("# Simple Banking System")
    
    with gr.Tab("Create Customer"):
        name = gr.Textbox(label="Name")
        age = gr.Number(label="Age")
        email = gr.Textbox(label="Email")
        create_btn = gr.Button("Create Customer")
        customer_output = gr.Textbox(label="Output", interactive=False)

        create_btn.click(create_customer, [name, age, email], customer_output)

    with gr.Tab("Open Account"):
        customer_id = gr.Textbox(label="Customer ID")
        account_type = gr.Radio(["checking", "savings"], label="Account Type")
        open_account_btn = gr.Button("Open Account")
        account_output = gr.Textbox(label="Output", interactive=False)

        open_account_btn.click(open_account, [customer_id, account_type], account_output)

    with gr.Tab("Deposit"):
        account_num_deposit = gr.Textbox(label="Account Number")
        amount_deposit = gr.Number(label="Amount")
        deposit_btn = gr.Button("Deposit")
        deposit_output = gr.Textbox(label="Output", interactive=False)

        deposit_btn.click(deposit, [account_num_deposit, amount_deposit], deposit_output)

    with gr.Tab("Withdraw"):
        account_num_withdraw = gr.Textbox(label="Account Number")
        amount_withdraw = gr.Number(label="Amount")
        withdraw_btn = gr.Button("Withdraw")
        withdraw_output = gr.Textbox(label="Output", interactive=False)

        withdraw_btn.click(withdraw, [account_num_withdraw, amount_withdraw], withdraw_output)

    with gr.Tab("Transfer"):
        from_account = gr.Textbox(label="From Account")
        to_account = gr.Textbox(label="To Account")
        transfer_amount = gr.Number(label="Amount")
        transfer_btn = gr.Button("Transfer")
        transfer_output = gr.Textbox(label="Output", interactive=False)

        transfer_btn.click(transfer, [from_account, to_account, transfer_amount], transfer_output)

    with gr.Tab("View Balance"):
        account_num_balance = gr.Textbox(label="Account Number")
        view_balance_btn = gr.Button("View Balance")
        balance_output = gr.Textbox(label="Balance", interactive=False)

        view_balance_btn.click(view_balance, [account_num_balance], balance_output)

    with gr.Tab("View Transaction History"):
        account_num_history = gr.Textbox(label="Account Number")
        view_history_btn = gr.Button("View History")
        history_output = gr.Dataframe(label="Transaction History")

        view_history_btn.click(view_transaction_history, [account_num_history], history_output)

    with gr.Tab("Audit Logs"):
        audit_logs_btn = gr.Button("Show Audit Logs")
        audit_logs_output = gr.Dataframe(label="Audit Logs")

        audit_logs_btn.click(view_audit_logs, [], audit_logs_output)

demo.launch()