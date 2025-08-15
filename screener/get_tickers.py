import os
import pandas as pd

def get_nasdaq100_tickers():
    """Fetches NASDAQ 100 tickers from Wikipedia."""
    url = "https://en.wikipedia.org/wiki/NASDAQ-100"
    os.makedirs("tickers", exist_ok=True)
    try:
        tables = pd.read_html(url)
        nasdaq_df = tables[4]
        tickers = nasdaq_df['Ticker'].tolist()

        if tickers:
            df = pd.DataFrame(tickers, columns=["Ticker"])
            df.to_csv("tickers/nasdaq-100.csv", index=False)
            print("Successfully saved NASDAQ 100 tickers to data/top_100_stocks.csv")

        return tickers
    except Exception as e:
        print(f"Could not fetch tickers: {e}")
        return []

if __name__ == "__main__":
    tickers = get_nasdaq100_tickers()