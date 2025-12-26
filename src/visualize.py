import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
import logging

# Setup logging to see progress in the terminal
logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

# Paths - using .parent.parent to navigate from /src to the project root
ANALYTICS_PATH = Path(__file__).parent.parent / "data/analytics/market_metrics.csv"
OUTPUT_PATH = Path(__file__).parent.parent / "visuals/dashboard.png"

def load_analytics_data():
    """Loads the CSV file created by the transform script."""
    if not ANALYTICS_PATH.exists():
        raise FileNotFoundError(f"Analytics data not found at {ANALYTICS_PATH}")
    
    df = pd.read_csv(ANALYTICS_PATH)
    logging.info(f"Loaded analytic data with shape {df.shape}")
    return df

def select_top_assets(df, n=20):
    """Sorts data by market cap and takes the top N results."""
    df_sorted = df.sort_values(by="market_cap_usd", ascending=False)
    return df_sorted.head(n)

def create_dashboard(df):
    """Creates a 3-part visual chart of the market data."""
    # Create a figure with 3 rows and 1 column
    fig, axes = plt.subplots(3, 1, figsize=(12, 18))

    # Plot 1 — Price comparison (Bar Chart)
    axes[0].bar(df["asset_id"], df["price_usd"], color='skyblue')
    axes[0].set_title("Top Assets by Price (USD)", fontsize=14)
    axes[0].set_ylabel("Price (USD)")
    axes[0].tick_params(axis="x", rotation=45)

    # Plot 2 — Volume comparison (Bar Chart)
    # FIXED: Changed 'volume' to 'Volume' to match the CSV column name
    axes[1].bar(df["asset_id"], df["Volume_24h_usd"], color='salmon')
    axes[1].set_title("24h Trading Volume (USD)", fontsize=14)
    axes[1].set_ylabel("Volume (USD)")
    axes[1].tick_params(axis="x", rotation=45)

    # Plot 3 — Correlation heatmap
    # FIXED: Changed 'volume' to 'Volume' here as well
    cols = ["price_usd", "market_cap_usd", "Volume_24h_usd"]
    corr = df[cols].corr()
    
    im = axes[2].imshow(corr, cmap='coolwarm')
    axes[2].set_title("Correlation Matrix (Price vs Cap vs Volume)", fontsize=14)
    
    # Setting labels for the heatmap
    axes[2].set_xticks(range(len(corr.columns)))
    axes[2].set_yticks(range(len(corr.columns)))
    axes[2].set_xticklabels(corr.columns)
    axes[2].set_yticklabels(corr.columns)

    # Add a color bar legend to the heatmap
    fig.colorbar(im, ax=axes[2])

    # Adjust layout so charts don't overlap
    plt.tight_layout()
    return fig

def save_dashboard(fig):
    """Creates the visuals folder if it doesn't exist and saves the PNG."""
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUTPUT_PATH)
    logging.info(f"Dashboard successfully saved to: {OUTPUT_PATH}")

# The main execution block
if __name__ == "__main__":
    try:
        # 1. Load the data
        data = load_analytics_data()
        
        # 2. Filter for the top 20 assets
        df_top = select_top_assets(data, n=20)
        
        # 3. Create the visual charts
        dashboard_fig = create_dashboard(df_top)
        
        # 4. Save to file
        save_dashboard(dashboard_fig)
        
    except Exception as e:
        logging.error(f"An error occurred: {e}")