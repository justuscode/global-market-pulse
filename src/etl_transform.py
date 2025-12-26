import pandas as pd
import json
import logging
from pathlib import Path
from typing import List, Dict, Any

logging.basicConfig( format = "%(levelname)s:%(message)s", level = logging.INFO)

RAW_DATA_PATH = Path(__file__).parent.parent /"data/raw/market_data.json"
PROCESSED_DATA_PATH = Path(__file__).parent.parent /"data/processed/market_data_clean.csv"

#function to load json data
def load_raw_json():
    if not RAW_DATA_PATH.exists():
        raise FileNotFoundError("Raw market data not found")
    with open(RAW_DATA_PATH, "r") as f:
        data = json.load(f)
        
    logging.info(f"Loaded {len(data)} raw records")
    return data

#function to  convert json to df
def json_to_dataframe(raw_data):
    df = pd.DataFrame(raw_data)
    logging.info(f"DataFrame created with shape {df.shape}")
    return df

#select and rename columns
def clean_and_select_columns(df):
    df_clean = df[[
        "id",
        "symbol",
        "current_price",
        "market_cap",
        "total_volume",
        "price_change_percentage_24h",
        "last_updated"
    ]].copy()
    
    df_clean.rename(columns = {
        "id": "asset_id",
        "symbol":"symbol",
        "current_price": "price_usd",
        "market_cap": "market_cap_usd",
        "total_volume":"volume_24h_usd",
        "price_change_percentage_24h":"price_change_24h_pct",
        "last_updated":"last_updated"
    }, inplace = True)
    
    logging.info("Selected and renamed columns")
    return df_clean

#converting timestamps and handling missing values
def handle_missing_and_types(df):
    df["last_updated"]= pd.to_datetime(df["last_updated"], errors ="coerce")
    numeric_cols = [
        "price_usd",
        "market_cap_usd",
        "volume_24h_usd",
        "price_change_24h_pct"
    ]
    df[numeric_cols] = df[numeric_cols].fillna(0)
    
    logging.info(f"Handled missing values and data types")
    return df

#saving the clean data
def save_clean_data(df):
    PROCESSED_DATA_PATH.parent.mkdir(parents =True, exist_ok = True)
    df.to_csv(PROCESSED_DATA_PATH, index = False)
    logging.info(f"saved clean data to {PROCESSED_DATA_PATH}")
    
    
    

#run script
if __name__ == "__main__":
    raw_data = load_raw_json()  
    df = json_to_dataframe(raw_data)
    df_clean = clean_and_select_columns(df)
    df_clean = handle_missing_and_types(df_clean)
    save_clean_data(df_clean) 
       
        
