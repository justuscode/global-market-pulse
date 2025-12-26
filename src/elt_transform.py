import sqlite3
import json
import pandas as pd 
from pathlib import Path
import logging

logging.basicConfig(level = logging.INFO, format = '%(levelname)s: %(message)s') 

DB_PATH = Path(__file__).parent.parent / 'database/market_data.db'
ANALYTICS_PATH = Path(__file__).parent.parent/ 'data/analytics/market_metrics.csv'

#transform function
def transform_from_sqlite():
    conn = sqlite3.connect(DB_PATH)
    
    df_raw = pd.read_sql(
        "SELECT raw_json FROM raw_market_data", conn
    )
    
    conn.close()
    
    records = df_raw["raw_json"].apply(json.loads).tolist()
    df = pd.DataFrame(records)
    
    #Data cleaning and transformation
    df_analytics = df[[
        "id",
        "current_price",
        "market_cap",
        "total_volume"
    ]].copy()
    
    df_analytics.rename(columns ={
        "id":"asset_id",
        "current_price": "price_usd",
        "market_cap" : "market_cap_usd",
        "total_volume": "Volume_24h_usd"
    }, inplace = True)
    
    #saving transformed data
    ANALYTICS_PATH.parent.mkdir(parents = True, exist_ok = True)
    df_analytics.to_csv(ANALYTICS_PATH, index = False)
    
    #log to check if it is done
    logging.info("ELT analytics transformed")
    
#run script
if __name__ == "__main__":
    transform_from_sqlite()
    