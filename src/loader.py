import sqlite3
import pandas as pd
import os
from datetime import date
from pathlib import Path


def load_data(ds=None):
    """
    Load cleaned_data.csv into the 'stocks' table as one daily snapshot.

    ds is the load date (YYYY-MM-DD). Airflow passes its run date automatically;
    when run by hand, today's date is used. Running again for the same date
    replaces that date's rows instead of adding duplicates.
    """
    load_date = ds or date.today().isoformat()

    # Step 1: Load cleaned CSV
    csv_path = "cleaned_data.csv"
    if not os.path.exists(csv_path):
        print(f" File not found: {csv_path}")
        return

    df = pd.read_csv(csv_path)
    print(f" Loaded {len(df)} rows from {csv_path}")

    # Step 2: Connect to SQLite database
    db = Path("data/output.db")

    # Ensure folder exists
    db.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(db)
    cursor = conn.cursor()

    # Step 3: Create 'stocks' table
    create_table_query = """
    CREATE TABLE IF NOT EXISTS stocks (
        Ticker TEXT,
        Name TEXT,
        Exchange TEXT,
        Industry TEXT,
        Market_Cap REAL,
        MarketCap_Digit REAL,
        PE_Ratio REAL,
        PEG_Ratio REAL,
        Price REAL,
        load_date TEXT
    );
    """
    cursor.execute(create_table_query)

    # Older databases were created without load_date: add the column once
    existing_columns = [row[1] for row in cursor.execute("PRAGMA table_info(stocks)")]
    if "load_date" not in existing_columns:
        cursor.execute("ALTER TABLE stocks ADD COLUMN load_date TEXT")

    # One row per ticker per day
    cursor.execute("""
    CREATE UNIQUE INDEX IF NOT EXISTS ux_stocks_date_ticker
    ON stocks (load_date, Ticker)
    """)

    # Step 4: Replace this date's snapshot (delete + insert in one transaction)
    insert_query = """
    INSERT INTO stocks (Ticker, Name, Exchange, Industry,
                        Market_Cap, MarketCap_Digit, PE_Ratio, PEG_Ratio, Price, load_date)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """
    data_to_insert = [row + [load_date] for row in df.values.tolist()]

    try:
        cursor.execute("DELETE FROM stocks WHERE load_date = ?", (load_date,))
        replaced = cursor.rowcount
        cursor.executemany(insert_query, data_to_insert)
        inserted = cursor.rowcount
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

    # Step 5: Report
    print(f" Load date {load_date}: replaced {replaced} old rows, inserted {inserted} rows into 'stocks' table.")
    print(" Database connection closed.")


if __name__ == "__main__":
    load_data()
