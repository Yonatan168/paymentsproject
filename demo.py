import sqlite3
from datetime import datetime, timezone
from pathlib import Path

FEE_PERCENT = 1
DB_PATH = Path(__file__).resolve().with_name("practice.db")

class LedgerError(Exception):
    pass

def connect(): #this will eventually become problematic, since i might access this from various other places
    conn = sqlite3.connect(DB_PATH)
    conn.executescript(SCHEMA)
    conn.row_factory = sqlite3.Row
    return conn


#conn = sqlite3.connect("practice.db")
#conn.row_factory = sqlite3.Row

SCHEMA = """
CREATE TABLE IF NOT EXISTS accounts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    balance INTEGER NOT NULL DEFAULT 0 CHECK (balance >= 0)
);

CREATE TABLE IF NOT EXISTS entries (
id INTEGER PRIMARY KEY AUTOINCREMENT,
account TEXT NOT NULL,
ts TEXT NOT NULL,
amount INTEGER NOT NULL,
memo TEXT NOT NULL DEFAULT ''
);
"""

def _check_amount(cents):
    if type(cents) is not int:
        raise LedgerError("amount must be a whole number of cents")
    if cents <= 0:
        raise LedgerError("amount cant be zero or negative")

def create_account_in(conn, name):
    try:
        with conn:
            conn.execute("INSERT INTO accounts (name) VALUES (?)", (name,),) #this is a tuple with one element, so we need the comma, balance is not included to avoid a lack of history of transactions
    except sqlite3.IntegrityError:
        raise LedgerError(f"Account {name} already exists")
    

def get_balance_in(conn, name):
    row = conn.execute("SELECT balance FROM accounts WHERE name = ?", (name,)).fetchone()
    if row is None:
        raise LedgerError(f"Account {name} does not exist")
    return row["balance"]

def _move(conn, account, amount, memo):
    cur = conn.execute("UPDATE accounts SET balance = balance + ? WHERE name = ?", (amount, account))
    if cur.rowcount == 0:
        raise LedgerError(f"Account {account} does not exist")
    now = datetime.now(timezone.utc).isoformat(timespec="seconds") #timestamp turned into string
    conn.execute("INSERT INTO entries (ts, account, amount, memo) VALUES (?, ?, ?, ?)", (now, account, amount, memo))

def deposit_in(conn, account, amount, memo="deposit"): # double fall back, if memo slot is put in, but no data, then it has default, same if nothing is provided at all
    _check_amount(amount)
    if memo is None:
        memo = "deposit"
    with conn:
        _move(conn, account, amount, memo)


def transfer_in(conn, payer, merchant, amount, memo="transfer"):
    _check_amount(amount)
    if payer == merchant:
        raise LedgerError("Cannot transfer to yourself")
    if memo is None:
        memo = "transfer"
    with conn:
        fee = amount * FEE_PERCENT // 100
        _move(conn, payer, -amount, memo)
        _move(conn, merchant, amount - fee, memo)
        if fee > 0:
            _move(conn, "fees", fee, f"fee for {memo}")
        return fee # if we want to hear about the fee later

def history_in(conn, account=None):
    if account is None:
        cur = conn.execute("SELECT * FROM entries ORDER BY id DESC") #newer id first, more reliable than timestamp since its only to the second
    else:
        cur = conn.execute("SELECT * FROM entries WHERE account = ? ORDER BY id DESC", (account,))
    rows = cur.fetchall()
    results = []
    for row in rows:
        results.append(
            {
                "account": row["account"],
                "ts": row["ts"],
                "amount": row["amount"],
                "memo": row["memo"],
            }
        )
    print(results)
    return results

#not enough redundancy and features (no triggers, not idempotent, no encyption, no website/html, not even my own cli)

#a few dev commands

def delete_all_in(conn):
    with conn:
        conn.execute("DELETE FROM entries")
        conn.execute("DELETE FROM accounts")

def delete_account_in(conn, account):
    with conn:
        conn.execute("DELETE FROM entries WHERE account = ?", (account,))
        conn.execute("DELETE FROM accounts WHERE name = ?", (account,))

def restart_db_in(conn):
    with conn:
        conn.executescript(SCHEMA)

restart_db_in(connect()) #this is a dev command, not to be used in production, it will delete all data and restart the database