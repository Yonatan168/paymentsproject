from demo import get_balance_in, create_account_in, history_in, deposit_in, transfer_in, SCHEMA
import sqlite3

def test_deposit_in():
    conn = sqlite3.connect(":memory:")
    conn.executescript(SCHEMA)
    conn.row_factory = sqlite3.Row
    
    try:
        # Arrange
        create_account_in(conn, "checking")
        deposit_in(conn, "checking", 500, "starting funds")
        history_before = history_in(conn, "checking")

        # Act
        deposit_in(conn, "checking", 200, "birthday money")

        # Assert
        assert get_balance_in(conn, "checking") == 700

        history_after = history_in(conn, "checking")
        assert len(history_after) == len(history_before) + 1

        newest_entry = history_after[0]
        assert newest_entry["amount"] == 200
        assert newest_entry["memo"] == "birthday money"
    finally:
        conn.close()


if __name__ == "__main__":
    
    #test_deposit_adds_to_balance_and_records_entry()
    test_deposit_in()
    print("Deposit test passed.")

    conn = sqlite3.connect(":memory:")
    conn.executescript(SCHEMA)
    conn.row_factory = sqlite3.Row
    create_account_in(conn, "?")
    deposit_in(conn, "?", 1000, "?")
    print("working")
    history_in(conn, "?")