import typer
from demo import connect, get_balance_in, create_account_in, history_in, deposit_in, transfer_in
from typing import Optional

app = typer.Typer()

@app.command()
def get_balance(account: str):
    conn = connect()
    current_balance = get_balance_in(conn, account)
    print(f"Balance for account {account}: {current_balance} cents")
    conn.close()


@app.command()
def create_account(account: str):
    conn = connect()
    create_account_in(conn, account)
    print(f"Account {account} created successfully.")
    conn.close()

@app.command()
def history(account: Optional[str] = typer.Argument(None)):
    conn = connect()
    hist_results = history_in(conn, account)
    for entry in hist_results:
        print(f"Account: {entry['account']}, Timestamp: {entry['ts']}, Amount: {entry['amount']} cents, Memo: {entry['memo']}")
    conn.close()

@app.command()
def transfer(payer: str, merchant: str, amount: int, memo: Optional[str] = typer.Argument(None)):
    conn = connect()
    fee = transfer_in(conn, payer, merchant, amount, memo)
    print(f"Transferred {amount} cents from {payer} to {merchant}. Fee charged: {fee} cents.")
    conn.close()

@app.command()
def deposit(account: str, amount: int, memo: Optional[str] = typer.Argument(None)):
    conn = connect()
    deposit_in(conn, account, amount, memo)
    print(f"Deposited {amount} cents into account {account}.")
    conn.close()

if __name__ == "__main__":
    app()

#take a class on security, databases (obviously) since its better to learn than do myself
#hardware class since i dont have a lab, hci is unclear 
