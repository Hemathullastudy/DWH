
import gradio as gr
from bank_system import BankSystem

def create_customer(admin_id, role, name):
    try:
        customer_id = bank_system.create_customer(admin_id, role, {'name': name})
        return f"Customer Created with ID: {customer_id}"
    except Exception as e:
        return str(e)

def open_account(admin_id, role, customer_id, account_type):
    try:
        account_number = bank_system.open_account(admin_id, role, customer_id, account_type)
        return f"Account Created with Number: {account_number}"
    except Exception as e:
        return str(e)

def deposit(teller_id, role, account_number, amount, transaction_key):
    try:
        if bank_system.deposit(teller_id, role, account_number, amount, transaction_key):
            return "Deposit Successful"
        else:
            return "Deposit Failed"
    except Exception as e:
        return str(e)

def withdraw(teller_id, role, account_number, amount, transaction_key):
    try:
        if bank_system.withdraw(teller_id, role, account_number, amount, transaction_key):
            return "Withdrawal Successful"
        else:
            return "Withdrawal Failed"
    except Exception as e:
        return str(e)

def transfer(teller_id, role, from_account, to_account, amount, transaction_key):
    try:
        if bank_system.transfer(teller_id, role, from_account, to_account, amount, transaction_key):
            return "Transfer Successful"
        else:
            return "Transfer Failed"
    except Exception as e:
        return str(e)

def view_balance(viewer_id, role, account_number):
    try:
        balance = bank_system.get_account_balance(viewer_id, role, account_number)
        return f"Balance: {balance}"
    except Exception as e:
        return str(e)

def view_transactions(viewer_id, role, account_number):
    try:
        transactions = bank_system.get_transaction_history(viewer_id, role, account_number)
        return transactions
    except Exception as e:
        return str(e)

def audit_log():
    return bank_system.audit_log

bank_system = BankSystem()

with gr.Blocks() as demo:
    gr.Markdown("## Banking System Prototype")
    
    with gr.Tab("Create Customer"):
        admin_id = gr.Textbox(label="Admin ID")
        role = gr.Textbox(label="Role (Admin/Only Admin Can Create)")
        name = gr.Textbox(label="Customer Name")
        create_btn = gr.Button("Create Customer")
        result = gr.Textbox(label="Result")
        create_btn.click(create_customer, [admin_id, role, name], result)
    
    with gr.Tab("Open Account"):
        admin_id = gr.Textbox(label="Admin ID")
        role = gr.Textbox(label="Role (Admin/Only Admin Can Open)")
        customer_id = gr.Textbox(label="Customer ID")
        account_type = gr.Radio(['Checking', 'Savings'], label="Account Type")
        open_btn = gr.Button("Open Account")
        result = gr.Textbox(label="Result")
        open_btn.click(open_account, [admin_id, role, customer_id, account_type], result)
    
    with gr.Tab("Deposit"):
        teller_id = gr.Textbox(label="Teller ID")
        role = gr.Textbox(label="Role (Teller/Only Teller Can Deposit)")
        account_number = gr.Textbox(label="Account Number")
        amount = gr.Number(label="Amount")
        transaction_key = gr.Textbox(label="Transaction Key")
        deposit_btn = gr.Button("Deposit")
        result = gr.Textbox(label="Result")
        deposit_btn.click(deposit, [teller_id, role, account_number, amount, transaction_key], result)

    with gr.Tab("Withdraw"):
        teller_id = gr.Textbox(label="Teller ID")
        role = gr.Textbox(label="Role (Teller/Only Teller Can Withdraw)")
        account_number = gr.Textbox(label="Account Number")
        amount = gr.Number(label="Amount")
        transaction_key = gr.Textbox(label="Transaction Key")
        withdraw_btn = gr.Button("Withdraw")
        result = gr.Textbox(label="Result")
        withdraw_btn.click(withdraw, [teller_id, role, account_number, amount, transaction_key], result)

    with gr.Tab("Transfer"):
        teller_id = gr.Textbox(label="Teller ID")
        role = gr.Textbox(label="Role (Teller/Only Teller Can Transfer)")
        from_account = gr.Textbox(label="From Account")
        to_account = gr.Textbox(label="To Account")
        amount = gr.Number(label="Amount")
        transaction_key = gr.Textbox(label="Transaction Key")
        transfer_btn = gr.Button("Transfer")
        result = gr.Textbox(label="Result")
        transfer_btn.click(transfer, [teller_id, role, from_account, to_account, amount, transaction_key], result)

    with gr.Tab("View Balance"):
        viewer_id = gr.Textbox(label="Viewer ID")
        role = gr.Textbox(label="Role (Admin/Teller/Viewer Can View)")
        account_number = gr.Textbox(label="Account Number")
        view_btn = gr.Button("View Balance")
        balance = gr.Textbox(label="Balance")
        view_btn.click(view_balance, [viewer_id, role, account_number], balance)

    with gr.Tab("View Transactions"):
        viewer_id = gr.Textbox(label="Viewer ID")
        role = gr.Textbox(label="Role (Admin/Teller/Viewer Can View)")
        account_number = gr.Textbox(label="Account Number")
        view_tx_btn = gr.Button("View Transactions")
        transactions = gr.Textbox(label="Transactions")
        view_tx_btn.click(view_transactions, [viewer_id, role, account_number], transactions)

    with gr.Tab("Audit Log"):
        result = gr.Textbox(label="Audit Log")
        log_btn = gr.Button("Show Audit Log")
        log_btn.click(audit_log, outputs=result)

demo.launch()