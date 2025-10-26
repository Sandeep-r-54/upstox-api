!pip install -e /content/drive/MyDrive/Upstox
!pip install python-dotenv pandas tqdm
# ==========================================================
# 🔹 Upstox SDK — BankNifty + INDIA VIX 1-Minute Data
# ==========================================================
import os
import json
import pandas as pd
from dotenv import load_dotenv
from upstox_client.configuration import Configuration
from upstox_client.api_client import ApiClient
from upstox_client.api.history_api import HistoryApi
from upstox_client.rest import ApiException

# ==========================================================
# 📁 Load credentials
# ==========================================================
load_dotenv("/content/drive/MyDrive/upstox_env.env")

ACCESS_TOKEN = os.getenv("UPSTOX_ACCESS_TOKEN")
API_VERSION = "2.0"

# ==========================================================
# 🔧 Configure client
# ==========================================================
cfg = Configuration()
cfg.access_token = ACCESS_TOKEN
cfg.api_key['Authorization'] = f"Bearer {ACCESS_TOKEN}"
cfg.host = "https://api.upstox.com"

client = ApiClient(cfg)
history_api = HistoryApi(client)

# ==========================================================
# 📊 Fetch BankNifty Data
# ==========================================================
def fetch_banknifty_data():
    try:
        print("🔧 Fetching 1-min BankNifty data...")

        instrument_key = "NSE_FO|52145"
        interval = "1minute"
        to_date = "2025-10-24"

        candles = history_api.get_historical_candle_data(
            instrument_key,
            interval,
            to_date,
            API_VERSION
        )

        candles_dict = candles.to_dict()
        data = candles_dict.get("data", {}).get("candles", [])

        if not data:
            raise Exception("No BankNifty candle data returned.")

        # Auto-handle 6 or 7 columns
        if len(data[0]) == 6:
            cols = ["timestamp", "open", "high", "low", "close", "volume"]
        elif len(data[0]) == 7:
            cols = ["timestamp", "open", "high", "low", "close", "volume", "open_interest"]
        else:
            raise Exception(f"Unexpected number of columns: {len(data[0])}")

        df = pd.DataFrame(data, columns=cols)
        df["timestamp"] = pd.to_datetime(df["timestamp"])
        df["banknifty_ltp"] = df["close"]
        df["banknifty_volume"] = df["volume"]

        # Filter for date range (16–24 Oct 2025)
        mask = (df["timestamp"] >= "2025-10-16") & (df["timestamp"] <= "2025-10-24")
        df_filtered = df.loc[mask]

        # Keep only required columns
        df_final = df_filtered[["timestamp", "banknifty_ltp", "banknifty_volume"]]

        print(f"✅ BankNifty data fetched: {len(df_final)} rows")
        return df_final

    except Exception as e:
        print(f"❌ Error fetching BankNifty data: {e}")
        return None

# ==========================================================
# 📊 Fetch INDIA VIX Data
# ==========================================================
def fetch_india_vix_data():
    try:
        print("🔧 Fetching 1-min INDIA VIX data...")

        instrument_key = "NSE_INDEX|India VIX"
        interval = "1minute"
        to_date = "2025-10-24"

        candles = history_api.get_historical_candle_data(
            instrument_key,
            interval,
            to_date,
            API_VERSION
        )

        candles_dict = candles.to_dict()
        data = candles_dict.get("data", {}).get("candles", [])

        if not data:
            raise Exception("No INDIA VIX candle data returned.")

        # Auto-handle columns (INDIA VIX typically has 6 columns)
        if len(data[0]) == 6:
            cols = ["timestamp", "open", "high", "low", "close", "volume"]
        elif len(data[0]) == 7:
            cols = ["timestamp", "open", "high", "low", "close", "volume", "open_interest"]
        else:
            raise Exception(f"Unexpected number of columns: {len(data[0])}")

        df = pd.DataFrame(data, columns=cols)
        df["timestamp"] = pd.to_datetime(df["timestamp"])
        df["india_vix_ltp"] = df["close"]

        # Filter for date range (16–24 Oct 2025)
        mask = (df["timestamp"] >= "2025-10-16") & (df["timestamp"] <= "2025-10-24")
        df_filtered = df.loc[mask]

        # Keep only required columns
        df_final = df_filtered[["timestamp", "india_vix_ltp"]]

        print(f"✅ INDIA VIX data fetched: {len(df_final)} rows")
        return df_final

    except Exception as e:
        print(f"❌ Error fetching INDIA VIX data: {e}")
        return None

# ==========================================================
# 🔄 Merge and Save Data
# ==========================================================
def merge_and_save_data(banknifty_df, india_vix_df):
    try:
        if banknifty_df is None or india_vix_df is None:
            raise Exception("Cannot merge - one or both datasets are empty")

        print("🔄 Merging BankNifty and INDIA VIX data...")

        # Merge on timestamp (inner join to keep only common timestamps)
        merged_df = pd.merge(banknifty_df, india_vix_df, on="timestamp", how="inner")

        # Sort by timestamp
        merged_df = merged_df.sort_values("timestamp").reset_index(drop=True)

        print(f"✅ Merged data: {len(merged_df)} rows")
        print("📊 Columns:", merged_df.columns.tolist())

        return merged_df

    except Exception as e:
        print(f"❌ Error merging data: {e}")
        return None

# ==========================================================
# 🚀 Main Execution
# ==========================================================
def main():
    try:
        # Fetch both datasets
        banknifty_df = fetch_banknifty_data()
        india_vix_df = fetch_india_vix_data()

        if banknifty_df is not None and india_vix_df is not None:
            # Merge data
            merged_df = merge_and_save_data(banknifty_df, india_vix_df)

            if merged_df is not None:
                # Save to CSV
                save_path = "/content/drive/MyDrive/USFULLDATA/BANKNIFTY_INDIAVIX_OCT25_1min.csv"
                os.makedirs(os.path.dirname(save_path), exist_ok=True)
                merged_df.to_csv(save_path, index=False)

                print(f"✅ Combined data saved successfully at: {save_path}")
                print("\n📋 Data Preview:")
                print(merged_df.head(10))

                # Show basic info
                print(f"\n📊 Dataset Info:")
                print(f"   Total rows: {len(merged_df)}")
                print(f"   Date range: {merged_df['timestamp'].min()} to {merged_df['timestamp'].max()}")
                print(f"   BankNifty LTP range: {merged_df['banknifty_ltp'].min():.2f} - {merged_df['banknifty_ltp'].max():.2f}")
                print(f"   INDIA VIX LTP range: {merged_df['india_vix_ltp'].min():.2f} - {merged_df['india_vix_ltp'].max():.2f}")

            else:
                print("❌ Failed to merge data")
        else:
            print("❌ One or both data fetches failed")

    except Exception as e:
        print(f"❌ Main execution error: {e}")

# ==========================================================
# ▶️ Run the script
# ==========================================================
if __name__ == "__main__":
    main()
