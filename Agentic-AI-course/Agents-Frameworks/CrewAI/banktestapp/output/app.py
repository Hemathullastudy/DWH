
import gradio as gr
from bank_system import BankSystem, AccessDeniedError, InsufficientFundsError, AccountDoesNotExistError, NegativeAmountError, DuplicateTransactionError

bs = BankSystem()
user_roles = {"Admin": "admin", "Teller": "teller", "Viewer": "viewer"}
current_user_role = "Admin"

def switch_role(role):
    global current_user_role
    current_user_role = role
    return f"Switched to role: {role}"

def create_customer(name):
    try:
        customer_id = bs.create_customer(user_roles[current_user_role], current_user_role, name)
        return f"Customer created with ID: {customer_id}"
    except AccessDeniedError as e:
        return str(e)

def open_account(customer_id, account_type):
    try:
        account_number = bs.open_account(user_roles[current_user_role], current_user_role, customer_id, account_type)
        return f"Account created with Number: {account_number}"
    except (AccessDeniedError, AssertionError) as e:
        return str(e)

def deposit(account_number, amount, transaction_id):
    try:
        if bs.deposit(user_roles[current_user_role], current_user_role, account_number, amount, transaction_id):
            return "Deposit successful"
    except (AccessDeniedError, DuplicateTransactionError, NegativeAmountError, AccountDoesNotExistError) as e:
        return str(e)

def withdraw(account_number, amount, transaction_id):
    try:
        if bs.withdraw(user_roles[current_user_role], current_user_role, account_number, amount, transaction_id):
            return "Withdrawal successful"
    except (AccessDeniedError, DuplicateTransactionError, InsufficientFundsError, NegativeAmountError, AccountDoesNotExistError) as e:
        return str(e)

def transfer(from_account, to_account, amount, transaction_id):
    try:
        if bs.transfer(user_roles[current_user_role], current_user_role, from_account, to_account, amount, transaction_id):
            return "Transfer successful"
    except (AccessDeniedError, DuplicateTransactionError, InsufficientFundsError, NegativeAmountError, AccountDoesNotExistError) as e:
        return str(e)

def view_balance(account_number):
    try:
        balance = bs.get_balance(user_roles[current_user_role], current_user_role, account_number)
        return f"Balance: {balance}"
    except (AccessDeniedError, AccountDoesNotExistError) as e:
        return str(e)

def view_transaction_history(account_number):
    try:
        history = bs.get_transaction_history(user_roles[current_user_role], current_user_role, account_number)
        return history
    except (AccessDeniedError, AccountDoesNotExistError) as e:
        return str(e)

def show_audit_log():
    return bs.audit_log.records

with gr.Blocks() as demo:
    gr.Markdown("# Simple Banking System Prototype")
    
    role_selector = gr.Dropdown(["Admin", "Teller", "Viewer"], label="Select Role", interactive=True)
    gr.Markdown(value=lambda: switch_role("Admin"))
    
    role_selector.change(fn=switch_role, inputs=role_selector, outputs="text")
    
    with gr.Tabs():
        with gr.TabItem("Create Customer"):
            with gr.Row():
                name = gr.Textbox(label="Customer Name")
                create_btn = gr.Button("Create Customer")
                result = gr.Textbox(label="Result")
                create_btn.click(fn=create_customer, inputs=name, outputs=result)
        
        with gr.TabItem("Open Account"):
            with gr.Row():
                customer_id = gr.Textbox(label="Customer ID")
                account_type = gr.Dropdown(["checking", "savings"], label="Account Type")
                open_btn = gr.Button("Open Account")
                result = gr.Textbox(label="Result")
                open_btn.click(fn=open_account, inputs=[customer_id, account_type], outputs=result)
        
        with gr.TabItem("Deposit"):
            with gr.Row():
                account_number = gr.Textbox(label="Account Number")
                amount = gr.Number(label="Amount")
                transaction_id = gr.Textbox(label="Transaction ID")
                deposit_btn = gr.Button("Deposit")
                result = gr.Textbox(label="Result")
                deposit_btn.click(fn=deposit, inputs=[account_number, amount, transaction_id], outputs=result)
        
        with gr.TabItem("Withdraw"):
            with gr.Row():
                account_number = gr.Textbox(label="Account Number")
                amount = gr.Number(label="Amount")
                transaction_id = gr.Textbox(label="Transaction ID")
                withdraw_btn = gr.Button("Withdraw")
                result = gr.Textbox(label="Result")
                withdraw_btn.click(fn=withdraw, inputs=[account_number, amount, transaction_id], outputs=result)
        
        with gr.TabItem("Transfer"):
            with gr.Row():
                from_account = gr.Textbox(label="From Account")
                to_account = gr.Textbox(label="To Account")
                amount = gr.Number(label="Amount")
                transaction_id = gr.Textbox(label="Transaction ID")
                transfer_btn = gr.Button("Transfer")
                result = gr.Textbox(label="Result")
                transfer_btn.click(fn=transfer, inputs=[from_account, to_account, amount, transaction_id], outputs=result)
        
        with gr.TabItem("View Balance"):
            with gr.Row():
                account_number = gr.Textbox(label="Account Number")
                view_btn = gr.Button("View Balance")
                result = gr.Textbox(label="Result")
                view_btn.click(fn=view_balance, inputs=account_number, outputs=result)
        
        with gr.TabItem("Transaction History"):
            with gr.Row():
                account_number = gr.Textbox(label="Account Number")
                history_btn = gr.Button("View Transaction History")
                result = gr.Textbox(label="Result", lines=5)
                history_btn.click(fn=view_transaction_history, inputs=account_number, outputs=result)
        
        with gr.TabItem("Audit Log"):
            with gr.Row():
                log_btn = gr.Button("Show Audit Log")
                audit_log = gr.JSON(label="Audit Log")
                log_btn.click(fn=show_audit_log, outputs=audit_log)

demo.launch()