import datetime
import logging
import time

import pandas as pd
from tqdm import tqdm

from screener.utils import extract_plan
from .get_tickers import get_nasdaq100_tickers
from .analysis import run_stock_analysis

logging.basicConfig(level=logging.INFO, format=f'\n%(asctime)s - %(levelname)s - %(message)s')
holdings_path = f'holdings/holdings.csv'
holdings_df = pd.read_csv(holdings_path, header=None, names=['ticker', 'purchase_date', 'quantity', 'cost'])

def main():
    """Reads tickers and runs analysis sequentially, with a timer."""
    try:
        tickers = get_nasdaq100_tickers()
        if not tickers:
            print("Could not retrieve tickers. Exiting.")
            return

        analysis_date = datetime.date.today().strftime("%Y-%m-%d")

        print(f"Starting sequential analysis for {len(tickers)} stocks...")
        start_time = time.time()

        # Loop through tickers one by one and show progress with tqdm
        for ticker in tqdm(tickers, desc="Analyzing stocks"):
            logging.log(logging.INFO, f"Starting analysis for {ticker}")
            print(f"Analyzing {ticker}...")
            try:
                results = run_stock_analysis(ticker, analysis_date)
                print(f"Result for {ticker}: {results.get('decision', results['error'])}")
                if results.get('decision'):
                    if results['decision'] == 'BUY' or (results['decision'] == 'SELL'
                                                            and results['ticker'] in holdings_df['ticker']):
                        extract_plan(ticker, analysis_date, results['decision'])
            except Exception as e:
                logging.exception(f"An error occurred: {e}")
            time.sleep(10)

        end_time = time.time()
        total_time = end_time - start_time

        print("\n--- Analysis Complete ---")
        print(f"Total time taken to analyze {len(tickers)} stocks: {total_time:.2f} seconds")
        print(f"Average time per stock: {total_time / len(tickers):.2f} seconds")

    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    main()
