import sqlite3
import json
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO, format = '%(levelname)s: %(message)s')
RAW_DATA_PATH =Path(__file__).parent.parent / "data/raw/market_data.json"
DB_PATH = Path(__file__).parent.parent / "database/market_data.db"

#function to load data
def load_raw_to_sqlite():
    if not RAW_DATA_PATH.exists():
        raise FileNotFoundError("Raw json not found")
    
    with open(RAW_DATA_PATH, "r") as f:
        data = json.load(f)
        
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS raw_market_data (
            asset_id TEXT,
            raw_json TEXT
        )"""
        )    
    cursor.execute("DELETE FROM raw_market_data")
    
    for record in data:
        cursor.execute(
            "INSERT INTO raw_market_data VALUES (?, ?)",
            (record["id"], json.dumps(record))
        )
        
    conn.commit()
    conn.close()
    
    logging.info (f"Loaded {len(data)} raw records into SQLite")
    
    
#run script
if __name__ == "__main__":
    load_raw_to_sqlite()
          