import requests
import json
import time
import logging
from pathlib import Path

# Configure logging to see what's happening
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

# In a real project, these would be in src/utils/config.py
RAW_DATA_PATH = Path(__file__).parent.parent / "data/raw/market_data.json"
BASE_URL = "https://api.coingecko.com/api/v3/coins/markets"
PARAMS = {
    "vs_currency": "usd",
    "order": "market_cap_desc",
    "per_page": 100,
    "sparkline": "false"
}

def fetch_page(page_num):
    """Fetch a single page of data from the API."""
    params = PARAMS.copy()
    params["page"] = page_num
    
    try:
        response = requests.get(BASE_URL, params=params, timeout=10)
        # raise_for_status() checks for 404, 500, etc.
        response.raise_for_status() 
        return response.json()
    except requests.exceptions.HTTPError as e:
        if response.status_code == 429:
            logging.warning("Rate limit hit! Coingecko is picky.")
        else:
            logging.error(f"HTTP Error: {e}")
        return []
    except Exception as e:
        logging.error(f"Unexpected Error: {e}")
        return []

def fetch_all_data(max_pages=5):
    """Loops through pages and gathers data."""
    all_data = []
    for page in range(1, max_pages + 1):
        logging.info(f"Extracting page {page}...")
        data = fetch_page(page)
        
        if not data:
            break # Stop if we hit an error or empty page
            
        all_data.extend(data)
        # Respect the API's rate limit
        time.sleep(1.5) 
        
    return all_data

def save_raw_data(data):
    """Saves list to JSON file."""
    if not data:
        logging.error("No data to save!")
        return

    RAW_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(RAW_DATA_PATH, "w") as f:
        json.dump(data, f, indent=4)
    logging.info(f"Successfully saved {len(data)} records to {RAW_DATA_PATH}")
#run scricpt
if __name__ == "__main__":
    raw_json_data = fetch_all_data(max_pages=3)
    logging.info(f"DEBUG: raw_json_data length = {len(raw_json_data)}")
    save_raw_data(raw_json_data)
