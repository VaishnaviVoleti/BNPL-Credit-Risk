import sqlite3
import pandas as pd
import os

# Define paths dynamically (Best Practice)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "data", "bnpl_data.csv")
DB_PATH = os.path.join(BASE_DIR, "database", "bnpl_banking.db")

def ingest_data():
    """
    Reads the raw CSV and pushes it to the SQL database.
    This simulates an 'ETL' (Extract, Transform, Load) pipeline.
    """
    
    # 1. Check if data exists
    if not os.path.exists(DATA_PATH):
        print(f"Error: File not found at {DATA_PATH}")
        return

    print("Loading data from CSV...")
    # 2. Load CSV into Pandas
    df = pd.read_csv(DATA_PATH)
    
    #3. Initial Data Inspection
    print(f"Initial data shape: {df.shape}")

    # 4. Clean Column Names (Standardization)
    # SQL prefers 'snake_case' (lowercase_with_underscores) over 'CamelCase'.
    # We replace spaces with underscores and make everything lowercase.
    df.columns = [col.strip().lower().replace(" ", "_") for col in df.columns]
    
    print(f"Data loaded. Columns found: {list(df.columns)}")

    # 5. Connect to Database
    conn = sqlite3.connect(DB_PATH)
    
    # 6. Write to SQL
    # if_exists='replace': Drops the table if it exists and creates a new one.
    # index=False: We don't want the pandas row numbers in our DB.
    table_name = "transactions"
    df.to_sql(table_name, conn, if_exists="replace", index=False)
    
    conn.close()
    print(f"Success! {len(df)} rows inserted into table '{table_name}' in database.")

if __name__ == "__main__":
    ingest_data()